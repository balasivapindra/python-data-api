"""Trade business logic."""

from __future__ import annotations

from sqlalchemy.ext.asyncio import AsyncSession

from common.pagination import CursorPage, build_cursor_page
from fastapi_app.db.repositories.trade_repo import TradeRepository
from fastapi_app.models.trade import Trade, TradeCreate


class TradeService:
    """Encapsulates trade-related business logic."""

    def __init__(self, session: AsyncSession) -> None:
        self._repo = TradeRepository(session)

    async def list_trades(
        self,
        after_id: int | None = None,
        limit: int = 20,
        symbol: str | None = None,
    ) -> CursorPage[Trade]:
        """List trades with cursor-based pagination."""
        rows = await self._repo.list_trades(
            after_id=after_id,
            limit=limit + 1,  # fetch one extra to detect has_more
            symbol=symbol,
        )
        trades = [Trade.model_validate(row) for row in rows]
        total = await self._repo.count_trades(symbol=symbol)
        return build_cursor_page(trades, limit=limit, cursor_field="id", total_count=total)

    async def get_trade(self, trade_id: int) -> Trade | None:
        """Get a single trade by ID."""
        row = await self._repo.get_trade(trade_id)
        if row is None:
            return None
        return Trade.model_validate(row)

    async def create_trade(self, data: TradeCreate) -> Trade:
        """Create and persist a new trade."""
        notional = data.quantity * data.price
        row = await self._repo.create_trade(
            symbol=data.symbol,
            side=data.side.value,
            quantity=data.quantity,
            price=data.price,
            notional=notional,
            source=data.source,
        )
        return Trade.model_validate(row)
