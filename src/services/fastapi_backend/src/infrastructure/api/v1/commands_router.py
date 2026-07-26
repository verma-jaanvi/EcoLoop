"""FastAPI Router for Actuation Commands and Human Override APIs."""
from __future__ import annotations

import uuid
from typing import Literal

from fastapi import APIRouter, Depends, Query, status
from pydantic import BaseModel, Field

from infrastructure.dependencies import (
    get_audit_repo,
    get_dispatch_command_use_case,
    get_handle_override_use_case,
)
from infrastructure.middleware.auth import Role, UserPayload, require_roles
from use_cases.dispatch_command import DispatchCommandUseCase
from use_cases.handle_override import HandleOverrideUseCase

from shared.ports.audit_repo import IAuditRepository
from shared.schemas.commands import ControlCommandSchema
from shared.utils.correlation import get_correlation_id
from shared.utils.logger import get_logger

logger = get_logger(__name__)

router = APIRouter(prefix="/api/v1/commands", tags=["Command Dispatch & Override"])


class DispatchResponse(BaseModel):
    """Response payload for dispatched actuation commands."""
    dispatch_id: str
    accepted_count: int
    status: str = "dispatched"
    correlation_id: str


class OverrideRequest(BaseModel):
    """Payload for human operator override decision."""
    plan_id: str = Field(..., description="ID of the actuation plan to override")
    decision: Literal["APPROVE", "REJECT"] = Field(..., description="Operator verdict")
    operator_id: str = Field(..., description="Unique operator badge/user ID")
    rationale: str | None = Field(None, description="Reason for override decision")


class OverrideResponse(BaseModel):
    """Response payload for operator override action."""
    status: str
    plan_id: str
    decision: str
    correlation_id: str


@router.post(
    "/dispatch",
    status_code=status.HTTP_202_ACCEPTED,
    response_model=DispatchResponse,
    summary="Dispatch actuation commands to BMS physical devices",
)
async def dispatch_commands(
    commands: list[ControlCommandSchema],
    use_case: DispatchCommandUseCase = Depends(get_dispatch_command_use_case),
    current_user: UserPayload = Depends(require_roles(Role.ADMIN, Role.ENGINEER, Role.OPERATOR)),
) -> DispatchResponse:
    """Dispatch validated control setpoint changes to BACnet actuators and record audit trail."""
    logger.info("command_dispatch_request count=%d sub=%s", len(commands), current_user.sub)
    await use_case.execute(commands)
    return DispatchResponse(
        dispatch_id=str(uuid.uuid4()),
        accepted_count=len(commands),
        correlation_id=get_correlation_id(),
    )


@router.post(
    "/override",
    status_code=status.HTTP_200_OK,
    response_model=OverrideResponse,
    summary="Handle human operator override for an actuation plan",
)
async def handle_override(
    request: OverrideRequest,
    use_case: HandleOverrideUseCase = Depends(get_handle_override_use_case),
    current_user: UserPayload = Depends(require_roles(Role.ADMIN, Role.OPERATOR)),
) -> OverrideResponse:
    """Process human operator approval or rejection of an LLM actuation plan."""
    logger.info("override_decision_received plan=%s decision=%s operator=%s", request.plan_id, request.decision, request.operator_id)
    await use_case.execute(request.plan_id, request.decision, request.operator_id, request.rationale)
    return OverrideResponse(
        status="processed",
        plan_id=request.plan_id,
        decision=request.decision,
        correlation_id=get_correlation_id(),
    )


@router.get(
    "/history",
    summary="Query audit trail of past control cycles and actuations",
)
async def get_command_history(
    cycle_id: str = Query(..., description="Control cycle ID to inspect"),
    audit_repo: IAuditRepository = Depends(get_audit_repo),
    current_user: UserPayload = Depends(require_roles(Role.ADMIN, Role.ENGINEER, Role.OPERATOR, Role.READONLY)),
) -> list[dict]:
    """Retrieve full audit records for a given control cycle."""
    return await audit_repo.get_audit_trail(cycle_id)


__all__ = ["router"]
