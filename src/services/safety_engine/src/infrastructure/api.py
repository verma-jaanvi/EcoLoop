from __future__ import annotations

from typing import Any
from fastapi import FastAPI

app = FastAPI(title='AI-BMS Safety Engine')

@app.post('/evaluate')
async def evaluate_plan(plan: Any) -> Any:
    pass

@app.post('/fallback/{zone_id}')
async def activate_fallback(zone_id: str, setpoint: float, current_temp: float) -> Any:
    pass

@app.get('/health')
async def health_check() -> dict[str, str]:
    pass
