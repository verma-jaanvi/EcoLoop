"""Abstract Base Class for production MCP Tools."""
from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Generic, TypeVar

from pydantic import BaseModel

from domain.security.permissions import PermissionLevel
from domain.context import ToolContext

InputT = TypeVar("InputT", bound=BaseModel)
OutputT = TypeVar("OutputT", bound=BaseModel)


@dataclass(frozen=True, slots=True)
class ToolConfig:
    """Execution configuration per tool."""
    timeout_seconds: float = 30.0
    max_retries: int = 3
    retry_backoff_factor: float = 1.5
    cache_enabled: bool = False
    cache_ttl_seconds: int = 300


class BaseMCPTool(ABC, Generic[InputT, OutputT]):
    """Abstract base class for all production MCP Tools."""

    name: str
    description: str
    input_model: type[InputT]
    output_model: type[OutputT]
    config: ToolConfig = ToolConfig()
    required_permission: PermissionLevel = PermissionLevel.READ_ONLY

    @abstractmethod
    async def execute_impl(self, input_data: InputT, context: ToolContext) -> OutputT:
        """Abstract method implemented by concrete tools containing execution logic placeholder."""
        raise NotImplementedError

    def get_json_schema(self) -> dict[str, str]:
        """Return schema definition suitable for MCP protocol discovery."""
        return {
            "name": self.name,
            "description": self.description,
            "input_schema": self.input_model.model_json_schema(),  # type: ignore[attr-defined]
            "output_schema": self.output_model.model_json_schema(),  # type: ignore[attr-defined]
            "required_permission": self.required_permission.value,
        }


__all__ = ["ToolConfig", "BaseMCPTool"]
