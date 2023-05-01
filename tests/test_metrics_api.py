"""Tests for the metrics API endpoints."""

from __future__ import annotations

from datetime import date, datetime, timezone
from decimal import Decimal
from unittest.mock import AsyncMock, patch

import pytest
from httpx import AsyncClient

from fastapi_app.models.metric import DailyMetric, RealtimeMetric


@pytest.fixture
def sample_daily_metric() -> DailyMetric:
    return DailyMetric(
        date=date(2024, 6, 15),
        symbol="AAPL",
        total_volume=Decimal("50000"),
        total_notional=Decimal("7500000.00"),
        trade_count=320,
        avg_price=Decimal("150.00"),
        high_price=Decimal("152.50"),
        low_price=Decimal("148.20"),
        vwap=Decimal("150.15"),
    )


@pytest.fixture
def sample_realtime_metric() -> RealtimeMetric:
    return RealtimeMetric(
        symbol="AAPL",
        window_start=datetime(2024, 6, 15, 14, 0, 0, tzinfo=timezone.utc),
        window_end=datetime(2024, 6, 15, 14, 5, 0, tzinfo=timezone.utc),
        volume=Decimal("1200"),
        notional=Decimal("180000.00"),
        trade_count=15,
        avg_price=Decimal("150.10"),
        last_price=Decimal("150.25"),
        price_change_pct=0.12,
        updated_at=datetime(2024, 6, 15, 14, 5, 0, tzinfo=timezone.utc),
    )


@pytest.mark.asyncio
async def test_get_daily_metrics(
    async_client: AsyncClient,
    api_headers: dict[str, str],
    sample_daily_metric: DailyMetric,
):
    """GET /metrics/daily returns aggregated daily metrics."""
    with patch("fastapi_app.routes.metrics.MetricService") as mock_cls:
        mock_service = mock_cls.return_value
        mock_service.get_daily_metrics = AsyncMock(return_value=[sample_daily_metric])

        response = await async_client.get("/metrics/daily", headers=api_headers)

    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "ok"
    assert len(body["data"]) == 1
    assert body["data"][0]["symbol"] == "AAPL"
    assert body["data"][0]["trade_count"] == 320


@pytest.mark.asyncio
async def test_get_daily_metrics_with_filters(
    async_client: AsyncClient,
    api_headers: dict[str, str],
):
    """GET /metrics/daily respects symbol and date filters."""
    with patch("fastapi_app.routes.metrics.MetricService") as mock_cls:
        mock_service = mock_cls.return_value
        mock_service.get_daily_metrics = AsyncMock(return_value=[])

        response = await async_client.get(
            "/metrics/daily",
            params={"symbol": "GOOG", "start_date": "2024-01-01", "end_date": "2024-06-30"},
            headers=api_headers,
        )

    assert response.status_code == 200
    mock_service.get_daily_metrics.assert_awaited_once_with(
        symbol="GOOG",
        start_date=date(2024, 1, 1),
        end_date=date(2024, 6, 30),
    )


@pytest.mark.asyncio
async def test_get_realtime_metrics(
    async_client: AsyncClient,
    api_headers: dict[str, str],
    sample_realtime_metric: RealtimeMetric,
):
    """GET /metrics/realtime returns live streaming metrics."""
    with patch("fastapi_app.routes.metrics.MetricService") as mock_cls:
        mock_service = mock_cls.return_value
        mock_service.get_realtime_metrics = AsyncMock(return_value=[sample_realtime_metric])

        response = await async_client.get("/metrics/realtime", headers=api_headers)

    assert response.status_code == 200
    body = response.json()
    assert len(body["data"]) == 1
    assert body["data"][0]["price_change_pct"] == 0.12
