"""JWT and API key authentication middleware."""

from __future__ import annotations

from typing import Any

from jose import JWTError, jwt
from starlette.middleware.base import BaseHTTPMiddleware, RequestResponseEndpoint
from starlette.requests import Request
from starlette.responses import JSONResponse, Response

from common.logging_config import get_logger

logger = get_logger(__name__)

# Paths that do not require authentication
PUBLIC_PATHS = {
    "/health",
    "/ready",
    "/docs",
    "/redoc",
    "/openapi.json",
}


class AuthMiddleware(BaseHTTPMiddleware):
    """Authenticate requests via JWT bearer token or X-API-Key header.

    Public paths (health checks, docs) are exempt. All other endpoints
    require either a valid JWT in the Authorization header or a matching
    API key in the X-API-Key header.
    """

    def __init__(self, app: Any, secret_key: str, api_key: str, algorithm: str = "HS256") -> None:
        super().__init__(app)
        self._secret_key = secret_key
        self._api_key = api_key
        self._algorithm = algorithm

    async def dispatch(self, request: Request, call_next: RequestResponseEndpoint) -> Response:
        path = request.url.path

        # Allow public paths and WebSocket upgrades (auth handled at connect)
        if path in PUBLIC_PATHS or path.startswith("/ws/"):
            return await call_next(request)

        # Try API key
        api_key = request.headers.get("x-api-key")
        if api_key and api_key == self._api_key:
            request.state.auth_method = "api_key"
            return await call_next(request)

        # Try JWT bearer token
        auth_header = request.headers.get("authorization", "")
        if auth_header.startswith("Bearer "):
            token = auth_header[7:]
            payload = self._decode_jwt(token)
            if payload is not None:
                request.state.auth_method = "jwt"
                request.state.user_id = payload.get("sub")
                request.state.user_role = payload.get("role")
                return await call_next(request)

        logger.warning("auth_failed", path=path, method=request.method)
        return JSONResponse(
            status_code=401,
            content={"error": "Invalid or missing credentials"},
        )

    def _decode_jwt(self, token: str) -> dict[str, Any] | None:
        """Decode and validate a JWT token."""
        try:
            return jwt.decode(token, self._secret_key, algorithms=[self._algorithm])
        except JWTError:
            return None

