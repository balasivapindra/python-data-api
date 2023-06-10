"""Trade API endpoints."""

from __future__ import annotations

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from common.exceptions import NotFoundError
from common.pagination import CursorPage, decode_cursor
from fastapi_app.db.database import get_session
from fastapi_app.models.response import PaginatedResponse, PaginationMeta, SuccessResponse
from fastapi_app.models.trade import Trade, TradeCreate
from fastapi_app.services.trade_service import TradeService

router = APIRouter()


def _get_trade_service(session: AsyncSession = Depends(get_session)) -> TradeService:
    return TradeService(session)


@router.get("", response_model=PaginatedResponse[Trade])
async def list_trades(
    cursor: str | None = Query(None, description="Pagination cursor"),
    limit: int = Query(20, ge=1, le=100, description="Page size"),
    symbol: str | None = Query(None, description="Filter by symbol"),
    service: TradeService = Depends(_get_trade_service),
) -> PaginatedResponse[Trade]:
    """List trades with cursor-based pagination."""
    after_id: int | None = None
    if cursor:
        cursor_data = decode_cursor(cursor)
        after_id = cursor_data.get("after")

    page: CursorPage[Trade] = await service.list_trades(
        after_id=after_id,
        limit=limit,
        symbol=symbol,
    )

    return PaginatedResponse(
        data=page.items,
        pagination=PaginationMeta(
            next_cursor=page.next_cursor,
            previous_cursor=page.previous_cursor,
            has_more=page.has_more,
            total_count=page.total_count,
        ),
    )


@router.get("/{trade_id}", response_model=SuccessResponse[Trade])
async def get_trade(
    trade_id: int,
    service: TradeService = Depends(_get_trade_service),
) -> SuccessResponse[Trade]:
    """Get a single trade by ID."""
    trade = await service.get_trade(trade_id)
    if not trade:
        raise NotFoundError("Trade", trade_id)
    return SuccessResponse(data=trade)


@router.post("", response_model=SuccessResponse[Trade], status_code=201)
async def create_trade(
    body: TradeCreate,
    service: TradeService = Depends(_get_trade_service),
) -> SuccessResponse[Trade]:
    """Create a new trade."""
    trade = await service.create_trade(body)
    return SuccessResponse(data=trade)

