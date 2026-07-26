"""Correlation-ID middleware for distributed request tracing."""
from __future__ import annotations

import uuid
from typing import Callable, Awaitable

from fastapi import Request, Response
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.types import ASGIApp

from shared.utils.correlation import set_correlation_id, generate_correlation_id
from shared.utils.logger import get_logger

logger = get_logger(__name__)

_HEADER_CORRELATION = "X-Correlation-ID"
_HEADER_REQUEST = "X-Request-ID"


class CorrelationIdMiddleware(BaseHTTPMiddleware):
    """Inject or extract a correlation ID for every HTTP request."""

    def __init__(self, app: ASGIApp) -> None:
        super().__init__(app)

    async def dispatch(
        self,
        request: Request,
        call_next: Callable[[Request], Awaitable[Response]],
    ) -> Response:
        # Extract from incoming header or generate a fresh one
        correlation_id: str = request.headers.get(
            _HEADER_CORRELATION,
            generate_correlation_id(),
        )

        # Push into the contextvars-backed context so loggers pick it up
        set_correlation_id(correlation_id)

        logger.debug(
            "req_start method=%s path=%s correlation_id=%s",
            request.method,
            request.url.path,
            correlation_id,
        )

        response: Response = await call_next(request)

        # Mirror the correlation ID back on the response
        response.headers[_HEADER_CORRELATION] = correlation_id
        response.headers[_HEADER_REQUEST] = correlation_id

        return response


__all__ = ["CorrelationIdMiddleware"]
