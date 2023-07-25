"""Confluent Kafka consumer wrapper."""

from __future__ import annotations

from confluent_kafka import Consumer, KafkaError, KafkaException

from common.logging_config import get_logger

logger = get_logger(__name__)


def create_consumer(
    bootstrap_servers: str,
    group_id: str,
    auto_offset_reset: str = "latest",
    **extra_config: str,
) -> Consumer:
    """Create a configured Confluent Kafka consumer.

    Args:
        bootstrap_servers: Comma-separated list of broker addresses.
        group_id: Consumer group identifier.
        auto_offset_reset: Where to start reading if no committed offset exists.
        **extra_config: Additional librdkafka configuration keys.

    Returns:
        A configured Consumer instance.
    """
    config = {
        "bootstrap.servers": bootstrap_servers,
        "group.id": group_id,
        "auto.offset.reset": auto_offset_reset,
        "enable.auto.commit": True,
        "auto.commit.interval.ms": 5000,
        "session.timeout.ms": 30000,
        "max.poll.interval.ms": 300000,
        "statistics.interval.ms": 60000,
        "error_cb": _error_callback,
        "stats_cb": _stats_callback,
        **extra_config,
    }

    logger.info("creating_kafka_consumer", group_id=group_id, servers=bootstrap_servers)
    return Consumer(config)


def _error_callback(error: KafkaError) -> None:
    """Handle Kafka consumer errors."""
    if error.code() == KafkaError._ALL_BROKERS_DOWN:
        logger.critical("kafka_all_brokers_down")
    else:
        logger.error("kafka_consumer_error", code=error.code(), reason=error.str())


def _stats_callback(stats_json: str) -> None:
    """Handle periodic Kafka statistics."""
    logger.debug("kafka_consumer_stats", stats=stats_json[:500])

