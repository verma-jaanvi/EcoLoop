"""Episodic Memory Manager Implementation"""
import json
from typing import Any

from src.agent_framework.ports.interfaces import IMemoryManager, IMemoryStore

class EpisodicMemoryManager(IMemoryManager):
    """Manager for handling agent working memory and consolidation to long-term memory."""

    def __init__(self, memory_store: IMemoryStore):
        self.store = memory_store
        self._working_memory: list[dict[str, Any]] = []

    async def append_working_memory(self, item: dict[str, Any]) -> None:
        """Append an observation or action step to active working memory."""
        self._working_memory.append(item)

    async def get_working_memory(self) -> list[dict[str, Any]]:
        """Retrieve current working memory contents."""
        return self._working_memory.copy()

    async def consolidate_to_long_term(self, cycle_id: str) -> None:
        """Consolidate working memory of a completed cycle into long-term storage."""
        # Wrap the current episodic working memory and push to Redis
        episode = {
            "cycle_id": cycle_id,
            "events": self._working_memory
        }
        
        # Store as JSON in long-term memory
        await self.store.store(f"episode:{cycle_id}", episode)
        
        # Clear working memory for the next cycle
        self._working_memory.clear()
