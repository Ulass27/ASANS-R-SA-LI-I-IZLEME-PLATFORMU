from app.services.elevator_registry import ElevatorRegistry
from app.services.telemetry_service import TelemetryService

registry = ElevatorRegistry()
telemetry_service = TelemetryService()


def get_registry() -> ElevatorRegistry:
    return registry


def get_telemetry_service() -> TelemetryService:
    return telemetry_service
