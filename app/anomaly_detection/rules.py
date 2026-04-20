from __future__ import annotations

from collections.abc import Iterable
from datetime import datetime, timedelta, timezone

from app.core.config import get_settings
from app.models.sensor_data import FaultEvent, SensorData


class ThresholdAnomalyDetector:
    def __init__(self) -> None:
        self.settings = get_settings()
        self.started_at = datetime.now(timezone.utc)
        self._last_seen: dict[tuple[str, str], datetime] = {}
        self._stale_alerted: set[tuple[str, str]] = set()
        self._threshold_map = {
            'temperature': ('TEMP_CRITICAL', self.settings.thresholds.temperature_c, 'sicaklik kritik esigi asti'),
            'vibration': ('VIBRATION_CRITICAL', self.settings.thresholds.vibration_ms2, 'titresim kritik esigi asti'),
            'acceleration': ('ACC_CRITICAL', self.settings.thresholds.acceleration_ms2, 'ivme kritik esigi asti'),
            'rpm': ('RPM_CRITICAL', self.settings.thresholds.rpm, 'devir kritik esigi asti'),
            'current': ('CURRENT_CRITICAL', self.settings.thresholds.current_a, 'akim kritik esigi asti'),
            'map': ('MAP_CRITICAL', self.settings.thresholds.map_kpa, 'motor basinci kritik esigi asti'),
        }

    def evaluate(self, payload: SensorData) -> list[FaultEvent]:
        events: list[FaultEvent] = []
        sensor_key = (payload.elevator_id, payload.sensor_type.value)
        self._last_seen[sensor_key] = payload.timestamp
        self._stale_alerted.discard(sensor_key)

        fault_code, threshold, message = self._threshold_map[payload.sensor_type.value]
        if payload.value > threshold:
            events.append(
                FaultEvent(
                    elevator_id=payload.elevator_id,
                    sensor_type=payload.sensor_type.value,
                    fault_code=fault_code,
                    message=message,
                    severity='critical',
                    observed_value=payload.value,
                    threshold=threshold,
                    timestamp=payload.timestamp,
                )
            )
        return events

    def detect_stale_sensors(self, elevators: Iterable[str], sensor_types: Iterable[str]) -> list[FaultEvent]:
        now = datetime.now(timezone.utc)
        stale_after = timedelta(seconds=self.settings.thresholds.sensor_stale_seconds)
        if now - self.started_at < stale_after:
            return []

        events: list[FaultEvent] = []
        for elevator_id in elevators:
            for sensor_type in sensor_types:
                sensor_key = (elevator_id, sensor_type)
                last_seen = self._last_seen.get(sensor_key)
                if last_seen is None:
                    continue
                if now - last_seen > stale_after and sensor_key not in self._stale_alerted:
                    self._stale_alerted.add(sensor_key)
                    events.append(
                        FaultEvent(
                            elevator_id=elevator_id,
                            sensor_type=sensor_type,
                            fault_code='SENSOR_STALE',
                            message='sensor verisi alinmiyor',
                            severity='high',
                            timestamp=now,
                        )
                    )
        return events
