from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any

class IAuditRepository(ABC):
    @abstractmethod
    async def log_control_cycle(self, cycle_id: str, phase: str, data: dict[str, Any]) -> None:
        raise NotImplementedError

    @abstractmethod
    async def log_actuation(self, plan_id: str, commands: list[dict[str, Any]], origin: str, outcome: str) -> None:
        raise NotImplementedError

    @abstractmethod
    async def get_audit_trail(self, cycle_id: str) -> list[dict[str, Any]]:
        raise NotImplementedError
