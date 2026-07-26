"""Scoring Decision Engine Implementation"""
from typing import Any

from src.agent_framework.ports.interfaces import IDecisionEngine
from src.agent_framework.domain.dtos import ActionDecisionDTO

class ScoringDecisionEngine(IDecisionEngine):
    """Decision engine that selects actions by weighing confidence, expected reward, and risk."""

    async def select_action(self, candidate_actions: list[ActionDecisionDTO], context: dict[str, Any]) -> ActionDecisionDTO:
        """Select the optimal action decision from candidate proposals."""
        if not candidate_actions:
            raise ValueError("No candidate actions provided to decision engine.")
            
        if len(candidate_actions) == 1:
            return candidate_actions[0]
            
        # Example naive scoring heuristic based on confidence and expected reward
        best_action = candidate_actions[0]
        highest_score = -float('inf')
        
        for action in candidate_actions:
            # Score formula: confidence * reward - risk
            score = (action.confidence * action.expected_reward) - action.risk_score
            if score > highest_score:
                highest_score = score
                best_action = action
                
        return best_action
