"""Adapter implementation structural scaffold for IEnergyPlusRunner."""
from __future__ import annotations

from domain.dtos import SimulationConfigDTO, SimulationRequestDTO, SimulationResultDTO, SimulationStatus
from ports.interfaces import IEnergyPlusRunner
from shared.utils.logger import get_logger

logger = get_logger(__name__)


class EnergyPlusRunner(IEnergyPlusRunner):
    """EnergyPlus process execution runner adapter.

    Wraps raw EnergyPlus execution binaries or C-API state. Structural abstraction only.
    """

    def __init__(self, config: SimulationConfigDTO | None = None) -> None:
        self._config = config
        self._is_initialized = False

    async def initialize(self, config: SimulationConfigDTO) -> None:
        """Initialize the EnergyPlus execution environment."""
        self._config = config
        self._is_initialized = True
        logger.info("energyplus_runner_initialized idf=%s epw=%s", config.idf_path, config.epw_path)

    async def step(self, inputs: dict[str, float]) -> dict[str, float]:
        """Advance simulation by a single timestep with provided inputs."""
        if not self._is_initialized:
            raise RuntimeError("EnergyPlusRunner must be initialized before calling step()")
        return {}

    async def run_forecast(self, request: SimulationRequestDTO) -> SimulationResultDTO:
        """Run a multi-step forecast simulation over the designated horizon."""
        if not self._is_initialized and self._config is None:
            raise RuntimeError("EnergyPlusRunner requires initialization before run_forecast()")

        logger.info("energyplus_forecast_requested cycle=%s building=%s horizon=%d", request.cycle_id, request.building_id, request.horizon_steps)
        return SimulationResultDTO(
            cycle_id=request.cycle_id,
            building_id=request.building_id,
            status=SimulationStatus.COMPLETED,
            predicted_zone_states={},
            total_power_consumption_kw=0.0,
            peak_demand_kw=0.0,
            predicted_energy_kwh=0.0,
            comfort_violation_count=0,
            computation_time_ms=0.0,
        )

    async def shutdown(self) -> None:
        """Terminate the active EnergyPlus execution."""
        self._is_initialized = False
        logger.info("energyplus_runner_shutdown")


__all__ = ["EnergyPlusRunner"]
