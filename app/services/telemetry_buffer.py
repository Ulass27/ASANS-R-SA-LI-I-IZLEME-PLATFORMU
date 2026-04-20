from __future__ import annotations

from collections import deque

from app.models.sensor_data import SensorData


class OfflineTelemetryBuffer:
    def __init__(self, max_items: int) -> None:
        self._items: deque[SensorData] = deque(maxlen=max_items)

    def push(self, payload: SensorData) -> None:
        self._items.append(payload)

    def pop_all(self) -> list[SensorData]:
        items = list(self._items)
        self._items.clear()
        return items

    def __len__(self) -> int:
        return len(self._items)
