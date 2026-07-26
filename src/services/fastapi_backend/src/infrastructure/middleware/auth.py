"""Authentication and authorization middleware infrastructure."""
from __future__ import annotations

from enum import Enum
from typing import Any, Callable

from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from jose import JWTError, jwt
from pydantic import BaseModel, Field

from config import Settings, get_settings
from shared.utils.logger import get_logger

logger = get_logger(__name__)

oauth2_scheme = OAuth2PasswordBearer(
    tokenUrl="/api/v1/auth/token",
    auto_error=False,
)


class Role(str, Enum):
    """User roles for Role-Based Access Control (RBAC)."""
    ADMIN = "ADMIN"
    ENGINEER = "ENGINEER"
    OPERATOR = "OPERATOR"
    READONLY = "READONLY"


class UserPayload(BaseModel):
    """Decoded user payload from JWT claim."""
    sub: str
    roles: list[Role] = Field(default_factory=lambda: [Role.READONLY])
    scopes: list[str] = Field(default_factory=list)
    email: str | None = None


class AuthService:
    """JWT Service for token issuance and validation."""

    def __init__(self, secret_key: str, algorithm: str = "HS256", expiration_minutes: int = 30) -> None:
        self.secret_key = secret_key
        self.algorithm = algorithm
        self.expiration_minutes = expiration_minutes

    def decode_token(self, token: str) -> UserPayload:
        """Decode and validate a JWT access token."""
        try:
            payload: dict[str, Any] = jwt.decode(
                token,
                self.secret_key,
                algorithms=[self.algorithm],
            )
            sub: str | None = payload.get("sub")
            if not sub:
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="Invalid token claims: subject missing",
                    headers={"WWW-Authenticate": "Bearer"},
                )
            raw_roles: list[str] = payload.get("roles", ["READONLY"])
            roles = [Role(r) for r in raw_roles if r in Role.__members__]
            return UserPayload(
                sub=sub,
                roles=roles,
                scopes=payload.get("scopes", []),
                email=payload.get("email"),
            )
        except JWTError as err:
            logger.warning("jwt_validation_failed error=%s", str(err))
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Could not validate credentials",
                headers={"WWW-Authenticate": "Bearer"},
            ) from err


# Dependency Functions

def get_auth_service(settings: Settings = Depends(get_settings)) -> AuthService:
    """FastAPI dependency providing the AuthService instance."""
    return AuthService(
        secret_key=settings.secret_key,
        algorithm=settings.jwt_algorithm,
        expiration_minutes=settings.jwt_expiration_minutes,
    )


async def get_current_user(
    token: str | None = Depends(oauth2_scheme),
    auth_service: AuthService = Depends(get_auth_service),
    settings: Settings = Depends(get_settings),
) -> UserPayload:
    """FastAPI dependency returning the current authenticated user."""
    if not token:
        if not settings.is_production:
            return UserPayload(
                sub="dev_operator",
                roles=[Role.ADMIN, Role.ENGINEER, Role.OPERATOR],
                scopes=["telemetry:read", "telemetry:write", "commands:dispatch", "override:execute"],
                email="operator@bms.local",
            )
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication token required",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return auth_service.decode_token(token)


def require_roles(*allowed_roles: Role) -> Callable[[UserPayload], UserPayload]:
    """Dependency factory enforcing that the authenticated user possesses at least one required role."""
    def _role_checker(current_user: UserPayload = Depends(get_current_user)) -> UserPayload:
        if not any(role in current_user.roles for role in allowed_roles):
            logger.warning(
                "access_denied sub=%s user_roles=%s required=%s",
                current_user.sub,
                current_user.roles,
                allowed_roles,
            )
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Insufficient permissions for this resource",
            )
        return current_user

    return _role_checker


__all__ = [
    "Role",
    "UserPayload",
    "AuthService",
    "oauth2_scheme",
    "get_auth_service",
    "get_current_user",
    "require_roles",
]
