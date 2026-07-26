from __future__ import annotations

from typing import Any


class BuildingTopologyResource:
    def __init__(self, database_connection: Any) -> None:
        self.database_connection = database_connection

    async def get_topology(self, building_id: str) -> dict:
        pass
