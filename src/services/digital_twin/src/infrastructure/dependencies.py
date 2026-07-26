"""Dependency Injection container for the Digital Twin & EnergyPlus integration layer."""
from __future__ import annotations

from functools import lru_cache

from config import TwinSettings, get_twin_settings
from src.adapters.energyplus_runner import EnergyPlusRunner
from src.adapters.loaders_and_parsers import (
    EMSInterface,
    EPWParser,
    IDFLoader,
    IDFParser,
    ResultExtractor,
    WeatherLoader,
)
from src.ports.interfaces import (
    IEMSInterface,
    IEnergyPlusRunner,
    IIDFLoader,
    IIDFParser,
    IEPWParser,
    IResultExtractor,
    IWeatherLoader,
)


@lru_cache(maxsize=1)
def get_weather_loader() -> IWeatherLoader:
    """Provide a singleton instance of IWeatherLoader."""
    return WeatherLoader()


@lru_cache(maxsize=1)
def get_idf_loader() -> IIDFLoader:
    """Provide a singleton instance of IIDFLoader."""
    return IDFLoader()


@lru_cache(maxsize=1)
def get_idf_parser() -> IIDFParser:
    """Provide a singleton instance of IIDFParser."""
    return IDFParser()


@lru_cache(maxsize=1)
def get_epw_parser() -> IEPWParser:
    """Provide a singleton instance of IEPWParser."""
    return EPWParser()


@lru_cache(maxsize=1)
def get_result_extractor() -> IResultExtractor:
    """Provide a singleton instance of IResultExtractor."""
    return ResultExtractor()


@lru_cache(maxsize=1)
def get_ems_interface() -> IEMSInterface:
    """Provide a singleton instance of IEMSInterface."""
    return EMSInterface()


def get_energyplus_runner(settings: TwinSettings = get_twin_settings()) -> IEnergyPlusRunner:
    """Construct an IEnergyPlusRunner instance with twin settings."""
    return EnergyPlusRunner()


__all__ = [
    "get_twin_settings",
    "get_weather_loader",
    "get_idf_loader",
    "get_idf_parser",
    "get_epw_parser",
    "get_result_extractor",
    "get_ems_interface",
    "get_energyplus_runner",
]
