"""
core/ant_algorithm.py
---------------------
KARINCA KOLONİSİ OPTİMİZASYONU (Ant Colony Optimization - ACO)
Gezgin Satıcı Problemi (TSP) için "Ant System" uygulaması.

Algoritmanın adımları
---------------------
1. Her kenara eşit miktarda feromon (tau_0) konur.
2. Her iterasyonda karıncalar başlangıç durağından çıkıp bütün durakları
   birer kez gezer ve başlangıca döner.
3. Karınca, i durağından j durağına gitme olasılığını şöyle hesaplar:

       P(i->j) = (tau_ij^alpha * eta_ij^beta) / toplam(tau_ik^alpha * eta_ik^beta)

   tau_ij : kenardaki feromon (sürünün geçmiş deneyimi)
   eta_ij : 1 / mesafe_ij  (yakın durak daha cazip)
   alpha  : feromonun ağırlığı
   beta   : mesafenin ağırlığı
4. Tüm karıncalar bitince feromon buharlaşır:  tau = (1 - rho) * tau
5. Her karınca gezdiği kenarlara Q / tur_uzunlugu kadar feromon bırakır.
   Kısa tur bulan karınca daha çok feromon bırakır.
6. İterasyonlar bitince bulunan en kısa tur döndürülür.
"""

import time

import numpy as np

import config


class KarincaKolonisi:
    """TSP'yi karınca kolonisi optimizasyonu ile çözer."""

    def __init__(
        self,
        maliyet_matrisi,
        karinca_sayisi=config.KARINCA_SAYISI,
        iterasyon_sayisi=config.ITERASYON_SAYISI,
        alpha=config.ALPHA,
        beta=config.BETA,
        buharlasma=config.BUHARLASMA,
        Q=config.Q,
        baslangic=config.BASLANGIC_DURAGI,
        tohum=config.TOHUM,
    ):
        self.maliyet = np.asarray(maliyet_matrisi, dtype=float)
        self.n = len(self.maliyet)

        self.karinca_sayisi = int(karinca_sayisi)
        self.iterasyon_sayisi = int(iterasyon_sayisi)
        self.alpha = float(alpha)
        self.beta = float(beta)
        self.rho = float(buharlasma)
        self.Q = float(Q)
        self.baslangic = int(baslangic)

        self.rng = np.random.default_rng(tohum)

        # Feromon matrisi: başlangıçta tüm kenarlarda eşit
        self.feromon = np.full((self.n, self.n), config.BASLANGIC_FEROMONU)

        # Sezgisel bilgi: eta = 1 / mesafe  (sıfıra bölmeyi engellemek için köşegen inf)
        guvenli = self.maliyet.copy()
        np.fill_diagonal(guvenli, np.inf)
        self.eta = 1.0 / guvenli

    # ---------------------------------------------------------- #
    def tur_maliyeti(self, rota):
        """Kapalı turun toplam maliyeti (son duraktan başlangıca dönüş dahil)."""
        toplam = sum(self.maliyet[rota[k]][rota[k + 1]] for k in range(len(rota) - 1))
        return float(toplam + self.maliyet[rota[-1]][rota[0]])

    # ---------------------------------------------------------- #
    def _sonraki_durak(self, mevcut, kalanlar):
        """Olasılıksal seçim (rulet tekerleği) ile bir sonraki durağı belirler."""
        cazibe = (self.feromon[mevcut, kalanlar] ** self.alpha) * \
                 (self.eta[mevcut, kalanlar] ** self.beta)

        toplam = cazibe.sum()
        if toplam <= 0:
            return int(self.rng.choice(kalanlar))

        return int(self.rng.choice(kalanlar, p=cazibe / toplam))

    # ---------------------------------------------------------- #
    def _tur_olustur(self):
        """Tek bir karıncanın tüm durakları gezmesi."""
        rota = [self.baslangic]
        kalanlar = [d for d in range(self.n) if d != self.baslangic]

        while kalanlar:
            sonraki = self._sonraki_durak(rota[-1], kalanlar)
            rota.append(sonraki)
            kalanlar.remove(sonraki)

        return rota

    # ---------------------------------------------------------- #
    def _feromon_guncelle(self, rotalar, maliyetler):
        """Buharlaşma + karıncaların feromon bırakması (ant-cycle)."""
        self.feromon *= (1.0 - self.rho)          # buharlaşma

        for rota, maliyet in zip(rotalar, maliyetler):
            birakilan = self.Q / maliyet
            for k in range(len(rota) - 1):
                self.feromon[rota[k]][rota[k + 1]] += birakilan
            self.feromon[rota[-1]][rota[0]] += birakilan

    # ---------------------------------------------------------- #
    def calistir(self, ilerleme=None):
        """
        ACO döngüsünü çalıştırır.

        ilerleme: Streamlit ilerleme çubuğu için isteğe bağlı fonksiyon
                  -> f(adim, toplam, o_anki_en_iyi)

        Dönüş: sonuçların tutulduğu sözlük
        """
        baslangic_zamani = time.perf_counter()

        en_iyi_rota, en_iyi_maliyet = None, float("inf")
        iterasyon_en_iyi, genel_en_iyi, ortalama = [], [], []

        for it in range(self.iterasyon_sayisi):
            rotalar, maliyetler = [], []

            # Tüm karıncalar turunu kurar
            for _ in range(self.karinca_sayisi):
                rota = self._tur_olustur()
                maliyet = self.tur_maliyeti(rota)
                rotalar.append(rota)
                maliyetler.append(maliyet)

                if maliyet < en_iyi_maliyet:
                    en_iyi_rota, en_iyi_maliyet = rota.copy(), maliyet

            # İstatistikleri kaydet
            iterasyon_en_iyi.append(min(maliyetler))
            ortalama.append(float(np.mean(maliyetler)))
            genel_en_iyi.append(en_iyi_maliyet)

            # Feromonu güncelle
            self._feromon_guncelle(rotalar, maliyetler)

            if ilerleme is not None:
                ilerleme(it + 1, self.iterasyon_sayisi, en_iyi_maliyet)

        return {
            "rota": en_iyi_rota,
            "maliyet": en_iyi_maliyet,
            "iterasyon_en_iyi": iterasyon_en_iyi,
            "genel_en_iyi": genel_en_iyi,
            "ortalama": ortalama,
            "sure_sn": time.perf_counter() - baslangic_zamani,
        }


def en_yakin_komsu(maliyet_matrisi, baslangic=config.BASLANGIC_DURAGI):
    """
    En yakın komşu (greedy) sezgiseli.
    ACO'nun ne kadar iyileştirme sağladığını göstermek için karşılaştırma amaçlı.
    """
    n = len(maliyet_matrisi)
    rota = [baslangic]
    kalanlar = [d for d in range(n) if d != baslangic]

    while kalanlar:
        mevcut = rota[-1]
        sonraki = min(kalanlar, key=lambda j: maliyet_matrisi[mevcut][j])
        rota.append(sonraki)
        kalanlar.remove(sonraki)

    return rota
