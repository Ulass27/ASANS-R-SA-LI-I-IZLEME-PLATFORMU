from __future__ import annotations

from dataclasses import dataclass, field
from typing import Final

from pydantic import BaseModel, Field

DEFAULT_SENSOR_TYPES: Final[tuple[str, ...]] = (
    'temperature',
    'vibration',
    'acceleration',
    'rpm',
    'current',
    'map',
)


@dataclass(slots=True)
class Elevator:
    elevator_id: str
    name: str
    building_name: str
    floor_count: int
    il: str = 'Istanbul'
    ilce: str = 'Fatih'
    mahalle: str = ''
    sokak: str = ''
    bina_no: str = ''
    tam_adres: str = ''
    enlem: float = 41.0082
    boylam: float = 28.9784
    sensor_types: tuple[str, ...] = field(default_factory=lambda: DEFAULT_SENSOR_TYPES)


class ElevatorCreate(BaseModel):
    elevator_id: str | None = Field(default=None, examples=['ELV-003'])
    name: str = Field(..., min_length=2, examples=['B Blok Yolcu Asansoru'])
    building_name: str = Field(..., min_length=2, examples=['B Blok'])
    floor_count: int = Field(..., ge=1, le=200, examples=[15])
    il: str = Field(..., min_length=2, examples=['Istanbul'])
    ilce: str = Field(..., min_length=2, examples=['Fatih'])
    mahalle: str = Field(..., min_length=2, examples=['Alemdar'])
    sokak: str = Field(..., min_length=2, examples=['Divan Yolu Caddesi'])
    bina_no: str = Field(..., min_length=1, examples=['12'])
    tam_adres: str | None = Field(default=None, min_length=2)
    enlem: float | None = Field(default=None, ge=-90, le=90)
    boylam: float | None = Field(default=None, ge=-180, le=180)


class ElevatorUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=2)
    building_name: str | None = Field(default=None, min_length=2)
    floor_count: int | None = Field(default=None, ge=1, le=200)
    il: str | None = Field(default=None, min_length=2)
    ilce: str | None = Field(default=None, min_length=2)
    mahalle: str | None = Field(default=None, min_length=2)
    sokak: str | None = Field(default=None, min_length=2)
    bina_no: str | None = Field(default=None, min_length=1)
