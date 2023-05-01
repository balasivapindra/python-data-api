"""Background Kafka consumer service that ingests trades."""

from __future__ import annotations

import asyncio
import json
from typing import Any

from common.logging_config import get_logger
from fastapi_app.config import Settings
from fastapi_app.routes.websocket import broadcast_trade

logger = get_logger(__name__)


class KafkaConsumerService:
    """Consumes trade messages from Kafka and persists them to the database.

    Runs as a background task within the FastAPI lifespan context. Incoming
    trades are also broadcast to connected WebSocket clients for real-time
    streaming.
    """

    def __init__(self, settings: Settings) -> None:
        self._settings = settings
        self._running = False
        self._consumer = None

    @property
    def is_running(self) -> bool:
        return self._running

    async def start(self) -> None:
        """Start consuming messages from Kafka in a loop."""
        from fastapi_app.kafka.consumer import create_consumer

        self._running = True
        logger.info(
            "kafka_consumer_starting",
            topic=self._settings.kafka_topic,
            group=self._settings.kafka_consumer_group,
        )

        try:
            self._consumer = create_consumer(
                bootstrap_servers=self._settings.kafka_bootstrap_servers,
                group_id=self._settings.kafka_consumer_group,
                auto_offset_reset=self._settings.kafka_auto_offset_reset,
            )
            self._consumer.subscribe([self._settings.kafka_topic])

            while self._running:
                msg = await asyncio.to_thread(self._consumer.poll, 1.0)

                if msg is None:
                    continue
                if msg.error():
                    logger.error("kafka_consumer_error", error=str(msg.error()))
                    continue

                await self._process_message(msg)

        except asyncio.CancelledError:
            logger.info("kafka_consumer_cancelled")
        except Exception:
            logger.exception("kafka_consumer_fatal_error")
        finally:
            self._running = False
            if self._consumer:
                self._consumer.close()
            logger.info("kafka_consumer_stopped")

    async def _process_message(self, msg: Any) -> None:
        """Process a single Kafka message."""
        try:
            value = json.loads(msg.value().decode("utf-8"))
            logger.info(
                "trade_received",
                symbol=value.get("symbol"),
                offset=msg.offset(),
                partition=msg.partition(),
            )

            # Broadcast to WebSocket clients
            await broadcast_trade(value)

        except json.JSONDecodeError:
            logger.error("kafka_invalid_json", raw=msg.value()[:200])
        except Exception:
            logger.exception("kafka_process_error", offset=msg.offset())

    def stop(self) -> None:
        """Signal the consumer to stop."""
        self._running = False
        logger.info("kafka_consumer_stop_requested")
