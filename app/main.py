from __future__ import annotations

import asyncio

from fastapi import FastAPI
from fastapi.responses import RedirectResponse

from app.api import api_router
from app.core.config import get_settings
from app.core.logging import configure_logging, get_logger
from app.database.session import SessionLocal, init_db
from app.sensors.simulator import SensorSimulator
from app.services.dependencies import get_registry, get_telemetry_service

configure_logging()
logger = get_logger(__name__)
settings = get_settings()
app = FastAPI(title=settings.app_name)
app.include_router(api_router, prefix=settings.api_prefix)


async def simulator_loop() -> None:
    registry = get_registry()
    telemetry_service = get_telemetry_service()
    simulator = SensorSimulator(registry.list_all)
    async for payload in simulator.stream():
        async with SessionLocal() as session:
            if registry.get(payload.elevator_id) is None:
                continue
            await telemetry_service.ingest(session, payload)
            await telemetry_service.flush_buffer(session)


async def stale_sensor_monitor() -> None:
    registry = get_registry()
    telemetry_service = get_telemetry_service()
    while True:
        async with SessionLocal() as session:
            await telemetry_service.persist_sensor_failures(session, registry.list_all())
        await asyncio.sleep(settings.thresholds.sensor_stale_seconds)


@app.on_event('startup')
async def startup_event() -> None:
    await init_db()
    logger.info('Uygulama baslatildi')
    asyncio.create_task(simulator_loop())
    asyncio.create_task(stale_sensor_monitor())


@app.get('/')
async def root() -> RedirectResponse:
    return RedirectResponse(url=f'{settings.api_prefix}/gosterge-paneli')
