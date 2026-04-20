from __future__ import annotations

import asyncio
import random
from collections.abc import Callable
from datetime import datetime, timezone
from typing import Any

from app.core.config import get_settings
from app.models.elevator import Elevator
from app.models.sensor_data import SensorData, SensorType


class SensorSimulator:
    def __init__(self, elevator_provider: Callable[[], list[Elevator]]) -> None:
        self.elevator_provider = elevator_provider
        self.settings = get_settings()

    def _reading(self, elevator: Elevator) -> list[SensorData]:
        timestamp = datetime.now(timezone.utc)
        anomaly_bias = 1.0 if random.random() > 0.08 else 1.35
        return [
            SensorData(elevator_id=elevator.elevator_id, sensor_type=SensorType.temperature, value=round(random.uniform(55, 92) * anomaly_bias, 2), unit='C', timestamp=timestamp),
            SensorData(elevator_id=elevator.elevator_id, sensor_type=SensorType.vibration, value=round(random.uniform(1.0, 4.0) * anomaly_bias, 2), unit='m/s2', timestamp=timestamp),
            SensorData(elevator_id=elevator.elevator_id, sensor_type=SensorType.acceleration, value=round(random.uniform(0.8, 3.0) * anomaly_bias, 2), unit='m/s2', timestamp=timestamp),
            SensorData(elevator_id=elevator.elevator_id, sensor_type=SensorType.rpm, value=round(random.uniform(1200, 2350) * anomaly_bias, 2), unit='rpm', timestamp=timestamp),
            SensorData(elevator_id=elevator.elevator_id, sensor_type=SensorType.current, value=round(random.uniform(8, 26) * anomaly_bias, 2), unit='A', timestamp=timestamp),
            SensorData(elevator_id=elevator.elevator_id, sensor_type=SensorType.map, value=round(random.uniform(85, 125) * anomaly_bias, 2), unit='kPa', timestamp=timestamp),
        ]

    async def stream(self):
        while True:
            for elevator in self.elevator_provider():
                for payload in self._reading(elevator):
                    yield payload
            await asyncio.sleep(self.settings.simulation.sample_interval_seconds)

    def preview_batch(self) -> list[dict[str, Any]]:
        batch: list[dict[str, Any]] = []
        for elevator in self.elevator_provider():
            batch.extend([payload.model_dump(mode='json') for payload in self._reading(elevator)])
        return batch
