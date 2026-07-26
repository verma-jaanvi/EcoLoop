"""ReadWeather MCP Tool Implementation Placeholder."""
from __future__ import annotations

from typing import ClassVar

from pydantic import BaseModel, Field

from domain.security.permissions import PermissionLevel
from domain.base import BaseMCPTool, ToolConfig
from domain.context import ToolContext


class ReadWeatherInput(BaseModel):
    """Input model for ReadWeather tool."""
    location_id: str = Field(..., description="Target facility location ID")


class ReadWeatherOutput(BaseModel):
    """Output model for ReadWeather tool."""
    outdoor_drybulb_c: float
    relative_humidity_pct: float
    direct_normal_radiation_w_m2: float
    wind_speed_m_s: float
    barometric_pressure_pa: float


class ReadWeatherTool(BaseMCPTool[ReadWeatherInput, ReadWeatherOutput]):
    """MCP Tool to read live ambient weather data."""

    name: str = "ReadWeather"
    description: str = "Read current live ambient weather metrics (drybulb temp, humidity, solar radiation, wind speed)."
    input_model: ClassVar[type[ReadWeatherInput]] = ReadWeatherInput
    output_model: ClassVar[type[ReadWeatherOutput]] = ReadWeatherOutput
    config: ToolConfig = ToolConfig(timeout_seconds=5.0, max_retries=3, cache_enabled=True, cache_ttl_seconds=300)
    required_permission: PermissionLevel = PermissionLevel.READ_ONLY

    async def execute_impl(self, input_data: ReadWeatherInput, context: ToolContext) -> ReadWeatherOutput:
        """Placeholder execution implementation returning structural response."""
        return ReadWeatherOutput(
            outdoor_drybulb_c=31.2,
            relative_humidity_pct=62.0,
            direct_normal_radiation_w_m2=450.0,
            wind_speed_m_s=3.5,
            barometric_pressure_pa=101325.0,
        )


__all__ = ["ReadWeatherInput", "ReadWeatherOutput", "ReadWeatherTool"]
