"""SQLAlchemy async engine and session management."""

from __future__ import annotations

from typing import AsyncGenerator

from sqlalchemy import MetaData, Column, Integer, String, Numeric, DateTime, Date, Enum, func
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.orm import DeclarativeBase

from fastapi_app.config import get_settings

settings = get_settings()

engine = create_async_engine(
    settings.database_url,
    echo=settings.debug,
    pool_size=20,
    max_overflow=10,
    pool_pre_ping=True,
    pool_recycle=3600,
)

sessionmaker = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

convention = {
    "ix": "ix_%(column_0_label)s",
    "uq": "uq_%(table_name)s_%(column_0_name)s",
    "ck": "ck_%(table_name)s_%(constraint_name)s",
    "fk": "fk_%(table_name)s_%(column_0_name)s_%(referred_table_name)s",
    "pk": "pk_%(table_name)s",
}


class Base(DeclarativeBase):
    metadata = MetaData(naming_convention=convention)


class TradeModel(Base):
    """SQLAlchemy model for the trades table."""
    __tablename__ = "trades"

    id = Column(Integer, primary_key=True, autoincrement=True)
    symbol = Column(String(20), nullable=False, index=True)
    side = Column(String(10), nullable=False)
    quantity = Column(Numeric(20, 8), nullable=False)
    price = Column(Numeric(20, 8), nullable=False)
    notional = Column(Numeric(20, 2), nullable=False)
    status = Column(String(20), nullable=False, default="pending")
    source = Column(String(50), nullable=False, default="api")
    created_at = Column(DateTime(timezone=True), nullable=False, server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())


class DailyMetricModel(Base):
    """SQLAlchemy model for pre-aggregated daily metrics."""
    __tablename__ = "daily_metrics"

    id = Column(Integer, primary_key=True, autoincrement=True)
    date = Column(Date, nullable=False, index=True)
    symbol = Column(String(20), nullable=False, index=True)
    total_volume = Column(Numeric(20, 8), nullable=False, default=0)
    total_notional = Column(Numeric(20, 2), nullable=False, default=0)
    trade_count = Column(Integer, nullable=False, default=0)
    avg_price = Column(Numeric(20, 8), nullable=False, default=0)
    high_price = Column(Numeric(20, 8), nullable=False, default=0)
    low_price = Column(Numeric(20, 8), nullable=False, default=0)
    vwap = Column(Numeric(20, 8), nullable=False, default=0)


class RealtimeMetricModel(Base):
    """SQLAlchemy model for real-time metric snapshots."""
    __tablename__ = "realtime_metrics"

    id = Column(Integer, primary_key=True, autoincrement=True)
    symbol = Column(String(20), nullable=False, index=True)
    window_start = Column(DateTime(timezone=True), nullable=False)
    window_end = Column(DateTime(timezone=True), nullable=False)
    volume = Column(Numeric(20, 8), nullable=False, default=0)
    notional = Column(Numeric(20, 2), nullable=False, default=0)
    trade_count = Column(Integer, nullable=False, default=0)
    avg_price = Column(Numeric(20, 8), nullable=False, default=0)
    last_price = Column(Numeric(20, 8), nullable=False, default=0)
    price_change_pct = Column(Numeric(10, 4), nullable=False, default=0)
    updated_at = Column(DateTime(timezone=True), nullable=False, server_default=func.now())


async def get_session() -> AsyncGenerator[AsyncSession, None]:
    """FastAPI dependency that yields an async database session."""
    async with sessionmaker() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
