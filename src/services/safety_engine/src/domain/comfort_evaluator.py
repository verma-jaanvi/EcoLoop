from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any

from config import SafetySettings


class IComfortEvaluator(ABC):
    @abstractmethod
    def evaluate(self, current_state: Any, proposed_setpoint: float, comfort_envelope: Any) -> tuple[bool, list[str]]:
        pass


class ASHRAEComfortEvaluator(IComfortEvaluator):
    def __init__(self, settings: SafetySettings) -> None:
        self.settings = settings

    def evaluate(self, current_state: Any, proposed_setpoint: float, comfort_envelope: Any) -> tuple[bool, list[str]]:
        pass
