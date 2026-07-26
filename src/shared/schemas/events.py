from __future__ import annotations

from datetime import datetime
from typing import Any
from pydantic import BaseModel

class EventEnvelope(BaseModel):
    event_id: str
    event_type: str
    timestamp: datetime
    source: str
    payload: dict[str, Any]
