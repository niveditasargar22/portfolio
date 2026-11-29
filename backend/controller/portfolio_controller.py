import hmac
import logging
import os
from functools import wraps

from flask import jsonify, request
from itsdangerous import BadSignature, SignatureExpired, URLSafeTimedSerializer
from psycopg2 import Error as PostgresError, IntegrityError
from werkzeug.security import check_password_hash

from models import portfolio_model

logger = logging.getLogger(__name__)
CONTENT_FIELDS = {
    "home": {"availability", "headline", "subheadline"},
    "about": {"title", "body"},
    "skills": {"title", "subtitle"},
    "projects": {"title", "subtitle"},
    "contact": {"title", "message", "email", "linkedin", "github"},
}
PASSWORD_RESET_CODE_MIN_LENGTH = 32


def _serializer():
    secret = os.getenv("ADMIN_SESSION_SECRET")
    if not secret:
        return None
    return URLSafeTimedSerializer(secret, salt="portfolio-admin")


def require_admin(handler):
    @wraps(handler)
    def wrapped(*args, **kwargs):
        authorization = request.headers.get("Authorization", "")
        scheme, _, token = authorization.partition(" ")
        serializer = _serializer()
        if scheme.lower() != "bearer" or not token or serializer is None:
            return jsonify({"error": "Admin authentication required."}), 401
        try:
            claims = serializer.loads(token, max_age=8 * 60 * 60)
        except (BadSignature, SignatureExpired):
            return jsonify({"error": "Admin session is invalid or expired."}), 401
        if (
            not isinstance(claims, dict)
            or claims.get("admin") is not True
            or not isinstance(claims.get("username"), str)
            or type(claims.get("auth_version")) is not int
        ):
            return jsonify({"error": "Admin session is invalid or expired."}), 401
        try:
            auth_version = portfolio_model.get_admin_auth_version(claims["username"])
        except PostgresError:
            logger.exception("Could not verify admin session")
            return jsonify({"error": "Admin authentication is temporarily unavailable."}), 503
        if auth_version != claims["auth_version"]:
            return jsonify({"error": "Admin session is invalid or expired."}), 401
        return handler(*args, **kwargs)

    return wrapped


def get_public_portfolio():
    try:
        return jsonify(portfolio_model.get_portfolio())
    except PostgresError:
        logger.exception("Could not load portfolio content")
        return jsonify({"error": "Portfolio content is temporarily unavailable."}), 503


@require_admin
def get_admin_portfolio():
    try:
        return jsonify(portfolio_model.get_portfolio())
    except PostgresError:
        logger.exception("Could not load portfolio content for admin")
        return jsonify({"error": "Portfolio content is temporarily unavailable."}), 503


def admin_login():
    payload = request.get_json(silent=True) or {}
    username = payload.get("username")
    password = payload.get("password")
    if not isinstance(username, str) or not isinstance(password, str):
        return jsonify({"error": "Username and password are required."}), 400

    try:
        admin = portfolio_model.get_admin_user(username)
    except PostgresError:
        logger.exception("Could not verify admin credentials")
        return jsonify({"error": "Admin sign-in is temporarily unavailable."}), 503

    if not admin or not check_password_hash(admin["password_hash"], password):
        return jsonify({"error": "Incorrect password."}), 401

    serializer = _serializer()
    if serializer is None:
        return jsonify({"error": "Admin session signing is not configured."}), 503
    return jsonify(
        {
            "token": serializer.dumps(
                {
                    "admin": True,
                    "username": username,
                    "auth_version": admin["auth_version"],
                }
            )
        }
    )


def recover_admin_password():
    payload = request.get_json(silent=True) or {}
    if not isinstance(payload, dict):
        return jsonify({"error": "Username, recovery code, and new password are required."}), 400
    username = payload.get("username")
    recovery_code = payload.get("recovery_code")
    password = payload.get("password")
    if (
        not isinstance(username, str)
        or not username.strip()
        or len(username) > 256
        or not isinstance(recovery_code, str)
        or not recovery_code
        or len(recovery_code) > 1024
        or not isinstance(password, str)
    ):
        return jsonify({"error": "Username, recovery code, and new password are required."}), 400
    if len(password) < 12:
        return jsonify({"error": "Password must be at least 12 characters."}), 400
    if len(password) > 1024:
        return jsonify({"error": "Password must be 1024 characters or fewer."}), 400

    expected_code = os.getenv("ADMIN_RECOVERY_CODE", "")
    if len(expected_code) < PASSWORD_RESET_CODE_MIN_LENGTH or not expected_code.isascii():
        return jsonify({"error": "Password recovery is not configured."}), 503
    if not hmac.compare_digest(recovery_code, expected_code):
        return jsonify({"error": "Invalid username or recovery code."}), 401

    try:
        updated = portfolio_model.reset_admin_password(username.strip(), password)
    except PostgresError:
        logger.exception("Could not reset admin password")
        return jsonify({"error": "Password reset is temporarily unavailable."}), 503
    if not updated:
        return jsonify({"error": "Invalid username or recovery code."}), 401
    return jsonify({"message": "Password updated. You can now sign in."})


