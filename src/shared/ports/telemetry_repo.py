from __future__ import annotations

from abc import ABC, abstractmethod
from datetime import datetime

from shared.schemas.telemetry import TelemetryReading, TelemetryBatch

class ITelemetryRepository(ABC):
    @abstractmethod
    async def save_reading(self, reading: TelemetryReading) -> None:
        raise NotImplementedError

    @abstractmethod
    async def save_batch(self, batch: TelemetryBatch) -> None:
        raise NotImplementedError

    @abstractmethod
    async def get_latest(self, zone_id: str) -> TelemetryReading | None:
        raise NotImplementedError

    @abstractmethod
    async def get_history(self, zone_id: str, start: datetime, end: datetime) -> list[TelemetryReading]:
        raise NotImplementedError
