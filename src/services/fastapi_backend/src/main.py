"""FastAPI application factory with full lifecycle management."""
from __future__ import annotations

import time
from contextlib import asynccontextmanager
from typing import Any, AsyncGenerator

import asyncpg
import redis.asyncio as aioredis
from fastapi import FastAPI, Request, Response
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import ORJSONResponse

from config import Settings, get_settings
from adapters.redis_telemetry_repo import RedisTelemetryRepository
from adapters.pg_audit_repo import PostgresAuditRepository
from adapters.redis_cache import RedisCacheService
from adapters.redis_event_bus import RedisEventBus
from adapters.bacnet_gateway import BACnetGateway
from infrastructure.api.v1 import (
    telemetry_router,
    commands_router,
    buildings_router,
    dashboard_router,
    simulation_router,
    agent_router,
)
from infrastructure.middleware.correlation_id import CorrelationIdMiddleware
from infrastructure.middleware.request_logging import RequestLoggingMiddleware
from infrastructure.middleware.error_handler import register_exception_handlers

from shared.utils.logger import get_logger

logger = get_logger(__name__)

# In-memory metrics counters
_start_time: float = 0.0
_request_count: int = 0
_error_count: int = 0


# Lifespan

@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    """Manage application startup and shutdown lifecycle."""
    global _start_time
    settings: Settings = get_settings()
    _start_time = time.monotonic()

    logger.info(
        "Starting %s v%s [env=%s]",
        settings.app_name,
        settings.app_version,
        settings.environment,
    )

    # Startup: create connection pools
    try:
        redis_pool: aioredis.Redis | None = aioredis.from_url(
            settings.redis_url,
            max_connections=settings.redis_max_connections,
            decode_responses=True,
        )
        await redis_pool.ping()
    except Exception as e:
        logger.warning(f"Redis connection failed: {e}")
        redis_pool = None

    try:
        db_pool: asyncpg.Pool | None = await asyncpg.create_pool(
            dsn=settings.asyncpg_dsn,
            min_size=settings.db_pool_min_size,
            max_size=settings.db_pool_max_size,
            timeout=settings.db_pool_timeout,
        )
    except Exception as e:
        logger.warning(f"Postgres connection failed: {e}")
        db_pool = None

    # Startup: wire adapters
    app.state.settings = settings
    app.state.redis_pool = redis_pool
    app.state.db_pool = db_pool
    app.state.telemetry_repo = RedisTelemetryRepository(redis_pool) if redis_pool else None
    app.state.audit_repo = PostgresAuditRepository(db_pool) if db_pool else None
    app.state.cache_service = RedisCacheService(redis_pool) if redis_pool else None
    app.state.event_bus = RedisEventBus(redis_pool) if redis_pool else None
    app.state.bacnet_gateway = BACnetGateway(
        interface=settings.bacnet_interface,
        port=settings.bacnet_port,
    )

    logger.info("All adapters initialised — service ready")

    yield  # Application runs

    # Shutdown: close pools
    logger.info("Shutting down %s …", settings.app_name)
    if redis_pool:
        await redis_pool.aclose()
    if db_pool:
        await db_pool.close()
    logger.info("Connection pools closed — goodbye")


# Application Factory

def create_app() -> FastAPI:
    """Build and return the fully configured FastAPI application."""
    settings = get_settings()

    app = FastAPI(
        title=settings.app_name,
        version=settings.app_version,
        description="Autonomous AI Building Management System",
        docs_url=settings.docs_url if settings.is_debug else None,
        redoc_url="/redoc" if settings.is_debug else None,
        openapi_url=settings.openapi_url if settings.is_debug else None,
        default_response_class=ORJSONResponse,
        lifespan=lifespan,
    )

    # Middleware stack (applied bottom -> top)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
        expose_headers=["X-Correlation-ID", "X-Request-ID"],
    )
    app.add_middleware(RequestLoggingMiddleware)
    app.add_middleware(CorrelationIdMiddleware)

    # Exception handlers
    register_exception_handlers(app)

    # Versioned API routers
    app.include_router(telemetry_router.router)
    app.include_router(commands_router.router)
    app.include_router(buildings_router.router)
    app.include_router(dashboard_router.router)
    app.include_router(simulation_router.router)
    app.include_router(agent_router.router)

    # Infrastructure endpoints

    @app.get("/health", tags=["Infrastructure"], summary="Liveness probe")
    async def health_check(request: Request) -> dict[str, Any]:
        """Shallow liveness check — returns 200 if the process is alive."""
        return {
            "status": "healthy",
            "service": settings.app_name,
            "version": settings.app_version,
            "environment": settings.environment,
        }

    @app.get("/ready", tags=["Infrastructure"], summary="Readiness probe")
    async def readiness_check(request: Request) -> Response:
        """Deep readiness check — verifies Redis and PostgreSQL connectivity."""
        checks: dict[str, str] = {}

        # Redis
        if getattr(request.app.state, "redis_pool", None):
            try:
                pong: Any = await request.app.state.redis_pool.ping()
                checks["redis"] = "ok" if pong else "degraded"
            except Exception:
                checks["redis"] = "unreachable"
        else:
            checks["redis"] = "unreachable"

        # PostgreSQL
        if getattr(request.app.state, "db_pool", None):
            try:
                async with request.app.state.db_pool.acquire() as conn:
                    await conn.fetchval("SELECT 1")
                checks["postgres"] = "ok"
            except Exception:
                checks["postgres"] = "unreachable"
        else:
            checks["postgres"] = "unreachable"

        all_ok = all(v == "ok" for v in checks.values())
        status_code = 200 if all_ok else 503
        return ORJSONResponse(
            status_code=status_code,
            content={
                "status": "ready" if all_ok else "degraded",
                "checks": checks,
            },
        )

    @app.get("/metrics", tags=["Infrastructure"], summary="Prometheus-compatible metrics")
    async def metrics_endpoint() -> dict[str, Any]:
        """Simple in-memory metrics. Replace with prometheus_client in production."""
        uptime = time.monotonic() - _start_time if _start_time else 0.0
        return {
            "uptime_seconds": round(uptime, 2),
            "total_requests": _request_count,
            "total_errors": _error_count,
            "environment": settings.environment,
        }

    # Request counter middleware (lightweight)
    @app.middleware("http")
    async def _count_requests(request: Request, call_next: Any) -> Response:
        global _request_count, _error_count
        _request_count += 1
        response: Response = await call_next(request)
        if response.status_code >= 500:
            _error_count += 1
        return response

    return app


# Module-level singleton used by Uvicorn
app: FastAPI = create_app()

__all__ = ["create_app", "app"]
