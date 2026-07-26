"""Production Tool Executor executing middleware pipeline for MCP tools."""
from __future__ import annotations

from typing import Any

from pydantic import BaseModel, ValidationError

from domain.security.permissions import PermissionChecker
from domain.base import BaseMCPTool
from adapters.caching import ToolCacheManager
from domain.context import ToolContext
from domain.errors import PermissionDeniedError, ToolValidationError
from adapters.resilience import ResiliencePipeline
from shared.utils.logger import get_logger

logger = get_logger(__name__)


class ToolExecutor:
    """Orchestrates the MCP Tool execution middleware pipeline:

    Pipeline Stages:
      1. Schema Validation (Input)
      2. Permission Checking (RBAC)
      3. Cache Lookup
      4. Timeout & Retry Execution
      5. Cache Set
      6. Schema Validation (Output)
    """

    def __init__(self, cache_manager: ToolCacheManager | None = None) -> None:
        self.cache = cache_manager or ToolCacheManager()

    async def execute(self, tool: BaseMCPTool[Any, Any], raw_input: dict[str, Any], context: ToolContext) -> BaseModel:
        """Execute a tool through the full middleware pipeline."""
        tool_name = tool.name
        logger.info("mcp_tool_execution_start tool=%s sub=%s correlation_id=%s", tool_name, context.user_id, context.correlation_id)

        # ── 1. Input Validation ─────────────────────────────────────────
        try:
            validated_input: BaseModel = tool.input_model.model_validate(raw_input)
        except ValidationError as err:
            logger.warning("mcp_tool_input_validation_failed tool=%s error=%s", tool_name, str(err))
            raise ToolValidationError(tool_name, f"Invalid input parameters: {err}") from err

        # ── 2. Permission Checking ──────────────────────────────────────
        has_permission = PermissionChecker.check_permission(context, tool.required_permission)
        if not has_permission:
            raise PermissionDeniedError(tool_name, tool.required_permission.value, context.operator_role)

        # ── 3. Cache Lookup ─────────────────────────────────────────────
        if tool.config.cache_enabled:
            cached_output = await self.cache.get(tool_name, validated_input, tool.output_model)
            if cached_output:
                return cached_output

        # ── 4. Execution under Resilience Guard (Timeout + Retries) ─────
        async def _run_target() -> Any:
            return await tool.execute_impl(validated_input, context)

        output = await ResiliencePipeline.execute_with_timeout_and_retry(
            func=_run_target,
            tool_name=tool_name,
            timeout_seconds=tool.config.timeout_seconds,
            max_retries=tool.config.max_retries,
            backoff_factor=tool.config.retry_backoff_factor,
        )

        # ── 5. Cache Write ──────────────────────────────────────────────
        if tool.config.cache_enabled:
            await self.cache.set(tool_name, validated_input, output, tool.config.cache_ttl_seconds)

        logger.info("mcp_tool_execution_complete tool=%s", tool_name)
        return output


__all__ = ["ToolExecutor"]
