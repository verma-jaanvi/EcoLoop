"""Abstract Interfaces for the EnergyPlus Integration Layer.

Contains pure ABC interface definitions for runners, controllers, services,
loaders, parsers, extractors, EMS interfaces, runtime APIs, and repositories.
"""
from __future__ import annotations

from abc import ABC, abstractmethod
from collections.abc import AsyncIterator
from datetime import datetime
from pathlib import Path
from typing import Any, Callable

from domain.dtos import (
    BuildingModelDTO,
    CalibrationParamsDTO,
    EMSOverrideDTO,
    SimulationConfigDTO,
    SimulationRequestDTO,
    SimulationResultDTO,
    WeatherSummaryDTO,
    ZoneStateDTO,
)


# ── 1. Simulation Runner Interface ───────────────────────────────────────────

class IEnergyPlusRunner(ABC):
    """Abstract interface for launching and managing raw EnergyPlus process/runtime executions."""

    @abstractmethod
    async def initialize(self, config: SimulationConfigDTO) -> None:
        """Initialize the EnergyPlus execution environment, validating paths and binaries."""
        raise NotImplementedError

    @abstractmethod
    async def step(self, inputs: dict[str, float]) -> dict[str, float]:
        """Advance the simulation by a single timestep with the provided inputs."""
        raise NotImplementedError

    @abstractmethod
    async def run_forecast(self, request: SimulationRequestDTO) -> SimulationResultDTO:
        """Run a multi-step forecast simulation over the designated horizon."""
        raise NotImplementedError

    @abstractmethod
    async def shutdown(self) -> None:
        """Terminate the active EnergyPlus process and release associated resources."""
        raise NotImplementedError


# ── 2. Simulation Controller Interface ────────────────────────────────────────

class ISimulationController(ABC):
    """Abstract interface controlling co-simulation state synchronization and step pacing."""

    @abstractmethod
    async def prepare_cycle(self, request: SimulationRequestDTO) -> None:
        """Prepare the simulation state for a new control cycle."""
        raise NotImplementedError

    @abstractmethod
    async def advance_timestep(self, ems_overrides: list[EMSOverrideDTO]) -> dict[str, ZoneStateDTO]:
        """Advance the co-simulation by one timestep and return updated zone states."""
        raise NotImplementedError

    @abstractmethod
    async def pause(self) -> None:
        """Pause execution at the current timestep barrier."""
        raise NotImplementedError

    @abstractmethod
    async def resume(self) -> None:
        """Resume execution from a paused timestep barrier."""
        raise NotImplementedError

    @abstractmethod
    async def abort(self) -> None:
        """Abort the active simulation run immediately."""
        raise NotImplementedError

    @abstractmethod
    async def get_current_state(self) -> dict[str, ZoneStateDTO]:
        """Fetch the current thermal state of all building zones."""
        raise NotImplementedError


# ── 3. Simulation Service Interface ───────────────────────────────────────────

class ISimulationService(ABC):
    """Abstract high-level application service facade for Digital Twin simulation operations."""

    @abstractmethod
    async def execute_cosimulation(self, request: SimulationRequestDTO) -> SimulationResultDTO:
        """Orchestrate a complete co-simulation execution for a control cycle."""
        raise NotImplementedError

    @abstractmethod
    async def evaluate_setpoint_changes(
        self,
        building_id: str,
        setpoints: dict[str, float],
        horizon_steps: int,
    ) -> SimulationResultDTO:
        """Run a dry-run simulation to evaluate setpoint change impact on comfort and energy."""
        raise NotImplementedError

    @abstractmethod
    async def calibrate_model(self, building_id: str, params: CalibrationParamsDTO) -> BuildingModelDTO:
        """Trigger calibration of a building model against telemetry history."""
        raise NotImplementedError


# ── 4. Weather Loader Interface ───────────────────────────────────────────────

class IWeatherLoader(ABC):
    """Abstract interface for loading and managing EPW weather files."""

    @abstractmethod
    async def load_epw(self, epw_path: Path) -> WeatherSummaryDTO:
        """Load and parse metadata from an EnergyPlus EPW weather file."""
        raise NotImplementedError

    @abstractmethod
    async def validate_epw(self, epw_path: Path) -> bool:
        """Validate structural integrity and date range of an EPW weather file."""
        raise NotImplementedError

    @abstractmethod
    async def inject_forecast_weather(self, epw_path: Path, forecast_temperatures: list[float]) -> Path:
        """Generate a modified temporary EPW file injected with short-term weather forecast arrays."""
        raise NotImplementedError


# ── 5. IDF Loader Interface ───────────────────────────────────────────────────

class IIDFLoader(ABC):
    """Abstract interface for loading EnergyPlus Input Data Files (IDF)."""

    @abstractmethod
    async def load_idf(self, idf_path: Path) -> BuildingModelDTO:
        """Load and inspect an EnergyPlus IDF model file."""
        raise NotImplementedError

    @abstractmethod
    async def save_idf(self, model: BuildingModelDTO, destination_path: Path) -> None:
        """Serialize a modified building model back to disk as an IDF file."""
        raise NotImplementedError

    @abstractmethod
    async def validate_idf(self, idf_path: Path) -> list[str]:
        """Run syntax and schema validation checks on an IDF file."""
        raise NotImplementedError


# ── 6. Model Manager Interface ────────────────────────────────────────────────

