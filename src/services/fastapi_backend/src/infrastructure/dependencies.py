"""FastAPI Dependency Injection container."""
from __future__ import annotations

import asyncpg
import redis.asyncio as aioredis
from fastapi import Depends, Request

from config import Settings, get_settings
from ports.bacnet_gateway import IBACnetGateway
from domain.telemetry_validator import TelemetryValidator
from use_cases.ingest_telemetry import IngestTelemetryUseCase
from use_cases.dispatch_command import DispatchCommandUseCase
from use_cases.handle_override import HandleOverrideUseCase

from shared.ports.telemetry_repo import ITelemetryRepository
from shared.ports.audit_repo import IAuditRepository
from shared.ports.cache_service import ICacheService
from shared.ports.event_bus import IEventBus


# Core Infrastructure Providers

def get_redis_pool(request: Request) -> aioredis.Redis:
    """Retrieve the Redis client pool from application state."""
    return request.app.state.redis_pool


def get_db_pool(request: Request) -> asyncpg.Pool:
    """Retrieve the TimescaleDB / asyncpg connection pool from application state."""
    return request.app.state.db_pool


# Port Interface Providers

def get_telemetry_repo(request: Request) -> ITelemetryRepository:
    """Retrieve the ITelemetryRepository instance from application state."""
    return request.app.state.telemetry_repo


def get_audit_repo(request: Request) -> IAuditRepository:
    """Retrieve the IAuditRepository instance from application state."""
    return request.app.state.audit_repo


def get_cache_service(request: Request) -> ICacheService:
    """Retrieve the ICacheService instance from application state."""
    return request.app.state.cache_service


def get_event_bus(request: Request) -> IEventBus:
    """Retrieve the IEventBus instance from application state."""
    return request.app.state.event_bus


def get_bacnet_gateway(request: Request) -> IBACnetGateway:
    """Retrieve the IBACnetGateway instance from application state."""
    return request.app.state.bacnet_gateway


# Domain & Use Case Providers

def get_telemetry_validator() -> TelemetryValidator:
    """Provide a singleton instance of TelemetryValidator."""
    return TelemetryValidator()


def get_ingest_telemetry_use_case(
    telemetry_repo: ITelemetryRepository = Depends(get_telemetry_repo),
    event_bus: IEventBus = Depends(get_event_bus),
    cache_service: ICacheService = Depends(get_cache_service),
    validator: TelemetryValidator = Depends(get_telemetry_validator),
) -> IngestTelemetryUseCase:
    """Construct and provide IngestTelemetryUseCase with injected dependencies."""
    return IngestTelemetryUseCase(
        telemetry_repo=telemetry_repo,
        event_bus=event_bus,
        cache=cache_service,
        validator=validator,
    )


def get_dispatch_command_use_case(
    audit_repo: IAuditRepository = Depends(get_audit_repo),
    event_bus: IEventBus = Depends(get_event_bus),
    bacnet_gateway: IBACnetGateway = Depends(get_bacnet_gateway),
) -> DispatchCommandUseCase:
    """Construct and provide DispatchCommandUseCase with injected dependencies."""
    return DispatchCommandUseCase(
        audit_repo=audit_repo,
        event_bus=event_bus,
        bacnet_gateway=bacnet_gateway,
    )


def get_handle_override_use_case(
    audit_repo: IAuditRepository = Depends(get_audit_repo),
    event_bus: IEventBus = Depends(get_event_bus),
) -> HandleOverrideUseCase:
    """Construct and provide HandleOverrideUseCase with injected dependencies."""
    return HandleOverrideUseCase(
        audit_repo=audit_repo,
        event_bus=event_bus,
    )


__all__ = [
    "get_settings",
    "get_redis_pool",
    "get_db_pool",
    "get_telemetry_repo",
    "get_audit_repo",
    "get_cache_service",
    "get_event_bus",
    "get_bacnet_gateway",
    "get_telemetry_validator",
    "get_ingest_telemetry_use_case",
    "get_dispatch_command_use_case",
    "get_handle_override_use_case",
]
