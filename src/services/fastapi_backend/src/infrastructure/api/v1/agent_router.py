"""Agent Router for Streamlit UI agent observability."""
from fastapi import APIRouter, Depends
from typing import Any

router = APIRouter(prefix="/agent", tags=["Agent"])

@router.get("/activity/logs")
async def get_agent_activity_logs(agent_id: str, limit: int = 50) -> dict[str, Any]:
    """Retrieve the most recent thought processes and reflections of the agent."""
    return {"status": "ok", "logs": [{"timestamp": "10:00", "action": "adjusted setpoint", "reason": "high PMV"}]}

@router.get("/activity/timeline")
async def get_decision_timeline(agent_id: str, timeframe: str = "24h") -> dict[str, Any]:
    """Retrieve a chronological timeline of actions taken by the agent."""
    return {"status": "ok", "timeline": [{"time": "09:00", "event": "started cooling"}]}

@router.get("/policies/active")
async def get_active_policies() -> dict[str, Any]:
    """Retrieve the currently active safety and comfort rules."""
    return {"status": "ok", "policies": [{"name": "eco-mode", "active": True}]}
