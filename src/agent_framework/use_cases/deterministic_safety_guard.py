"""Deterministic Safety Guard Implementation"""
from typing import Any

from src.agent_framework.ports.interfaces import ISafetyGuard
from src.agent_framework.domain.dtos import PlanDTO

class DeterministicSafetyGuard(ISafetyGuard):
    """Statically checks plans against hard physical limits before execution."""

    async def validate_plan_safety(self, plan: PlanDTO) -> tuple[bool, list[str]]:
        """Validate an entire plan against physical safety guardrails before approval."""
        violations = []
        
        # Example validation: Check if any step requires an unsafe tool or parameter
        for step in plan.steps:
            # Example rule: Disallow EmergencyShutdown unless specifically authorized
            if "EmergencyShutdown" in step.required_tools:
                violations.append(f"Step {step.step_id} requested EmergencyShutdown, which violates safety constraints.")
                
            # Note: More complex rules would inspect action_input for parameter boundaries
                
        is_safe = len(violations) == 0
        return is_safe, violations
