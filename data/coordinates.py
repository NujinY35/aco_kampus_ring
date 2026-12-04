"""
data/coordinates.py
-------------------
Ring hattının 10 durağı ve koordinatların **OpenStreetMap Nominatim** servisi
ile alınması.

Nominatim, OpenStreetMap'in ücretsiz adres arama (geocoding) servisidir:
API anahtarı, kredi kartı veya faturalandırma hesabı gerektirmez.
Kullanım koşulları gereği isteklere tanımlayıcı bir User-Agent başlığı eklenir
ve saniyede en fazla 1 istek atılır.

Duraklar Isparta Uygulamalı Bilimler Üniversitesi Çünür yerleşkesinden
seçilmiştir: 1 merkez, 4 akademik birim, 1 kütüphane, 2 öğrenci yurdu,
2 spor tesisi.

Her durak için birden fazla arama metni tanımlanmıştır; ilk bulunan sonuç
kullanılır. Hiçbiri bulunamazsa o durak için yedek konum kullanılır.
"""

import time

import requests

import config

NOMINATIM_URL = "https://nominatim.openstreetmap.org/search"

# Aramaları kampüs çevresine yönlendiren kutu: (sol, üst, sağ, alt)
# Çünür yerleşkesi ve yakın çevresi
VIEWBOX = "30.500,37.860,30.560,37.815"

# "ad"       -> harita ve tablolarda görünen kısa isim
# "sorgular" -> sırayla denenecek arama metinleri
# "tur"      -> durak tipi (harita ikonu için)
# "yaklasik" -> hiçbir arama sonuç vermezse kullanılacak yedek konum
DURAKLAR = [
    {"ad": "Kampüs Ana Giriş / Rektörlük",
     "sorgular": ["Isparta Uygulamalı Bilimler Üniversitesi, Çünür, Isparta",
                  "Isparta Uygulamalı Bilimler Üniversitesi Rektörlük",
                  "Süleyman Demirel Üniversitesi Rektörlük, Isparta"],
     "tur": "merkez",  "yaklasik": (37.8358, 30.5290)},

    {"ad": "Teknoloji Fakültesi",
     "sorgular": ["Teknoloji Fakültesi, Çünür, Isparta",
                  "Isparta Uygulamalı Bilimler Üniversitesi Teknoloji Fakültesi",
                  "Teknoloji Fakültesi Isparta"],
     "tur": "fakulte", "yaklasik": (37.8341, 30.5372)},

    {"ad": "Ziraat Fakültesi",
     "sorgular": ["Ziraat Fakültesi, Çünür, Isparta",
                  "Isparta Uygulamalı Bilimler Üniversitesi Ziraat Fakültesi",
                  "Ziraat Fakültesi Isparta"],
     "tur": "fakulte", "yaklasik": (37.8429, 30.5285)},

    {"ad": "Orman Fakültesi",
     "sorgular": ["Orman Fakültesi, Çünür, Isparta",
                  "Isparta Uygulamalı Bilimler Üniversitesi Orman Fakültesi",
                  "Orman Fakültesi Isparta"],
     "tur": "fakulte", "yaklasik": (37.8447, 30.5348)},

    {"ad": "Isparta Meslek Yüksekokulu",
     "sorgular": ["Isparta Meslek Yüksekokulu, Çünür, Isparta",
                  "Meslek Yüksekokulu, Çünür, Isparta",
                  "Mühendislik Fakültesi, Çünür, Isparta"],
     "tur": "fakulte", "yaklasik": (37.8392, 30.5331)},

    {"ad": "Merkez Kütüphane",
     "sorgular": ["Merkez Kütüphane, Çünür, Isparta",
                  "Üniversite Kütüphanesi, Çünür, Isparta",
                  "Kütüphane, Çünür, Isparta"],
     "tur": "sosyal",  "yaklasik": (37.8375, 30.5309)},

    {"ad": "KYK Erkek Öğrenci Yurdu",
     "sorgular": ["Çünür Erkek Öğrenci Yurdu, Isparta",
                  "KYK Erkek Öğrenci Yurdu, Isparta",
                  "Erkek Öğrenci Yurdu, Çünür, Isparta"],
     "tur": "yurt",    "yaklasik": (37.8311, 30.5261)},

    {"ad": "KYK Kız Öğrenci Yurdu",
     "sorgular": ["Çünür Kız Öğrenci Yurdu, Isparta",
                  "KYK Kız Öğrenci Yurdu, Isparta",
                  "Kız Öğrenci Yurdu, Çünür, Isparta"],
     "tur": "yurt",    "yaklasik": (37.8289, 30.5327)},

    {"ad": "Kapalı Spor Salonu",
     "sorgular": ["Kapalı Spor Salonu, Çünür, Isparta",
                  "Üniversite Spor Salonu, Isparta",
                  "Spor Salonu, Çünür, Isparta"],
     "tur": "spor",    "yaklasik": (37.8404, 30.5248)},

    {"ad": "Stadyum / Spor Kompleksi",
     "sorgular": ["Üniversite Stadyumu, Çünür, Isparta",
                  "Stadyum, Çünür, Isparta",
                  "Spor Kompleksi, Çünür, Isparta"],
     "tur": "spor",    "yaklasik": (37.8333, 30.5218)},
]


