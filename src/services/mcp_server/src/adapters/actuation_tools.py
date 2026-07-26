from __future__ import annotations

from typing import Any


class ActuationTools:
    def __init__(self, event_bus: Any) -> None:
        self.event_bus = event_bus

    async def set_hvac_setpoint(self, zone_id: str, parameter: str, value: float) -> dict:
        pass
