"""Avro and JSON serialization utilities for Kafka messages."""

from __future__ import annotations

import io
import json
from typing import Any

import fastavro

from common.logging_config import get_logger

logger = get_logger(__name__)

# Avro schema for trade messages
TRADE_AVRO_SCHEMA = {
    "type": "record",
    "name": "Trade",
    "namespace": "com.dataapi.trades",
    "fields": [
        {"name": "symbol", "type": "string"},
        {"name": "side", "type": {"type": "enum", "name": "Side", "symbols": ["buy", "sell"]}},
        {"name": "quantity", "type": "double"},
        {"name": "price", "type": "double"},
        {"name": "notional", "type": "double"},
        {"name": "source", "type": ["null", "string"], "default": None},
        {"name": "timestamp", "type": {"type": "long", "logicalType": "timestamp-millis"}},
    ],
}

_parsed_trade_schema = fastavro.parse_schema(TRADE_AVRO_SCHEMA)


def serialize_json(data: dict[str, Any]) -> bytes:
    """Serialize a dictionary to JSON bytes."""
    return json.dumps(data, default=str).encode("utf-8")


def deserialize_json(raw: bytes) -> dict[str, Any]:
    """Deserialize JSON bytes to a dictionary."""
    return json.loads(raw.decode("utf-8"))


def serialize_avro(data: dict[str, Any], schema: dict | None = None) -> bytes:
    """Serialize a dictionary to Avro binary format.

    Args:
        data: The record to serialize.
        schema: Avro schema dict. Defaults to the trade schema.

    Returns:
        Avro-encoded bytes.
    """
    parsed = fastavro.parse_schema(schema) if schema else _parsed_trade_schema
    buffer = io.BytesIO()
    fastavro.schemaless_writer(buffer, parsed, data)
    return buffer.getvalue()


def deserialize_avro(raw: bytes, schema: dict | None = None) -> dict[str, Any]:
    """Deserialize Avro binary data to a dictionary.

    Args:
        raw: Avro-encoded bytes.
        schema: Avro schema dict. Defaults to the trade schema.

    Returns:
        Deserialized record.
    """
    parsed = fastavro.parse_schema(schema) if schema else _parsed_trade_schema
    buffer = io.BytesIO(raw)
    return fastavro.schemaless_reader(buffer, parsed)
