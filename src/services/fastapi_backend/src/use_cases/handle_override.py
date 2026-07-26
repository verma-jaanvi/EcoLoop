"""Use case for processing human operator override decisions."""
from __future__ import annotations

from typing import Any

from shared.ports.audit_repo import IAuditRepository
from shared.ports.event_bus import IEventBus
from shared.utils.logger import get_logger

logger = get_logger(__name__)


class HandleOverrideUseCase:
    """Orchestrates human override decision processing: audit → event notification."""

    def __init__(
        self,
        audit_repo: IAuditRepository,
        event_bus: IEventBus,
    ) -> None:
        self._audit_repo = audit_repo
        self._event_bus = event_bus

    async def execute(
        self,
        plan_id: str,
        decision: str,
        operator_id: str,
        rationale: str | None = None,
    ) -> dict[str, Any]:
        """Process human operator override (APPROVE/REJECT) for an autonomous actuation plan."""
        # 1. Log audit event
        await self._audit_repo.log_control_cycle(
            cycle_id=plan_id,
            phase="HUMAN_OVERRIDE",
            data={
                "plan_id": plan_id,
                "decision": decision,
                "operator_id": operator_id,
                "rationale": rationale,
            },
        )

        # 2. Publish event to stream for Safety Engine / Backend orchestrator
        await self._event_bus.publish_event(
            stream="actuation.override.v1",
            event={
                "plan_id": plan_id,
                "decision": decision,
                "operator_id": operator_id,
                "rationale": rationale or "",
            },
        )

        logger.info("human_override_processed plan=%s decision=%s operator=%s", plan_id, decision, operator_id)
        return {
            "status": "PROCESSED",
            "plan_id": plan_id,
            "decision": decision,
            "operator_id": operator_id,
        }


__all__ = ["HandleOverrideUseCase"]
