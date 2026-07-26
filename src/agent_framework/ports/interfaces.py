"""Core Abstract Interfaces for the Autonomous Agent Framework.

Contains pure ABC contracts for all 17 framework modules: Planner, Reasoner,
Memory, Reflection, Policy Engine, Decision Engine, Prompt Manager, Context Builder,
Action Executor, Safety Guard, Tool Selector, Learning Engine, Experience Store,
Prompt Registry, Prompt Loader, and Prompt Version Manager.
"""
from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any

from src.agent_framework.domain.dtos import (
    ActionDecisionDTO,
    AgentStateDTO,
    ExperienceRecordDTO,
    PlanDTO,
    PolicyRuleDTO,
    PromptTemplateDTO,
    ReasoningStepDTO,
    ReflectionDTO,
)


# ── 1. Planner Interface ──────────────────────────────────────────────────────

class IPlanner(ABC):
    """Abstract interface for multi-step goal decomposition and plan generation."""

    @abstractmethod
    async def create_plan(self, goal: str, context: dict[str, Any]) -> PlanDTO:
        """Decompose a high-level building optimization goal into an actionable PlanDTO."""
        raise NotImplementedError

    @abstractmethod
    async def evaluate_plan(self, plan: PlanDTO) -> float:
        """Evaluate predicted effectiveness and risk score of a proposed plan."""
        raise NotImplementedError

    @abstractmethod
    async def replan(self, plan: PlanDTO, failed_step_id: str, reason: str) -> PlanDTO:
        """Dynamically adjust a plan following a step failure or constraint violation."""
        raise NotImplementedError


# ── 2. Reasoner Interface ─────────────────────────────────────────────────────

class IReasoner(ABC):
    """Abstract interface for chain-of-thought cognitive reasoning."""

    @abstractmethod
    async def reason_step(self, trajectory: list[ReasoningStepDTO], context: dict[str, Any]) -> ReasoningStepDTO:
        """Perform a single step of chain-of-thought reasoning to produce the next action."""
        raise NotImplementedError

    @abstractmethod
    async def synthesize_summary(self, trajectory: list[ReasoningStepDTO]) -> str:
        """Synthesize a human-readable summary from a chain-of-thought trajectory."""
        raise NotImplementedError


# ── 3. Memory Interfaces ──────────────────────────────────────────────────────

class IMemoryStore(ABC):
    """Abstract interface for low-level memory storage engines."""

    @abstractmethod
    async def store(self, key: str, value: Any, metadata: dict[str, Any] | None = None) -> None:
        """Store an item in memory."""
        raise NotImplementedError

    @abstractmethod
    async def retrieve(self, key: str) -> Any | None:
        """Retrieve an item from memory by key."""
        raise NotImplementedError

    @abstractmethod
    async def search_similar(self, query_vector: list[float], limit: int = 5) -> list[dict[str, Any]]:
        """Perform vector similarity search over episodic memory embeddings."""
        raise NotImplementedError


class IMemoryManager(ABC):
    """Abstract interface managing working and long-term agent memory buffers."""

    @abstractmethod
    async def append_working_memory(self, item: dict[str, Any]) -> None:
        """Append an observation or action step to active working memory."""
        raise NotImplementedError

    @abstractmethod
    async def get_working_memory(self) -> list[dict[str, Any]]:
        """Retrieve current working memory contents."""
        raise NotImplementedError

    @abstractmethod
    async def consolidate_to_long_term(self, cycle_id: str) -> None:
        """Consolidate working memory of a completed cycle into long-term storage."""
        raise NotImplementedError


# ── 4. Reflection Engine Interface ───────────────────────────────────────────

class IReflectionEngine(ABC):
    """Abstract interface for self-reflection and post-execution critique."""

    @abstractmethod
    async def reflect_on_cycle(self, cycle_id: str, plan: PlanDTO, actual_results: dict[str, Any]) -> ReflectionDTO:
        """Analyze cycle execution performance and produce self-critique insights."""
        raise NotImplementedError

    @abstractmethod
    async def extract_learnings(self, reflection: ReflectionDTO) -> list[str]:
        """Extract actionable learning heuristics from a reflection object."""
        raise NotImplementedError


# ── 5. Policy Engine Interface ────────────────────────────────────────────────

class IPolicyEngine(ABC):
    """Abstract interface for enforcing safety, comfort, and operational policy rules."""

    @abstractmethod
    async def evaluate_action(self, action: ActionDecisionDTO) -> tuple[bool, list[str]]:
        """Evaluate an action against registered policy rules; returns (passed, violations)."""
        raise NotImplementedError

    @abstractmethod
    async def register_rule(self, rule: PolicyRuleDTO) -> None:
        """Register a new policy rule constraint."""
        raise NotImplementedError

    @abstractmethod
    async def get_active_rules(self) -> list[PolicyRuleDTO]:
        """Retrieve all currently active policy rules."""
        raise NotImplementedError


# ── 6. Decision Engine Interface ──────────────────────────────────────────────

