"""Trade repository for database operations."""

from __future__ import annotations

from decimal import Decimal
from typing import Any, Sequence

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from fastapi_app.db.database import TradeModel


class TradeRepository:
    """Data access layer for trades."""

    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def list_trades(
        self,
        after_id: int | None = None,
        limit: int = 21,
        symbol: str | None = None,
    ) -> Sequence[TradeModel]:
        """List trades with optional cursor and symbol filter."""
        stmt = select(TradeModel).order_by(TradeModel.id.desc()).limit(limit)

        if after_id is not None:
            stmt = stmt.where(TradeModel.id < after_id)
        if symbol:
            stmt = stmt.where(TradeModel.symbol == symbol.upper())

        result = await self._session.execute(stmt)
        return result.scalars().all()

    async def get_trade(self, trade_id: int) -> TradeModel | None:
        """Get a single trade by primary key."""
        return await self._session.get(TradeModel, trade_id)

    async def create_trade(
        self,
        symbol: str,
        side: str,
        quantity: Decimal,
        price: Decimal,
        notional: Decimal,
        source: str = "api",
    ) -> TradeModel:
        """Insert a new trade row."""
        trade = TradeModel(
            symbol=symbol.upper(),
            side=side,
            quantity=quantity,
            price=price,
            notional=notional,
            source=source,
            status="pending",
        )
        self._session.add(trade)
        await self._session.flush()
        await self._session.refresh(trade)
        return trade

    async def count_trades(self, symbol: str | None = None) -> int:
        """Count total trades, optionally filtered by symbol."""
        stmt = select(func.count(TradeModel.id))
        if symbol:
            stmt = stmt.where(TradeModel.symbol == symbol.upper())
        result = await self._session.execute(stmt)
        return result.scalar_one()
