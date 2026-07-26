"""Application configuration using Pydantic v2 Settings."""
from __future__ import annotations

from functools import lru_cache
from typing import Any

from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Central configuration for the AI-BMS FastAPI backend."""

    # Application
    app_name: str = "AI-BMS Backend"
    app_version: str = "1.0.0"
    environment: str = "development"
    debug: bool = True
    log_level: str = "INFO"

    # Server
    host: str = "0.0.0.0"
    port: int = 8000
    workers: int = 4
    request_timeout_seconds: int = 30

    # API
    api_prefix: str = "/api"
    docs_url: str = "/docs"
    openapi_url: str = "/openapi.json"
    cors_origins: list[str] = ["*"]
    allowed_hosts: list[str] = ["*"]

    # Database
    database_url: str = "postgresql://bms_user:changeme@postgres:5432/bms_db"
    db_pool_min_size: int = 5
    db_pool_max_size: int = 20
    db_pool_timeout: int = 30

    # Redis
    redis_url: str = "redis://redis:6379/0"
    redis_max_connections: int = 20

    # Telemetry
    telemetry_cache_ttl_seconds: int = 300

    # Downstream Services
    mcp_server_url: str = "http://mcp-server:8001"
    vllm_base_url: str = "http://vllm-inference:8002/v1"
    safety_engine_url: str = "http://safety-engine:8003"

    # Authentication
    secret_key: str = "CHANGE-ME-IN-PRODUCTION"
    jwt_algorithm: str = "HS256"
    jwt_expiration_minutes: int = 30

    # BACnet
    bacnet_interface: str = ""
    bacnet_port: int = 47808

    # Observability
    metrics_enabled: bool = True

    # Computed Properties
    @property
    def is_production(self) -> bool:
        """True when running in the production environment."""
        return self.environment.lower() == "production"

    @property
    def is_debug(self) -> bool:
        """Alias for the debug flag."""
        return self.debug

    @property
    def asyncpg_dsn(self) -> str:
        """Return a DSN compatible with asyncpg (strip driver prefixes)."""
        dsn = self.database_url
        for prefix in ("postgresql+asyncpg://", "postgresql://"):
            if dsn.startswith(prefix):
                return "postgresql://" + dsn[len(prefix):]
        return dsn

    # Validators
    @field_validator("log_level")
    @classmethod
    def _validate_log_level(cls, v: str) -> str:
        allowed = {"DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"}
        upper = v.upper()
        if upper not in allowed:
            msg = f"log_level must be one of {allowed}, got '{v}'"
            raise ValueError(msg)
        return upper

    @field_validator("environment")
    @classmethod
    def _validate_environment(cls, v: str) -> str:
        allowed = {"development", "staging", "production"}
        lower = v.lower()
        if lower not in allowed:
            msg = f"environment must be one of {allowed}, got '{v}'"
            raise ValueError(msg)
        return lower

    model_config = SettingsConfigDict(
        env_file=".env",
        env_prefix="BMS_",
        case_sensitive=False,
        env_nested_delimiter="__",
        extra="ignore",
    )


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Return a cached singleton of the application settings."""
    return Settings()


__all__ = ["Settings", "get_settings"]
