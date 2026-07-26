"""Security and Permission Layer for MCP Tools."""
from __future__ import annotations

from enum import Enum

from domain.context import ToolContext
from shared.utils.logger import get_logger

logger = get_logger(__name__)


class PermissionLevel(str, Enum):
    """Permission access tiers for MCP Tool execution."""
    READ_ONLY = "READ_ONLY"
    ANALYTICS = "ANALYTICS"
    SIMULATION = "SIMULATION"
    ACTUATION = "ACTUATION"
    SYSTEM_ADMIN = "SYSTEM_ADMIN"


ROLE_PERMISSION_MATRIX: dict[str, set[PermissionLevel]] = {
    "READONLY": {PermissionLevel.READ_ONLY, PermissionLevel.ANALYTICS},
    "OPERATOR": {PermissionLevel.READ_ONLY, PermissionLevel.ANALYTICS, PermissionLevel.SIMULATION},
    "ENGINEER": {PermissionLevel.READ_ONLY, PermissionLevel.ANALYTICS, PermissionLevel.SIMULATION, PermissionLevel.ACTUATION},
    "ADMIN": {
        PermissionLevel.READ_ONLY,
        PermissionLevel.ANALYTICS,
        PermissionLevel.SIMULATION,
        PermissionLevel.ACTUATION,
        PermissionLevel.SYSTEM_ADMIN,
    },
}


class PermissionChecker:
    """Evaluates whether an execution context possesses required tool permissions."""

    @staticmethod
    def check_permission(context: ToolContext, required_permission: PermissionLevel) -> bool:
        """Verify if context.operator_role satisfies required_permission."""
        user_role = context.operator_role.upper()
        granted_permissions = ROLE_PERMISSION_MATRIX.get(user_role, set())

        is_allowed = required_permission in granted_permissions
        if not is_allowed:
            logger.warning(
                "permission_denied sub=%s role=%s required_permission=%s",
                context.user_id,
                context.operator_role,
                required_permission.value,
            )
        return is_allowed


__all__ = ["PermissionLevel", "ROLE_PERMISSION_MATRIX", "PermissionChecker"]
