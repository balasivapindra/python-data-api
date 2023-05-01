"""Metrics API endpoints."""

from __future__ import annotations

from datetime import date

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from fastapi_app.db.database import get_session
from fastapi_app.models.metric import DailyMetric, RealtimeMetric
from fastapi_app.models.response import SuccessResponse
from fastapi_app.services.metric_service import MetricService

router = APIRouter()


def _get_metric_service(session: AsyncSession = Depends(get_session)) -> MetricService:
    return MetricService(session)


@router.get("/daily", response_model=SuccessResponse[list[DailyMetric]])
async def get_daily_metrics(
    symbol: str | None = Query(None, description="Filter by symbol"),
    start_date: date | None = Query(None, description="Start date (inclusive)"),
    end_date: date | None = Query(None, description="End date (inclusive)"),
    service: MetricService = Depends(_get_metric_service),
) -> SuccessResponse[list[DailyMetric]]:
    """Get daily aggregated metrics."""
    metrics = await service.get_daily_metrics(
        symbol=symbol,
        start_date=start_date,
        end_date=end_date,
    )
    return SuccessResponse(data=metrics)


@router.get("/realtime", response_model=SuccessResponse[list[RealtimeMetric]])
async def get_realtime_metrics(
    symbol: str | None = Query(None, description="Filter by symbol"),
    service: MetricService = Depends(_get_metric_service),
) -> SuccessResponse[list[RealtimeMetric]]:
    """Get real-time metrics computed from the Kafka stream."""
    metrics = await service.get_realtime_metrics(symbol=symbol)
    return SuccessResponse(data=metrics)
