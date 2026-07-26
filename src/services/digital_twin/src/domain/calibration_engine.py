from __future__ import annotations

from abc import ABC, abstractmethod

from .simulation_request import CalibrationResult


class ICalibrationEngine(ABC):
    @abstractmethod
    async def calibrate(self, telemetry: list[dict], current_params: dict) -> CalibrationResult:
        pass

    @abstractmethod
    async def get_current_rmse(self) -> float:
        pass
