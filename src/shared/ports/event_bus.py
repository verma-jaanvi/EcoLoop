from __future__ import annotations

from abc import ABC, abstractmethod
from collections.abc import AsyncIterator
from typing import Any

class IEventBus(ABC):
    @abstractmethod
    async def publish_event(self, stream: str, event: dict[str, Any]) -> str:
        raise NotImplementedError

    @abstractmethod
    async def subscribe(self, stream: str, group: str, consumer: str) -> AsyncIterator[dict[str, Any]]:
        raise NotImplementedError

    @abstractmethod
    async def acknowledge(self, stream: str, group: str, event_id: str) -> None:
        raise NotImplementedError
