"""Tests for the token bucket rate limiter."""

from __future__ import annotations

import time
from unittest.mock import patch

import pytest

from fastapi_app.middleware.rate_limiter import TokenBucket


class TestTokenBucket:
    """Unit tests for the TokenBucket implementation."""

    def test_initial_state_has_full_tokens(self):
        bucket = TokenBucket(max_tokens=10, refill_rate=1.0)
        assert bucket.tokens == 10.0

    def test_consume_reduces_tokens(self):
        bucket = TokenBucket(max_tokens=10, refill_rate=1.0)
        assert bucket.consume() is True
        assert bucket.tokens < 10.0

    def test_consume_returns_false_when_empty(self):
        bucket = TokenBucket(max_tokens=1, refill_rate=0.001)
        assert bucket.consume() is True
        assert bucket.consume() is False

    def test_tokens_refill_over_time(self):
        bucket = TokenBucket(max_tokens=10, refill_rate=100.0)
        # Consume all tokens
        for _ in range(10):
            bucket.consume()

        # Simulate time passing (refill_rate=100 means 100 tokens/sec)
        bucket.last_refill -= 0.1  # 10 tokens worth of time
        assert bucket.consume() is True

    def test_tokens_do_not_exceed_max(self):
        bucket = TokenBucket(max_tokens=5, refill_rate=100.0)
        bucket.last_refill -= 10.0  # Way more time than needed
        bucket.consume()
        assert bucket.tokens <= 5.0

    def test_retry_after_when_empty(self):
        bucket = TokenBucket(max_tokens=1, refill_rate=1.0)
        bucket.consume()
        assert bucket.retry_after >= 1

    def test_retry_after_when_available(self):
        bucket = TokenBucket(max_tokens=10, refill_rate=1.0)
        assert bucket.retry_after == 0


@pytest.mark.asyncio
async def test_rate_limiter_middleware_allows_requests(async_client, api_headers):
    """Requests within rate limit should succeed."""
    response = await async_client.get("/health")
    assert response.status_code == 200


@pytest.mark.asyncio
async def test_rate_limiter_exempt_paths(async_client):
    """Health and docs paths should be exempt from rate limiting."""
    response = await async_client.get("/health")
    assert response.status_code == 200
    assert "X-RateLimit-Limit" not in response.headers
