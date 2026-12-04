"""
core/matrix_utils.py
--------------------
Duraklar arası MESAFE (km) ve SÜRE (dakika) matrislerinin oluşturulması.

Ana kaynak : **OSRM** (Open Source Routing Machine) Table servisi
             https://router.project-osrm.org/table/v1/driving/...
             OpenStreetMap yol ağı üzerinden gerçek karayolu mesafesi ve
             sürüş süresi hesaplar. API anahtarı gerektirmez.
             Tüm matris tek istekte alınır.

Yedek kaynak: Haversine kuş uçuşu mesafe x dolambaçlılık katsayısı
              (internet erişimi yokken)

Not: OSRM gerçek yol ağını kullandığı için matris SİMETRİK OLMAYABİLİR
(tek yönlü yollar nedeniyle i->j ile j->i farklı çıkabilir). Projedeki ACO
uygulaması bu durumu desteklemektedir.
"""

import numpy as np
import requests

import config
from core.haversine import haversine_matrisi

OSRM_URL = "https://router.project-osrm.org/table/v1"


def _osrm_matrisi(koordinatlar, profil=config.OSRM_PROFILI):
    """
    OSRM Table servisi ile mesafe (km) ve süre (dakika) matrisi.

    OSRM koordinatları "boylam,enlem" sırasında ve ';' ile ayrılmış bekler.
    """
    # Dikkat: OSRM boylam,enlem sırası kullanır (enlem,boylam değil)
    noktalar = ";".join(f"{lon},{lat}" for lat, lon in koordinatlar)
    adres = f"{OSRM_URL}/{profil}/{noktalar}"

    cevap = requests.get(
        adres,
        params={"annotations": "distance,duration"},
        headers={"User-Agent": config.USER_AGENT},
        timeout=config.ZAMAN_ASIMI,
    )
    cevap.raise_for_status()
    veri = cevap.json()

    if veri.get("code") != "Ok":
        raise RuntimeError(f"OSRM hatası: {veri.get('code')} - {veri.get('message', '')}")

    mesafe = np.array(veri["distances"], dtype=float) / 1000.0   # metre -> km
    sure = np.array(veri["durations"], dtype=float) / 60.0       # saniye -> dakika

    np.fill_diagonal(mesafe, 0.0)
    np.fill_diagonal(sure, 0.0)
    return mesafe, sure


def matrisleri_olustur(koordinatlar, cevrimici=True):
    """
    Mesafe (km) ve süre (dakika) matrislerini üretir.

    Dönüş: (mesafe_matrisi, sure_matrisi, kaynak)
    """
    if cevrimici:
        try:
            mesafe, sure = _osrm_matrisi(koordinatlar)
            return mesafe, sure, "osrm"
        except Exception as hata:
            print(f"OSRM'e ulaşılamadı ({hata}); kuş uçuşu mesafeye geçiliyor.")

    # Yedek: kuş uçuşu mesafe + sabit ortalama hızdan tahmini süre
    mesafe = haversine_matrisi(koordinatlar, config.YOL_KATSAYISI)
    sure = mesafe / config.ORTALAMA_HIZ * 60.0
    return mesafe, sure, "haversine"
