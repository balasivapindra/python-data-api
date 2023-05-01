"""Health check blueprint."""

from __future__ import annotations

from flask import Blueprint, jsonify

from flask_app.extensions import db

health_bp = Blueprint("health", __name__)


@health_bp.route("/health")
def health_check():
    """Basic liveness probe."""
    return jsonify({"status": "healthy"})


@health_bp.route("/ready")
def readiness_check():
    """Readiness probe that verifies database connectivity."""
    checks = {}

    try:
        db.session.execute(db.text("SELECT 1"))
        checks["database"] = "ok"
    except Exception:
        checks["database"] = "unavailable"

    all_ok = all(v == "ok" for v in checks.values())
    status_code = 200 if all_ok else 503

    return jsonify({
        "status": "ready" if all_ok else "degraded",
        "checks": checks,
    }), status_code
