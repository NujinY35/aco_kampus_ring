"""
config.py
---------
ACO parametre ayarları ve proje geneli sabitler.

Senaryo 7: Üniversite kampüsünde ring seferi yapan otobüsün, fakülteler /
yurtlar / spor kompleksleri gibi 10 durakta durarak en kısa turu atması.

Veri kaynağı: OpenStreetMap (Nominatim + OSRM) - API anahtarı gerektirmez.
"""

from pathlib import Path

# ----- Proje yolları -----
BASE_DIR = Path(__file__).resolve().parent
FIGURE_DIR = BASE_DIR / "figure"
FIGURE_DIR.mkdir(exist_ok=True)

# ----- Senaryo -----
SENARYO_NO = 7
SENARYO_METNI = (
    "Bir üniversitenin kampüsü içinde ring seferi yapan otobüsün; fakülteler, "
    "yurtlar ve spor kompleksleri gibi 10 durakta durarak en kısa sürede tur "
    "atması hedeflenmektedir."
)

# Ring otobüsü turu bu duraktan başlatır ve yine buraya döner
BASLANGIC_DURAGI = 0

# ----- OpenStreetMap servis ayarları -----
# Nominatim ve OSRM kullanım koşulları tanımlayıcı bir User-Agent ister.
USER_AGENT = "aco-kampus-ring/1.0 (universite odevi; iletisim: ogrenci@ornek.edu.tr)"
NOMINATIM_BEKLEME = 1.1     # saniye - Nominatim: saniyede en fazla 1 istek
OSRM_PROFILI = "driving"    # ring otobüsü karayolu kullanır
ZAMAN_ASIMI = 30            # saniye

# İnternet yokken kuş uçuşu mesafeyi karayoluna yaklaştıran katsayı
YOL_KATSAYISI = 1.30
# Kampüs içi ring otobüsünün varsayılan ortalama hızı (km/sa)
ORTALAMA_HIZ = 25.0

# ----- ACO varsayılan parametreleri -----
KARINCA_SAYISI = 20        # her iterasyonda tur kuran karınca adedi
ITERASYON_SAYISI = 100     # toplam iterasyon
ALPHA = 1.0                # feromonun ağırlığı
BETA = 3.0                 # mesafenin (sezgisel bilginin) ağırlığı
BUHARLASMA = 0.5           # rho - feromon buharlaşma oranı
Q = 100.0                  # feromon bırakma sabiti
BASLANGIC_FEROMONU = 1.0   # tau_0
TOHUM = 42                 # tekrarlanabilirlik için rastgelelik tohumu
