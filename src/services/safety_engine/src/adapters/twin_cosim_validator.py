from __future__ import annotations

from typing import Any


class TwinCoSimValidator:
    def __init__(self, twin_service: Any) -> None:
        self.twin_service = twin_service

    async def validate_plan(self, plan: Any) -> tuple[bool, dict[str, Any]]:
        pass
