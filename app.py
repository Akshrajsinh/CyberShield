"""
CyberShield: Interactive Cyber Crime Investigation Simulator
Flask application factory.

Run locally with:
    python run.py
then open http://127.0.0.1:5000
"""
import os
from datetime import datetime

from flask import Flask, g, render_template
from dotenv import load_dotenv

from config import config_map
import models
from services import mission_service, chatbot_service

load_dotenv()


def _seed_demo_accounts(app):
    """Creates a 'demo' trainee account and an 'admin' account the first
    time the app runs, so graders/instructors can log in immediately."""
    from models import user as user_model
    if not user_model.get_by_username("demo"):
        user_model.create_user("demo", "demo@cybershield.local", "Demo Investigator", "demo1234")
    if not user_model.get_by_username("admin"):
        user_model.create_user("admin", "admin@cybershield.local", "Site Administrator",
                                "admin1234", is_admin=True)


def create_app(env=None):
    env = env or os.environ.get("FLASK_ENV", "development")
    app = Flask(__name__, instance_relative_config=True)
    app.config.from_object(config_map.get(env, config_map["default"]))

    os.makedirs(os.path.join(app.config["BASE_DIR"], "instance"), exist_ok=True)
    os.makedirs(app.config["CERTIFICATE_FOLDER"], exist_ok=True)
    os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)

    # ---- data layer ----
    models.init_app(app)
    with app.app_context():
        models.init_db(app)  # idempotent: CREATE TABLE IF NOT EXISTS + INSERT OR IGNORE seeds
        _seed_demo_accounts(app)

    # ---- static-content services ----
    mission_service.configure(app)
    chatbot_service.configure(app)

    # ---- request lifecycle: load the logged-in user (if any) onto g.user ----
    from services.authentication_service import load_logged_in_user

    @app.before_request
    def _load_user():
        load_logged_in_user()

    # ---- template globals / context ----
    @app.context_processor
    def inject_globals():
        return {
            "current_user": g.get("user"),
            "current_year": datetime.utcnow().year,
            "total_mission_count": mission_service.total_mission_count(),
        }

    from utils.helpers import format_datetime, seconds_to_mmss
    app.jinja_env.filters["fmt_datetime"] = format_datetime
    app.jinja_env.filters["mmss"] = seconds_to_mmss

    # ---- blueprints ----
    from routes import auth, dashboard, missions, investigation, leaderboard, achievements
    from routes import certificate, chatbot, lab, api, admin, learning

    app.register_blueprint(auth.bp)
    app.register_blueprint(dashboard.bp)
    app.register_blueprint(missions.bp)
    app.register_blueprint(investigation.bp)
    app.register_blueprint(leaderboard.bp)
    app.register_blueprint(achievements.bp)
    app.register_blueprint(certificate.bp)
    app.register_blueprint(chatbot.bp)
    app.register_blueprint(lab.bp)
    app.register_blueprint(api.bp)
    app.register_blueprint(admin.bp)
    app.register_blueprint(learning.bp)

    # ---- error pages ----
    @app.errorhandler(404)
    def not_found(e):
        return render_template("errors/404.html"), 404

    @app.errorhandler(403)
    def forbidden(e):
        return render_template("errors/403.html"), 403

    @app.errorhandler(500)
    def server_error(e):
        return render_template("errors/500.html"), 500

    return app


# WSGI entrypoint (e.g. `flask --app app run` or gunicorn `app:app`)
app = create_app()


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))

    app.run(
        host="0.0.0.0",
        port=port,
        debug=False
    )