class IDecisionEngine(ABC):
    """Abstract interface for selecting final action decisions from candidates."""

    @abstractmethod
    async def select_action(self, candidate_actions: list[ActionDecisionDTO], context: dict[str, Any]) -> ActionDecisionDTO:
        """Select the optimal action decision from candidate proposals."""
        raise NotImplementedError


# ── 7. Prompt Manager Interface ───────────────────────────────────────────────

class IPromptManager(ABC):
    """Abstract interface for rendering and parameterizing prompt templates."""

    @abstractmethod
    def render_prompt(self, template_name: str, parameters: dict[str, Any], version: str | None = None) -> str:
        """Render a prompt template with provided parameters."""
        raise NotImplementedError


# ── 8. Context Builder Interface ──────────────────────────────────────────────

class IContextBuilder(ABC):
    """Abstract interface for assembling cognitive context windows for LLM inference."""

    @abstractmethod
    async def build_context(self, building_id: str, agent_state: AgentStateDTO) -> dict[str, Any]:
        """Aggregate telemetry, topology, weather, tariff, and memory into a token-budgeted context dict."""
        raise NotImplementedError


# ── 9. Action Executor Interface ──────────────────────────────────────────────

class IActionExecutor(ABC):
    """Abstract interface executing validated action decisions via tool protocols."""

    @abstractmethod
    async def execute_action(self, action: ActionDecisionDTO) -> dict[str, Any]:
        """Execute a validated ActionDecisionDTO against downstream physical/virtual targets."""
        raise NotImplementedError


# ── 10. Safety Guard Interface ────────────────────────────────────────────────

class ISafetyGuard(ABC):
    """Abstract interface for deterministic pre-execution safety evaluation."""

    @abstractmethod
    async def validate_plan_safety(self, plan: PlanDTO) -> tuple[bool, list[str]]:
        """Validate an entire plan against physical safety guardrails before approval."""
        raise NotImplementedError


# ── 11. Tool Selector Interface ───────────────────────────────────────────────

class IToolSelector(ABC):
    """Abstract interface for selecting optimal tools for a plan step."""

    @abstractmethod
    def select_tools_for_goal(self, goal_description: str, available_tool_schemas: list[dict[str, Any]]) -> list[str]:
        """Select relevant tool names matching a goal description."""
        raise NotImplementedError


# ── 12. Learning Engine Interface ─────────────────────────────────────────────

class ILearningEngine(ABC):
    """Abstract interface processing experience trajectories to tune agent performance."""

    @abstractmethod
    async def process_experience(self, experience: ExperienceRecordDTO) -> None:
        """Process an experience record to update in-context parameters or reward weights."""
        raise NotImplementedError


# ── 13. Experience Store Interface ────────────────────────────────────────────

class IExperienceStore(ABC):
    """Abstract interface storing experience trajectory records."""

    @abstractmethod
    async def record_experience(self, experience: ExperienceRecordDTO) -> None:
        """Save an experience record to persistent storage."""
        raise NotImplementedError

    @abstractmethod
    async def sample_experiences(self, batch_size: int = 32) -> list[ExperienceRecordDTO]:
        """Sample a batch of experience records for offline evaluation/fine-tuning."""
        raise NotImplementedError


# ── 14. Prompt Registry Interface ──────────────────────────────────────────────

class IPromptRegistry(ABC):
    """Abstract interface registering and looking up prompt template metadata."""

    @abstractmethod
    def register_template(self, template: PromptTemplateDTO) -> None:
        """Register a prompt template schema declaration."""
        raise NotImplementedError

    @abstractmethod
    def get_template(self, name: str, version: str | None = None) -> PromptTemplateDTO:
        """Fetch prompt template metadata by name and optional version tag."""
        raise NotImplementedError


# ── 15. Prompt Loader Interface ────────────────────────────────────────────────

class IPromptLoader(ABC):
    """Abstract interface loading prompt templates from disk or remote storage."""

    @abstractmethod
    def load_templates(self, directory: Path) -> list[PromptTemplateDTO]:
        """Load all prompt template definitions from a directory."""
        raise NotImplementedError


# ── 16. Prompt Version Manager Interface ──────────────────────────────────────

class IPromptVersionManager(ABC):
    """Abstract interface managing prompt version tags and A/B test splits."""

    @abstractmethod
    def resolve_version(self, template_name: str, context: dict[str, Any]) -> str:
        """Resolve the active prompt version tag for a template name based on context/A-B rules."""
        raise NotImplementedError


__all__ = [
    "IPlanner",
    "IReasoner",
    "IMemoryStore",
    "IMemoryManager",
    "IReflectionEngine",
    "IPolicyEngine",
    "IDecisionEngine",
    "IPromptManager",
    "IContextBuilder",
    "IActionExecutor",
    "ISafetyGuard",
    "IToolSelector",
    "ILearningEngine",
    "IExperienceStore",
    "IPromptRegistry",
    "IPromptLoader",
    "IPromptVersionManager",
]
