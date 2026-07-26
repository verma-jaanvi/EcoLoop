"""Redis Streams implementation of IEventBus."""
from __future__ import annotations

import json
from collections.abc import AsyncIterator
from typing import Any

import redis.asyncio as aioredis

from shared.ports.event_bus import IEventBus
from shared.domain.exceptions import CacheConnectionError
from shared.utils.logger import get_logger

logger = get_logger(__name__)


class RedisEventBus(IEventBus):
    """Redis Streams backed asynchronous event bus."""

    def __init__(self, redis_client: aioredis.Redis) -> None:
        self._redis = redis_client

    async def publish_event(self, stream: str, event: dict[str, Any]) -> str:
        """Publish an event dictionary to a Redis Stream."""
        try:
            payload = {k: json.dumps(v) if isinstance(v, (dict, list)) else str(v) for k, v in event.items()}
            event_id: str = await self._redis.xadd(stream, payload)  # type: ignore[arg-type]
            return event_id
        except Exception as err:
            logger.error("redis_event_publish_failed stream=%s error=%s", stream, str(err))
            raise CacheConnectionError(
                message=f"Failed to publish event to stream '{stream}': {err}",
                error_code="EVENT_BUS_PUBLISH_ERROR",
            ) from err

    async def subscribe(self, stream: str, group: str, consumer: str) -> AsyncIterator[dict[str, Any]]:
        """Subscribe to a Redis Stream consumer group as an AsyncIterator."""
        try:
            await self._redis.xgroup_create(stream, group, id="0", mkstream=True)
        except Exception:
            pass  # Group already exists

        while True:
            try:
                entries = await self._redis.xreadgroup(
                    groupname=group,
                    consumername=consumer,
                    streams={stream: ">"},
                    count=10,
                    block=1000,
                )
                if not entries:
                    continue

                for _stream_name, messages in entries:
                    for message_id, data in messages:
                        yield {
                            "_event_id": message_id,
                            **data,
                        }
            except Exception as err:
                logger.error("redis_event_subscribe_loop_error stream=%s error=%s", stream, str(err))
                raise CacheConnectionError(
                    message=f"Stream subscription error on '{stream}': {err}",
                    error_code="EVENT_BUS_SUBSCRIBE_ERROR",
                ) from err

    async def acknowledge(self, stream: str, group: str, event_id: str) -> None:
        """Acknowledge processing of a stream event."""
        try:
            await self._redis.xack(stream, group, event_id)
        except Exception as err:
            logger.error("redis_event_ack_failed stream=%s event_id=%s error=%s", stream, event_id, str(err))
            raise CacheConnectionError(
                message=f"Failed to acknowledge event '{event_id}' on stream '{stream}': {err}",
                error_code="EVENT_BUS_ACK_ERROR",
            ) from err


__all__ = ["RedisEventBus"]
