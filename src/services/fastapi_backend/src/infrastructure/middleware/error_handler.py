"""Centralised exception handlers for the FastAPI application."""
from __future__ import annotations

import traceback
from typing import Any

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from shared.domain.exceptions import (
    BMSBaseException,
    DomainException,
    InfrastructureException,
)
from shared.utils.correlation import get_correlation_id
from shared.utils.logger import get_logger
from shared.utils.time_utils import utc_now, to_iso8601

logger = get_logger(__name__)


def _error_body(
    *,
    status: int,
    error_code: str,
    message: str,
    details: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Build a uniform error response envelope."""
    body: dict[str, Any] = {
        "error": {
            "code": error_code,
            "message": message,
            "correlation_id": get_correlation_id(),
            "timestamp": to_iso8601(utc_now()),
        },
    }
    if details:
        body["error"]["details"] = details
    return body


# Handler: Domain exceptions (client errors)

async def _handle_domain_exception(
    request: Request,
    exc: DomainException,
) -> JSONResponse:
    logger.warning(
        "domain_error code=%s message=%s path=%s",
        exc.error_code,
        exc.message,
        request.url.path,
    )
    return JSONResponse(
        status_code=422,
        content=_error_body(
            status=422,
            error_code=exc.error_code,
            message=exc.message,
            details=exc.details,
        ),
    )


# Handler: Infrastructure exceptions (service errors)

async def _handle_infrastructure_exception(
    request: Request,
    exc: InfrastructureException,
) -> JSONResponse:
    logger.error(
        "infra_error code=%s message=%s path=%s",
        exc.error_code,
        exc.message,
        request.url.path,
    )
    response = JSONResponse(
        status_code=503,
        content=_error_body(
            status=503,
            error_code=exc.error_code,
            message=exc.message,
        ),
    )
    response.headers["Retry-After"] = "30"
    return response


# Handler: Base BMS exceptions (catch-all for hierarchy)

async def _handle_bms_base_exception(
    request: Request,
    exc: BMSBaseException,
) -> JSONResponse:
    logger.error(
        "bms_error code=%s message=%s path=%s",
        exc.error_code,
        exc.message,
        request.url.path,
    )
    return JSONResponse(
        status_code=500,
        content=_error_body(
            status=500,
            error_code=exc.error_code,
            message=exc.message,
        ),
    )


# Handler: Pydantic / FastAPI validation errors

async def _handle_validation_error(
    request: Request,
    exc: RequestValidationError,
) -> JSONResponse:
    field_errors: list[dict[str, Any]] = []
    for err in exc.errors():
        field_errors.append({
            "field": " → ".join(str(loc) for loc in err.get("loc", [])),
            "message": err.get("msg", ""),
            "type": err.get("type", ""),
        })
    logger.warning(
        "validation_error path=%s errors=%d",
        request.url.path,
        len(field_errors),
    )
    return JSONResponse(
        status_code=422,
        content=_error_body(
            status=422,
            error_code="VALIDATION_ERROR",
            message="Request validation failed",
            details={"fields": field_errors},
        ),
    )


# Handler: Unhandled exceptions (500, hide internals in prod)

async def _handle_unexpected_error(
    request: Request,
    exc: Exception,
) -> JSONResponse:
    logger.critical(
        "unhandled_exception path=%s type=%s message=%s\n%s",
        request.url.path,
        type(exc).__name__,
        str(exc),
        traceback.format_exc(),
    )
    # In production, never leak internal details
    from config import get_settings
    settings = get_settings()
    message = (
        str(exc)
        if not settings.is_production
        else "An unexpected internal error occurred"
    )
    return JSONResponse(
        status_code=500,
        content=_error_body(
            status=500,
            error_code="INTERNAL_ERROR",
            message=message,
        ),
    )


# Registration

def register_exception_handlers(app: FastAPI) -> None:
    """Register all custom exception handlers on the FastAPI application."""
    app.add_exception_handler(DomainException, _handle_domain_exception)  # type: ignore[arg-type]
    app.add_exception_handler(InfrastructureException, _handle_infrastructure_exception)  # type: ignore[arg-type]
    app.add_exception_handler(BMSBaseException, _handle_bms_base_exception)  # type: ignore[arg-type]
    app.add_exception_handler(RequestValidationError, _handle_validation_error)  # type: ignore[arg-type]
    app.add_exception_handler(Exception, _handle_unexpected_error)  # type: ignore[arg-type]


__all__ = ["register_exception_handlers"]
