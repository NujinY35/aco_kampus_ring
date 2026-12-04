# 🚌 Kampüs Ring Otobüsü Rota Optimizasyonu — Karınca Kolonisi Optimizasyonu (ACO)

**Senaryo 7:** Bir üniversitenin kampüsü içinde ring seferi yapan otobüsün; fakülteler,
yurtlar ve spor kompleksleri gibi **10 durakta** durarak **en kısa sürede tur atması**
hedeflenmektedir.

Proje, duraklar arasındaki gerçek **karayolu mesafelerini OpenStreetMap** servislerinden
alır, problemi bir **Gezgin Satıcı Problemi (TSP)** olarak modeller, **Karınca Kolonisi
Optimizasyonu (ACO)** ile en kısa kapalı turu bulur ve sonucu **Streamlit** arayüzünde
harita ve grafiklerle sunar.

> **API anahtarı, kredi kartı veya faturalandırma hesabı gerekmez.**
> Ödev metninde Google Maps API önerilmişti; ancak Google Maps Platform artık
> Türkiye'de faturalandırma hesabına ön ödeme zorunluluğu getirmektedir. Ders
> kapsamında OpenStreetMap tabanlı servislerin kullanılmasına izin verilmiştir.
> Nominatim ve OSRM aynı işi görür: gerçek adres araması ve gerçek karayolu mesafesi.

---

## 1. Problem

Ring otobüsü **Kampüs Ana Giriş / Rektörlük** durağından çıkar, 10 durağın tamamına
**birer kez** uğrar ve **yine başlangıç durağına döner**.

| | |
|---|---|
| Durak sayısı | n = 10 |
| Farklı tur sayısı | (n−1)! / 2 = **181.440** |
| Amaç | Kapalı turun toplam **mesafesini (km)** veya **süresini (dakika)** en küçüklemek |
| Yöntem | Karınca Kolonisi Optimizasyonu (Ant System) |
| Koordinatlar | OpenStreetMap **Nominatim** (geocoding) |
| Mesafe matrisi | **OSRM** — Open Source Routing Machine (karayolu mesafesi ve süresi) |

### Ring hattının durakları

Duraklar **Isparta Uygulamalı Bilimler Üniversitesi Çünür yerleşkesi** esas alınarak
seçilmiştir.

| # | Durak | Tür |
|---|-------|-----|
| 1 | Kampüs Ana Giriş / Rektörlük | başlangıç–bitiş |
| 2 | Teknoloji Fakültesi | akademik |
| 3 | Ziraat Fakültesi | akademik |
| 4 | Orman Fakültesi | akademik |
| 5 | Isparta Meslek Yüksekokulu | akademik |
| 6 | Merkez Kütüphane | sosyal tesis |
| 7 | KYK Erkek Öğrenci Yurdu | yurt |
| 8 | KYK Kız Öğrenci Yurdu | yurt |
| 9 | Kapalı Spor Salonu | spor |
| 10 | Stadyum / Spor Kompleksi | spor |

> Durak listesi yalnızca `data/coordinates.py` içindeki `DURAKLAR` listesinden yönetilir.
> Her durak için birden fazla arama metni tanımlıdır; Nominatim'de ilk bulunan sonuç
> kullanılır, hiçbiri bulunamazsa listedeki yedek konuma düşülür ve bu durum arayüzde
> bildirilir.

---

## 2. Kurulum

```bash
git clone https://github.com/kullanici_adi/aco_kampus_ring.git
cd aco_kampus_ring

python -m venv .venv
# Windows:        .venv\Scripts\activate
# macOS / Linux:  source .venv/bin/activate

pip install -r requirements.txt
```

Hepsi bu — yapılandırılacak anahtar veya hesap yok.

### Gizlilik ve güvenlik

Bu proje **hiçbir API anahtarı kullanmaz**; Nominatim ve OSRM açık servislerdir, bu
yüzden kaynak kodda, yapılandırma dosyalarında veya commit geçmişinde saklanması
gereken bir gizli bilgi yoktur.

Buna rağmen `.gitignore` dosyası, ileride bir anahtar eklenmesi ihtimaline karşı
şunları koruma altına alır:

```gitignore
.env
.env.*
.streamlit/secrets.toml
*.key
credentials.json
```

