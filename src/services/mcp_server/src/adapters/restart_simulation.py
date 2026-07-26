"""RestartSimulation MCP Tool Implementation Placeholder."""
from __future__ import annotations

from typing import ClassVar

from pydantic import BaseModel, Field

from domain.security.permissions import PermissionLevel
from domain.base import BaseMCPTool, ToolConfig
from domain.context import ToolContext


class RestartSimulationInput(BaseModel):
    """Input model for RestartSimulation tool."""
    building_id: str = Field(..., description="Target facility ID")
    reason: str = Field(..., description="Justification for restarting the simulation worker")


class RestartSimulationOutput(BaseModel):
    """Output model for RestartSimulation tool."""
    building_id: str
    status: str = "RESTARTED"
    restarted_at: str


class RestartSimulationTool(BaseMCPTool[RestartSimulationInput, RestartSimulationOutput]):
    """MCP Tool to reset and restart an EnergyPlus simulation instance."""

    name: str = "RestartSimulation"
    description: str = "Reset state and restart an active EnergyPlus Digital Twin simulation worker."
    input_model: ClassVar[type[RestartSimulationInput]] = RestartSimulationInput
    output_model: ClassVar[type[RestartSimulationOutput]] = RestartSimulationOutput
    config: ToolConfig = ToolConfig(timeout_seconds=30.0, max_retries=1, cache_enabled=False)
    required_permission: PermissionLevel = PermissionLevel.SYSTEM_ADMIN

    async def execute_impl(self, input_data: RestartSimulationInput, context: ToolContext) -> RestartSimulationOutput:
        """Placeholder execution implementation returning structural response."""
        return RestartSimulationOutput(
            building_id=input_data.building_id,
            status="RESTARTED",
            restarted_at=context.timestamp.isoformat(),
        )


__all__ = ["RestartSimulationInput", "RestartSimulationOutput", "RestartSimulationTool"]
