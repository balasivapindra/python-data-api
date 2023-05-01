"""Standard API response wrappers."""

from __future__ import annotations

from typing import Any, Generic, Sequence, TypeVar

from pydantic import BaseModel, Field

T = TypeVar("T")


class SuccessResponse(BaseModel, Generic[T]):
    """Standard success response wrapper."""
    status: str = "ok"
    data: T
    meta: dict[str, Any] = Field(default_factory=dict)


class PaginatedResponse(BaseModel, Generic[T]):
    """Paginated response with cursor-based navigation."""
    status: str = "ok"
    data: Sequence[T]
    pagination: PaginationMeta


class PaginationMeta(BaseModel):
    """Pagination metadata."""
    next_cursor: str | None = None
    previous_cursor: str | None = None
    has_more: bool = False
    total_count: int | None = None


class ErrorResponse(BaseModel):
    """Standard error response."""
    error: str
    details: dict[str, Any] = Field(default_factory=dict)
