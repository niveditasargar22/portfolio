from flask import Blueprint

from controller.health_controller import health_check

health_routes = Blueprint("health", __name__)
health_routes.add_url_rule("/health", view_func=health_check, methods=["GET"])
