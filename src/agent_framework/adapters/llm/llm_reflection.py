"""LLM Reflection Engine Implementation"""
import json
from typing import Any

from src.agent_framework.ports.interfaces import IReflectionEngine
from src.agent_framework.domain.dtos import ReflectionDTO, PlanDTO
from src.agent_framework.adapters.llm.llm_client import LLMClient

class LLMReflectionEngine(IReflectionEngine):
    """Reflection engine for analyzing agent cycles and extracting heuristics."""

    def __init__(self, llm_client: LLMClient):
        self.llm = llm_client

    async def reflect_on_cycle(self, cycle_id: str, plan: PlanDTO, actual_results: dict[str, Any]) -> ReflectionDTO:
        """Analyze cycle execution performance and produce self-critique insights."""
        
        prompt = (
            f"Cycle ID: {cycle_id}\n"
            f"Plan: {plan.model_dump_json()}\n"
            f"Results: {json.dumps(actual_results)}\n"
            "Critique the performance and identify mistakes or successes."
        )
        
        await self.llm.generate_completion(prompt, schema=ReflectionDTO)
        
        # Mocking the output
        success = actual_results.get("status") == "success"
        
        return ReflectionDTO(
            cycle_id=cycle_id,
            success=success,
            critique="The agent successfully executed the plan." if success else "The agent failed to adjust the HVAC correctly.",
            identified_mistakes=[] if success else ["Did not check the weather forecast before setting HVAC."],
            extracted_heuristics=["Always verify forecast before cooling adjustments."]
        )

    async def extract_learnings(self, reflection: ReflectionDTO) -> list[str]:
        """Extract actionable learning heuristics from a reflection object."""
        return reflection.extracted_heuristics
