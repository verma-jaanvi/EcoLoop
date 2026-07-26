"""Rule Policy Engine Implementation"""
from typing import Any

from src.agent_framework.ports.interfaces import IPolicyEngine
from src.agent_framework.domain.dtos import ActionDecisionDTO, PolicyRuleDTO
from src.agent_framework.domain.base import BasePolicyRule

class RulePolicyEngine(IPolicyEngine):
    """Enforces safety, comfort, and operational policy rules via registered deterministic rules."""

    def __init__(self):
        self._rules: list[BasePolicyRule] = []
        self._dtos: list[PolicyRuleDTO] = []

    async def evaluate_action(self, action: ActionDecisionDTO) -> tuple[bool, list[str]]:
        """Evaluate an action against registered policy rules; returns (passed, violations)."""
        violations = []
        passed = True
        
        for rule in self._rules:
            is_valid, reason = rule.check(action)
            if not is_valid:
                passed = False
                if reason:
                    violations.append(reason)
                    
        return passed, violations

    async def register_rule(self, rule: PolicyRuleDTO) -> None:
        """Register a new policy rule constraint."""
        self._dtos.append(rule)
        # Note: In a full implementation, we'd dynamically map DTOs to BasePolicyRule classes.
        # This is scaffolded.

    async def get_active_rules(self) -> list[PolicyRuleDTO]:
        """Retrieve all currently active policy rules."""
        return self._dtos.copy()
