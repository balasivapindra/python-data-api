"""Health check endpoints."""

from __future__ import annotations

from fastapi import APIRouter, Request
from fastapi.responses import ORJSONResponse

from fastapi_app.db.database import engine

router = APIRouter()


@router.get("/health")
async def health_check() -> dict[str, str]:
    """Basic liveness probe."""
    return {"status": "healthy"}


@router.get("/ready")
async def readiness_check(request: Request) -> ORJSONResponse:
    """Readiness probe that verifies downstream dependencies."""
    checks: dict[str, str] = {}

    # Database check
    try:
        async with engine.connect() as conn:
            await conn.execute(text("SELECT 1"))
        checks["database"] = "ok"
    except Exception:
        checks["database"] = "unavailable"

    # Kafka consumer check
    kafka_consumer = getattr(request.app.state, "kafka_consumer", None)
    if kafka_consumer and kafka_consumer.is_running:
        checks["kafka_consumer"] = "ok"
    else:
        checks["kafka_consumer"] = "unavailable"

    all_ok = all(v == "ok" for v in checks.values())
    return ORJSONResponse(
        status_code=200 if all_ok else 503,
        content={"status": "ready" if all_ok else "degraded", "checks": checks},
    )


# Import here to avoid circular imports
from sqlalchemy import text  # noqa: E402
