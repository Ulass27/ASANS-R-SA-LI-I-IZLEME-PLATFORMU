from __future__ import annotations

from functools import lru_cache
from pathlib import Path
from typing import Any

import yaml
from pydantic import BaseModel
from pydantic_settings import BaseSettings, SettingsConfigDict

BASE_DIR = Path(__file__).resolve().parents[2]


class ThresholdSettings(BaseModel):
    temperature_c: float = 85.0
    vibration_ms2: float = 4.5
    acceleration_ms2: float = 3.2
    rpm: float = 2400.0
    current_a: float = 28.0
    map_kpa: float = 130.0
    sensor_stale_seconds: int = 20


class SimulationSettings(BaseModel):
    sample_interval_seconds: float = 1.0
    offline_buffer_limit: int = 1000


class AppSettings(BaseSettings):
    model_config = SettingsConfigDict(env_file='.env', env_prefix='EHM_', extra='ignore')

    app_name: str = 'Asansor Sagligi Izleme Platformu'
    environment: str = 'development'
    api_prefix: str = '/api/v1'
    database_url: str = f"sqlite+aiosqlite:///{(BASE_DIR / 'elevator_monitoring.db').as_posix()}"
    google_maps_api_key: str = ''
    thresholds_file: Path = BASE_DIR / 'config' / 'thresholds.yaml'
    elevators_file: Path = BASE_DIR / 'config' / 'elevators.json'

    def load_yaml(self) -> dict[str, Any]:
        with self.thresholds_file.open('r', encoding='utf-8') as file:
            return yaml.safe_load(file) or {}

    @property
    def thresholds(self) -> ThresholdSettings:
        return ThresholdSettings(**self.load_yaml().get('thresholds', {}))

    @property
    def simulation(self) -> SimulationSettings:
        return SimulationSettings(**self.load_yaml().get('simulation', {}))


@lru_cache
def get_settings() -> AppSettings:
    return AppSettings()
