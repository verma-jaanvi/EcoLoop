"""Redis implementation of ICacheService."""
from __future__ import annotations

import redis.asyncio as aioredis

from shared.ports.cache_service import ICacheService
from shared.domain.exceptions import CacheConnectionError
from shared.utils.logger import get_logger

logger = get_logger(__name__)


class RedisCacheService(ICacheService):
    """Redis-backed generic cache and pub/sub service."""

    def __init__(self, redis_client: aioredis.Redis) -> None:
        self._redis = redis_client

    async def set(self, key: str, value: str, ttl_seconds: int | None = None) -> None:
        """Store a string value in Redis with optional TTL."""
        try:
            if ttl_seconds:
                await self._redis.set(key, value, ex=ttl_seconds)
            else:
                await self._redis.set(key, value)
        except Exception as err:
            logger.error("redis_cache_set_failed key=%s error=%s", key, str(err))
            raise CacheConnectionError(
                message=f"Failed to set key in cache: {err}",
                error_code="CACHE_WRITE_ERROR",
            ) from err

    async def get(self, key: str) -> str | None:
        """Retrieve a string value from Redis."""
        try:
            val = await self._redis.get(key)
            return str(val) if val is not None else None
        except Exception as err:
            logger.error("redis_cache_get_failed key=%s error=%s", key, str(err))
            raise CacheConnectionError(
                message=f"Failed to get key from cache: {err}",
                error_code="CACHE_READ_ERROR",
            ) from err

    async def delete(self, key: str) -> None:
        """Delete a key from Redis."""
        try:
            await self._redis.delete(key)
        except Exception as err:
            logger.error("redis_cache_delete_failed key=%s error=%s", key, str(err))
            raise CacheConnectionError(
                message=f"Failed to delete key from cache: {err}",
                error_code="CACHE_DELETE_ERROR",
            ) from err

    async def publish(self, channel: str, message: str) -> None:
        """Publish a message to a Redis Pub/Sub channel."""
        try:
            await self._redis.publish(channel, message)
        except Exception as err:
            logger.error("redis_cache_publish_failed channel=%s error=%s", channel, str(err))
            raise CacheConnectionError(
                message=f"Failed to publish message: {err}",
                error_code="PUBSUB_ERROR",
            ) from err


__all__ = ["RedisCacheService"]
