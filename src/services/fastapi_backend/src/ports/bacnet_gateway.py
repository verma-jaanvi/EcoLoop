from __future__ import annotations
from abc import ABC, abstractmethod
from typing import Any

class IBACnetGateway(ABC):
    """Port for interacting with BACnet devices."""

    @abstractmethod
    async def read_property(self, device_address: str, object_id: str, property_id: str) -> Any:
        """Read a property from a BACnet device."""
        pass

    @abstractmethod
    async def write_property(self, device_address: str, object_id: str, property_id: str, value: Any) -> bool:
        """Write a property to a BACnet device."""
        pass

    @abstractmethod
    async def discover_devices(self) -> list[dict[str, Any]]:
        """Discover available BACnet devices on the network."""
        pass

__all__ = ["IBACnetGateway"]
