"""UpdateHVAC MCP Tool Implementation Placeholder."""
from __future__ import annotations

from typing import ClassVar

from pydantic import BaseModel, Field

from domain.security.permissions import PermissionLevel
from domain.base import BaseMCPTool, ToolConfig
from domain.context import ToolContext


class HVACCommand(BaseModel):
    """Individual HVAC actuation parameter update."""
    zone_id: str
    parameter: str = Field(..., description="Target parameter e.g., 'cooling_setpoint_c'")
    target_value: float = Field(..., description="New target setpoint value")
    rationale: str = Field(..., description="LLM cognitive reasoning justification")


class UpdateHVACInput(BaseModel):
    """Input model for UpdateHVAC tool."""
    commands: list[HVACCommand] = Field(..., description="List of proposed HVAC setpoint modifications")


class UpdateHVACOutput(BaseModel):
    """Output model for UpdateHVAC tool."""
    plan_id: str
    dispatched_count: int
    status: str = "PROPOSED"
    requires_human_approval: bool = False
    message: str = "Actuation plan submitted to Safety Engine for evaluation"


class UpdateHVACTool(BaseMCPTool[UpdateHVACInput, UpdateHVACOutput]):
    """MCP Tool to propose or dispatch HVAC setpoint modifications."""

    name: str = "UpdateHVAC"
    description: str = "Propose or dispatch HVAC temperature/damper setpoint updates to physical building controllers via Safety Engine guardrails."
    input_model: ClassVar[type[UpdateHVACInput]] = UpdateHVACInput
    output_model: ClassVar[type[UpdateHVACOutput]] = UpdateHVACOutput
    config: ToolConfig = ToolConfig(timeout_seconds=20.0, max_retries=2, cache_enabled=False)
    required_permission: PermissionLevel = PermissionLevel.ACTUATION

    async def execute_impl(self, input_data: UpdateHVACInput, context: ToolContext) -> UpdateHVACOutput:
        """Placeholder execution implementation returning structural response."""
        return UpdateHVACOutput(
            plan_id=context.correlation_id,
            dispatched_count=len(input_data.commands),
            status="PROPOSED",
            requires_human_approval=False,
            message="Actuation plan successfully submitted to Safety Engine",
        )


__all__ = ["HVACCommand", "UpdateHVACInput", "UpdateHVACOutput", "UpdateHVACTool"]
