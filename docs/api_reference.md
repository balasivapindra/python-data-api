# API Reference

## Authentication

All endpoints (except health checks) require one of:

- **API Key**: Include `X-API-Key: <your-key>` header
- **JWT Bearer**: Include `Authorization: Bearer <token>` header

## FastAPI Endpoints

### Health

| Method | Path     | Description       |
|--------|----------|-------------------|
| GET    | /health  | Liveness probe    |
| GET    | /ready   | Readiness probe   |

### Trades

| Method | Path           | Description                    |
|--------|----------------|--------------------------------|
| GET    | /trades        | List trades (paginated)        |
| GET    | /trades/{id}   | Get trade by ID                |
| POST   | /trades        | Create a new trade             |

#### GET /trades

Query parameters:
- `cursor` (string, optional) - Pagination cursor
- `limit` (int, 1-100, default 20) - Page size
- `symbol` (string, optional) - Filter by symbol

Response:
```json
{
  "status": "ok",
  "data": [
    {
      "id": 1,
      "symbol": "AAPL",
      "side": "buy",
      "quantity": "100.00000000",
      "price": "150.25000000",
      "notional": "15025.00",
      "status": "filled",
      "source": "api",
      "created_at": "2024-01-15T10:30:00Z"
    }
  ],
  "pagination": {
    "next_cursor": "eyJhZnRlciI6IDEsICJsaW1pdCI6IDIwfQ==",
    "has_more": true,
    "total_count": 1500
  }
}
```

#### POST /trades

Request body:
```json
{
  "symbol": "AAPL",
  "side": "buy",
  "quantity": 100,
  "price": 150.25
}
```

### Metrics

| Method | Path              | Description                  |
|--------|-------------------|------------------------------|
| GET    | /metrics/daily    | Daily aggregated metrics     |
| GET    | /metrics/realtime | Real-time streaming metrics  |

#### GET /metrics/daily

Query parameters:
- `symbol` (string, optional) - Filter by symbol
- `start_date` (date, optional) - Start date (YYYY-MM-DD)
- `end_date` (date, optional) - End date (YYYY-MM-DD)

### WebSocket

| Protocol  | Path       | Description                     |
|-----------|------------|---------------------------------|
| WebSocket | /ws/trades | Live trade stream               |

Connect and optionally send a subscription message:
```json
{"symbols": ["AAPL", "GOOG"]}
```

## Flask Endpoints

### Data

| Method | Path                           | Description              |
|--------|--------------------------------|--------------------------|
| GET    | /api/v1/data/                  | List datasets            |
| GET    | /api/v1/data/{id}              | Get dataset by ID        |
| POST   | /api/v1/data/                  | Create dataset           |
| GET    | /api/v1/data/{id}/records      | List dataset records     |

### Pipelines

| Method | Path                                | Description              |
|--------|-------------------------------------|--------------------------|
| GET    | /api/v1/pipelines/                  | List pipelines           |
| GET    | /api/v1/pipelines/{id}              | Get pipeline details     |
| POST   | /api/v1/pipelines/                  | Create pipeline          |
| POST   | /api/v1/pipelines/{id}/trigger      | Trigger pipeline run     |

## Rate Limiting

- **Limit**: 100 requests per 60 seconds per IP
- **Algorithm**: Token bucket
- **Headers**: `X-RateLimit-Limit`, `X-RateLimit-Remaining`
- **429 Response**: Includes `Retry-After` header

## Correlation IDs

Every response includes an `X-Correlation-ID` header. Pass `X-Correlation-ID` in your request to trace requests across services.
