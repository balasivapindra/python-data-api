"""Confluent Kafka producer wrapper."""

from __future__ import annotations

import json
from typing import Any

from confluent_kafka import KafkaError, Producer

from common.logging_config import get_logger
from fastapi_app.kafka.serializers import serialize_json

logger = get_logger(__name__)


class KafkaProducer:
    """High-level wrapper around the Confluent Kafka producer.

    Provides JSON serialization, delivery callbacks, and flush management.
    """

    def __init__(self, bootstrap_servers: str, **extra_config: str) -> None:
        config = {
            "bootstrap.servers": bootstrap_servers,
            "acks": "all",
            "retries": 3,
            "retry.backoff.ms": 500,
            "linger.ms": 10,
            "batch.num.messages": 1000,
            "compression.type": "snappy",
            "error_cb": self._error_callback,
            **extra_config,
        }
        self._producer = Producer(config)
        logger.info("kafka_producer_created", servers=bootstrap_servers)

    def produce(
        self,
        topic: str,
        value: dict[str, Any],
        key: str | None = None,
        headers: dict[str, str] | None = None,
    ) -> None:
        """Produce a JSON-serialized message to a Kafka topic.

        Args:
            topic: Target Kafka topic.
            value: Message payload (will be JSON-serialized).
            key: Optional message key for partitioning.
            headers: Optional message headers.
        """
        serialized = serialize_json(value)
        kafka_headers = [(k, v.encode()) for k, v in (headers or {}).items()]

        self._producer.produce(
            topic=topic,
            value=serialized,
            key=key.encode() if key else None,
            headers=kafka_headers,
            callback=self._delivery_callback,
        )
        self._producer.poll(0)

    def flush(self, timeout: float = 10.0) -> int:
        """Flush pending messages. Returns the number of messages still in queue."""
        return self._producer.flush(timeout)

    @staticmethod
    def _delivery_callback(err: KafkaError | None, msg: Any) -> None:
        if err:
            logger.error(
                "kafka_delivery_failed",
                topic=msg.topic(),
                partition=msg.partition(),
                error=str(err),
            )
        else:
            logger.debug(
                "kafka_message_delivered",
                topic=msg.topic(),
                partition=msg.partition(),
                offset=msg.offset(),
            )

    @staticmethod
    def _error_callback(error: KafkaError) -> None:
        logger.error("kafka_producer_error", code=error.code(), reason=error.str())

    def close(self) -> None:
        """Flush remaining messages and clean up."""
        remaining = self.flush(timeout=30.0)
        if remaining > 0:
            logger.warning("kafka_producer_unflushed_messages", count=remaining)
        logger.info("kafka_producer_closed")
