"""State Context Builder Implementation"""
from typing import Any

from src.agent_framework.ports.interfaces import IContextBuilder, IMemoryManager
from src.agent_framework.domain.dtos import AgentStateDTO

class StateContextBuilder(IContextBuilder):
    """Assembles cognitive context windows for LLM inference."""

    def __init__(self, memory_manager: IMemoryManager):
        self.memory_manager = memory_manager

    async def build_context(self, building_id: str, agent_state: AgentStateDTO) -> dict[str, Any]:
        """Aggregate telemetry, topology, weather, tariff, and memory into a token-budgeted context dict."""
        working_memory = await self.memory_manager.get_working_memory()
        
        # In a real system, this service would call the Digital Twin service 
        # to fetch current telemetry, weather, and building state.
        # For now, it returns a simulated context dictionary.
        
        context = {
            "building_id": building_id,
            "agent_state": agent_state.model_dump(),
            "working_memory": working_memory,
            "telemetry": {
                "indoor_temperature_c": 24.5,
                "outdoor_temperature_c": 31.0,
                "occupancy": 150,
                "power_consumption_kw": 450.5
            },
            "system_time": "2026-07-26T14:00:00Z"
        }
        
        return context
