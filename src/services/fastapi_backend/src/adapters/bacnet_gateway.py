from __future__ import annotations
from abc import ABC, abstractmethod
from typing import Any

from ports.bacnet_gateway import IBACnetGateway

class BACnetGateway(IBACnetGateway):
    """Adapter for BACnet communication."""

    def __init__(self, interface: str, port: int) -> None:
        """Initialize the BACnet gateway with interface and port."""
        self.interface = interface
        self.port = port

    async def read_property(self, device_address: str, object_id: str, property_id: str) -> Any:
        """Read a property via the BACnet protocol."""
        pass

    async def write_property(self, device_address: str, object_id: str, property_id: str, value: Any) -> bool:
        """Write a property via the BACnet protocol."""
        pass

    async def discover_devices(self) -> list[dict[str, Any]]:
        """Discover devices via the BACnet protocol."""
        pass

__all__ = ["BACnetGateway"]
