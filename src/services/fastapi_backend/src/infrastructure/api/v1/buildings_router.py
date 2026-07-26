"""FastAPI Router for Building Topology and Zone Metadata APIs."""
from __future__ import annotations

from datetime import datetime

from fastapi import APIRouter, Depends, status
from pydantic import BaseModel, Field

from infrastructure.middleware.auth import UserPayload, get_current_user
from shared.domain.exceptions import DomainException
from shared.utils.logger import get_logger

logger = get_logger(__name__)

router = APIRouter(prefix="/api/v1/buildings", tags=["Building Topology"])


class BuildingResponse(BaseModel):
    """Building metadata response payload."""
    id: str
    name: str
    location_lat: float
    location_lon: float
    climate_zone: str
    zone_count: int
    created_at: str


class ZoneResponse(BaseModel):
    """Zone metadata response payload."""
    id: str
    building_id: str
    name: str
    zone_type: str
    area_sqm: float
    min_temp_c: float = 21.0
    max_temp_c: float = 25.0
    max_co2_ppm: float = 1000.0


class DeviceResponse(BaseModel):
    """Device metadata response payload."""
    id: str
    zone_id: str
    device_type: str
    protocol_address: str
    health: str = "HEALTHY"


# Static topology stubs for infrastructure validation — replaced by DB query in production
_MOCK_BUILDINGS: dict[str, BuildingResponse] = {
    "bldg_001": BuildingResponse(
        id="bldg_001",
        name="Honeywell HQ Tower",
        location_lat=12.9716,
        location_lon=77.5946,
        climate_zone="4A - Mixed Humid",
        zone_count=4,
        created_at="2026-01-01T00:00:00Z",
    )
}

_MOCK_ZONES: dict[str, list[ZoneResponse]] = {
    "bldg_001": [
        ZoneResponse(id="zone_north_1", building_id="bldg_001", name="Floor 1 North Open Office", zone_type="OFFICE", area_sqm=450.0),
        ZoneResponse(id="zone_south_1", building_id="bldg_001", name="Floor 1 South Conference", zone_type="CONFERENCE", area_sqm=120.0),
        ZoneResponse(id="zone_server_1", building_id="bldg_001", name="Floor 1 Server Room", zone_type="DATA_CENTER", area_sqm=80.0, min_temp_c=18.0, max_temp_c=22.0),
    ]
}


@router.get(
    "/",
    response_model=list[BuildingResponse],
    summary="List all managed building facilities",
)
async def list_buildings(
    current_user: UserPayload = Depends(get_current_user),
) -> list[BuildingResponse]:
    """Retrieve metadata for all configured buildings."""
    return list(_MOCK_BUILDINGS.values())


@router.get(
    "/{building_id}",
    response_model=BuildingResponse,
    summary="Get building details by ID",
)
async def get_building(
    building_id: str,
    current_user: UserPayload = Depends(get_current_user),
) -> BuildingResponse:
    """Retrieve metadata for a specific building facility."""
    bldg = _MOCK_BUILDINGS.get(building_id)
    if not bldg:
        raise DomainException(
            message=f"Building '{building_id}' not found",
            error_code="BUILDING_NOT_FOUND",
        )
    return bldg


@router.get(
    "/{building_id}/zones",
    response_model=list[ZoneResponse],
    summary="List zones within a building",
)
async def list_building_zones(
    building_id: str,
    current_user: UserPayload = Depends(get_current_user),
) -> list[ZoneResponse]:
    """Retrieve all zone topologies belonging to a building."""
    zones = _MOCK_ZONES.get(building_id)
    if zones is None:
        raise DomainException(
            message=f"Building '{building_id}' not found",
            error_code="BUILDING_NOT_FOUND",
        )
    return zones


__all__ = ["router"]