Projeye sonradan bir servis anahtarı eklenirse, anahtar **koda değil** `.env`
dosyasına yazılmalı ve `os.getenv("ANAHTAR_ADI")` ile okunmalıdır; `.gitignore`
zaten o dosyanın repoya gitmesini engeller.

`figure/` klasörü de yoksayılır: içindeki PNG'ler her çalıştırmada yeniden
üretilen çıktılardır, kaynak dosya değildir.

---

## 3. Çalıştırma

```bash
python -m streamlit run main.py
```

Tarayıcıda `http://localhost:8501` açılır.

İnternet bağlantısı yoksa kenar çubuğundaki **"OpenStreetMap'ten canlı veri çek"**
kutusunu kapatın; uygulama kuş uçuşu (Haversine) mesafelerini `1.30` dolambaçlılık
katsayısıyla kullanarak çalışmaya devam eder.

Teslim notebook'u için:

```bash
jupyter notebook ACO_Kampus_Ring_Senaryo7.ipynb
```

---

## 4. Proje yapısı

```
aco_kampus_ring/
│
├── main.py                          # Streamlit ana uygulama dosyası
├── config.py                        # ACO parametreleri ve servis ayarları
├── requirements.txt                 # Gerekli kütüphaneler listesi
├── .gitignore
│
├── data/
│   └── coordinates.py               # Durak verileri + Nominatim geocoding
│
├── core/
│   ├── haversine.py                 # Kuş uçuşu mesafe (yedek kaynak)
│   ├── matrix_utils.py              # OSRM ile karayolu mesafe matrisi
│   └── ant_algorithm.py             # ACO algoritması
│
├── visual/
│   └── plotting.py                  # Yol ve yakınsama grafikleri
│
├── figure/
│   ├── rota.png
│   └── convergence.png
│
├── ACO_Kampus_Ring_Senaryo7.ipynb   # Teslim notebook'u
└── README.md
```

---

## 5. Veri kaynakları

### Nominatim (koordinatlar)
OpenStreetMap'in ücretsiz adres arama servisi. Kullanım koşulları iki şey ister ve
ikisi de kodda uygulanmıştır:
* isteklere **tanımlayıcı bir User-Agent** başlığı eklenmesi (`config.USER_AGENT`),
* **saniyede en fazla 1 istek** atılması (`config.NOMINATIM_BEKLEME`).

### OSRM (mesafe matrisi)
OpenStreetMap yol ağı üzerinde rota hesaplayan açık kaynaklı motor. `table` servisi
10 × 10 mesafe ve süre matrisinin tamamını **tek istekte** döndürür:

```
https://router.project-osrm.org/table/v1/driving/{boylam,enlem;...}?annotations=distance,duration
```

OSRM gerçek yol ağını kullandığı için **matris simetrik olmayabilir** — tek yönlü yollar
nedeniyle A→B ile B→A farklı çıkabilir. Projedeki ACO uygulaması bu durumu
desteklemektedir.

---

## 6. ACO algoritması nasıl çalışıyor?

Tüm algoritma `core/ant_algorithm.py` içindeki `KarincaKolonisi` sınıfındadır.

**1) Başlangıç.** Her kenara eşit miktarda feromon konur (`τ₀ = 1`).

**2) Tur kurma.** Her karınca, `i` durağından gitmediği `j` durağına şu olasılıkla gider:

```
P(i→j) = (τ_ij^α · η_ij^β) / Σ_k (τ_ik^α · η_ik^β)
```

- `τ_ij` : kenardaki feromon → sürünün geçmiş deneyimi
- `η_ij = 1 / mesafe_ij` : sezgisel bilgi → yakın durak daha cazip
- `α` : feromonun ağırlığı, `β` : mesafenin ağırlığı

Seçim **rulet tekerleği** ile yapılır; kısa kenarlar daha olasıdır ama uzun kenarların
da şansı vardır (keşif davranışı, yerel optimuma takılmayı önler).

**3) Buharlaşma.** `τ_ij ← (1 − ρ) · τ_ij` — kötü çözümler zamanla unutulur.

**4) Feromon bırakma (ant-cycle).** Her karınca gezdiği kenarlara `Q / tur_uzunluğu`
kadar feromon bırakır. **Kısa tur bulan karınca daha çok feromon bırakır**, böylece iyi
kenarlar bir sonraki iterasyonda daha çok tercih edilir.

