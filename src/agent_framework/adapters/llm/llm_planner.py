"""LLM Planner Implementation"""
import json
from typing import Any

from src.agent_framework.domain.base import BasePlanner
from src.agent_framework.domain.dtos import PlanDTO, PlanStepDTO
from src.agent_framework.adapters.llm.llm_client import LLMClient

class LLMPlanner(BasePlanner):
    """Planner implementation using an LLM to decompose goals."""

    def __init__(self, llm_client: LLMClient, max_steps: int = 5):
        super().__init__(max_steps=max_steps)
        self.llm = llm_client

    async def create_plan(self, goal: str, context: dict[str, Any]) -> PlanDTO:
        """Decompose a high-level building optimization goal into an actionable PlanDTO."""
        prompt = f"Goal: {goal}\nContext: {json.dumps(context)}\nCreate a step-by-step plan."
        
        # In a real system, we parse LLM JSON output into the DTO
        response_text = await self.llm.generate_completion(prompt, schema=PlanDTO)
        
        # Mocking the parsed plan
        return PlanDTO(
            plan_id="plan_123",
            goal=goal,
            steps=[
                PlanStepDTO(
                    step_id="step_1",
                    description="Analyze telemetry data",
                    required_tools=["ReadSensors"],
                    dependencies=[]
                )
            ],
            estimated_duration=300,
            confidence_score=0.85
        )

    async def evaluate_plan(self, plan: PlanDTO) -> float:
        """Evaluate predicted effectiveness and risk score of a proposed plan."""
        # Simple heuristic or an LLM call
        return plan.confidence_score

    async def replan(self, plan: PlanDTO, failed_step_id: str, reason: str) -> PlanDTO:
        """Dynamically adjust a plan following a step failure or constraint violation."""
        prompt = f"Plan failed at step {failed_step_id}. Reason: {reason}. Adjust plan: {plan.model_dump_json()}"
        
        await self.llm.generate_completion(prompt, schema=PlanDTO)
        
        # Mocking an adjusted plan
        plan.steps.append(
            PlanStepDTO(
                step_id="step_recovery",
                description="Recover from failure",
                required_tools=[],
                dependencies=[failed_step_id]
            )
        )
        plan.confidence_score -= 0.1
        return plan
