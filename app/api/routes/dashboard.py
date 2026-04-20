from __future__ import annotations

from pathlib import Path

from fastapi import APIRouter, Depends
from fastapi.responses import HTMLResponse

from app.core.config import get_settings
from app.services.dependencies import get_registry, get_telemetry_service
from app.services.elevator_registry import ElevatorRegistry
from app.services.telemetry_service import TelemetryService

router = APIRouter(tags=['gosterge_paneli'])
dashboard_path = Path(__file__).resolve().parents[2] / 'static' / 'dashboard.html'


@router.get('/gosterge-paneli', response_class=HTMLResponse)
async def gosterge_paneli() -> str:
    return dashboard_path.read_text(encoding='utf-8')


@router.get('/gosterge-paneli/veri')
async def gosterge_paneli_veri(
    registry: ElevatorRegistry = Depends(get_registry),
    telemetry_service: TelemetryService = Depends(get_telemetry_service),
) -> dict[str, object]:
    return telemetry_service.dashboard_snapshot(registry.list_all())


@router.get('/gosterge-paneli/ayarlar')
async def gosterge_paneli_ayarlari() -> dict[str, object]:
    settings = get_settings()
    return {
        'google_maps_api_key': settings.google_maps_api_key,
        'google_maps_kullanilabilir': bool(settings.google_maps_api_key),
        'turkiye_api_url': 'https://api.turkiyeapi.dev/v1',
    }
