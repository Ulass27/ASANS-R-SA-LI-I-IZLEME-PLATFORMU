from __future__ import annotations

import json
from dataclasses import dataclass
from urllib.parse import urlencode
from urllib.request import Request, urlopen


@dataclass(slots=True)
class AdresSonucu:
    enlem: float
    boylam: float
    tam_adres: str


class AdresCozumlemeHatasi(Exception):
    pass


class TurkiyeAdresCozumleyici:
    base_url = 'https://nominatim.openstreetmap.org/search'

    def _istek_gonder(self, params: dict[str, object]) -> list[dict[str, object]]:
        request = Request(
            f'{self.base_url}?{urlencode(params)}',
            headers={'User-Agent': 'asansor-sagligi-izleme/1.0'},
        )
        with urlopen(request, timeout=10) as response:
            return json.loads(response.read().decode('utf-8'))

    def _sonucu_olustur(
        self,
        kayit: dict[str, object],
        *,
        varsayilan_adres: str,
    ) -> AdresSonucu:
        return AdresSonucu(
            enlem=float(kayit['lat']),
            boylam=float(kayit['lon']),
            tam_adres=str(kayit.get('display_name', varsayilan_adres)),
        )

    def konum_bul(
        self,
        *,
        il: str,
        ilce: str,
        mahalle: str,
        sokak: str,
        bina_no: str,
    ) -> AdresSonucu:
        il = il.strip()
        ilce = ilce.strip()
        mahalle = mahalle.strip()
        sokak = sokak.strip()
        bina_no = bina_no.strip()
        varsayilan_adres = f"{sokak} No:{bina_no}, {mahalle}, {ilce}, {il}, Türkiye"

        ortak_parametreler = {
            'format': 'jsonv2',
            'limit': 1,
            'countrycodes': 'tr',
            'addressdetails': 1,
        }
        adaylar = (
            {
                **ortak_parametreler,
                'street': f'{sokak} {bina_no}'.strip(),
                'city_district': mahalle,
                'county': ilce,
                'state': il,
                'country': 'Türkiye',
            },
            {
                **ortak_parametreler,
                'street': sokak,
                'city_district': mahalle,
                'county': ilce,
                'state': il,
                'country': 'Türkiye',
            },
            {
                **ortak_parametreler,
                'q': f'{sokak} {bina_no}, {mahalle}, {ilce}, {il}, Türkiye',
            },
            {
                **ortak_parametreler,
                'q': f'{sokak}, {mahalle}, {ilce}, {il}, Türkiye',
            },
            {
                **ortak_parametreler,
                'q': f'{mahalle}, {ilce}, {il}, Türkiye',
            },
        )

        try:
            for params in adaylar:
                temiz_parametreler = {key: value for key, value in params.items() if value}
                data = self._istek_gonder(temiz_parametreler)
                if data:
                    return self._sonucu_olustur(data[0], varsayilan_adres=varsayilan_adres)
        except Exception as exc:
            raise AdresCozumlemeHatasi('Adres servisine baglanilamadi.') from exc

        raise AdresCozumlemeHatasi('Adres bulunamadi. Sokak veya bina numarasi yerine sadece mahalle secip tekrar deneyin.')
