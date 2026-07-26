from __future__ import annotations

import uuid
from typing import Any
from contextvars import ContextVar

_correlation_id_var: ContextVar[str] = ContextVar("correlation_id", default="")

class CorrelationContext:
    def __init__(self, correlation_id: str | None = None) -> None:
        self.correlation_id: str = correlation_id or generate_correlation_id()
        self.token = None

    def __enter__(self) -> CorrelationContext:
        self.token = _correlation_id_var.set(self.correlation_id)
        return self

    def __exit__(self, exc_type: Any, exc_val: Any, exc_tb: Any) -> None:
        if self.token:
            _correlation_id_var.reset(self.token)

def set_correlation_id(cid: str) -> None:
    _correlation_id_var.set(cid)

def get_correlation_id() -> str:
    return _correlation_id_var.get()

def generate_correlation_id() -> str:
    return str(uuid.uuid4())
