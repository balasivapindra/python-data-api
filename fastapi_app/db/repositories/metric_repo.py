"""Metric repository for database operations."""

from __future__ import annotations

from datetime import date
from typing import Sequence

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from fastapi_app.db.database import DailyMetricModel, RealtimeMetricModel


class MetricRepository:
    """Data access layer for aggregated metrics."""

    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def get_daily_metrics(
        self,
        symbol: str | None = None,
        start_date: date | None = None,
        end_date: date | None = None,
    ) -> Sequence[DailyMetricModel]:
        """Query daily metrics with optional filters."""
        stmt = select(DailyMetricModel).order_by(
            DailyMetricModel.date.desc(),
            DailyMetricModel.symbol,
        )

        if symbol:
            stmt = stmt.where(DailyMetricModel.symbol == symbol.upper())
        if start_date:
            stmt = stmt.where(DailyMetricModel.date >= start_date)
        if end_date:
            stmt = stmt.where(DailyMetricModel.date <= end_date)

        result = await self._session.execute(stmt)
        return result.scalars().all()

    async def get_realtime_metrics(
        self,
        symbol: str | None = None,
    ) -> Sequence[RealtimeMetricModel]:
        """Query the most recent real-time metric snapshot per symbol."""
        stmt = (
            select(RealtimeMetricModel)
            .order_by(RealtimeMetricModel.updated_at.desc())
            .limit(100)
        )

        if symbol:
            stmt = stmt.where(RealtimeMetricModel.symbol == symbol.upper())

        result = await self._session.execute(stmt)
        return result.scalars().all()
