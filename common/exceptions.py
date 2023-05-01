"""Custom exception classes for the data API."""

from __future__ import annotations

from typing import Any


class DataAPIError(Exception):
    """Base exception for all data API errors."""

    def __init__(
        self,
        message: str = "An unexpected error occurred",
        status_code: int = 500,
        details: dict[str, Any] | None = None,
    ) -> None:
        self.message = message
        self.status_code = status_code
        self.details = details or {}
        super().__init__(self.message)


class NotFoundError(DataAPIError):
    """Resource not found."""

    def __init__(self, resource: str, identifier: str | int) -> None:
        super().__init__(
            message=f"{resource} with id '{identifier}' not found",
            status_code=404,
            details={"resource": resource, "identifier": str(identifier)},
        )


class ValidationError(DataAPIError):
    """Request validation failed."""

    def __init__(self, message: str, fields: dict[str, str] | None = None) -> None:
        super().__init__(
            message=message,
            status_code=422,
            details={"fields": fields or {}},
        )


class AuthenticationError(DataAPIError):
    """Authentication failed."""

    def __init__(self, message: str = "Invalid or missing credentials") -> None:
        super().__init__(message=message, status_code=401)


class AuthorizationError(DataAPIError):
    """Authorization failed."""

    def __init__(self, message: str = "Insufficient permissions") -> None:
        super().__init__(message=message, status_code=403)


class RateLimitExceededError(DataAPIError):
    """Rate limit exceeded."""

    def __init__(self, retry_after: int = 60) -> None:
        super().__init__(
            message="Rate limit exceeded",
            status_code=429,
            details={"retry_after_seconds": retry_after},
        )


class KafkaError(DataAPIError):
    """Kafka-related error."""

    def __init__(self, message: str = "Kafka operation failed") -> None:
        super().__init__(message=message, status_code=503)


class DatabaseError(DataAPIError):
    """Database-related error."""

    def __init__(self, message: str = "Database operation failed") -> None:
        super().__init__(message=message, status_code=503)
