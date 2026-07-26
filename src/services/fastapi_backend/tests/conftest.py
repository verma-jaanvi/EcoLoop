"""Pytest fixtures for FastAPI Backend infrastructure integration and unit tests."""
from __future__ import annotations

from typing import AsyncGenerator
from unittest.mock import AsyncMock

import pytest
from fastapi import FastAPI
from httpx import ASGITransport, AsyncClient

from config import Settings, get_settings
from src.infrastructure.dependencies import (
    get_audit_repo,
    get_bacnet_gateway,
    get_cache_service,
    get_event_bus,
    get_telemetry_repo,
)
from src.main import create_app

from shared.ports.audit_repo import IAuditRepository
from shared.ports.cache_service import ICacheService
from shared.ports.event_bus import IEventBus
from shared.ports.telemetry_repo import ITelemetryRepository


@pytest.fixture
def settings() -> Settings:
    """Fixture providing overridden settings for test environment."""
    return Settings(
        app_name="AI-BMS Backend Test",
        environment="development",
        debug=True,
        database_url="postgresql://bms_user:testpass@localhost:5432/bms_test_db",
        redis_url="redis://localhost:6379/15",
        secret_key="test-secret-key-not-for-production",
        log_level="DEBUG",
    )


@pytest.fixture
def mock_telemetry_repo() -> AsyncMock:
    """Mock fixture for ITelemetryRepository port."""
    mock = AsyncMock(spec=ITelemetryRepository)
    mock.get_latest.return_value = None
    mock.get_history.return_value = []
    return mock


@pytest.fixture
def mock_audit_repo() -> AsyncMock:
    """Mock fixture for IAuditRepository port."""
    mock = AsyncMock(spec=IAuditRepository)
    mock.get_audit_trail.return_value = []
    return mock


@pytest.fixture
def mock_cache_service() -> AsyncMock:
    """Mock fixture for ICacheService port."""
    mock = AsyncMock(spec=ICacheService)
    mock.get.return_value = None
    return mock


@pytest.fixture
def mock_event_bus() -> AsyncMock:
    """Mock fixture for IEventBus port."""
    mock = AsyncMock(spec=IEventBus)
    mock.publish_event.return_value = "msg_12345"
    return mock


@pytest.fixture
def app(
    settings: Settings,
    mock_telemetry_repo: AsyncMock,
    mock_audit_repo: AsyncMock,
    mock_cache_service: AsyncMock,
    mock_event_bus: AsyncMock,
) -> FastAPI:
    """Fixture providing the FastAPI test app with mock DI overrides."""
    app_instance = create_app()

    # Override configuration dependency
    app_instance.dependency_overrides[get_settings] = lambda: settings

    # Override port repository dependencies
    app_instance.dependency_overrides[get_telemetry_repo] = lambda: mock_telemetry_repo
    app_instance.dependency_overrides[get_audit_repo] = lambda: mock_audit_repo
    app_instance.dependency_overrides[get_cache_service] = lambda: mock_cache_service
    app_instance.dependency_overrides[get_event_bus] = lambda: mock_event_bus

    return app_instance


@pytest.fixture
async def client(app: FastAPI) -> AsyncGenerator[AsyncClient, None]:
    """Fixture providing an async HTTP client connected via ASGITransport."""
    async with AsyncClient(
        transport=ASGITransport(app=app),
        base_url="http://testserver",
    ) as ac:
        yield ac


__all__ = [
    "settings",
    "mock_telemetry_repo",
    "mock_audit_repo",
    "mock_cache_service",
    "mock_event_bus",
    "app",
    "client",
]
