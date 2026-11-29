import os

from dotenv import load_dotenv
from flask import Flask
from flask_cors import CORS

from models.portfolio_model import initialize_database
from routes.portfolio_routes import portfolio_routes
from routes.health_routes import health_routes

load_dotenv()


def create_app():
    app = Flask(__name__)
    frontend_origin = os.getenv("FRONTEND_ORIGIN", "").rstrip("/")
    allowed_origins = ["http://localhost:5173", "http://127.0.0.1:5173"]
    if frontend_origin:
        allowed_origins.append(frontend_origin)
    CORS(
        app,
        resources={r"/api/*": {"origins": allowed_origins}},
    )
    app.register_blueprint(health_routes, url_prefix="/api")
    app.register_blueprint(portfolio_routes, url_prefix="/api")
    initialize_database()
    return app


app = create_app()


if __name__ == "__main__":
    app.run(
        host=os.getenv("HOST", "0.0.0.0"),
        port=int(os.getenv("PORT", "5000")),
        debug=os.getenv("FLASK_DEBUG", "false").lower() == "true",
    )
