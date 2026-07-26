from __future__ import annotations

from typing import Any


class RedisStateReader:
    def __init__(self, cache: Any) -> None:
        self.cache = cache

    async def get_current_state(self, zone_id: str) -> dict[str, Any] | None:
        pass

    async def get_daily_change_budget(self, zone_id: str) -> float:
        pass
