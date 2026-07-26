from __future__ import annotations

import uuid
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from datetime import datetime
from typing import Any

@dataclass
class DomainEvent(ABC):
    event_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    timestamp: datetime = field(default_factory=datetime.utcnow)

    @property
    @abstractmethod
    def event_type(self) -> str:
        raise NotImplementedError

@dataclass
class TelemetryReceivedEvent(DomainEvent):
    zone_id: str = ""
    readings: dict[str, float] = field(default_factory=dict)

    @property
    def event_type(self) -> str:
        return "TelemetryReceivedEvent"

@dataclass
class SensorAnomalyDetectedEvent(DomainEvent):
    device_id: str = ""
    anomaly_type: str = ""
    severity: str = ""

    @property
    def event_type(self) -> str:
        return "SensorAnomalyDetectedEvent"

@dataclass
class TwinForecastCompletedEvent(DomainEvent):
    building_id: str = ""
    forecasted_states: list[dict[str, Any]] = field(default_factory=list)

    @property
    def event_type(self) -> str:
        return "TwinForecastCompletedEvent"

@dataclass
class ControlCycleStartedEvent(DomainEvent):
    cycle_id: str = ""
    building_id: str = ""

    @property
    def event_type(self) -> str:
        return "ControlCycleStartedEvent"

@dataclass
class ActuationPlanProposedEvent(DomainEvent):
    plan_id: str = ""
    cycle_id: str = ""
    commands: list[dict[str, Any]] = field(default_factory=list)

    @property
    def event_type(self) -> str:
        return "ActuationPlanProposedEvent"

@dataclass
class SafetyEvaluationCompletedEvent(DomainEvent):
    plan_id: str = ""
    risk_score: float = 0.0
    verdict: str = ""

    @property
    def event_type(self) -> str:
        return "SafetyEvaluationCompletedEvent"

@dataclass
class ActuationDispatchedEvent(DomainEvent):
    commands: list[dict[str, Any]] = field(default_factory=list)
    confirmation: dict[str, Any] = field(default_factory=dict)

    @property
    def event_type(self) -> str:
        return "ActuationDispatchedEvent"

@dataclass
class SafetyGuardrailRejectedEvent(DomainEvent):
    plan_id: str = ""
    violations: list[str] = field(default_factory=list)

    @property
    def event_type(self) -> str:
        return "SafetyGuardrailRejectedEvent"

@dataclass
class PIDFallbackActivatedEvent(DomainEvent):
    zone_id: str = ""
    reason: str = ""

    @property
    def event_type(self) -> str:
        return "PIDFallbackActivatedEvent"

@dataclass
class HumanOverrideRequestedEvent(DomainEvent):
    plan_id: str = ""
    violation_details: dict[str, Any] = field(default_factory=dict)

    @property
    def event_type(self) -> str:
        return "HumanOverrideRequestedEvent"
