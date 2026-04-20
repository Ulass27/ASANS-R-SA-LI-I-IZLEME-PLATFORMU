from __future__ import annotations

from sqlalchemy import desc, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database.models import FaultEventORM, SensorDataORM
from app.models.sensor_data import FaultEvent, SensorData


class TelemetryRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def save_sensor_data(self, payload: SensorData) -> None:
        self.session.add(
            SensorDataORM(
                elevator_id=payload.elevator_id,
                sensor_type=payload.sensor_type.value,
                value=payload.value,
                unit=payload.unit,
                timestamp=payload.timestamp,
            )
        )
        await self.session.commit()

    async def save_fault(self, fault: FaultEvent) -> None:
        self.session.add(
            FaultEventORM(
                elevator_id=fault.elevator_id,
                sensor_type=fault.sensor_type,
                fault_code=fault.fault_code,
                message=fault.message,
                severity=fault.severity,
                observed_value=fault.observed_value,
                threshold=fault.threshold,
                timestamp=fault.timestamp,
            )
        )
        await self.session.commit()

    async def get_recent_faults(self, limit: int = 20) -> list[FaultEventORM]:
        statement = select(FaultEventORM).order_by(desc(FaultEventORM.timestamp)).limit(limit)
        result = await self.session.execute(statement)
        return list(result.scalars().all())

    async def get_latest_sensor_data(self, limit: int = 120) -> list[SensorDataORM]:
        statement = select(SensorDataORM).order_by(desc(SensorDataORM.timestamp)).limit(limit)
        result = await self.session.execute(statement)
        return list(result.scalars().all())

    async def get_elevator_count(self) -> int:
        result = await self.session.execute(select(func.count(func.distinct(SensorDataORM.elevator_id))))
        return int(result.scalar_one())
