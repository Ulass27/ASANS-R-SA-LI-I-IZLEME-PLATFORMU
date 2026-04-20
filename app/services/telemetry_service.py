from __future__ import annotations

from collections.abc import Iterable

from sqlalchemy.ext.asyncio import AsyncSession

from app.anomaly_detection.rules import ThresholdAnomalyDetector
from app.core.config import get_settings
from app.core.logging import get_logger
from app.core.yerellestirme import hata_kodu, onem_seviyesi, sensor_adi, sensor_gorunum_adi
from app.models.elevator import Elevator
from app.models.sensor_data import FaultEvent, SensorData
from app.services.notification_service import NotificationService
from app.services.repository import TelemetryRepository
from app.services.telemetry_buffer import OfflineTelemetryBuffer

logger = get_logger(__name__)


class TelemetryService:
    def __init__(self, detector: ThresholdAnomalyDetector | None = None) -> None:
        settings = get_settings()
        self.detector = detector or ThresholdAnomalyDetector()
        self.notification_service = NotificationService()
        self.offline_buffer = OfflineTelemetryBuffer(settings.simulation.offline_buffer_limit)
        self.connected = True
        self.latest_payloads: dict[tuple[str, str], SensorData] = {}
        self.latest_faults: list[FaultEvent] = []
        self.active_faults: dict[tuple[str, str], FaultEvent] = {}

    def set_connectivity(self, is_connected: bool) -> None:
        self.connected = is_connected

    def _ariza_yerlestir(self, ariza: FaultEvent) -> dict[str, object]:
        return {
            'asansor_id': ariza.elevator_id,
            'sensor': sensor_adi(ariza.sensor_type),
            'sensor_adi': sensor_gorunum_adi(ariza.sensor_type),
            'hata_kodu': hata_kodu(ariza.fault_code),
            'mesaj': ariza.message,
            'seviye': onem_seviyesi(ariza.severity),
            'olculen_deger': ariza.observed_value,
            'esik_degeri': ariza.threshold,
            'zaman_damgasi': ariza.timestamp.isoformat(),
        }

    def remove_elevator_state(self, elevator_id: str) -> None:
        self.latest_payloads = {
            key: value for key, value in self.latest_payloads.items() if key[0] != elevator_id
        }
        self.active_faults = {
            key: value for key, value in self.active_faults.items() if key[0] != elevator_id
        }
        self.latest_faults = [fault for fault in self.latest_faults if fault.elevator_id != elevator_id]

    async def ingest(self, session: AsyncSession, payload: SensorData) -> list[FaultEvent]:
        sensor_key = (payload.elevator_id, payload.sensor_type.value)
        self.latest_payloads[sensor_key] = payload
        if not self.connected:
            self.offline_buffer.push(payload)
            logger.info('Baglanti yok, veri buffer icine alindi | asansor=%s sensor=%s', payload.elevator_id, payload.sensor_type.value)
            return []

        repository = TelemetryRepository(session)
        await repository.save_sensor_data(payload)
        faults = self.detector.evaluate(payload)
        if faults:
            for fault in faults:
                self.active_faults[(fault.elevator_id, fault.sensor_type)] = fault
                self.latest_faults.insert(0, fault)
                self.latest_faults = self.latest_faults[:100]
                await repository.save_fault(fault)
                await self.notification_service.notify_technical_service(fault)
        else:
            self.active_faults.pop(sensor_key, None)
        return faults

    async def flush_buffer(self, session: AsyncSession) -> int:
        if not self.connected:
            return 0

        flushed = 0
        for payload in self.offline_buffer.pop_all():
            await self.ingest(session, payload)
            flushed += 1
        return flushed

    def detect_sensor_failures(self, elevators: Iterable[Elevator]) -> list[FaultEvent]:
        elevator_list = list(elevators)
        return self.detector.detect_stale_sensors(
            [elevator.elevator_id for elevator in elevator_list],
            elevator_list[0].sensor_types if elevator_list else [],
        )

    async def persist_sensor_failures(self, session: AsyncSession, elevators: Iterable[Elevator]) -> list[FaultEvent]:
        repository = TelemetryRepository(session)
        events = self.detect_sensor_failures(elevators)
        for event in events:
            self.active_faults[(event.elevator_id, event.sensor_type)] = event
            self.latest_faults.insert(0, event)
            self.latest_faults = self.latest_faults[:100]
            await repository.save_fault(event)
            await self.notification_service.notify_technical_service(event)
        return events

    def dashboard_snapshot(self, elevators: Iterable[Elevator]) -> dict[str, object]:
        elevator_list = list(elevators)
        latest_by_elevator: dict[str, dict[str, object]] = {}
        fault_counts: dict[str, int] = {}

        for fault in self.active_faults.values():
            fault_counts[fault.elevator_id] = fault_counts.get(fault.elevator_id, 0) + 1

        for (elevator_id, sensor_type), payload in self.latest_payloads.items():
            latest_by_elevator.setdefault(
                elevator_id,
                {
                    'elevator_id': elevator_id,
                    'timestamp': payload.timestamp.isoformat(),
                    'sensors': {},
                },
            )
            latest_by_elevator[elevator_id]['timestamp'] = payload.timestamp.isoformat()
            latest_by_elevator[elevator_id]['sensors'][sensor_adi(sensor_type)] = {
                'etiket': sensor_gorunum_adi(sensor_type),
                'value': payload.value,
                'unit': payload.unit,
            }

        elevators_payload: list[dict[str, object]] = []
        for elevator in elevator_list:
            base = latest_by_elevator.get(
                elevator.elevator_id,
                {
                    'elevator_id': elevator.elevator_id,
                    'timestamp': None,
                    'sensors': {},
                },
            )
            elevators_payload.append(
                {
                    **base,
                    'name': elevator.name,
                    'bina_adi': elevator.building_name,
                    'kat_sayisi': elevator.floor_count,
                    'il': elevator.il,
                    'ilce': elevator.ilce,
                    'mahalle': elevator.mahalle,
                    'sokak': elevator.sokak,
                    'bina_no': elevator.bina_no,
                    'tam_adres': elevator.tam_adres,
                    'enlem': elevator.enlem,
                    'boylam': elevator.boylam,
                    'sensor_tipleri': [sensor_adi(sensor) for sensor in elevator.sensor_types],
                    'ariza_var_mi': fault_counts.get(elevator.elevator_id, 0) > 0,
                    'ariza_sayisi': fault_counts.get(elevator.elevator_id, 0),
                    'durum_etiketi': 'Ariza var' if fault_counts.get(elevator.elevator_id, 0) > 0 else 'Normal',
                }
            )

        return {
            'sistem_durumu': 'cevrimici' if self.connected else 'cevrimdisi_buffer_modu',
            'buffer_veri_sayisi': len(self.offline_buffer),
            'asansor_sayisi': len(elevator_list),
            'aktif_ariza_sayisi': len(self.active_faults),
            'asansorler': elevators_payload,
            'son_arizalar': [self._ariza_yerlestir(ariza) for ariza in self.latest_faults[:20]],
            'asansor_bazli_aktif_arizalar': fault_counts,
        }
