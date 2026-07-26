"""Resilience abstractions for retry logic and timeout handling."""
from __future__ import annotations

import asyncio
from typing import Awaitable, Callable, TypeVar

from domain.errors import ToolExecutionTimeoutError
from shared.utils.logger import get_logger

logger = get_logger(__name__)

T = TypeVar("T")


class ResiliencePipeline:
    """Executes async callables under timeout barriers and exponential backoff retry strategies."""

    @staticmethod
    async def execute_with_timeout_and_retry(
        func: Callable[[], Awaitable[T]],
        tool_name: str,
        timeout_seconds: float,
        max_retries: int,
        backoff_factor: float = 1.5,
    ) -> T:
        """Run func with asyncio.timeout and retry backoff on failures."""
        attempt = 0
        last_exception: Exception | None = None

        while attempt < max_retries:
            attempt += 1
            try:
                # Wrap execution in asyncio.timeout
                async with asyncio.timeout(timeout_seconds):
                    return await func()
            except TimeoutError as err:
                logger.warning("tool_timeout_attempt tool=%s attempt=%d timeout=%.1fs", tool_name, attempt, timeout_seconds)
                last_exception = ToolExecutionTimeoutError(tool_name, timeout_seconds)
            except Exception as err:
                logger.warning("tool_attempt_failed tool=%s attempt=%d error=%s", tool_name, attempt, str(err))
                last_exception = err

            if attempt < max_retries:
                delay = (backoff_factor ** (attempt - 1)) * 0.5
                await asyncio.sleep(delay)

        if isinstance(last_exception, ToolExecutionTimeoutError):
            raise last_exception
        raise RuntimeError(f"Tool '{tool_name}' failed after {max_retries} attempts: {last_exception}") from last_exception


__all__ = ["ResiliencePipeline"]
