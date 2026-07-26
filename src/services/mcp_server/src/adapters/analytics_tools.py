from __future__ import annotations

from typing import Any


class AnalyticsTools:
    def __init__(self, telemetry_repo: Any) -> None:
        self.telemetry_repo = telemetry_repo

    async def get_historical_data(self, zone_id: str, hours: int = 24) -> dict:
        pass

    async def get_energy_profile(self, building_id: str, days: int = 7) -> dict:
        pass
