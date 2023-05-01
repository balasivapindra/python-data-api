"""Trade data models."""

from __future__ import annotations

from datetime import datetime
from decimal import Decimal
from enum import Enum
from typing import Annotated

from pydantic import BaseModel, Field


class TradeSide(str, Enum):
    """Trade direction."""
    BUY = "buy"
    SELL = "sell"


class TradeStatus(str, Enum):
    """Trade lifecycle status."""
    PENDING = "pending"
    FILLED = "filled"
    PARTIALLY_FILLED = "partially_filled"
    CANCELLED = "cancelled"
    REJECTED = "rejected"


class TradeCreate(BaseModel):
    """Schema for creating a new trade."""
    symbol: Annotated[str, Field(min_length=1, max_length=20, examples=["AAPL"])]
    side: TradeSide
    quantity: Annotated[Decimal, Field(gt=0, decimal_places=8, examples=[100.0])]
    price: Annotated[Decimal, Field(gt=0, decimal_places=8, examples=[150.25])]
    source: str = Field(default="api", max_length=50)


class Trade(BaseModel):
    """Complete trade representation."""
    id: int
    symbol: str
    side: TradeSide
    quantity: Decimal
    price: Decimal
    notional: Decimal
    status: TradeStatus = TradeStatus.PENDING
    source: str
    created_at: datetime
    updated_at: datetime | None = None

    model_config = {"from_attributes": True}
