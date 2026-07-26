"""Automated MCP Tool Discovery module."""
from __future__ import annotations

import inspect
from typing import Any

import src.tools.implementations as tool_module
from domain.base import BaseMCPTool
from use_cases.registry import ToolRegistry
from shared.utils.logger import get_logger

logger = get_logger(__name__)


class ToolDiscovery:
    """Discovers and registers all BaseMCPTool subclasses within the implementations package."""

    @staticmethod
    def discover_and_register(registry: ToolRegistry) -> None:
        """Scan tool_module for BaseMCPTool classes and register instances."""
        discovered_count = 0
        for _name, obj in inspect.getmembers(tool_module, inspect.isclass):
            if issubclass(obj, BaseMCPTool) and obj is not BaseMCPTool:
                tool_instance = obj()
                registry.register(tool_instance)
                discovered_count += 1
        logger.info("mcp_tool_discovery_complete count=%d", discovered_count)


__all__ = ["ToolDiscovery"]
