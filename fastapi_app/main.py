"""FastAPI application with lifespan management."""

from __future__ import annotations

import asyncio
from contextlib import asynccontextmanager
from typing import AsyncGenerator

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import ORJSONResponse

from common.exceptions import DataAPIError
from common.logging_config import configure_logging, get_logger
from fastapi_app.config import get_settings
from fastapi_app.db.database import engine, sessionmaker
from fastapi_app.middleware.auth import AuthMiddleware
from fastapi_app.middleware.rate_limiter import RateLimiterMiddleware
from fastapi_app.middleware.request_logger import RequestLoggerMiddleware
from fastapi_app.routes import health, metrics, trades, websocket
from fastapi_app.services.kafka_consumer_service import KafkaConsumerService

logger = get_logger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    """Manage application startup and shutdown lifecycle."""
    settings = get_settings()
    configure_logging(settings.log_level)

    logger.info("starting_application", version=settings.app_version)

    # Start background Kafka consumer
    consumer_service = KafkaConsumerService(settings)
    consumer_task = asyncio.create_task(consumer_service.start())
    app.state.kafka_consumer = consumer_service

    yield

    # Graceful shutdown
    logger.info("shutting_down_application")
    consumer_service.stop()
    consumer_task.cancel()
    try:
        await consumer_task
    except asyncio.CancelledError:
        pass

    await engine.dispose()
    logger.info("application_shutdown_complete")


def create_app() -> FastAPI:
    """Create and configure the FastAPI application."""
    settings = get_settings()

    app = FastAPI(
        title=settings.app_name,
        version=settings.app_version,
        description="FastAPI REST API with Kafka integration and WebSocket streaming",
        lifespan=lifespan,
        default_response_class=ORJSONResponse,
        docs_url="/docs",
        redoc_url="/redoc",
    )

    # Middleware (order matters: outermost first)
    app.add_middleware(RequestLoggerMiddleware)
    app.add_middleware(RateLimiterMiddleware, max_requests=settings.rate_limit_requests, window_seconds=settings.rate_limit_window_seconds)
    app.add_middleware(AuthMiddleware, secret_key=settings.jwt_secret_key, api_key=settings.api_key)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # Exception handler
    @app.exception_handler(DataAPIError)
    async def data_api_error_handler(request: Request, exc: DataAPIError) -> ORJSONResponse:
        return ORJSONResponse(
            status_code=exc.status_code,
            content={
                "error": exc.message,
                "details": exc.details,
            },
        )

    # Routes
    app.include_router(health.router, tags=["health"])
    app.include_router(trades.router, prefix="/trades", tags=["trades"])
    app.include_router(metrics.router, prefix="/metrics", tags=["metrics"])
    app.include_router(websocket.router, tags=["websocket"])

    return app


app = create_app()
