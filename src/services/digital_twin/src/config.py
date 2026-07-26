"""Configuration settings for the Digital Twin & EnergyPlus simulation layer.

Driven by environment variables prefixed with TWIN_.
"""
from __future__ import annotations

from functools import lru_cache
from pathlib import Path

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class TwinSettings(BaseSettings):
    """Pydantic v2 Configuration settings for the Digital Twin service."""

    # ── Service Metadata ─────────────────────────────────────────
    service_name: str = "digital-twin"
    environment: str = "development"
    log_level: str = "INFO"

    # ── EnergyPlus Environment Paths ──────────────────────────────
    energyplus_install_dir: Path = Path("/usr/local/EnergyPlus-23-2-0")
    energyplus_api_path: Path = Path("/usr/local/EnergyPlus-23-2-0/EnergyPlusAPI")
    energyplus_idf_path: Path = Path("/app/models/building.idf")
    energyplus_epw_path: Path = Path("/app/models/weather.epw")
    simulation_output_dir: Path = Path("/tmp/energyplus_outputs")

    # ── Co-Simulation Timings ─────────────────────────────────────
    simulation_timestep_minutes: int = 15
    forecast_horizon_steps: int = 4
    calibration_interval_minutes: int = 60
    max_simulation_duration_seconds: int = 45

    # ── Output Configuration ──────────────────────────────────────
    output_format: str = "csv"  # csv, sql, eso
    enable_ems_logging: bool = True
    save_raw_eso: bool = False

    # ── Infrastructure Connections ────────────────────────────────
    redis_url: str = "redis://redis:6379/0"
    database_url: str = "postgresql://bms_user:changeme@postgres:5432/bms_db"
    stream_name: str = "telemetry.raw.v1"
    forecast_stream: str = "twin.forecast.v1"
    consumer_group: str = "twin-workers"
    consumer_name: str = "twin-worker-1"

    # ── Parallel Execution ────────────────────────────────────────
    max_parallel_simulations: int = 4
    num_threads: int = 2

    # ── Computed Properties ──────────────────────────────────────
    @property
    def forecast_duration_hours(self) -> float:
        """Return the forecast horizon in hours."""
        return (self.forecast_horizon_steps * self.simulation_timestep_minutes) / 60.0

    @field_validator("log_level")
    @classmethod
    def _validate_log_level(cls, v: str) -> str:
        allowed = {"DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"}
        upper = v.upper()
        if upper not in allowed:
            msg = f"log_level must be one of {allowed}, got '{v}'"
            raise ValueError(msg)
        return upper

    model_config = SettingsConfigDict(
        env_file=".env",
        env_prefix="TWIN_",
        case_sensitive=False,
        extra="ignore",
    )


@lru_cache(maxsize=1)
def get_twin_settings() -> TwinSettings:
    """Return a cached singleton instance of TwinSettings."""
    return TwinSettings()


__all__ = ["TwinSettings", "get_twin_settings"]
