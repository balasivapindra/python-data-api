"""Cursor-based pagination utilities."""

from __future__ import annotations

import base64
import json
from dataclasses import dataclass
from typing import Any, Generic, Sequence, TypeVar

T = TypeVar("T")


@dataclass(frozen=True)
class CursorPage(Generic[T]):
    """A page of results with cursor-based pagination metadata."""

    items: Sequence[T]
    next_cursor: str | None
    previous_cursor: str | None
    has_more: bool
    total_count: int | None = None


def encode_cursor(data: dict[str, Any]) -> str:
    """Encode pagination state into an opaque cursor string."""
    payload = json.dumps(data, sort_keys=True, default=str)
    return base64.urlsafe_b64encode(payload.encode()).decode()


def decode_cursor(cursor: str) -> dict[str, Any]:
    """Decode an opaque cursor string into pagination state."""
    try:
        payload = base64.urlsafe_b64decode(cursor.encode()).decode()
        return json.loads(payload)
    except (ValueError, json.JSONDecodeError) as exc:
        raise ValueError(f"Invalid cursor: {cursor}") from exc


def build_cursor_page(
    items: Sequence[T],
    limit: int,
    cursor_field: str = "id",
    total_count: int | None = None,
    previous_cursor: str | None = None,
) -> CursorPage[T]:
    """Build a CursorPage from a sequence of items.

    Assumes items are fetched with limit + 1 to detect whether more
    results exist beyond the requested page size.
    """
    has_more = len(items) > limit
    page_items = items[:limit] if has_more else items

    next_cursor = None
    if has_more and page_items:
        last_item = page_items[-1]
        cursor_value = (
            getattr(last_item, cursor_field)
            if hasattr(last_item, cursor_field)
            else last_item.get(cursor_field)  # type: ignore[union-attr]
        )
        next_cursor = encode_cursor({"after": cursor_value, "limit": limit})

    return CursorPage(
        items=page_items,
        next_cursor=next_cursor,
        previous_cursor=previous_cursor,
        has_more=has_more,
        total_count=total_count,
    )
