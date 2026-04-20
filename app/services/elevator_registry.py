from __future__ import annotations

import json
from dataclasses import asdict

from app.core.config import get_settings
from app.models.elevator import DEFAULT_SENSOR_TYPES, Elevator


class ElevatorRegistry:
    def __init__(self) -> None:
        self.settings = get_settings()
        self._elevators: dict[str, Elevator] = {}
        self._load()

    def _default_elevators(self) -> list[Elevator]:
        return [
            Elevator(
                elevator_id='ELV-001',
                name='A Blok Ana Asansor',
                building_name='A Blok',
                floor_count=12,
                il='Istanbul',
                ilce='Fatih',
                mahalle='Alemdar',
                sokak='Divan Yolu Caddesi',
                bina_no='12',
                tam_adres='Divan Yolu Caddesi No:12, Alemdar, Fatih, Istanbul, Türkiye',
                enlem=41.0082,
                boylam=28.9784,
            ),
            Elevator(
                elevator_id='ELV-002',
                name='A Blok Servis Asansoru',
                building_name='A Blok',
                floor_count=10,
                il='Istanbul',
                ilce='Beyoglu',
                mahalle='Asmalı Mescit',
                sokak='Istiklal Caddesi',
                bina_no='145',
                tam_adres='Istiklal Caddesi No:145, Asmalı Mescit, Beyoglu, Istanbul, Türkiye',
                enlem=41.0340,
                boylam=28.9778,
            ),
        ]

    def _load(self) -> None:
        path = self.settings.elevators_file
        if not path.exists():
            self._elevators = {item.elevator_id: item for item in self._default_elevators()}
            self._save()
            return

        raw_items = json.loads(path.read_text(encoding='utf-8'))
        self._elevators = {
            item['elevator_id']: Elevator(
                elevator_id=item['elevator_id'],
                name=item['name'],
                building_name=item['building_name'],
                floor_count=item['floor_count'],
                il=item.get('il', 'Istanbul'),
                ilce=item.get('ilce', 'Fatih'),
                mahalle=item.get('mahalle', ''),
                sokak=item.get('sokak', ''),
                bina_no=item.get('bina_no', ''),
                tam_adres=item.get('tam_adres', ''),
                enlem=item.get('enlem', 41.0082),
                boylam=item.get('boylam', 28.9784),
                sensor_types=tuple(item.get('sensor_types', DEFAULT_SENSOR_TYPES)),
            )
            for item in raw_items
        }

    def _save(self) -> None:
        payload = [asdict(elevator) for elevator in self.list_all()]
        self.settings.elevators_file.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding='utf-8')

    def _next_id(self) -> str:
        numbers = []
        for elevator_id in self._elevators:
            if elevator_id.startswith('ELV-'):
                suffix = elevator_id.removeprefix('ELV-')
                if suffix.isdigit():
                    numbers.append(int(suffix))
        next_number = max(numbers, default=0) + 1
        return f'ELV-{next_number:03d}'

    def list_all(self) -> list[Elevator]:
        return sorted(self._elevators.values(), key=lambda item: item.elevator_id)

    def get(self, elevator_id: str) -> Elevator | None:
        return self._elevators.get(elevator_id)

    def add(self, elevator: Elevator) -> Elevator:
        if elevator.elevator_id in self._elevators:
            raise ValueError('Bu asansor kimligi zaten kullaniliyor.')
        self._elevators[elevator.elevator_id] = elevator
        self._save()
        return elevator

    def create(
        self,
        name: str,
        building_name: str,
        floor_count: int,
        elevator_id: str | None = None,
        il: str = 'Istanbul',
        ilce: str = 'Fatih',
        mahalle: str = '',
        sokak: str = '',
        bina_no: str = '',
        tam_adres: str = '',
        enlem: float = 41.0082,
        boylam: float = 28.9784,
    ) -> Elevator:
        elevator = Elevator(
            elevator_id=elevator_id or self._next_id(),
            name=name.strip(),
            building_name=building_name.strip(),
            floor_count=floor_count,
            il=il.strip(),
            ilce=ilce.strip(),
            mahalle=mahalle.strip(),
            sokak=sokak.strip(),
            bina_no=bina_no.strip(),
            tam_adres=tam_adres.strip(),
            enlem=enlem,
            boylam=boylam,
        )
        return self.add(elevator)

    def update(
        self,
        elevator_id: str,
        *,
        name: str | None,
        building_name: str | None,
        floor_count: int | None,
        il: str | None,
        ilce: str | None,
        mahalle: str | None,
        sokak: str | None,
        bina_no: str | None,
        tam_adres: str | None,
        enlem: float | None,
        boylam: float | None,
    ) -> Elevator:
        elevator = self.get(elevator_id)
        if elevator is None:
            raise KeyError('Asansor bulunamadi.')
        if name is not None:
            elevator.name = name.strip()
        if building_name is not None:
            elevator.building_name = building_name.strip()
        if floor_count is not None:
            elevator.floor_count = floor_count
        if il is not None:
            elevator.il = il.strip()
        if ilce is not None:
            elevator.ilce = ilce.strip()
        if mahalle is not None:
            elevator.mahalle = mahalle.strip()
        if sokak is not None:
            elevator.sokak = sokak.strip()
        if bina_no is not None:
            elevator.bina_no = bina_no.strip()
        if tam_adres is not None:
            elevator.tam_adres = tam_adres.strip()
        if enlem is not None:
            elevator.enlem = enlem
        if boylam is not None:
            elevator.boylam = boylam
        self._save()
        return elevator

    def remove(self, elevator_id: str) -> Elevator:
        elevator = self._elevators.pop(elevator_id, None)
        if elevator is None:
            raise KeyError('Asansor bulunamadi.')
        self._save()
        return elevator
