from __future__ import annotations

from collections.abc import AsyncIterator

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from app.core.config import get_settings
from app.core.logging import get_logger
from app.database.base import Base

settings = get_settings()
engine = create_async_engine(settings.database_url, pool_pre_ping=True)
SessionLocal = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
logger = get_logger(__name__)


async def get_db_session() -> AsyncIterator[AsyncSession]:
    async with SessionLocal() as session:
        yield session


async def init_db() -> None:
    async with engine.begin() as connection:
        await connection.run_sync(Base.metadata.create_all)
        if settings.database_url.startswith('postgresql'):
            try:
                await connection.execute(text('CREATE EXTENSION IF NOT EXISTS timescaledb;'))
                await connection.execute(text("SELECT create_hypertable('sensor_data', 'timestamp', if_not_exists => TRUE);"))
            except Exception as exc:
                logger.warning('TimescaleDB initialization skipped: %s', exc)
