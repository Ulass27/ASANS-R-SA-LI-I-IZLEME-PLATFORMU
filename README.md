# Elevator Health Monitoring Platform

FastAPI, PostgreSQL, TimescaleDB ve async SQLAlchemy kullanan, coklu asansor destekli bir saglik izleme platformu.

## Mimari Diyagram

```text
+--------------------+     +---------------------+     +----------------------+
| Sensor Simulator   | --> | FastAPI Ingestion   | --> | Telemetry Service    |
| 10 Elevator / MAP  |     | /api/v1/elevators   |     | Buffer + Detection   |
+--------------------+     +---------------------+     +----------+-----------+
                                                                  |
                                                                  v
                                                       +----------------------+
                                                       | PostgreSQL           |
                                                       | TimescaleDB          |
                                                       | sensor_data/faults   |
                                                       +----------+-----------+
                                                                  |
                                                                  v
                                                       +----------------------+
                                                       | Notification Service |
                                                       | Technical Team       |
                                                       +----------------------+
```

## Klasor Yapisi

- `app/models/`: Domain modelleri (`Elevator`, `SensorData`, `FaultEvent`)
- `app/services/`: Is kurallari, ingestion, bildirim, registry, buffer
- `app/sensors/`: Sensor simulatoru ve veri uretimi
- `app/anomaly_detection/`: Esik tabanli anomali tespiti
- `app/database/`: SQLAlchemy modelleri, session, TimescaleDB init
- `app/api/`: FastAPI route katmani
- `app/core/`: Config ve logging
- `config/thresholds.yaml`: Degistirilebilir kritik esik degerleri

## Veri Akisi

1. Sensor simulatoru 10 farkli asansor icin surekli telemetry uretir.
2. Her payload `SensorData` olarak API veya servis katmanina gelir.
3. `TelemetryService` veriyi baglanti durumuna gore ya buffer'a alir ya da veritabanina yazar.
4. `ThresholdAnomalyDetector` esik kontrolu yapar.
5. Kritik durum varsa `FaultEvent` uretilir, kaydedilir ve teknik servise bildirim gonderilir.
6. Sensor uzun sure veri gondermezse `SENSOR_STALE` olayi uretilir.
7. Baglanti geri geldiginde buffer'daki veriler flush edilir.

## Ornek Sensor Veri Akisi

```json
{
  "elevator_id": "ELV-003",
  "sensor_type": "map",
  "value": 118.4,
  "unit": "kPa",
  "timestamp": "2026-04-01T09:00:00Z"
}
```

## Calistirma

```bash
pip install -e .
uvicorn app.main:app --reload
```

## Notlar

- Yeni bir asansor eklemek icin `ElevatorRegistry.add()` yeterlidir.
- Kritik esikler `config/thresholds.yaml` icinden degistirilebilir.
- Zaman serisi verileri TimescaleDB hypertable olarak tutulur.
