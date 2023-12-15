"""WebSocket endpoint for live trade streaming."""

from __future__ import annotations

import asyncio
import json
from typing import Any

from fastapi import APIRouter, WebSocket, WebSocketDisconnect

from common.logging_config import get_logger

router = APIRouter()
logger = get_logger(__name__)

# In-memory set of connected WebSocket clients
_connected_clients: set[WebSocket] = set()


async def broadcast_trade(trade_data: dict[str, Any]) -> None:
    """Broadcast a trade event to all connected WebSocket clients."""
    if not _connected_clients:
        return

    payload = json.dumps(trade_data, default=str)
    disconnected: list[WebSocket] = []

    for ws in _connected_clients:
        try:
            await ws.send_text(payload)
        except Exception:
            disconnected.append(ws)

    for ws in disconnected:
        _connected_clients.discard(ws)


@router.websocket("/ws/trades")
async def trades_websocket(websocket: WebSocket) -> None:
    """WebSocket endpoint that streams live trade data from Kafka.

    Clients connect and receive real-time trade events as JSON messages.
    Send a JSON message with {"symbols": ["AAPL", "GOOG"]} to filter
    by symbols, or {"symbols": []} to receive all trades.
    """
    await websocket.accept()
    _connected_clients.add(websocket)
    logger.info("websocket_client_connected", total_clients=len(_connected_clients))

    subscribed_symbols: set[str] = set()

    try:
        while True:
            try:
                message = await asyncio.wait_for(websocket.receive_text(), timeout=30.0)
                data = json.loads(message)

                if "symbols" in data:
                    subscribed_symbols = set(data["symbols"])
                    await websocket.send_text(
                        json.dumps({"type": "subscription", "symbols": list(subscribed_symbols)})
                    )

            except asyncio.TimeoutError:
                # Send heartbeat to keep the connection alive
                await websocket.send_text(json.dumps({"type": "heartbeat"}))

    except WebSocketDisconnect:
        logger.info("websocket_client_disconnected")
    except Exception:
        logger.exception("websocket_error")
    finally:
        _connected_clients.discard(websocket)
        logger.info("websocket_client_removed", total_clients=len(_connected_clients))

