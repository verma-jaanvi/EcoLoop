"""Configuration for the Streamlit dashboard."""
from __future__ import annotations

from pydantic_settings import BaseSettings, SettingsConfigDict

class DashboardSettings(BaseSettings):
    service_name: str = "streamlit-dashboard"
    backend_url: str = "http://localhost:8000"
    refresh_interval_seconds: int = 5
    page_title: str = "AI-BMS Operations Dashboard"
    page_icon: str = "🏢"
    layout: str = "wide"

    model_config = SettingsConfigDict(env_prefix="DASHBOARD_")

__all__ = ["DashboardSettings"]
