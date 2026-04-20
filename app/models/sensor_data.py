from __future__ import annotations

from datetime import datetime, timezone
from enum import Enum

from pydantic import BaseModel, Field


class SensorType(str, Enum):
    temperature = 'temperature'
    vibration = 'vibration'
    acceleration = 'acceleration'
    rpm = 'rpm'
    current = 'current'
    map = 'map'


class SensorData(BaseModel):
    elevator_id: str = Field(..., examples=['ELV-001'])
    sensor_type: SensorType
    value: float
    unit: str
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


class FaultEvent(BaseModel):
    elevator_id: str
    sensor_type: str
    fault_code: str
    message: str
    severity: str
    observed_value: float | None = None
    threshold: float | None = None
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


def ornek_sensor_satirlari(veri: SensorData) -> str:
    sensor_adlari = {
        SensorType.temperature: 'Sıcaklık',
        SensorType.vibration: 'Titreşim',
        SensorType.acceleration: 'İvme',
        SensorType.rpm: 'Devir',
        SensorType.current: 'Akım',
        SensorType.map: 'Motor Basıncı',
    }
    return f"{sensor_adlari[veri.sensor_type]}: {veri.value} {veri.unit}"
