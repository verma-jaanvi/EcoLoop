"""Middleware package exports for FastAPI Backend infrastructure."""
from __future__ import annotations

from infrastructure.middleware.correlation_id import CorrelationIdMiddleware
from infrastructure.middleware.request_logging import RequestLoggingMiddleware
from infrastructure.middleware.auth import (
    AuthService,
    Role,
    UserPayload,
    get_auth_service,
    get_current_user,
    require_roles,
)
from infrastructure.middleware.error_handler import register_exception_handlers

__all__ = [
    "CorrelationIdMiddleware",
    "RequestLoggingMiddleware",
    "AuthService",
    "Role",
    "UserPayload",
    "get_auth_service",
    "get_current_user",
    "require_roles",
    "register_exception_handlers",
]
