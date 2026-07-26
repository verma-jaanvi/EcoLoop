"""Autonomous BMS Agent Implementation"""
from typing import Any
import uuid

from src.agent_framework.domain.base import BaseAgent
from src.agent_framework.domain.dtos import ActionDecisionDTO, AgentPhase, PlanDTO
from src.agent_framework.ports.interfaces import IReflectionEngine

class AutonomousBMSAgent(BaseAgent):
    """The central agent coordinating the Sense -> Model -> Plan -> Reason -> Guard -> Act cycle."""

    def __init__(self, *args, reflection_engine: IReflectionEngine, **kwargs):
        super().__init__(*args, **kwargs)
        self.reflection_engine = reflection_engine
        
    async def run_control_cycle(self, building_id: str, cycle_id: str) -> ActionDecisionDTO:
        """Execute a full closed-loop control cycle."""
        
        self._state.cycle_id = cycle_id
        
        # --- 1. Sense ---
        self._state.phase = AgentPhase.SENSE
        context = await self.context_builder.build_context(building_id, self._state)
        
        # --- 2. Model ---
        self._state.phase = AgentPhase.MODEL
        await self.memory.append_working_memory({
            "event_type": "cycle_start",
            "context_summary": context.get("telemetry", {})
        })
        
        # --- 3. Plan ---
        self._state.phase = AgentPhase.PLAN
        plan = await self.planner.create_plan(self._state.current_goal or "Optimize Building Energy", context)
        
        # --- 4. Guard (Plan-level) ---
        self._state.phase = AgentPhase.GUARD
        is_safe, plan_violations = await self.safety_guard.validate_plan_safety(plan)
        if not is_safe:
            # Replan or fail
            plan = await self.planner.replan(plan, failed_step_id="plan_validation", reason="; ".join(plan_violations))
        
        # --- 5. Reason ---
        self._state.phase = AgentPhase.REASON
        # In a full cycle, we would run loop over plan steps. Here we run one step of reasoning for scaffolding.
        trajectory = []
        reasoning_step = await self.reasoner.reason_step(trajectory, context)
        trajectory.append(reasoning_step)
        
        candidate_action = ActionDecisionDTO(
            action_id=str(uuid.uuid4()),
            action_type=reasoning_step.proposed_action,
            parameters=reasoning_step.action_input,
            confidence=reasoning_step.confidence,
            expected_reward=1.0,
            risk_score=0.1
        )
        
        # --- 6. Guard (Action-level Policy) ---
        self._state.phase = AgentPhase.GUARD
        is_valid, action_violations = await self.policy_engine.evaluate_action(candidate_action)
        if not is_valid:
            # Handle action violation (fallback action or re-reasoning)
            pass
            
        # --- 7. Act ---
        self._state.phase = AgentPhase.ACT
        # Using Decision Engine to potentially select from multiple candidate actions
        final_action = await self.decision_engine.select_action([candidate_action], context)
        
        execution_result = await self.action_executor.execute_action(final_action)
        
        # Update working memory
        await self.memory.append_working_memory({
            "event_type": "action_execution",
            "action": final_action.model_dump(),
            "result": execution_result
        })
        
        # --- 8. Reflect ---
        reflection = await self.reflection_engine.reflect_on_cycle(cycle_id, plan, execution_result)
        
        # Consolidate memory
        await self.memory.consolidate_to_long_term(cycle_id)
        
        self._state.phase = AgentPhase.IDLE
        return final_action
