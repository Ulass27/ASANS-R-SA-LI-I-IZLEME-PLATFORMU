from __future__ import annotations

SENSOR_ADLARI = {
    'temperature': 'sicaklik',
    'vibration': 'titresim',
    'acceleration': 'ivme',
    'rpm': 'devir',
    'current': 'akim',
    'map': 'basinc',
}

SENSOR_GORUNUM_ADLARI = {
    'temperature': 'Sıcaklık',
    'vibration': 'Titreşim',
    'acceleration': 'İvme',
    'rpm': 'Devir',
    'current': 'Akım',
    'map': 'Motor Basıncı',
}

HATA_KODLARI = {
    'TEMP_CRITICAL': 'SICAKLIK_KRITIK',
    'VIBRATION_CRITICAL': 'TITRESIM_KRITIK',
    'ACC_CRITICAL': 'IVME_KRITIK',
    'RPM_CRITICAL': 'DEVIR_KRITIK',
    'CURRENT_CRITICAL': 'AKIM_KRITIK',
    'MAP_CRITICAL': 'BASINC_KRITIK',
    'SENSOR_STALE': 'SENSOR_VERISI_YOK',
}

ONEM_SEVIYELERI = {
    'critical': 'kritik',
    'high': 'yuksek',
}

def sensor_adi(sensor_kodu: str) -> str:
    return SENSOR_ADLARI.get(sensor_kodu, sensor_kodu)

def sensor_gorunum_adi(sensor_kodu: str) -> str:
    return SENSOR_GORUNUM_ADLARI.get(sensor_kodu, sensor_kodu)

def hata_kodu(hata: str) -> str:
    return HATA_KODLARI.get(hata, hata)

def onem_seviyesi(seviye: str) -> str:
    return ONEM_SEVIYELERI.get(seviye, seviye)
