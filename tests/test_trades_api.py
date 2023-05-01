"""Tests for the trades API endpoints."""

from __future__ import annotations

from unittest.mock import AsyncMock, patch

import pytest
import pytest_asyncio
from httpx import AsyncClient

from common.pagination import CursorPage
from fastapi_app.models.trade import Trade, TradeStatus


@pytest.fixture
def sample_trade() -> Trade:
    from datetime import datetime, timezone
    from decimal import Decimal

    return Trade(
        id=1,
        symbol="AAPL",
        side="buy",
        quantity=Decimal("100"),
        price=Decimal("150.25"),
        notional=Decimal("15025.00"),
        status=TradeStatus.FILLED,
        source="api",
        created_at=datetime(2024, 1, 15, 10, 30, 0, tzinfo=timezone.utc),
    )


@pytest.mark.asyncio
async def test_list_trades_returns_paginated_response(
    async_client: AsyncClient,
    api_headers: dict[str, str],
    sample_trade: Trade,
):
    """GET /trades returns a paginated list of trades."""
    page = CursorPage(
        items=[sample_trade],
        next_cursor=None,
        previous_cursor=None,
        has_more=False,
        total_count=1,
    )
    with patch("fastapi_app.routes.trades.TradeService") as mock_cls:
        mock_service = mock_cls.return_value
        mock_service.list_trades = AsyncMock(return_value=page)

        response = await async_client.get("/trades", headers=api_headers)

    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "ok"
    assert len(body["data"]) == 1
    assert body["data"][0]["symbol"] == "AAPL"
    assert body["pagination"]["has_more"] is False


@pytest.mark.asyncio
async def test_get_trade_by_id(
    async_client: AsyncClient,
    api_headers: dict[str, str],
    sample_trade: Trade,
):
    """GET /trades/{id} returns a single trade."""
    with patch("fastapi_app.routes.trades.TradeService") as mock_cls:
        mock_service = mock_cls.return_value
        mock_service.get_trade = AsyncMock(return_value=sample_trade)

        response = await async_client.get("/trades/1", headers=api_headers)

    assert response.status_code == 200
    assert response.json()["data"]["id"] == 1


@pytest.mark.asyncio
async def test_get_trade_not_found(
    async_client: AsyncClient,
    api_headers: dict[str, str],
):
    """GET /trades/{id} returns 404 when trade does not exist."""
    with patch("fastapi_app.routes.trades.TradeService") as mock_cls:
        mock_service = mock_cls.return_value
        mock_service.get_trade = AsyncMock(return_value=None)

        response = await async_client.get("/trades/999", headers=api_headers)

    assert response.status_code == 404


@pytest.mark.asyncio
async def test_create_trade(
    async_client: AsyncClient,
    api_headers: dict[str, str],
    sample_trade: Trade,
):
    """POST /trades creates a new trade."""
    with patch("fastapi_app.routes.trades.TradeService") as mock_cls:
        mock_service = mock_cls.return_value
        mock_service.create_trade = AsyncMock(return_value=sample_trade)

        response = await async_client.post(
            "/trades",
            headers=api_headers,
            json={
                "symbol": "AAPL",
                "side": "buy",
                "quantity": 100,
                "price": 150.25,
            },
        )

    assert response.status_code == 201
    assert response.json()["data"]["symbol"] == "AAPL"


@pytest.mark.asyncio
async def test_create_trade_validation_error(
    async_client: AsyncClient,
    api_headers: dict[str, str],
):
    """POST /trades rejects invalid payloads."""
    response = await async_client.post(
        "/trades",
        headers=api_headers,
        json={"symbol": "", "side": "invalid", "quantity": -1, "price": 0},
    )

    assert response.status_code == 422
