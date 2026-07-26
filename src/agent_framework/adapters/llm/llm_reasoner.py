"""LLM Reasoner Implementation"""
import json
from typing import Any

from src.agent_framework.domain.base import BaseReasoner
from src.agent_framework.domain.dtos import ReasoningStepDTO
from src.agent_framework.adapters.llm.llm_client import LLMClient

class LLMReasoner(BaseReasoner):
    """Reasoner implementation for chain-of-thought using an LLM."""

    def __init__(self, llm_client: LLMClient, max_depth: int = 10):
        super().__init__(max_depth=max_depth)
        self.llm = llm_client

    async def reason_step(self, trajectory: list[ReasoningStepDTO], context: dict[str, Any]) -> ReasoningStepDTO:
        """Perform a single step of chain-of-thought reasoning to produce the next action."""
        
        prompt = (
            f"Context: {json.dumps(context)}\n"
            f"Trajectory: {[t.model_dump() for t in trajectory]}\n"
            "Produce the next reasoning step and propose an action."
        )
        
        # In a real system, the LLM generates the step.
        await self.llm.generate_completion(prompt, schema=ReasoningStepDTO)
        
        # Mocking the output
        return ReasoningStepDTO(
            step_id=f"r_step_{len(trajectory)+1}",
            thought="I need to check the HVAC setpoints given the high indoor temperature.",
            proposed_action="ReadSensors",
            action_input={"sensor_type": "temperature"},
            confidence=0.9
        )

    async def synthesize_summary(self, trajectory: list[ReasoningStepDTO]) -> str:
        """Synthesize a human-readable summary from a chain-of-thought trajectory."""
        prompt = (
            f"Trajectory: {[t.thought for t in trajectory]}\n"
            "Provide a brief 2-sentence summary of this reasoning trajectory."
        )
        
        # Simulating completion
        await self.llm.generate_completion(prompt)
        
        return f"Synthesized summary for {len(trajectory)} reasoning steps."
