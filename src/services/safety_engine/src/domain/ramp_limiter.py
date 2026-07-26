from __future__ import annotations

from abc import ABC, abstractmethod

from config import SafetySettings


class IRampLimiter(ABC):
    @abstractmethod
    def check_rate(self, current_value: float, proposed_value: float, max_delta: float) -> tuple[bool, list[str]]:
        pass


class RampLimiter(IRampLimiter):
    def __init__(self, settings: SafetySettings) -> None:
        self.settings = settings

    def check_rate(self, current_value: float, proposed_value: float, max_delta: float) -> tuple[bool, list[str]]:
        pass