@require_admin
def update_content():
    payload = request.get_json(silent=True)
    if not isinstance(payload, dict) or set(payload) != set(CONTENT_FIELDS):
        return jsonify({"error": "Provide all editable portfolio sections."}), 400
    for section, fields in CONTENT_FIELDS.items():
        section_data = payload.get(section)
        if (
            not isinstance(section_data, dict)
            or set(section_data) != fields
            or any(not isinstance(value, str) for value in section_data.values())
        ):
            return jsonify({"error": f"Invalid {section} content."}), 400
    try:
        portfolio_model.save_content(payload)
        return jsonify({"content": payload})
    except PostgresError:
        logger.exception("Could not save portfolio content")
        return jsonify({"error": "Could not save portfolio content."}), 503


def _project_payload(payload):
    if not isinstance(payload, dict):
        return None
    title = payload.get("title")
    category = payload.get("category")
    description = payload.get("description")
    tags = payload.get("tags", [])
    image_url = payload.get("image_url", "")
    project_url = payload.get("project_url", "")
    position = payload.get("position", 0)
    if (
        not all(isinstance(value, str) and value.strip() for value in (title, category, description))
        or not isinstance(image_url, str)
        or not isinstance(project_url, str)
        or not isinstance(tags, list)
        or any(not isinstance(tag, str) or not tag.strip() for tag in tags)
        or not isinstance(position, int)
        or isinstance(position, bool)
    ):
        return None
    return {
        "title": title.strip(),
        "category": category.strip(),
        "description": description.strip(),
        "image_url": image_url.strip(),
        "project_url": project_url.strip(),
        "tags": [tag.strip() for tag in tags],
        "position": position,
    }


def _skill_payload(payload):
    if not isinstance(payload, dict):
        return None
    category = payload.get("category")
    name = payload.get("name")
    position = payload.get("position", 0)
    if (
        not isinstance(category, str)
        or not category.strip()
        or not isinstance(name, str)
        or not name.strip()
        or not isinstance(position, int)
        or isinstance(position, bool)
    ):
        return None
    return {"category": category.strip(), "name": name.strip(), "position": position}


@require_admin
def create_project():
    project = _project_payload(request.get_json(silent=True))
    if project is None:
        return jsonify({"error": "Provide a title, category, description, tags, and valid order."}), 400
    try:
        return jsonify({"project": portfolio_model.create_project(project)}), 201
    except PostgresError:
        logger.exception("Could not create project")
        return jsonify({"error": "Could not create project."}), 503


@require_admin
def edit_project(project_id):
    project = _project_payload(request.get_json(silent=True))
    if project is None:
        return jsonify({"error": "Provide a title, category, description, tags, and valid order."}), 400
    try:
        saved = portfolio_model.update_project(project_id, project)
        if saved is None:
            return jsonify({"error": "Project not found."}), 404
        return jsonify({"project": saved})
    except PostgresError:
        logger.exception("Could not update project")
        return jsonify({"error": "Could not update project."}), 503


@require_admin
def remove_project(project_id):
    try:
        if not portfolio_model.delete_project(project_id):
            return jsonify({"error": "Project not found."}), 404
        return jsonify({"deleted": True})
    except PostgresError:
        logger.exception("Could not delete project")
        return jsonify({"error": "Could not delete project."}), 503


@require_admin
def create_skill():
    skill = _skill_payload(request.get_json(silent=True))
    if skill is None:
        return jsonify({"error": "Provide a skill name, category, and valid order."}), 400
    try:
        return jsonify({"skill": portfolio_model.create_skill(skill)}), 201
    except IntegrityError:
        return jsonify({"error": "That skill already exists in this category."}), 409
    except PostgresError:
        logger.exception("Could not create skill")
        return jsonify({"error": "Could not create skill."}), 503


@require_admin
def edit_skill(skill_id):
    skill = _skill_payload(request.get_json(silent=True))
    if skill is None:
        return jsonify({"error": "Provide a skill name, category, and valid order."}), 400
    try:
        saved = portfolio_model.update_skill(skill_id, skill)
        if saved is None:
            return jsonify({"error": "Skill not found."}), 404
        return jsonify({"skill": saved})
    except IntegrityError:
        return jsonify({"error": "That skill already exists in this category."}), 409
    except PostgresError:
        logger.exception("Could not update skill")
        return jsonify({"error": "Could not update skill."}), 503


@require_admin
def remove_skill(skill_id):
    try:
        if not portfolio_model.delete_skill(skill_id):
            return jsonify({"error": "Skill not found."}), 404
        return jsonify({"deleted": True})
    except PostgresError:
        logger.exception("Could not delete skill")
        return jsonify({"error": "Could not delete skill."}), 503
