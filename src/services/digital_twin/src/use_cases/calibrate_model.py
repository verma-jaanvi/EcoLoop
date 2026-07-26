from __future__ import annotations

from typing import Any
from ..domain.calibration_engine import ICalibrationEngine
from ..domain.simulation_request import CalibrationResult

# Assuming ITelemetryRepository is defined somewhere or injected as Any for scaffolding
class CalibrateModelUseCase:
    def __init__(self, calibration_engine: ICalibrationEngine, telemetry_repo: Any) -> None:
        self.calibration_engine = calibration_engine
        self.telemetry_repo = telemetry_repo

    async def execute(self, building_id: str) -> CalibrationResult:
        pass
