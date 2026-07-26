"""Data Transfer Objects (DTOs) for the Autonomous Agent Framework."""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum
from typing import Any


class AgentPhase(str, Enum):
    """Execution phase of the autonomous agent control loop."""
    IDLE = "IDLE"
    SENSE = "SENSE"
    MODEL = "MODEL"
    PLAN = "PLAN"
    REASON = "REASON"
    GUARD = "GUARD"
    ACT = "ACT"
    REFLECT = "REFLECT"
    ERROR = "ERROR"


class PlanStatus(str, Enum):
    """Lifecycle status of an actuation plan."""
    PROPOSED = "PROPOSED"
    APPROVED = "APPROVED"
    REJECTED = "REJECTED"
    EXECUTING = "EXECUTING"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"


@dataclass(frozen=True, slots=True)
class PlanStepDTO:
    """Value object representing a single action step in a multi-step plan."""
    step_id: str
    tool_name: str
    parameters: dict[str, Any]
    expected_outcome: str
    dependency_step_id: str | None = None


@dataclass(frozen=True, slots=True)
class PlanDTO:
    """DTO representing an autonomous multi-step actuation plan."""
    plan_id: str
    cycle_id: str
    building_id: str
    goal_description: str
    steps: list[PlanStepDTO]
    predicted_energy_savings_kwh: float
    risk_score: float
    status: PlanStatus = PlanStatus.PROPOSED
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))


@dataclass(frozen=True, slots=True)
class ReasoningStepDTO:
    """DTO representing a single step in a chain-of-thought reasoning trajectory."""
    step_index: int
    thought: str
    action_type: str
    action_input: dict[str, Any]
    observation: str | None = None
    confidence_score: float = 1.0


@dataclass(frozen=True, slots=True)
class ActionDecisionDTO:
    """DTO representing a final validated action decision ready for execution."""
    decision_id: str
    plan_id: str
    target_device_id: str
    parameter: str
    target_value: float
    safety_verdict: str
    reasoning_summary: str


@dataclass(frozen=True, slots=True)
class ReflectionDTO:
    """DTO representing post-execution self-reflection and performance feedback analysis."""
    reflection_id: str
    cycle_id: str
    plan_id: str
    actual_vs_predicted_kwh_delta: float
    comfort_violation_occurred: bool
    lessons_learned: str
    suggested_policy_adjustments: list[str]


@dataclass(frozen=True, slots=True)
class PolicyRuleDTO:
    """Value object representing a constraint rule in the Policy Engine."""
    rule_id: str
    rule_name: str
    category: str  # SAFETY, COMFORT, EQUIPMENT, ENERGY
    target_parameter: str
    min_allowed: float | None = None
    max_allowed: float | None = None
    priority: int = 1


@dataclass(frozen=True, slots=True)
class ExperienceRecordDTO:
    """DTO representing a state-action-reward trajectory experience for agent learning."""
    experience_id: str
    state_vector: dict[str, Any]
    action_taken: dict[str, Any]
    reward: float
    next_state_vector: dict[str, Any]
    timestamp: datetime = field(default_factory=lambda: datetime.now(timezone.utc))


@dataclass(frozen=True, slots=True)
class PromptTemplateDTO:
    """Metadata and schema declaration for a versioned prompt template (no raw prompts)."""
    template_id: str
    name: str
    version: str
    author: str
    parameter_names: list[str]
    description: str


@dataclass(frozen=True, slots=True)
class AgentStateDTO:
    """DTO representing the current operational state snapshot of an autonomous agent."""
    agent_id: str
    cycle_id: str
    phase: AgentPhase
    current_goal: str
    active_plan: PlanDTO | None = None
    memory_buffer_size: int = 0
    health_status: str = "HEALTHY"
    last_updated: datetime = field(default_factory=lambda: datetime.now(timezone.utc))


__all__ = [
    "AgentPhase",
    "PlanStatus",
    "PlanStepDTO",
    "PlanDTO",
    "ReasoningStepDTO",
    "ActionDecisionDTO",
    "ReflectionDTO",
    "PolicyRuleDTO",
    "ExperienceRecordDTO",
    "PromptTemplateDTO",
    "AgentStateDTO",
]
