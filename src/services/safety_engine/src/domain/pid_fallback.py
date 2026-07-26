from __future__ import annotations

from abc import ABC, abstractmethod


class IPIDController(ABC):
    @abstractmethod
    def compute(self, setpoint: float, current_value: float, dt: float) -> float:
        pass

    @abstractmethod
    def reset(self) -> None:
        pass


class PIDController(IPIDController):
    def __init__(self, kp: float, ki: float, kd: float) -> None:
        self.kp = kp
        self.ki = ki
        self.kd = kd
        self._integral: float = 0.0
        self._previous_error: float = 0.0

    def compute(self, setpoint: float, current_value: float, dt: float) -> float:
        pass

    def reset(self) -> None:
        pass
