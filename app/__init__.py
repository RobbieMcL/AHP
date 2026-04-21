"""Flask application factory."""

import os
from flask import Flask
from .models import db


def create_app(config: dict | None = None) -> Flask:
    app = Flask(__name__, instance_relative_config=True)

    # Defaults
    app.config.update(
        SECRET_KEY=os.environ.get("FLASK_SECRET_KEY", "dev-secret-change-me"),
        SQLALCHEMY_DATABASE_URI=os.environ.get(
            "DATABASE_URL", f"sqlite:///{os.path.join(app.instance_path, 'meeting_intelligence.db')}"
        ),
        SQLALCHEMY_TRACK_MODIFICATIONS=False,
        ANALYSIS_PROVIDER=os.environ.get("ANALYSIS_PROVIDER", "mock"),
        ANTHROPIC_API_KEY=os.environ.get("ANTHROPIC_API_KEY", ""),
    )

    if config:
        app.config.update(config)

    # Ensure instance folder exists
    os.makedirs(app.instance_path, exist_ok=True)

    db.init_app(app)

    # Register blueprints
    from .routes.meetings import bp as meetings_bp
    from .routes.tasks import bp as tasks_bp
    from .routes.analysis import bp as analysis_bp
    from .routes.themes import bp as themes_bp
    from .routes.main import bp as main_bp

    app.register_blueprint(main_bp)
    app.register_blueprint(meetings_bp, url_prefix="/meetings")
    app.register_blueprint(tasks_bp, url_prefix="/tasks")
    app.register_blueprint(analysis_bp, url_prefix="/analysis")
    app.register_blueprint(themes_bp, url_prefix="/themes")

    return app
