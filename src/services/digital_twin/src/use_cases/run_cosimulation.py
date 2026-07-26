from __future__ import annotations

from typing import Any
from ..domain.simulation_request import SimulationRequest, SimulationResult
from ..ports.interfaces import IEnergyPlusRunner

# Assuming IEventBus is defined somewhere or injected as Any for scaffolding
class RunCoSimulationUseCase:
    def __init__(self, twin_runner: IEnergyPlusRunner, event_bus: Any) -> None:
        self.twin_runner = twin_runner
        self.event_bus = event_bus

    async def execute(self, request: SimulationRequest) -> SimulationResult:
        pass
