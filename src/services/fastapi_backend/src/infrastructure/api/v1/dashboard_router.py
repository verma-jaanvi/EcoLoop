"""Dashboard Router for Streamlit UI data aggregation."""
from fastapi import APIRouter, Depends
from typing import Any

router = APIRouter(prefix="/dashboard", tags=["Dashboard"])

@router.get("/metrics/live")
async def get_live_metrics(building_id: str) -> dict[str, Any]:
    """Retrieve aggregate live metrics (temp, power, cost) for the dashboard."""
    return {
        "status": "ok",
        "metrics": {
            "indoor_temp": 23.4,
            "power_kw": 145.2,
            "cost_today": 312.50,
            "pmv_score": 0.3
        }
    }

@router.get("/energy/summary")
async def get_energy_summary(building_id: str, timeframe: str = "24h") -> dict[str, Any]:
    """Retrieve energy usage timeseries and summary statistics."""
    return {"status": "ok", "data": [{"time": "10:00", "usage": 150}]}

@router.get("/comfort/summary")
async def get_comfort_summary(building_id: str, timeframe: str = "24h") -> dict[str, Any]:
    """Retrieve PMV and temperature timeseries."""
    return {"status": "ok", "data": [{"time": "10:00", "pmv": 0.3}]}

@router.get("/weather/current")
async def get_current_weather(building_id: str) -> dict[str, Any]:
    """Retrieve current weather conditions and short-term forecast."""
    return {"status": "ok", "weather": {"temp": 28.5, "condition": "Sunny"}}
