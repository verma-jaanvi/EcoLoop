"""Redis implementation of ITelemetryRepository."""
from __future__ import annotations

import json
from datetime import datetime
from typing import Any

import redis.asyncio as aioredis

from shared.ports.telemetry_repo import ITelemetryRepository
from shared.schemas.telemetry import TelemetryBatch, TelemetryReading
from shared.domain.exceptions import CacheConnectionError
from shared.utils.logger import get_logger

logger = get_logger(__name__)


class RedisTelemetryRepository(ITelemetryRepository):
    """Redis-backed repository for hot telemetry data and real-time streams."""

    KEY_PREFIX = "bms:telemetry:latest:"
    STREAM_NAME = "telemetry.raw.v1"

    def __init__(self, redis_client: aioredis.Redis) -> None:
        self._redis = redis_client

    async def save_reading(self, reading: TelemetryReading) -> None:
        """Save latest telemetry reading to key-value cache and push to Redis Stream."""
        key = f"{self.KEY_PREFIX}{reading.zone_id}"
        payload = reading.model_dump_json()

        try:
            # 1. Update hot key-value cache
            await self._redis.set(key, payload, ex=300)

            # 2. Append to Redis Stream for downstream consumers (Digital Twin, Safety Engine)
            stream_data: dict[str, str] = {
                "zone_id": reading.zone_id,
                "readings": json.dumps(reading.readings),
                "timestamp": reading.timestamp.isoformat(),
                "sensor_health": reading.sensor_health,
            }
            await self._redis.xadd(self.STREAM_NAME, stream_data)  # type: ignore[arg-type]
        except Exception as err:
            logger.error("redis_telemetry_save_failed zone=%s error=%s", reading.zone_id, str(err))
            raise CacheConnectionError(
                message=f"Failed to save telemetry to Redis: {err}",
                error_code="CACHE_WRITE_ERROR",
            ) from err

    async def save_batch(self, batch: TelemetryBatch) -> None:
        """Save a batch of telemetry readings."""
        for reading in batch.readings:
            await self.save_reading(reading)

    async def get_latest(self, zone_id: str) -> TelemetryReading | None:
        """Retrieve latest reading for a zone from hot Redis cache."""
        key = f"{self.KEY_PREFIX}{zone_id}"
        try:
            data = await self._redis.get(key)
            if not data:
                return None
            return TelemetryReading.model_validate_json(data)
        except Exception as err:
            logger.error("redis_telemetry_get_failed zone=%s error=%s", zone_id, str(err))
            raise CacheConnectionError(
                message=f"Failed to get telemetry from Redis: {err}",
                error_code="CACHE_READ_ERROR",
            ) from err

    async def get_history(self, zone_id: str, start: datetime, end: datetime) -> list[TelemetryReading]:
        """Fetch historical readings from Redis stream within a time window."""
        try:
            start_ms = int(start.timestamp() * 1000)
            end_ms = int(end.timestamp() * 1000)
            entries = await self._redis.xrange(self.STREAM_NAME, min=str(start_ms), max=str(end_ms))

            readings: list[TelemetryReading] = []
            for _entry_id, fields in entries:
                if fields.get("zone_id") == zone_id:
                    readings.append(
                        TelemetryReading(
                            zone_id=fields["zone_id"],
                            readings=json.loads(fields["readings"]),
                            timestamp=datetime.fromisoformat(fields["timestamp"]),
                            sensor_health=fields.get("sensor_health", "HEALTHY"),
                        )
                    )
            return readings
        except Exception as err:
            logger.error("redis_telemetry_history_failed zone=%s error=%s", zone_id, str(err))
            raise CacheConnectionError(
                message=f"Failed to fetch telemetry history from Redis: {err}",
                error_code="CACHE_QUERY_ERROR",
            ) from err


__all__ = ["RedisTelemetryRepository"]
