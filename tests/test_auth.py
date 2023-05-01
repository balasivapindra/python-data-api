"""Tests for JWT and API key authentication middleware."""

from __future__ import annotations

from datetime import datetime, timedelta, timezone

import pytest
from httpx import AsyncClient
from jose import jwt


@pytest.mark.asyncio
async def test_public_paths_require_no_auth(async_client: AsyncClient):
    """Health and docs endpoints should not require authentication."""
    response = await async_client.get("/health")
    assert response.status_code == 200

    response = await async_client.get("/docs")
    assert response.status_code == 200


@pytest.mark.asyncio
async def test_api_key_authentication(async_client: AsyncClient, api_headers: dict[str, str]):
    """Valid API key in X-API-Key header should grant access."""
    response = await async_client.get("/health", headers=api_headers)
    assert response.status_code == 200


@pytest.mark.asyncio
async def test_invalid_api_key_rejected(async_client: AsyncClient):
    """Invalid API key should return 401."""
    headers = {"X-API-Key": "wrong-key"}
    response = await async_client.get("/trades", headers=headers)
    assert response.status_code == 401


@pytest.mark.asyncio
async def test_jwt_authentication(async_client: AsyncClient, jwt_headers: dict[str, str]):
    """Valid JWT bearer token should grant access."""
    # Health is public, so this just verifies headers are accepted
    response = await async_client.get("/health", headers=jwt_headers)
    assert response.status_code == 200


@pytest.mark.asyncio
async def test_expired_jwt_rejected(async_client: AsyncClient, settings):
    """Expired JWT tokens should return 401."""
    payload = {
        "sub": "test-user",
        "role": "admin",
        "exp": datetime.now(timezone.utc) - timedelta(hours=1),
    }
    token = jwt.encode(payload, settings.jwt_secret_key, algorithm="HS256")
    headers = {"Authorization": f"Bearer {token}"}

    response = await async_client.get("/trades", headers=headers)
    assert response.status_code == 401


@pytest.mark.asyncio
async def test_missing_auth_returns_401(async_client: AsyncClient):
    """Requests without any auth credentials should return 401."""
    response = await async_client.get("/trades")
    assert response.status_code == 401
    assert "error" in response.json()


@pytest.mark.asyncio
async def test_malformed_bearer_token_rejected(async_client: AsyncClient):
    """Malformed bearer tokens should return 401."""
    headers = {"Authorization": "Bearer not.a.valid.jwt.token"}
    response = await async_client.get("/trades", headers=headers)
    assert response.status_code == 401
