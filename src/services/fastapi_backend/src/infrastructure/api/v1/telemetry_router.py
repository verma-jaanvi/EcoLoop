"""FastAPI Router for Telemetry Ingestion and Query APIs."""
from __future__ import annotations

from datetime import datetime
from typing import Any

from fastapi import APIRouter, Depends, Query, status
from pydantic import BaseModel, Field

from infrastructure.dependencies import (
    get_ingest_telemetry_use_case,
    get_telemetry_repo,
)
from infrastructure.middleware.auth import UserPayload, get_current_user
from use_cases.ingest_telemetry import IngestTelemetryUseCase

from shared.ports.telemetry_repo import ITelemetryRepository
from shared.schemas.telemetry import TelemetryBatch, TelemetryReading
from shared.utils.correlation import get_correlation_id
from shared.utils.logger import get_logger

logger = get_logger(__name__)

router = APIRouter(prefix="/api/v1/telemetry", tags=["Telemetry Ingestion"])


class IngestResponse(BaseModel):
    """Response returned upon successful telemetry acceptance."""
    status: str = "accepted"
    zone_id: str
    correlation_id: str
    timestamp: datetime


class BatchIngestResponse(BaseModel):
    """Response returned upon successful batch telemetry acceptance."""
    status: str = "accepted"
    building_id: str
    count: int
    correlation_id: str


@router.post(
    "/",
    status_code=status.HTTP_202_ACCEPTED,
    response_model=IngestResponse,
    summary="Ingest single zone telemetry reading",
    description="Validates physically possible thermal bounds, caches hot state, pushes to Redis Stream, and persists.",
)
async def ingest_telemetry(
    reading: TelemetryReading,
    use_case: IngestTelemetryUseCase = Depends(get_ingest_telemetry_use_case),
    current_user: UserPayload = Depends(get_current_user),
) -> IngestResponse:
    """Ingest and process a single zone telemetry payload."""
    logger.info("telemetry_ingest_request zone=%s sub=%s", reading.zone_id, current_user.sub)
    await use_case.execute(reading)
    return IngestResponse(
        status="accepted",
        zone_id=reading.zone_id,
        correlation_id=get_correlation_id(),
        timestamp=reading.timestamp,
    )


@router.post(
    "/batch",
    status_code=status.HTTP_202_ACCEPTED,
    response_model=BatchIngestResponse,
    summary="Ingest batch of building telemetry readings",
)
async def ingest_telemetry_batch(
    batch: TelemetryBatch,
    use_case: IngestTelemetryUseCase = Depends(get_ingest_telemetry_use_case),
    current_user: UserPayload = Depends(get_current_user),
) -> BatchIngestResponse:
    """Ingest a batch of telemetry readings for a building."""
    logger.info("telemetry_batch_ingest_request building=%s count=%d", batch.building_id, len(batch.readings))
    for reading in batch.readings:
        await use_case.execute(reading)
    return BatchIngestResponse(
        status="accepted",
        building_id=batch.building_id,
        count=len(batch.readings),
        correlation_id=get_correlation_id(),
    )


@router.get(
    "/{zone_id}/latest",
    response_model=TelemetryReading,
    summary="Fetch latest cached telemetry reading for a zone",
)
async def get_latest_telemetry(
    zone_id: str,
    repo: ITelemetryRepository = Depends(get_telemetry_repo),
    current_user: UserPayload = Depends(get_current_user),
) -> Any:
    """Query hot Redis key-value cache for the most recent reading."""
    reading = await repo.get_latest(zone_id)
    if not reading:
        from shared.domain.exceptions import DomainException
        raise DomainException(
            message=f"No telemetry found for zone '{zone_id}'",
            error_code="ZONE_NOT_FOUND",
        )
    return reading


@router.get(
    "/{zone_id}/history",
    response_model=list[TelemetryReading],
    summary="Fetch historical telemetry range for a zone",
)
async def get_telemetry_history(
    zone_id: str,
    start: datetime = Query(..., description="Range start ISO-8601 timestamp"),
    end: datetime = Query(..., description="Range end ISO-8601 timestamp"),
    repo: ITelemetryRepository = Depends(get_telemetry_repo),
    current_user: UserPayload = Depends(get_current_user),
) -> Any:
    """Query stream history for telemetry readings between start and end."""
    return await repo.get_history(zone_id, start, end)


__all__ = ["router"]
