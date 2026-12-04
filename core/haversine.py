"""
core/haversine.py
-----------------
Kuş uçuşu (büyük daire) mesafe hesabı.

Google Maps API anahtarı olmadığında mesafe matrisinin yedek kaynağıdır.
"""

import math

import numpy as np

DUNYA_YARICAPI_KM = 6371.0


def haversine_km(nokta1, nokta2):
    """İki (enlem, boylam) noktası arasındaki kuş uçuşu mesafe (km)."""
    lat1, lon1 = math.radians(nokta1[0]), math.radians(nokta1[1])
    lat2, lon2 = math.radians(nokta2[0]), math.radians(nokta2[1])

    dlat, dlon = lat2 - lat1, lon2 - lon1
    a = math.sin(dlat / 2) ** 2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlon / 2) ** 2
    return DUNYA_YARICAPI_KM * 2 * math.asin(math.sqrt(a))


def haversine_matrisi(koordinatlar, katsayi=1.0):
    """
    Tüm duraklar arası kuş uçuşu mesafe matrisi (km).

    katsayi: kuş uçuşu mesafeyi karayoluna yaklaştıran dolambaçlılık katsayısı.
    """
    n = len(koordinatlar)
    matris = np.zeros((n, n))

    for i in range(n):
        for j in range(i + 1, n):
            d = haversine_km(koordinatlar[i], koordinatlar[j]) * katsayi
            matris[i][j] = matris[j][i] = d   # kuş uçuşu mesafe simetriktir

    return matris
