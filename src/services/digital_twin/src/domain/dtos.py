"""Data Transfer Objects (DTOs) and Value Objects for the EnergyPlus Integration Layer."""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from pathlib import Path
from typing import Any


class SimulationStatus(str, Enum):
    """Execution status of an EnergyPlus co-simulation run."""
    PENDING = "PENDING"
    RUNNING = "RUNNING"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"
    ABORTED = "ABORTED"
    TIMED_OUT = "TIMED_OUT"


class OutputFileFormat(str, Enum):
    """EnergyPlus output report formats."""
    CSV = "CSV"
    ESO = "ESO"
    SQL = "SQL"


@dataclass(frozen=True, slots=True)
class EMSOverrideDTO:
    """Value object representing an Energy Management System (EMS) variable/actuator override."""
    variable_name: str
    component_type: str
    control_value: float
    unit: str
    handle_id: int | None = None


@dataclass(frozen=True, slots=True)
class ZoneStateDTO:
    """Predicted thermal and environmental state for a specific zone at a timestep."""
    timestamp: datetime
    zone_id: str
    drybulb_temp_c: float
    relative_humidity_pct: float
    co2_ppm: float
    cooling_load_kw: float
    heating_load_kw: float
    airflow_m3s: float
    occupancy_count: float


@dataclass(frozen=True, slots=True)
class SimulationRequestDTO:
    """DTO encapsulating a request to trigger an EnergyPlus simulation or forecast."""
    cycle_id: str
    building_id: str
    start_time: datetime
    horizon_steps: int
    timestep_minutes: int
    setpoint_changes: dict[str, float] = field(default_factory=dict)
    ems_overrides: list[EMSOverrideDTO] = field(default_factory=list)
    custom_epw_path: Path | None = None


@dataclass(frozen=True, slots=True)
class SimulationResultDTO:
    """DTO encapsulating the outcome of an EnergyPlus co-simulation run."""
    cycle_id: str
    building_id: str
    status: SimulationStatus
    predicted_zone_states: dict[str, list[ZoneStateDTO]]
    total_power_consumption_kw: float
    peak_demand_kw: float
    predicted_energy_kwh: float
    comfort_violation_count: int
    computation_time_ms: float
    error_messages: list[str] = field(default_factory=list)
    output_files: dict[str, Path] = field(default_factory=dict)


@dataclass(frozen=True, slots=True)
class WeatherSummaryDTO:
    """Metadata and environmental data summary loaded from an EPW weather file."""
    epw_path: Path
    location_name: str
    latitude: float
    longitude: float
    elevation_m: float
    design_day_count: int
    start_date: datetime
    end_date: datetime
    hourly_drybulb_temps_c: list[float] = field(default_factory=list)


@dataclass(frozen=True, slots=True)
class BuildingModelDTO:
    """Metadata representing a parsed EnergyPlus IDF building model."""
    model_id: str
    idf_path: Path
    version: str
    zone_names: list[str]
    surface_count: int
    equipment_types: list[str]
    ems_variable_names: list[str]
    calibrated_at: datetime | None = None


@dataclass(frozen=True, slots=True)
class SimulationConfigDTO:
    """Run configuration parameters for an EnergyPlus simulation instance."""
    idf_path: Path
    epw_path: Path
    output_directory: Path
    timestep_per_hour: int = 4
    run_period_days: int = 1
    output_format: OutputFileFormat = OutputFileFormat.CSV
    num_threads: int = 1
    verbose_logging: bool = False


@dataclass(frozen=True, slots=True)
class CalibrationParamsDTO:
    """Parameters for tuning/calibrating EnergyPlus model thermal capacitance and resistance."""
    building_id: str
    wall_insulation_r_value: float
    window_shgc: float
    chiller_cop: float
    infiltration_rate_ach: float
    internal_gains_watts_sqm: float


__all__ = [
    "SimulationStatus",
    "OutputFileFormat",
    "EMSOverrideDTO",
    "ZoneStateDTO",
    "SimulationRequestDTO",
    "SimulationResultDTO",
    "WeatherSummaryDTO",
    "BuildingModelDTO",
    "SimulationConfigDTO",
    "CalibrationParamsDTO",
]
