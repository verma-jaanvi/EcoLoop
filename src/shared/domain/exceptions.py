from __future__ import annotations

from typing import Any

class BMSBaseException(Exception):
    def __init__(self, message: str, error_code: str, details: dict[str, Any] | None = None) -> None:
        super().__init__(message)
        self.message: str = message
        self.error_code: str = error_code
        self.details: dict[str, Any] | None = details

class DomainException(BMSBaseException):
    pass

class InfrastructureException(BMSBaseException):
    pass

class ComfortViolationError(DomainException):
    pass

class EquipmentLimitError(DomainException):
    pass

class RampRateExceededError(DomainException):
    pass

class SensorFaultError(DomainException):
    pass

class SimulationFailedError(DomainException):
    pass

class InvalidCommandError(DomainException):
    pass

class ControlCycleTimeoutError(DomainException):
    pass

class DatabaseConnectionError(InfrastructureException):
    pass

class CacheConnectionError(InfrastructureException):
    pass

class BACnetCommunicationError(InfrastructureException):
    pass

class LLMInferenceError(InfrastructureException):
    pass

class MCPProtocolError(InfrastructureException):
    pass

class TwinServiceUnavailableError(InfrastructureException):
    pass
