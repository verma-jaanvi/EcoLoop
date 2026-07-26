from __future__ import annotations

from datetime import datetime, timezone

def utc_now() -> datetime:
    return datetime.now(timezone.utc)

def to_iso8601(dt: datetime) -> str:
    return dt.isoformat()

def from_iso8601(s: str) -> datetime:
    return datetime.fromisoformat(s)
