import os

from datetime import timedelta
from dotenv import load_dotenv
from flask import Flask, jsonify, request

from routes.user_routes import user_bp
from routes.academic_routes import academic_bp
from routes.work_routes import work_bp
from routes.conflict_routes import conflict_bp
from routes.reminder_routes import reminder_bp
from routes.budget_routes import budget_bp
from routes.dashboard_routes import dashboard_bp
from routes.study_routes import study_bp

from routes.auth_routes import auth_bp
from auth_security import protect_request

load_dotenv()

def create_app():

    app = Flask(__name__)

    secret_key = os.getenv("SECRET_KEY")

    if not secret_key:
        raise RuntimeError("SECRET_KEY is missing")

    # Session configuration
    app.config.update(
        SECRET_KEY=secret_key,
        SESSION_COOKIE_NAME="studentsync_session",
        SESSION_COOKIE_HTTPONLY=True,
        SESSION_COOKIE_SAMESITE="Lax",
        SESSION_COOKIE_SECURE=(
            os.getenv("COOKIE_SECURE", "false").lower()
            == "true"
        ),
        PERMANENT_SESSION_LIFETIME=timedelta(days=1),
        MAX_CONTENT_LENGTH=1024 * 1024
    )

    # Register authentication
    app.register_blueprint(auth_bp)

    # Register existing blueprints
    app.register_blueprint(user_bp)
    app.register_blueprint(academic_bp)
    app.register_blueprint(work_bp)
    app.register_blueprint(conflict_bp)
    app.register_blueprint(reminder_bp)
    app.register_blueprint(budget_bp)
    app.register_blueprint(dashboard_bp)
    app.register_blueprint(study_bp)

    # Check security before executing routes
    app.before_request(protect_request)

    # Prevent private API responses from being cached
    @app.after_request
    def disable_cache(response):

        if request.path.startswith(("/auth/", "/users")):
            response.headers["Cache-Control"] = "no-store"

        return response

    # Handle invalid input
    @app.errorhandler(ValueError)
    def invalid_data(error):
        return jsonify({
            "error": str(error)
        }), 400

    @app.get("/")
    def home():
        return jsonify({
            "app": "StudentSync",
            "status": "running"
        })

    return app

if __name__ == "__main__":
    create_app().run(debug=True)