def durak_adlari():
    """Durakların kısa adlarını sırayla döndürür."""
    return [d["ad"] for d in DURAKLAR]


def _nominatim_ara(sorgu):
    """
    Bir adresi Nominatim ile (enlem, boylam, tam adres) bilgisine çevirir.
    Bulunamazsa None döndürür.
    """
    params = {
        "q": sorgu,
        "format": "json",
        "limit": 1,
        "countrycodes": "tr",
        "accept-language": "tr",
        "viewbox": VIEWBOX,      # sonuçları kampüs çevresine yönlendir
    }
    cevap = requests.get(NOMINATIM_URL, params=params,
                         headers={"User-Agent": config.USER_AGENT},
                         timeout=config.ZAMAN_ASIMI)
    cevap.raise_for_status()
    sonuclar = cevap.json()

    if not sonuclar:
        return None

    ilk = sonuclar[0]
    return float(ilk["lat"]), float(ilk["lon"]), ilk.get("display_name", sorgu)


def koordinatlari_getir(cevrimici=True):
    """
    10 durağın koordinatlarını döndürür.

    cevrimici=True  -> Nominatim'den canlı olarak alır (önerilen)
    cevrimici=False -> dosyadaki yedek konumları kullanır (internet yokken)

    Dönüş: (koordinatlar, adresler, kaynak, bulunamayanlar)
    """
    if not cevrimici:
        return ([d["yaklasik"] for d in DURAKLAR],
                [d["sorgular"][0] + "  (yedek konum)" for d in DURAKLAR],
                "yedek", [])

    koordinatlar, adresler, bulunamayanlar = [], [], []
    ilk_istek = True

    for d in DURAKLAR:
        bulundu = None

        # Arama metinlerini sırayla dene, ilk bulunanı kullan
        for sorgu in d["sorgular"]:
            if not ilk_istek:
                time.sleep(config.NOMINATIM_BEKLEME)   # saniyede 1 istek kuralı
            ilk_istek = False

            try:
                bulundu = _nominatim_ara(sorgu)
            except Exception:
                bulundu = None

            if bulundu is not None:
                break

        if bulundu is None:
            koordinatlar.append(d["yaklasik"])
            adresler.append(d["sorgular"][0] + "  (yedek konum - OSM'de bulunamadı)")
            bulunamayanlar.append(d["ad"])
        else:
            lat, lon, adres = bulundu
            koordinatlar.append((lat, lon))
            adresler.append(adres)

    return koordinatlar, adresler, "nominatim", bulunamayanlar
