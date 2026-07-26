"""Request logging middleware — structured access logs per request."""
from __future__ import annotations

import time
from typing import Callable, Awaitable

from fastapi import Request, Response
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.types import ASGIApp

from shared.utils.logger import get_logger

logger = get_logger(__name__)

_SKIP_PATHS: frozenset[str] = frozenset({"/health", "/ready", "/metrics"})


class RequestLoggingMiddleware(BaseHTTPMiddleware):
    """Log every HTTP request with method, path, status, and duration."""

    def __init__(self, app: ASGIApp, *, skip_paths: frozenset[str] | None = None) -> None:
        super().__init__(app)
        self._skip: frozenset[str] = skip_paths or _SKIP_PATHS

    async def dispatch(
        self,
        request: Request,
        call_next: Callable[[Request], Awaitable[Response]],
    ) -> Response:
        path: str = request.url.path

        if path in self._skip:
            return await call_next(request)

        start: float = time.perf_counter()
        response: Response = await call_next(request)
        duration_ms: float = (time.perf_counter() - start) * 1_000

        status: int = response.status_code
        log_data: str = (
            "method=%s path=%s status=%d duration_ms=%.2f query=%s"
        )
        log_args = (
            request.method,
            path,
            status,
            duration_ms,
            str(request.query_params) if request.query_params else "",
        )

        if status < 400:
            logger.info(log_data, *log_args)
        elif status < 500:
            logger.warning(log_data, *log_args)
        else:
            logger.error(log_data, *log_args)

        response.headers["X-Response-Time-Ms"] = f"{duration_ms:.2f}"
        return response


__all__ = ["RequestLoggingMiddleware"]