class IModelManager(ABC):
    """Abstract interface managing IDF/EPW model artifacts, caching, and versions."""

    @abstractmethod
    async def get_active_model(self, building_id: str) -> BuildingModelDTO:
        """Fetch the currently active, calibrated IDF model for a building."""
        raise NotImplementedError

    @abstractmethod
    async def register_model(self, building_id: str, idf_path: Path, epw_path: Path) -> BuildingModelDTO:
        """Register a new IDF/EPW model pairing for a building facility."""
        raise NotImplementedError

    @abstractmethod
    async def update_calibration_parameters(self, building_id: str, params: CalibrationParamsDTO) -> BuildingModelDTO:
        """Apply calibrated thermal capacitance and resistance parameters to the active model."""
        raise NotImplementedError


# ── 7. Parsers Interfaces ─────────────────────────────────────────────────────

class IIDFParser(ABC):
    """Abstract interface for parsing raw IDF text objects into structured graphs."""

    @abstractmethod
    def parse_objects(self, idf_content: str) -> dict[str, list[dict[str, Any]]]:
        """Parse raw IDF text into a dictionary of object types to parameter lists."""
        raise NotImplementedError

    @abstractmethod
    def extract_zones(self, idf_content: str) -> list[str]:
        """Extract all zone names declared in an IDF file."""
        raise NotImplementedError


class IEPWParser(ABC):
    """Abstract interface for parsing EPW weather file lines and headers."""

    @abstractmethod
    def parse_header(self, epw_content: str) -> dict[str, Any]:
        """Parse location header lines from EPW text."""
        raise NotImplementedError

    @abstractmethod
    def parse_hourly_data(self, epw_content: str) -> list[dict[str, Any]]:
        """Parse environmental hourly records from EPW text."""
        raise NotImplementedError


# ── 8. Result Extractor Interface ─────────────────────────────────────────────

class IResultExtractor(ABC):
    """Abstract interface for extracting time-series results from EnergyPlus output files."""

    @abstractmethod
    async def extract_csv_results(self, csv_path: Path) -> dict[str, list[ZoneStateDTO]]:
        """Extract zone states from an EnergyPlus output `.csv` file."""
        raise NotImplementedError

    @abstractmethod
    async def extract_eso_results(self, eso_path: Path) -> dict[str, Any]:
        """Extract detailed raw variable outputs from an EnergyPlus `.eso` file."""
        raise NotImplementedError

    @abstractmethod
    async def extract_sql_results(self, sql_path: Path) -> dict[str, Any]:
        """Query summary report tables from an EnergyPlus output SQLite database."""
        raise NotImplementedError


# ── 9. EMS Interface ──────────────────────────────────────────────────────────

class IEMSInterface(ABC):
    """Abstract interface interacting with EnergyPlus Energy Management System (EMS) constructs."""

    @abstractmethod
    async def get_variable_value(self, variable_name: str) -> float:
        """Read the current value of an EMS sensor or internal variable."""
        raise NotImplementedError

    @abstractmethod
    async def set_actuator_override(self, override: EMSOverrideDTO) -> bool:
        """Set a value override on an EMS actuator."""
        raise NotImplementedError

    @abstractmethod
    async def release_actuator_override(self, variable_name: str) -> bool:
        """Release an active EMS actuator override back to standard EnergyPlus control logic."""
        raise NotImplementedError


# ── 10. Runtime C-API Interface ───────────────────────────────────────────────

class IRuntimeApiInterface(ABC):
    """Abstract interface wrapping EnergyPlus Python C-API state callbacks and C-function pointers."""

    @abstractmethod
    def register_callback(self, point: str, callback_fn: Callable[[Any], None]) -> None:
        """Register a Python callback function at a specific EnergyPlus runtime execution point."""
        raise NotImplementedError

    @abstractmethod
    def get_actuator_handle(self, component_type: str, control_type: str, component_name: str) -> int:
        """Lookup an integer handle for an EnergyPlus actuator."""
        raise NotImplementedError

    @abstractmethod
    def set_actuator_value(self, handle: int, value: float) -> None:
        """Write a value directly to an actuator via C-API integer handle."""
        raise NotImplementedError

    @abstractmethod
    def run_energyplus(self, command_line_args: list[str]) -> int:
        """Execute EnergyPlus via shared library C-API entry point."""
        raise NotImplementedError


# ── 11. Simulation Repository Interface ──────────────────────────────────────

class ISimulationRepository(ABC):
    """Abstract interface persisting simulation requests, results, and forecast trajectories."""

    @abstractmethod
    async def save_result(self, result: SimulationResultDTO) -> None:
        """Persist a simulation run result to database/storage."""
        raise NotImplementedError

    @abstractmethod
    async def get_result_by_cycle(self, cycle_id: str) -> SimulationResultDTO | None:
        """Fetch simulation result for a given control cycle ID."""
        raise NotImplementedError

    @abstractmethod
    async def get_latest_forecast(self, building_id: str) -> SimulationResultDTO | None:
        """Retrieve the most recent forecast result for a building facility."""
        raise NotImplementedError


__all__ = [
    "IEnergyPlusRunner",
    "ISimulationController",
    "ISimulationService",
    "IWeatherLoader",
    "IIDFLoader",
    "IModelManager",
    "IIDFParser",
    "IEPWParser",
    "IResultExtractor",
    "IEMSInterface",
    "IRuntimeApiInterface",
    "ISimulationRepository",
]
