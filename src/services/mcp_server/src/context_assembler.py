from __future__ import annotations

from typing import Any


class ContextAssembler:
    def __init__(self, cache_service: Any, telemetry_repo: Any, twin_service: Any) -> None:
        self.cache_service = cache_service
        self.telemetry_repo = telemetry_repo
        self.twin_service = twin_service

    async def assemble(self, building_id: str) -> dict:
        pass
