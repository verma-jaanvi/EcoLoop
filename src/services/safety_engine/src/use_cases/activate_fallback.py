from __future__ import annotations

from typing import Any

from domain.pid_fallback import IPIDController


class ActivateFallbackUseCase:
    def __init__(self, pid_controller: IPIDController, event_bus: Any) -> None:
        self.pid_controller = pid_controller
        self.event_bus = event_bus

    async def execute(self, zone_id: str, setpoint: float, current_temp: float) -> dict[str, Any]:
        pass
