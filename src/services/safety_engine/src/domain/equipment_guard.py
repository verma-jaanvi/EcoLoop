from __future__ import annotations

from abc import ABC, abstractmethod

from config import SafetySettings


class IEquipmentGuard(ABC):
    @abstractmethod
    def check_limits(self, device_type: str, parameter: str, proposed_value: float) -> tuple[bool, list[str]]:
        pass


class EquipmentGuard(IEquipmentGuard):
    def __init__(self, settings: SafetySettings) -> None:
        self.settings = settings

    def check_limits(self, device_type: str, parameter: str, proposed_value: float) -> tuple[bool, list[str]]:
        pass
