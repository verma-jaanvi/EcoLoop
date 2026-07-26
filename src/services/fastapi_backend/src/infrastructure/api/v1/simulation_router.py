"""Simulation Router for Streamlit UI digital twin controls."""
from fastapi import APIRouter, Depends
from typing import Any

router = APIRouter(prefix="/simulation", tags=["Simulation"])

@router.get("/status")
async def get_simulation_status(building_id: str) -> dict[str, Any]:
    """Retrieve the current runtime status of the EnergyPlus digital twin."""
    return {"status": "ok", "sim_status": "running", "timestep": 15, "elapsed_time": "1h 30m"}

@router.post("/start")
async def start_simulation(building_id: str, config: dict[str, Any]) -> dict[str, Any]:
    """Start the EnergyPlus simulation with the provided configuration."""
    return {"status": "started", "config": config}

@router.post("/stop")
async def stop_simulation(building_id: str) -> dict[str, Any]:
    """Stop an active EnergyPlus simulation."""
    return {"status": "stopped"}

@router.get("/metrics/runtime")
async def get_runtime_metrics(building_id: str) -> dict[str, Any]:
    """Retrieve simulation speed, elapsed time, and error logs."""
    return {"status": "ok", "metrics": {"speed": "1.5x", "elapsed_time": "1h 30m", "errors": 0}}
