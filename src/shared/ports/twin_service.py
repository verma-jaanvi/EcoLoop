from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any

class ITwinService(ABC):
    @abstractmethod
    async def run_simulation(self, zone_id: str, setpoint_changes: dict[str, float]) -> dict[str, Any]:
        raise NotImplementedError

    @abstractmethod
    async def get_latest_forecast(self, building_id: str) -> dict[str, Any] | None:
        raise NotImplementedError

    @abstractmethod
    async def calibrate(self, telemetry_batch: list[dict[str, Any]]) -> dict[str, Any]:
        raise NotImplementedError