**5) Durdurma.** İterasyon sayısı dolunca bulunan en kısa tur döndürülür.

### Parametreler

Hem `config.py` içinden hem de **Streamlit arayüzündeki kaydırıcılardan** değiştirilebilir:

| Parametre | Varsayılan | Etkisi |
|-----------|-----------|--------|
| Karınca sayısı | 20 | Çok olması aramayı genişletir, süreyi uzatır |
| İterasyon sayısı | 100 | Yakınsama için gereken tur sayısı |
| α (alpha) | 1.0 | Büyükse sürü deneyimine bağlılık, erken yakınsama riski |
| β (beta) | 3.0 | Büyükse açgözlü davranış |
| ρ (buharlaşma) | 0.5 | Düşükse yerel optimuma takılır, yüksekse bilgi unutulur |
| Q | 100 | Bırakılan feromon miktarını ölçekler |
| Tohum (seed) | 42 | Sabitlenirse sonuçlar tekrarlanabilir olur |

---

## 7. Arayüz

| Sekme | İçerik |
|-------|--------|
| **📍 Duraklar** | 10 durağın adı, türü, Nominatim'den gelen enlem/boylam ve OSM adresi |
| **📊 Mesafe Matrisi** | 10×10 karayolu mesafe matrisi (km), süre matrisi (dk), özet istatistikler |
| **🗺️ Sonuç** | En kısa rota, Folium haritası, yakınsama grafiği, iterasyon tablosu |

Ek olarak:

- **Mesafe (km)** veya **Süre (dakika)** hedefi seçilebilir.
- Sonuç **en yakın komşu (greedy)** sezgiseliyle karşılaştırılıp yüzde kazanç gösterilir.
- Grafikler tek tuşla `figure/rota.png` ve `figure/convergence.png` olarak kaydedilir.

---

## 8. Örnek sonuç

Varsayılan parametrelerle (20 karınca, 100 iterasyon, α=1, β=3, ρ=0.5):

| Yöntem | Tur uzunluğu | Süre | Denenen tur sayısı |
|--------|--------------|------|--------------------|
| En yakın komşu (greedy) | 8.383 km | ~0 sn | 1 |
| **Karınca Kolonisi (ACO)** | **7.181 km** | **0.20 sn** | 2.000 |
| Kaba kuvvet (kesin optimum) | 7.181 km | ~3 sn | 362.880 |

- ACO, greedy sezgiseline göre **%14.3 daha kısa** bir tur bulmuştur.
- ACO, **kesin optimumu** kaba kuvvetin yaklaşık **15'te biri sürede** yakalamıştır.
- 10 farklı rastgelelik tohumuyla yapılan denemede **10/10 oranında** kesin optimum
  bulunmuştur (doğrulama kodu teslim notebook'undadır).

> Yukarıdaki değerler yedek (Haversine) veriyle alınmıştır. OSRM'den gelen gerçek
> karayolu mesafeleriyle sayılar değişir; ACO ↔ greedy karşılaştırması ve yakınsama
> davranışı aynı kalır.

> **Grafikler nerede?** Hocanın yönergesi gereği `figure/` klasörü `.gitignore`
> içindedir, bu yüzden PNG'ler repoda tutulmaz. Rotanın haritası, statik çizimi ve
> yakınsama grafiği iki yerde görülebilir:
> * **Teslim notebook'unda** (`ACO_Kampus_Ring_Senaryo7.ipynb`) — çıktılarıyla birlikte kayıtlıdır,
> * **Streamlit arayüzünde** — uygulama çalıştırıldığında canlı olarak üretilir ve
>   "Rotanın statik çizimi ve grafikleri kaydetme" bölümünden `figure/` klasörüne
>   PNG olarak kaydedilebilir.

---

## 9. Kullanılan teknolojiler

**Python 3.10+** · Streamlit · Folium + streamlit-folium · OpenStreetMap
(Nominatim & OSRM) · NumPy · Pandas · Matplotlib · Requests

Harita altlığı ve yol verisi © OpenStreetMap katkıcıları.

---

## 10. Geliştirilebilecek yönler

- ACO çıktısına **2-opt yerel arama** eklenerek büyük durak sayılarında iyileştirme
- Saate göre değişen trafik verisiyle dinamik süre matrisi
- Birden fazla ring aracı için **Araç Rotalama Problemi (VRP)** uyarlaması
