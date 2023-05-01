"""Metrics aggregation service."""

from __future__ import annotations

from datetime import date

from sqlalchemy.ext.asyncio import AsyncSession

from fastapi_app.db.repositories.metric_repo import MetricRepository
from fastapi_app.models.metric import DailyMetric, RealtimeMetric
from fastapi_app.services.cache_service import CacheService


class MetricService:
    """Computes and retrieves aggregated trading metrics."""

    def __init__(self, session: AsyncSession) -> None:
        self._repo = MetricRepository(session)
        self._cache = CacheService()

    async def get_daily_metrics(
        self,
        symbol: str | None = None,
        start_date: date | None = None,
        end_date: date | None = None,
    ) -> list[DailyMetric]:
        """Retrieve daily aggregated metrics, with optional Redis caching."""
        cache_key = f"metrics:daily:{symbol}:{start_date}:{end_date}"
        cached = await self._cache.get(cache_key)
        if cached:
            return [DailyMetric.model_validate(m) for m in cached]

        rows = await self._repo.get_daily_metrics(
            symbol=symbol,
            start_date=start_date,
            end_date=end_date,
        )
        metrics = [DailyMetric.model_validate(row) for row in rows]

        await self._cache.set(cache_key, [m.model_dump(mode="json") for m in metrics])
        return metrics

    async def get_realtime_metrics(
        self,
        symbol: str | None = None,
    ) -> list[RealtimeMetric]:
        """Retrieve real-time metrics from the most recent Kafka window."""
        rows = await self._repo.get_realtime_metrics(symbol=symbol)
        return [RealtimeMetric.model_validate(row) for row in rows]
