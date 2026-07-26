from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any

class ILLMService(ABC):
    @abstractmethod
    async def generate(self, prompt: str, tools: list[dict[str, Any]] | None = None, temperature: float = 0.1, max_tokens: int = 2048) -> dict[str, Any]:
        raise NotImplementedError

    @abstractmethod
    async def health_check(self) -> bool:
        raise NotImplementedError
