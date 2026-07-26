from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from typing import NewType

BuildingId = NewType("BuildingId", str)
ZoneId = NewType("ZoneId", str)
DeviceId = NewType("DeviceId", str)
CommandId = NewType("CommandId", str)
CycleId = NewType("CycleId", str)
PlanId = NewType("PlanId", str)
ModelId = NewType("ModelId", str)

@dataclass(frozen=True, slots=True)
class ThermalState:
    drybulb_temp_c: float
    relative_humidity_pct: float
    co2_ppm: float
    timestamp: datetime

@dataclass(frozen=True, slots=True)
class ComfortEnvelope:
    min_temp_c: float
    max_temp_c: float
    max_humidity_pct: float
    max_co2_ppm: float

    def is_violated_by(self, thermal_state: ThermalState) -> bool:
        raise NotImplementedError

@dataclass(frozen=True, slots=True)
class Building:
    id: BuildingId
    name: str
    location: tuple[float, float]
    climate_zone: str
    created_at: datetime

@dataclass(frozen=True, slots=True)
class Zone:
    id: ZoneId
    building_id: BuildingId
    name: str
    zone_type: str
    area_sqm: float
    comfort_envelope: ComfortEnvelope

@dataclass(frozen=True, slots=True)
class SensorDevice:
    id: DeviceId
    zone_id: ZoneId
    sensor_type: str
    protocol_address: str
    is_healthy: bool

@dataclass(frozen=True, slots=True)
class OperatingLimits:
    min_value: float
    max_value: float
    max_delta_per_cycle: float
    unit: str

    def is_within_bounds(self, value: float) -> bool:
        raise NotImplementedError

@dataclass(frozen=True, slots=True)
class Actuator:
    id: DeviceId
    zone_id: ZoneId
    actuator_type: str
    protocol_address: str
    operating_limits: OperatingLimits
