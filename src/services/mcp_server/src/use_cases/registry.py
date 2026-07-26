"""MCP Tool Registry for managing tool discovery, registration, and lookup."""
from __future__ import annotations

from typing import Any

from domain.base import BaseMCPTool
from domain.errors import ToolNotFoundError
from shared.utils.logger import get_logger

logger = get_logger(__name__)


class ToolRegistry:
    """Registry maintaining all available MCP tools."""

    def __init__(self) -> None:
        self._tools: dict[str, BaseMCPTool[Any, Any]] = {}

    def register(self, tool: BaseMCPTool[Any, Any]) -> None:
        """Register a tool instance."""
        name = tool.name
        if name in self._tools:
            logger.warning("mcp_tool_overwritten tool=%s", name)
        self._tools[name] = tool
        logger.info("mcp_tool_registered tool=%s permission=%s", name, tool.required_permission.value)

    def get_tool(self, name: str) -> BaseMCPTool[Any, Any]:
        """Fetch a registered tool by name."""
        tool = self._tools.get(name)
        if not tool:
            raise ToolNotFoundError(name)
        return tool

    def list_tools(self) -> list[BaseMCPTool[Any, Any]]:
        """Return all registered tool instances."""
        return list(self._tools.values())

    def get_tool_schemas(self) -> list[dict[str, Any]]:
        """Return JSON schema definitions for all registered tools."""
        return [tool.get_json_schema() for tool in self._tools.values()]


__all__ = ["ToolRegistry"]
