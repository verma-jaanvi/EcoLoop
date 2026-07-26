"""MCP Server Configuration using Pydantic v2 BaseSettings."""
from __future__ import annotations

from functools import lru_cache
from typing import Literal

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class MCPSettings(BaseSettings):
    """Pydantic v2 settings for the Model Context Protocol (MCP) Server."""

    # ── Service Metadata ─────────────────────────────────────────
    service_name: str = "mcp-server"
    environment: str = "development"
    log_level: str = "INFO"
    host: str = "0.0.0.0"
    port: int = 8001

    # ── Downstream Service Endpoints ──────────────────────────────
    redis_url: str = "redis://redis:6379/0"
    database_url: str = "postgresql://bms_user:changeme@postgres:5432/bms_db"
    vllm_base_url: str = "http://vllm-inference:8002/v1"
    twin_service_url: str = "http://digital-twin:8080"
    safety_engine_url: str = "http://safety-engine:8003"
    backend_url: str = "http://fastapi-backend:8000"

    # ── MCP Protocol Settings ─────────────────────────────────────
    control_cycle_interval_minutes: int = 15
    context_window_budget: int = 8192
    default_tool_timeout_seconds: float = 30.0
    default_max_retries: int = 3
    cache_enabled: bool = True
    strict_permissions: bool = True

    # ── Security & Authentication ─────────────────────────────────
    secret_key: str = "CHANGE-ME-IN-PRODUCTION"
    jwt_algorithm: str = "HS256"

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
        env_prefix="MCP_",
        case_sensitive=False,
        extra="ignore",
    )


@lru_cache(maxsize=1)
def get_mcp_settings() -> MCPSettings:
    """Return a cached singleton instance of MCPSettings."""
    return MCPSettings()


__all__ = ["MCPSettings", "get_mcp_settings"]
