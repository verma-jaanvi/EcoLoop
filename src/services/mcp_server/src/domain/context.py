"""ToolContext holding execution state, security claims, and service clients for tool runs."""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any

from shared.utils.correlation import generate_correlation_id


@dataclass(frozen=True, slots=True)
class ToolContext:
    """Execution context injected into every MCP tool during execution pipeline."""

    correlation_id: str = field(default_factory=generate_correlation_id)
    operator_role: str = "OPERATOR"
    session_id: str | None = None
    user_id: str = "system"
    timestamp: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    metadata: dict[str, Any] = field(default_factory=dict)

    def with_metadata(self, key: str, value: Any) -> ToolContext:
        """Return a new ToolContext with an updated metadata entry."""
        new_meta = dict(self.metadata)
        new_meta[key] = value
        return ToolContext(
            correlation_id=self.correlation_id,
            operator_role=self.operator_role,
            session_id=self.session_id,
            user_id=self.user_id,
            timestamp=self.timestamp,
            metadata=new_meta,
        )


__all__ = ["ToolContext"]
