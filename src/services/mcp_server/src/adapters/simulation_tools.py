from __future__ import annotations

from typing import Any


class SimulationTools:
    def __init__(self, twin_service: Any) -> None:
        self.twin_service = twin_service

    async def run_twin_simulation(self, zone_id: str, setpoint_changes: dict[str, float]) -> dict:
        pass
