from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any


class IAnomalyDetector(ABC):
    @abstractmethod
    def detect(self, readings: dict[str, float], history: list[dict[str, Any]]) -> list[dict[str, Any]]:
        pass


class SensorAnomalyDetector(IAnomalyDetector):
    def __init__(self, stuck_threshold: int = 10, zscore_threshold: float = 3.0) -> None:
        self.stuck_threshold = stuck_threshold
        self.zscore_threshold = zscore_threshold

    def detect(self, readings: dict[str, float], history: list[dict[str, Any]]) -> list[dict[str, Any]]:
        pass
