"""Telemetry Validator — validates physically possible physical bounds for telemetry values."""
from __future__ import annotations

from typing import ClassVar

from shared.domain.exceptions import SensorFaultError
from shared.schemas.telemetry import TelemetryBatch, TelemetryReading
from shared.utils.logger import get_logger

logger = get_logger(__name__)


class TelemetryValidator:
    """Validates telemetry readings against physical impossibility boundaries."""

    # Physical min/max bounds per reading key
    PHYSICAL_BOUNDS: ClassVar[dict[str, tuple[float, float]]] = {
        "drybulb_temp_c": (-50.0, 80.0),
        "temperature": (-50.0, 80.0),
        "relative_humidity_pct": (0.0, 100.0),
        "humidity": (0.0, 100.0),
        "co2_ppm": (0.0, 10000.0),
        "co2": (0.0, 10000.0),
        "power_kw": (0.0, 50000.0),
        "supply_air_temp_c": (-20.0, 60.0),
        "vav_damper_position_pct": (0.0, 100.0),
    }

    def validate(self, reading: TelemetryReading) -> TelemetryReading:
        """Validate that a single TelemetryReading contains physically realistic values.

        Raises SensorFaultError if any parameter is outside plausible bounds.
        """
        for key, value in reading.readings.items():
            bounds = self.PHYSICAL_BOUNDS.get(key)
            if bounds:
                min_val, max_val = bounds
                if not (min_val <= value <= max_val):
                    logger.warning(
                        "sensor_out_of_bounds zone=%s key=%s value=%.2f bounds=(%.1f, %.1f)",
                        reading.zone_id,
                        key,
                        value,
                        min_val,
                        max_val,
                    )
                    raise SensorFaultError(
                        message=f"Sensor reading '{key}' value {value} out of physical bounds [{min_val}, {max_val}] for zone '{reading.zone_id}'",
                        error_code="PHYSICAL_BOUNDS_VIOLATION",
                        details={
                            "zone_id": reading.zone_id,
                            "parameter": key,
                            "value": value,
                            "min_allowed": min_val,
                            "max_allowed": max_val,
                        },
                    )
        return reading

    def validate_batch(self, batch: TelemetryBatch) -> TelemetryBatch:
        """Validate every reading in a TelemetryBatch."""
        for reading in batch.readings:
            self.validate(reading)
        return batch


__all__ = ["TelemetryValidator"]
