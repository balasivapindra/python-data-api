"""Redis caching layer for hot data."""

from __future__ import annotations

import json
from typing import Any

import redis.asyncio as aioredis

from common.logging_config import get_logger
from fastapi_app.config import get_settings

logger = get_logger(__name__)


class CacheService:
    """Async Redis caching service with JSON serialization."""

    def __init__(self) -> None:
        settings = get_settings()
        self._redis: aioredis.Redis | None = None
        self._url = settings.redis_url
        self._ttl = settings.cache_ttl_seconds

    async def _get_client(self) -> aioredis.Redis:
        if self._redis is None:
            self._redis = aioredis.from_url(
                self._url,
                encoding="utf-8",
                decode_responses=True,
            )
        return self._redis

    async def get(self, key: str) -> Any | None:
        """Retrieve a value from cache, returning None on miss or error."""
        try:
            client = await self._get_client()
            raw = await client.get(key)
            if raw is None:
                return None
            return json.loads(raw)
        except Exception:
            logger.warning("cache_get_failed", key=key)
            return None

    async def set(self, key: str, value: Any, ttl: int | None = None) -> None:
        """Store a value in cache with TTL."""
        try:
            client = await self._get_client()
            payload = json.dumps(value, default=str)
            await client.set(key, payload, ex=ttl or self._ttl)
        except Exception:
            logger.warning("cache_set_failed", key=key)

    async def delete(self, key: str) -> None:
        """Remove a key from cache."""
        try:
            client = await self._get_client()
            await client.delete(key)
        except Exception:
            logger.warning("cache_delete_failed", key=key)

    async def invalidate_pattern(self, pattern: str) -> int:
        """Delete all keys matching a pattern. Returns count deleted."""
        try:
            client = await self._get_client()
            keys = []
            async for key in client.scan_iter(match=pattern, count=100):
                keys.append(key)
            if keys:
                return await client.delete(*keys)
            return 0
        except Exception:
            logger.warning("cache_invalidate_failed", pattern=pattern)
            return 0

    async def close(self) -> None:
        """Close the Redis connection."""
        if self._redis:
            await self._redis.close()
            self._redis = None
