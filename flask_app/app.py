"""Flask application factory."""

from __future__ import annotations

import os
from typing import Any

from flask import Flask, jsonify

from common.logging_config import configure_logging


def create_app(config_override: dict[str, Any] | None = None) -> Flask:
    """Create and configure the Flask application.

    Uses the application factory pattern for testability and flexibility.

    Args:
        config_override: Optional config dict for testing.

    Returns:
        Configured Flask app instance.
    """
    app = Flask(__name__)

    # Load configuration
    app.config.from_object("flask_app.config.Config")
    if config_override:
        app.config.update(config_override)

    configure_logging(app.config.get("LOG_LEVEL", "INFO"))

    # Initialize extensions
    from flask_app.extensions import db, ma
    db.init_app(app)
    ma.init_app(app)

    # Register blueprints
    from flask_app.blueprints.data_blueprint import data_bp
    from flask_app.blueprints.pipeline_blueprint import pipeline_bp
    from flask_app.blueprints.health_blueprint import health_bp

    app.register_blueprint(health_bp)
    app.register_blueprint(data_bp, url_prefix="/api/v1/data")
    app.register_blueprint(pipeline_bp, url_prefix="/api/v1/pipelines")

    # Error handlers
    @app.errorhandler(404)
    def not_found(error: Any) -> tuple:
        return jsonify({"error": "Resource not found"}), 404

    @app.errorhandler(422)
    def unprocessable(error: Any) -> tuple:
        return jsonify({"error": "Validation failed", "details": str(error)}), 422

    @app.errorhandler(500)
    def internal_error(error: Any) -> tuple:
        return jsonify({"error": "Internal server error"}), 500

    return app

