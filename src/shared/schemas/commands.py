from __future__ import annotations

from pydantic import BaseModel

class ControlCommandSchema(BaseModel):
    target_device_id: str
    parameter: str
    current_value: float
    target_value: float
    reasoning: str
    origin: str

class ActuationPlanSchema(BaseModel):
    plan_id: str
    cycle_id: str
    commands: list[ControlCommandSchema]
    predicted_energy_savings_kwh: float
    comfort_risk_score: float
    llm_reasoning_summary: str

class SafetyEvaluationResult(BaseModel):
    plan_id: str
    overall_risk_score: float
    ashrae_passed: bool
    equipment_limits_passed: bool
    ramp_rate_passed: bool
    cosim_dry_run_passed: bool
    violations: list[str]
    verdict: str
