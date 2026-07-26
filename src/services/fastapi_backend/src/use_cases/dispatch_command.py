"""Use case for dispatching control commands to BMS physical devices."""
from __future__ import annotations

from typing import Any

from ports.bacnet_gateway import IBACnetGateway

from shared.ports.audit_repo import IAuditRepository
from shared.ports.event_bus import IEventBus
from shared.schemas.commands import ControlCommandSchema
from shared.utils.logger import get_logger

logger = get_logger(__name__)


class DispatchCommandUseCase:
    """Orchestrates control command dispatch: write BACnet → publish event → audit log."""

    def __init__(
        self,
        audit_repo: IAuditRepository,
        event_bus: IEventBus,
        bacnet_gateway: IBACnetGateway,
    ) -> None:
        self._audit_repo = audit_repo
        self._event_bus = event_bus
        self._bacnet_gateway = bacnet_gateway

    async def execute(self, commands: list[ControlCommandSchema]) -> dict[str, Any]:
        """Execute command dispatch pipeline across all target devices."""
        dispatched_count = 0
        for cmd in commands:
            # Write via BACnet gateway adapter
            await self._bacnet_gateway.write_property(
                device_address=cmd.target_device_id,
                object_id=cmd.parameter,
                property_id="present-value",
                value=cmd.target_value,
            )
            dispatched_count += 1

        # Audit log
        command_dicts = [cmd.model_dump() for cmd in commands]
        await self._audit_repo.log_actuation(
            plan_id="manual_dispatch",
            commands=command_dicts,
            origin=commands[0].origin if commands else "UNKNOWN",
            outcome="DISPATCHED",
        )

        logger.info("command_dispatch_complete count=%d", dispatched_count)
        return {"status": "DISPATCHED", "count": dispatched_count}


__all__ = ["DispatchCommandUseCase"]
