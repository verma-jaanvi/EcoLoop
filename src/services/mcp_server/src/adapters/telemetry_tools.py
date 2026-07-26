from __future__ import annotations

from typing import Any


class TelemetryTools:
    def __init__(self, cache_service: Any, telemetry_repo: Any) -> None:
        self.cache_service = cache_service
        self.telemetry_repo = telemetry_repo

    async def get_zone_telemetry(self, zone_id: str) -> dict:
        pass

    async def get_building_state(self, building_id: str) -> dict:
        pass
