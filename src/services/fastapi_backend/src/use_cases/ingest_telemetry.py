"""Use case for ingesting telemetry readings."""
from __future__ import annotations

from domain.telemetry_validator import TelemetryValidator

from shared.ports.cache_service import ICacheService
from shared.ports.event_bus import IEventBus
from shared.ports.telemetry_repo import ITelemetryRepository
from shared.schemas.telemetry import TelemetryReading
from shared.utils.logger import get_logger

logger = get_logger(__name__)


class IngestTelemetryUseCase:
    """Orchestrates telemetry ingestion pipeline: validate → cache → publish → persist."""

    def __init__(
        self,
        telemetry_repo: ITelemetryRepository,
        event_bus: IEventBus,
        cache: ICacheService,
        validator: TelemetryValidator,
    ) -> None:
        self._telemetry_repo = telemetry_repo
        self._event_bus = event_bus
        self._cache = cache
        self._validator = validator

    async def execute(self, reading: TelemetryReading) -> None:
        """Execute the telemetry ingestion flow.

        Steps:
          1. Validate physical bounds via TelemetryValidator
          2. Cache latest reading in Redis
          3. Publish TelemetryReceived event to event bus stream
          4. Persist reading to repository
        """
        # 1. Validate
        validated_reading = self._validator.validate(reading)

        # 2. Save (handles hot cache + stream publish)
        await self._telemetry_repo.save_reading(validated_reading)

        logger.debug("telemetry_ingest_complete zone=%s", validated_reading.zone_id)


__all__ = ["IngestTelemetryUseCase"]
