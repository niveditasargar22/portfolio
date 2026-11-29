from flask import Blueprint

from controller.portfolio_controller import (
    admin_login,
    create_project,
    create_skill,
    edit_project,
    edit_skill,
    get_admin_portfolio,
    get_public_portfolio,
    recover_admin_password,
    remove_project,
    remove_skill,
    update_content,
)

portfolio_routes = Blueprint("portfolio", __name__)
portfolio_routes.add_url_rule("/portfolio", view_func=get_public_portfolio, methods=["GET"])
portfolio_routes.add_url_rule("/admin/login", view_func=admin_login, methods=["POST"])
portfolio_routes.add_url_rule(
    "/admin/password-reset",
    view_func=recover_admin_password,
    methods=["POST"],
)
portfolio_routes.add_url_rule(
    "/admin/content", view_func=get_admin_portfolio, methods=["GET"]
)
portfolio_routes.add_url_rule("/admin/content", view_func=update_content, methods=["PUT"])
portfolio_routes.add_url_rule("/admin/projects", view_func=create_project, methods=["POST"])
portfolio_routes.add_url_rule(
    "/admin/projects/<int:project_id>", view_func=edit_project, methods=["PUT"]
)
portfolio_routes.add_url_rule(
    "/admin/projects/<int:project_id>", view_func=remove_project, methods=["DELETE"]
)
portfolio_routes.add_url_rule("/admin/skills", view_func=create_skill, methods=["POST"])
portfolio_routes.add_url_rule(
    "/admin/skills/<int:skill_id>", view_func=edit_skill, methods=["PUT"]
)
portfolio_routes.add_url_rule(
    "/admin/skills/<int:skill_id>", view_func=remove_skill, methods=["DELETE"]
)
