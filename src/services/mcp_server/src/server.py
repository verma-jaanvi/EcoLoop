"""Production MCP Server implementation."""
from __future__ import annotations

import asyncio
from typing import Any

from config import MCPSettings, get_mcp_settings
from domain.context import ToolContext
from use_cases.discovery import ToolDiscovery
from use_cases.executor import ToolExecutor
from use_cases.registry import ToolRegistry
from shared.utils.logger import get_logger

logger = get_logger(__name__)


class BMSMCPServer:
    """Production Model Context Protocol (MCP) Server.

    Exposes tools, resources, and prompts to the Open-Source LLM Cognitive Core.
    """

    def __init__(self, settings: MCPSettings | None = None) -> None:
        self.settings = settings or get_mcp_settings()
        self.registry = ToolRegistry()
        self.executor = ToolExecutor()
        self.is_running = False

    async def start(self) -> None:
        """Start the MCP Server and register tools, resources, and prompts."""
        logger.info("Starting %s v1.0.0 [port=%d]", self.settings.service_name, self.settings.port)

        # ── 1. Discover and register all 11 MCP tools ───────────────────
        ToolDiscovery.discover_and_register(self.registry)

        self.is_running = True
        logger.info("BMSMCPServer active — %d tools registered", len(self.registry.list_tools()))

    async def execute_tool(self, name: str, input_params: dict[str, Any], context: ToolContext | None = None) -> dict[str, Any]:
        """Execute a tool by name through the production middleware pipeline."""
        tool = self.registry.get_tool(name)
        ctx = context or ToolContext()
        output = await self.executor.execute(tool, input_params, ctx)
        return output.model_dump()

    async def stop(self) -> None:
        """Gracefully stop the MCP Server."""
        logger.info("Stopping %s …", self.settings.service_name)
        self.is_running = False
        logger.info("BMSMCPServer stopped")


async def main() -> None:
    """Main process entry point."""
    server = BMSMCPServer()
    await server.start()
    try:
        while server.is_running:
            await asyncio.sleep(1)
    except (KeyboardInterrupt, asyncio.CancelledError):
        await server.stop()


if __name__ == "__main__":
    asyncio.run(main())

__all__ = ["BMSMCPServer", "main"]
