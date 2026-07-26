from __future__ import annotations

from datetime import datetime
from pydantic import BaseModel, ConfigDict

class TelemetryReading(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    zone_id: str
    readings: dict[str, float]
    timestamp: datetime
    sensor_health: str = "HEALTHY"

class TelemetryBatch(BaseModel):
    building_id: str
    readings: list[TelemetryReading]
