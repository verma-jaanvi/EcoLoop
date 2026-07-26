"""Exception taxonomy for the MCP Tool Execution Pipeline."""
from __future__ import annotations

from typing import Any

from shared.domain.exceptions import BMSBaseException


class MCPToolError(BMSBaseException):
    """Base exception for all MCP tool failures."""

    def __init__(self, message: str, tool_name: str, error_code: str = "MCP_TOOL_ERROR", details: dict[str, Any] | None = None) -> None:
        super().__init__(message=message, error_code=error_code, details=details)
        self.tool_name = tool_name


class PermissionDeniedError(MCPToolError):
    """Raised when context role fails permission validation."""

    def __init__(self, tool_name: str, required_permission: str, actual_role: str) -> None:
        super().__init__(
            message=f"Permission denied for tool '{tool_name}'. Required: '{required_permission}', Actual Role: '{actual_role}'",
            tool_name=tool_name,
            error_code="PERMISSION_DENIED",
            details={"required_permission": required_permission, "actual_role": actual_role},
        )


class ToolExecutionTimeoutError(MCPToolError):
    """Raised when tool execution exceeds timeout limit."""

    def __init__(self, tool_name: str, timeout_seconds: float) -> None:
        super().__init__(
            message=f"Tool '{tool_name}' timed out after {timeout_seconds}s",
            tool_name=tool_name,
            error_code="TOOL_TIMEOUT",
            details={"timeout_seconds": timeout_seconds},
        )


class ToolValidationError(MCPToolError):
    """Raised when tool input or output validation fails."""

    def __init__(self, tool_name: str, validation_message: str) -> None:
        super().__init__(
            message=f"Validation failed for tool '{tool_name}': {validation_message}",
            tool_name=tool_name,
            error_code="TOOL_VALIDATION_ERROR",
        )


class ToolNotFoundError(MCPToolError):
    """Raised when an unregistered tool is requested."""

    def __init__(self, tool_name: str) -> None:
        super().__init__(
            message=f"Tool '{tool_name}' is not registered",
            tool_name=tool_name,
            error_code="TOOL_NOT_FOUND",
        )


__all__ = [
    "MCPToolError",
    "PermissionDeniedError",
    "ToolExecutionTimeoutError",
    "ToolValidationError",
    "ToolNotFoundError",
]
