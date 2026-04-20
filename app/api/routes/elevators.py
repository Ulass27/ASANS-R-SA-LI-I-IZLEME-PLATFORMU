from __future__ import annotations

from dataclasses import asdict

from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.database.session import get_db_session
from app.models.elevator import ElevatorCreate, ElevatorUpdate
from app.models.sensor_data import SensorData
from app.sensors.simulator import SensorSimulator
from app.services.adres_cozumleyici import AdresCozumlemeHatasi, TurkiyeAdresCozumleyici
from app.services.dependencies import get_registry, get_telemetry_service
from app.services.elevator_registry import ElevatorRegistry
from app.services.telemetry_service import TelemetryService

router = APIRouter(prefix='/asansorler', tags=['asansorler'])
adres_cozumleyici = TurkiyeAdresCozumleyici()


@router.get('')
async def list_elevators(registry: ElevatorRegistry = Depends(get_registry)) -> list[dict[str, object]]:
    return [asdict(elevator) for elevator in registry.list_all()]


@router.post('', status_code=status.HTTP_201_CREATED)
async def create_elevator(
    payload: ElevatorCreate,
    registry: ElevatorRegistry = Depends(get_registry),
) -> dict[str, object]:
    try:
        if payload.enlem is not None and payload.boylam is not None and payload.tam_adres:
            enlem = payload.enlem
            boylam = payload.boylam
            tam_adres = payload.tam_adres
        else:
            sonuc = adres_cozumleyici.konum_bul(
                il=payload.il,
                ilce=payload.ilce,
                mahalle=payload.mahalle,
                sokak=payload.sokak,
                bina_no=payload.bina_no,
            )
            enlem = sonuc.enlem
            boylam = sonuc.boylam
            tam_adres = sonuc.tam_adres
        elevator = registry.create(
            name=payload.name,
            building_name=payload.building_name,
            floor_count=payload.floor_count,
            elevator_id=payload.elevator_id,
            il=payload.il,
            ilce=payload.ilce,
            mahalle=payload.mahalle,
            sokak=payload.sokak,
            bina_no=payload.bina_no,
            tam_adres=tam_adres,
            enlem=enlem,
            boylam=boylam,
        )
    except AdresCozumlemeHatasi as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    return asdict(elevator)


@router.put('/{elevator_id}')
async def update_elevator(
    elevator_id: str,
    payload: ElevatorUpdate,
    registry: ElevatorRegistry = Depends(get_registry),
) -> dict[str, object]:
    try:
        mevcut = registry.get(elevator_id)
        if mevcut is None:
            raise KeyError('Asansor bulunamadi.')
        yeni_il = payload.il if payload.il is not None else mevcut.il
        yeni_ilce = payload.ilce if payload.ilce is not None else mevcut.ilce
        yeni_mahalle = payload.mahalle if payload.mahalle is not None else mevcut.mahalle
        yeni_sokak = payload.sokak if payload.sokak is not None else mevcut.sokak
        yeni_bina_no = payload.bina_no if payload.bina_no is not None else mevcut.bina_no
        sonuc = adres_cozumleyici.konum_bul(
            il=yeni_il,
            ilce=yeni_ilce,
            mahalle=yeni_mahalle,
            sokak=yeni_sokak,
            bina_no=yeni_bina_no,
        )
        elevator = registry.update(
            elevator_id,
            name=payload.name,
            building_name=payload.building_name,
            floor_count=payload.floor_count,
            il=yeni_il,
            ilce=yeni_ilce,
            mahalle=yeni_mahalle,
            sokak=yeni_sokak,
            bina_no=yeni_bina_no,
            tam_adres=sonuc.tam_adres,
            enlem=sonuc.enlem,
            boylam=sonuc.boylam,
        )
    except AdresCozumlemeHatasi as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    return asdict(elevator)


@router.delete('/{elevator_id}', status_code=status.HTTP_204_NO_CONTENT)
async def delete_elevator(
    elevator_id: str,
    registry: ElevatorRegistry = Depends(get_registry),
    telemetry_service: TelemetryService = Depends(get_telemetry_service),
) -> Response:
    try:
        registry.remove(elevator_id)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    telemetry_service.remove_elevator_state(elevator_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.post('/telemetri')
async def telemetri_al(
    payload: SensorData,
    session: AsyncSession = Depends(get_db_session),
    registry: ElevatorRegistry = Depends(get_registry),
    telemetry_service: TelemetryService = Depends(get_telemetry_service),
) -> dict[str, object]:
    if registry.get(payload.elevator_id) is None:
        raise HTTPException(status_code=404, detail='Asansor bulunamadi.')
    faults = await telemetry_service.ingest(session, payload)
    return {'kabul_edildi': True, 'arizalar': [telemetry_service._ariza_yerlestir(fault) for fault in faults]}


@router.get('/{elevator_id}/durum')
async def asansor_durumu(
    elevator_id: str,
    registry: ElevatorRegistry = Depends(get_registry),
    telemetry_service: TelemetryService = Depends(get_telemetry_service),
) -> dict[str, object]:
    elevator = registry.get(elevator_id)
    if elevator is None:
        raise HTTPException(status_code=404, detail='Asansor bulunamadi.')
    stale_events = telemetry_service.detect_sensor_failures([elevator])
    return {'asansor': asdict(elevator), 'sensor_hatalari': [telemetry_service._ariza_yerlestir(event) for event in stale_events]}

@router.get('/simulasyon/onizleme')
async def simulasyon_onizleme(registry: ElevatorRegistry = Depends(get_registry)) -> dict[str, object]:
    simulator = SensorSimulator(registry.list_all)
    batch = simulator.preview_batch()
    return {'ornek_sayi': len(batch), 'veriler': batch[:12]}


@router.post('/adres/coz')
async def adres_coz(payload: ElevatorCreate) -> dict[str, object]:
    try:
        sonuc = adres_cozumleyici.konum_bul(
            il=payload.il,
            ilce=payload.ilce,
            mahalle=payload.mahalle,
            sokak=payload.sokak,
            bina_no=payload.bina_no,
        )
    except AdresCozumlemeHatasi as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    return {'tam_adres': sonuc.tam_adres, 'enlem': sonuc.enlem, 'boylam': sonuc.boylam}
