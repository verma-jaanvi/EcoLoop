"""Adapter structural implementations for Loaders, Parsers, Extractors, and EMS interfaces."""
from __future__ import annotations

from datetime import datetime
from pathlib import Path
from typing import Any

from domain.dtos import BuildingModelDTO, EMSOverrideDTO, WeatherSummaryDTO, ZoneStateDTO
from ports.interfaces import (
    IEMSInterface,
    IIDFParser,
    IIDFLoader,
    IEPWParser,
    IResultExtractor,
    IWeatherLoader,
)
from shared.utils.logger import get_logger

logger = get_logger(__name__)


class WeatherLoader(IWeatherLoader):
    """Adapter for loading and validating EPW weather files."""

    async def load_epw(self, epw_path: Path) -> WeatherSummaryDTO:
        return WeatherSummaryDTO(
            epw_path=epw_path,
            location_name="Default Location",
            latitude=0.0,
            longitude=0.0,
            elevation_m=0.0,
            design_day_count=0,
            start_date=datetime.utcnow(),
            end_date=datetime.utcnow(),
        )

    async def validate_epw(self, epw_path: Path) -> bool:
        return epw_path.exists()

    async def inject_forecast_weather(self, epw_path: Path, forecast_temperatures: list[float]) -> Path:
        return epw_path


class IDFLoader(IIDFLoader):
    """Adapter for loading and validating EnergyPlus IDF building model files."""

    async def load_idf(self, idf_path: Path) -> BuildingModelDTO:
        return BuildingModelDTO(
            model_id="building_model_default",
            idf_path=idf_path,
            version="23.2.0",
            zone_names=[],
            surface_count=0,
            equipment_types=[],
            ems_variable_names=[],
        )

    async def save_idf(self, model: BuildingModelDTO, destination_path: Path) -> None:
        pass

    async def validate_idf(self, idf_path: Path) -> list[str]:
        return []


class IDFParser(IIDFParser):
    """Parser adapter for raw IDF text structures."""

    def parse_objects(self, idf_content: str) -> dict[str, list[dict[str, Any]]]:
        return {}

    def extract_zones(self, idf_content: str) -> list[str]:
        return []


class EPWParser(IEPWParser):
    """Parser adapter for raw EPW weather file text."""

    def parse_header(self, epw_content: str) -> dict[str, Any]:
        return {}

    def parse_hourly_data(self, epw_content: str) -> list[dict[str, Any]]:
        return []


class ResultExtractor(IResultExtractor):
    """Extractor adapter for EnergyPlus output CSV/ESO/SQL files."""

    async def extract_csv_results(self, csv_path: Path) -> dict[str, list[ZoneStateDTO]]:
        return {}

    async def extract_eso_results(self, eso_path: Path) -> dict[str, Any]:
        return {}

    async def extract_sql_results(self, sql_path: Path) -> dict[str, Any]:
        return {}


class EMSInterface(IEMSInterface):
    """Adapter interacting with EnergyPlus EMS variables and actuators."""

    async def get_variable_value(self, variable_name: str) -> float:
        return 0.0

    async def set_actuator_override(self, override: EMSOverrideDTO) -> bool:
        return True

    async def release_actuator_override(self, variable_name: str) -> bool:
        return True


__all__ = [
    "WeatherLoader",
    "IDFLoader",
    "IDFParser",
    "EPWParser",
    "ResultExtractor",
    "EMSInterface",
]
