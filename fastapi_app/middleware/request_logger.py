"""Structured request logging middleware with correlation IDs."""

from __future__ import annotations

import time
import uuid
from typing import Any

from starlette.middleware.base import BaseHTTPMiddleware, RequestResponseEndpoint
from starlette.requests import Request
from starlette.responses import Response

from common.logging_config import get_logger, set_correlation_id

logger = get_logger(__name__)


class RequestLoggerMiddleware(BaseHTTPMiddleware):
    """Log every HTTP request with timing and correlation ID."""

    def __init__(self, app: Any) -> None:
        super().__init__(app)

    async def dispatch(self, request: Request, call_next: RequestResponseEndpoint) -> Response:
        # Correlation ID: use incoming header or generate a new one
        correlation_id = request.headers.get("x-correlation-id", uuid.uuid4().hex[:16])
        set_correlation_id(correlation_id)

        start = time.perf_counter()
        response: Response | None = None

        try:
            response = await call_next(request)
            return response
        finally:
            elapsed_ms = round((time.perf_counter() - start) * 1000, 2)
            status = response.status_code if response else 500

            logger.info(
                "http_request",
                method=request.method,
                path=request.url.path,
                status=status,
                duration_ms=elapsed_ms,
                client=request.client.host if request.client else "unknown",
                correlation_id=correlation_id,
            )

            if response:
                response.headers["X-Correlation-ID"] = correlation_id
                response.headers["X-Response-Time-Ms"] = str(elapsed_ms)
