"""Caching layer for MCP Tool outputs."""
from __future__ import annotations

import hashlib
import json
from typing import Any

from pydantic import BaseModel

from shared.utils.logger import get_logger

logger = get_logger(__name__)


class ToolCacheManager:
    """In-memory or Redis-backed cache manager for deterministic MCP tools."""

    def __init__(self) -> None:
        self._memory_cache: dict[str, tuple[float, str]] = {}

    def _compute_key(self, tool_name: str, input_data: BaseModel) -> str:
        raw_json = input_data.model_dump_json()
        digest = hashlib.sha256(raw_json.encode("utf-8")).hexdigest()[:16]
        return f"mcp:cache:{tool_name}:{digest}"

    async def get(self, tool_name: str, input_data: BaseModel, output_model: type[BaseModel]) -> BaseModel | None:
        """Fetch cached output if present and not expired."""
        import time
        key = self._compute_key(tool_name, input_data)
        item = self._memory_cache.get(key)
        if not item:
            return None

        expiry, json_str = item
        if time.time() > expiry:
            del self._memory_cache[key]
            return None

        logger.debug("mcp_cache_hit tool=%s key=%s", tool_name, key)
        return output_model.model_validate_json(json_str)

    async def set(self, tool_name: str, input_data: BaseModel, output_data: BaseModel, ttl_seconds: int) -> None:
        """Store tool output in cache with TTL."""
        import time
        key = self._compute_key(tool_name, input_data)
        expiry = time.time() + ttl_seconds
        self._memory_cache[key] = (expiry, output_data.model_dump_json())
        logger.debug("mcp_cache_set tool=%s key=%s ttl=%d", tool_name, key, ttl_seconds)


__all__ = ["ToolCacheManager"]
