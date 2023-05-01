"""Aggregated metric models."""

from __future__ import annotations

from datetime import date, datetime
from decimal import Decimal

from pydantic import BaseModel, Field


class DailyMetric(BaseModel):
    """Daily aggregated trading metrics."""
    date: date
    symbol: str
    total_volume: Decimal = Field(decimal_places=8)
    total_notional: Decimal = Field(decimal_places=2)
    trade_count: int
    avg_price: Decimal = Field(decimal_places=8)
    high_price: Decimal = Field(decimal_places=8)
    low_price: Decimal = Field(decimal_places=8)
    vwap: Decimal = Field(decimal_places=8, description="Volume-weighted average price")

    model_config = {"from_attributes": True}


class RealtimeMetric(BaseModel):
    """Real-time streaming metrics computed from Kafka."""
    symbol: str
    window_start: datetime
    window_end: datetime
    volume: Decimal
    notional: Decimal
    trade_count: int
    avg_price: Decimal
    last_price: Decimal
    price_change_pct: float = Field(description="Percentage price change in window")
    updated_at: datetime
