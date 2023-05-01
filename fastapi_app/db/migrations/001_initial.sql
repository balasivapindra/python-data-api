-- Initial schema migration for the Data API
-- Creates trades, daily_metrics, and realtime_metrics tables

CREATE TABLE IF NOT EXISTS trades (
    id              SERIAL PRIMARY KEY,
    symbol          VARCHAR(20)     NOT NULL,
    side            VARCHAR(10)     NOT NULL CHECK (side IN ('buy', 'sell')),
    quantity        NUMERIC(20, 8)  NOT NULL CHECK (quantity > 0),
    price           NUMERIC(20, 8)  NOT NULL CHECK (price > 0),
    notional        NUMERIC(20, 2)  NOT NULL,
    status          VARCHAR(20)     NOT NULL DEFAULT 'pending',
    source          VARCHAR(50)     NOT NULL DEFAULT 'api',
    created_at      TIMESTAMPTZ     NOT NULL DEFAULT NOW(),
    updated_at      TIMESTAMPTZ
);

CREATE INDEX IF NOT EXISTS ix_trades_symbol ON trades (symbol);
CREATE INDEX IF NOT EXISTS ix_trades_created_at ON trades (created_at DESC);
CREATE INDEX IF NOT EXISTS ix_trades_status ON trades (status);

CREATE TABLE IF NOT EXISTS daily_metrics (
    id              SERIAL PRIMARY KEY,
    date            DATE            NOT NULL,
    symbol          VARCHAR(20)     NOT NULL,
    total_volume    NUMERIC(20, 8)  NOT NULL DEFAULT 0,
    total_notional  NUMERIC(20, 2)  NOT NULL DEFAULT 0,
    trade_count     INTEGER         NOT NULL DEFAULT 0,
    avg_price       NUMERIC(20, 8)  NOT NULL DEFAULT 0,
    high_price      NUMERIC(20, 8)  NOT NULL DEFAULT 0,
    low_price       NUMERIC(20, 8)  NOT NULL DEFAULT 0,
    vwap            NUMERIC(20, 8)  NOT NULL DEFAULT 0,
    UNIQUE (date, symbol)
);

CREATE INDEX IF NOT EXISTS ix_daily_metrics_date ON daily_metrics (date DESC);
CREATE INDEX IF NOT EXISTS ix_daily_metrics_symbol ON daily_metrics (symbol);

CREATE TABLE IF NOT EXISTS realtime_metrics (
    id              SERIAL PRIMARY KEY,
    symbol          VARCHAR(20)     NOT NULL,
    window_start    TIMESTAMPTZ     NOT NULL,
    window_end      TIMESTAMPTZ     NOT NULL,
    volume          NUMERIC(20, 8)  NOT NULL DEFAULT 0,
    notional        NUMERIC(20, 2)  NOT NULL DEFAULT 0,
    trade_count     INTEGER         NOT NULL DEFAULT 0,
    avg_price       NUMERIC(20, 8)  NOT NULL DEFAULT 0,
    last_price      NUMERIC(20, 8)  NOT NULL DEFAULT 0,
    price_change_pct NUMERIC(10, 4) NOT NULL DEFAULT 0,
    updated_at      TIMESTAMPTZ     NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS ix_realtime_metrics_symbol ON realtime_metrics (symbol);
CREATE INDEX IF NOT EXISTS ix_realtime_metrics_updated ON realtime_metrics (updated_at DESC);
