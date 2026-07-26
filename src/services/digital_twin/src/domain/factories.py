"""Factory Interfaces for constructing simulation instances and building models."""
from __future__ import annotations

from abc import ABC, abstractmethod
from pathlib import Path

from .dtos import BuildingModelDTO, SimulationConfigDTO, SimulationRequestDTO
from ports.interfaces import IEnergyPlusRunner, ISimulationController


class ISimulationFactory(ABC):
    """Abstract factory interface for creating configured simulation runners and controllers."""

    @abstractmethod
    def create_runner(self, config: SimulationConfigDTO) -> IEnergyPlusRunner:
        """Construct and return an IEnergyPlusRunner instance for a simulation configuration."""
        raise NotImplementedError

    @abstractmethod
    def create_controller(self, runner: IEnergyPlusRunner) -> ISimulationController:
        """Construct and return an ISimulationController instance for a runner."""
        raise NotImplementedError

    @abstractmethod
    def create_config_from_request(self, request: SimulationRequestDTO, idf_path: Path, epw_path: Path) -> SimulationConfigDTO:
        """Derive a SimulationConfigDTO from an incoming request and model file paths."""
        raise NotImplementedError


class IModelFactory(ABC):
    """Abstract factory interface for creating BuildingModelDTO instances from files."""

    @abstractmethod
    def create_building_model(
        self,
        building_id: str,
        idf_path: Path,
        epw_path: Path,
    ) -> BuildingModelDTO:
        """Assemble a BuildingModelDTO by parsing IDF and EPW file contents."""
        raise NotImplementedError


__all__ = ["ISimulationFactory", "IModelFactory"]
