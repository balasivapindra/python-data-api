"""Shared test fixtures."""

from __future__ import annotations

import asyncio
from typing import AsyncGenerator, Generator
from unittest.mock import AsyncMock, MagicMock, patch

import pytest
import pytest_asyncio
from httpx import ASGITransport, AsyncClient

from fastapi_app.config import Settings


@pytest.fixture(scope="session")
def event_loop() -> Generator[asyncio.AbstractEventLoop, None, None]:
    """Create a session-scoped event loop for async tests."""
    loop = asyncio.new_event_loop()
    yield loop
    loop.close()


@pytest.fixture
def settings() -> Settings:
    """Return test settings with overrides."""
    return Settings(
        database_url="sqlite+aiosqlite:///test.db",
        redis_url="redis://localhost:6379/15",
        kafka_bootstrap_servers="localhost:9092",
        jwt_secret_key="test-secret-key",
        api_key="test-api-key",
        debug=True,
    )


@pytest_asyncio.fixture
async def async_client(settings: Settings) -> AsyncGenerator[AsyncClient, None]:
    """Create an httpx AsyncClient for testing the FastAPI app."""
    with patch("fastapi_app.config.get_settings", return_value=settings):
        with patch("fastapi_app.services.kafka_consumer_service.KafkaConsumerService.start", new_callable=AsyncMock):
            from fastapi_app.main import create_app

            app = create_app()
            transport = ASGITransport(app=app)

            async with AsyncClient(transport=transport, base_url="http://test") as client:
                yield client


@pytest.fixture
def api_headers(settings: Settings) -> dict[str, str]:
    """Return headers with a valid API key for authenticated requests."""
    return {
        "X-API-Key": settings.api_key,
        "Content-Type": "application/json",
    }


@pytest.fixture
def jwt_token(settings: Settings) -> str:
    """Generate a valid JWT token for testing."""
    from datetime import datetime, timedelta, timezone
    from jose import jwt

    payload = {
        "sub": "test-user",
        "role": "admin",
        "exp": datetime.now(timezone.utc) + timedelta(hours=1),
    }
    return jwt.encode(payload, settings.jwt_secret_key, algorithm="HS256")


@pytest.fixture
def jwt_headers(jwt_token: str) -> dict[str, str]:
    """Return headers with a valid JWT bearer token."""
    return {
        "Authorization": f"Bearer {jwt_token}",
        "Content-Type": "application/json",
    }


@pytest.fixture
def flask_client():
    """Create a Flask test client."""
    from flask_app.app import create_app

    app = create_app({"TESTING": True, "SQLALCHEMY_DATABASE_URI": "sqlite:///:memory:"})

    with app.app_context():
        from flask_app.extensions import db
        db.create_all()

        with app.test_client() as client:
            yield client

