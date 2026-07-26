"""Pydantic v2 Configuration Settings for the Autonomous Agent Framework."""
from __future__ import annotations

from functools import lru_cache
from pathlib import Path

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class AgentSettings(BaseSettings):
    """Pydantic v2 settings for the Autonomous Agent Framework."""

    # ── Agent Core Metadata ──────────────────────────────────────
    agent_id: str = "bms-autonomous-agent-01"
    agent_role: str = "BuildingEnergyOptimizer"
    environment: str = "development"
    log_level: str = "INFO"

    # ── LLM Cognitive Engine ──────────────────────────────────────
    model_name: str = "Qwen/Qwen2.5-72B-Instruct-AWQ"
    vllm_base_url: str = "http://vllm-inference:8002/v1"
    temperature: float = 0.1
    top_p: float = 0.9
    max_tokens: int = 2048
    context_window_budget_tokens: int = 8192

    # ── Planning & Reasoning Limits ───────────────────────────────
    max_planning_steps: int = 5
    max_reasoning_depth: int = 10
    reflection_frequency_cycles: int = 4
    safety_risk_threshold: float = 0.3

    # ── Memory & Experience Settings ──────────────────────────────
    working_memory_capacity: int = 20
    episodic_memory_ttl_days: int = 30
    experience_store_capacity: int = 10000

    # ── Prompt Management & Versioning ───────────────────────────
    prompt_registry_dir: Path = Path("/app/prompts")
    default_prompt_version: str = "v1.0.0"
    enable_prompt_ab_testing: bool = False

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
        env_prefix="AGENT_",
        case_sensitive=False,
        extra="ignore",
    )


@lru_cache(maxsize=1)
def get_agent_settings() -> AgentSettings:
    """Return a cached singleton instance of AgentSettings."""
    return AgentSettings()


__all__ = ["AgentSettings", "get_agent_settings"]
