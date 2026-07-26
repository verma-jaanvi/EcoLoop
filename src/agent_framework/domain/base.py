"""Base abstract classes for the Autonomous Agent Framework."""
from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any

from src.agent_framework.config import AgentSettings
from src.agent_framework.domain.dtos import ActionDecisionDTO, AgentPhase, AgentStateDTO, PlanDTO, PolicyRuleDTO, ReasoningStepDTO
from src.agent_framework.ports.interfaces import IActionExecutor, IContextBuilder, IDecisionEngine, IMemoryManager, IPlanner, IPolicyEngine, IReasoner, ISafetyGuard


class BaseAgent(ABC):
    """Abstract base class for autonomous building control agents."""

    def __init__(
        self,
        settings: AgentSettings,
        planner: IPlanner,
        reasoner: IReasoner,
        memory: IMemoryManager,
        context_builder: IContextBuilder,
        policy_engine: IPolicyEngine,
        decision_engine: IDecisionEngine,
        safety_guard: ISafetyGuard,
        action_executor: IActionExecutor,
    ) -> None:
        self.settings = settings
        self.planner = planner
        self.reasoner = reasoner
        self.memory = memory
        self.context_builder = context_builder
        self.policy_engine = policy_engine
        self.decision_engine = decision_engine
        self.safety_guard = safety_guard
        self.action_executor = action_executor
        self._state = AgentStateDTO(
            agent_id=settings.agent_id,
            cycle_id="",
            phase=AgentPhase.IDLE,
            current_goal="",
        )

    @property
    def state(self) -> AgentStateDTO:
        """Return the current agent state snapshot."""
        return self._state

    @abstractmethod
    async def run_control_cycle(self, building_id: str, cycle_id: str) -> ActionDecisionDTO:
        """Execute a full closed-loop control cycle: Sense → Model → Plan → Reason → Guard → Act."""
        raise NotImplementedError


class BasePlanner(IPlanner, ABC):
    """Abstract base class for Planners."""

    def __init__(self, max_steps: int = 5) -> None:
        self.max_steps = max_steps


class BaseReasoner(IReasoner, ABC):
    """Abstract base class for Reasoners."""

    def __init__(self, max_depth: int = 10) -> None:
        self.max_depth = max_depth


class BasePolicyRule(ABC):
    """Abstract base class for individual policy rule checkers."""

    def __init__(self, rule_dto: PolicyRuleDTO) -> None:
        self.rule_dto = rule_dto

    @abstractmethod
    def check(self, action: ActionDecisionDTO) -> tuple[bool, str | None]:
        """Check action against rule constraint; returns (passed, violation_reason)."""
        raise NotImplementedError


__all__ = ["BaseAgent", "BasePlanner", "BaseReasoner", "BasePolicyRule"]
