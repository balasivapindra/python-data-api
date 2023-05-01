"""Tests for the Kafka consumer service."""

from __future__ import annotations

import json
from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from fastapi_app.config import Settings
from fastapi_app.services.kafka_consumer_service import KafkaConsumerService


@pytest.fixture
def consumer_settings() -> Settings:
    return Settings(
        kafka_bootstrap_servers="localhost:9092",
        kafka_consumer_group="test-group",
        kafka_topic="test-trades",
        kafka_auto_offset_reset="earliest",
    )


@pytest.fixture
def consumer_service(consumer_settings: Settings) -> KafkaConsumerService:
    return KafkaConsumerService(consumer_settings)


def test_consumer_initializes_as_not_running(consumer_service: KafkaConsumerService):
    """Consumer should not be running before start() is called."""
    assert consumer_service.is_running is False


def test_consumer_stop_sets_flag(consumer_service: KafkaConsumerService):
    """stop() should set the running flag to False."""
    consumer_service._running = True
    consumer_service.stop()
    assert consumer_service.is_running is False


@pytest.mark.asyncio
async def test_process_message_broadcasts_valid_trade(consumer_service: KafkaConsumerService):
    """Valid JSON messages should be broadcast to WebSocket clients."""
    trade_data = {
        "symbol": "AAPL",
        "side": "buy",
        "quantity": 100,
        "price": 150.25,
    }

    msg = MagicMock()
    msg.value.return_value = json.dumps(trade_data).encode("utf-8")
    msg.offset.return_value = 42
    msg.partition.return_value = 0

    with patch("fastapi_app.services.kafka_consumer_service.broadcast_trade", new_callable=AsyncMock) as mock_broadcast:
        await consumer_service._process_message(msg)
        mock_broadcast.assert_awaited_once_with(trade_data)


@pytest.mark.asyncio
async def test_process_message_handles_invalid_json(consumer_service: KafkaConsumerService):
    """Invalid JSON should be logged but not raise."""
    msg = MagicMock()
    msg.value.return_value = b"not valid json"
    msg.offset.return_value = 1

    # Should not raise
    await consumer_service._process_message(msg)


@pytest.mark.asyncio
async def test_consumer_creates_kafka_consumer():
    """start() should create a Confluent Kafka consumer with correct config."""
    settings = Settings(
        kafka_bootstrap_servers="broker:9092",
        kafka_consumer_group="my-group",
        kafka_topic="my-topic",
    )
    service = KafkaConsumerService(settings)

    mock_consumer = MagicMock()
    mock_consumer.poll.return_value = None

    with patch("fastapi_app.services.kafka_consumer_service.create_consumer", return_value=mock_consumer):
        # Run for one iteration then stop
        async def stop_after_poll(*args, **kwargs):
            service.stop()
            return None

        mock_consumer.poll.side_effect = stop_after_poll
        await service.start()

    mock_consumer.subscribe.assert_called_once_with(["my-topic"])
    mock_consumer.close.assert_called_once()
