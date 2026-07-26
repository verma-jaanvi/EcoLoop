from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime


@dataclass
class SimulationRequest:
    zone_id: str
    setpoint_changes: dict[str, float]
    horizon_steps: int = 4


@dataclass
class SimulationResult:
    predicted_temps: list[float]
    predicted_power_kw: float
    energy_delta_pct: float
    comfort_violation: bool
    computation_time_ms: float


@dataclass
class CalibrationResult:
    parameters_updated: dict[str, float]
    rmse_before: float
    rmse_after: float
    timestamp: datetime
