"""
visual/plotting.py
------------------
Yol ve yakınsama grafikleri.

  rota_haritasi()     -> Folium ile interaktif harita (en kısa yolun çizimi)
  yakinsama_grafigi() -> iterasyonlara göre en kısa mesafe grafiği
  rota_grafigi()      -> rotanın statik çizimi (figure/rota.png için)
  figurleri_kaydet()  -> grafikleri figure/ klasörüne PNG olarak yazar
"""

import matplotlib

matplotlib.use("Agg")          # pencere açmadan çizim yapar
import matplotlib.pyplot as plt
import numpy as np

import config

# Durak türüne göre harita işaretçisi rengi ve ikonu
DURAK_STILI = {
    "merkez":  ("red",    "flag"),
    "fakulte": ("blue",   "graduation-cap"),
    "yurt":    ("green",  "bed"),
    "spor":    ("orange", "futbol-o"),
    "sosyal":  ("purple", "book"),
}


def rota_haritasi(duraklar, koordinatlar, rota):
    """Bulunan en kısa ring rotasını Folium haritası üzerinde çizer."""
    import folium

    enlemler = [c[0] for c in koordinatlar]
    boylamlar = [c[1] for c in koordinatlar]
    merkez = [float(np.mean(enlemler)), float(np.mean(boylamlar))]

    harita = folium.Map(location=merkez, zoom_start=15)

    # Rota çizgisi (ring olduğu için başlangıç durağına geri döner)
    kapali_rota = list(rota) + [rota[0]]
    folium.PolyLine(
        [koordinatlar[i] for i in kapali_rota],
        color="#D62728", weight=4, opacity=0.85,
        tooltip="ACO ile bulunan en kısa ring rotası",
    ).add_to(harita)

    # Duraklar ve ziyaret sırası
    for sira, i in enumerate(rota, start=1):
        renk, ikon = DURAK_STILI.get(duraklar[i]["tur"], ("blue", "info-sign"))
        lat, lng = koordinatlar[i]

        folium.Marker(
            [lat, lng],
            tooltip=f"{sira}. {duraklar[i]['ad']}",
            popup=f"<b>{sira}. durak</b><br>{duraklar[i]['ad']}<br>{lat:.5f}, {lng:.5f}",
            icon=folium.Icon(color=renk, icon=ikon, prefix="fa"),
        ).add_to(harita)

        folium.map.Marker(
            [lat, lng],
            icon=folium.DivIcon(html=(
                '<div style="font-size:11pt;font-weight:700;color:#fff;background:#222;'
                'border-radius:50%;width:22px;height:22px;line-height:22px;'
                f'text-align:center;">{sira}</div>'
            )),
        ).add_to(harita)

    harita.fit_bounds([[min(enlemler), min(boylamlar)], [max(enlemler), max(boylamlar)]])
    return harita


def yakinsama_grafigi(sonuc, birim="km"):
    """İterasyonlara göre en kısa mesafenin nasıl iyileştiğini gösterir."""
    fig, ax = plt.subplots(figsize=(8, 4.2), dpi=120)
    x = range(1, len(sonuc["genel_en_iyi"]) + 1)

    ax.plot(x, sonuc["ortalama"], color="#9CA3AF", lw=1.2, label="Karıncaların ortalaması")
    ax.plot(x, sonuc["iterasyon_en_iyi"], color="#60A5FA", lw=1.2, label="İterasyonun en iyisi")
    ax.plot(x, sonuc["genel_en_iyi"], color="#D62728", lw=2.2, label="Genel en iyi")

    ax.set_xlabel("İterasyon")
    ax.set_ylabel(f"Tur maliyeti ({birim})")
    ax.set_title("ACO yakınsama grafiği")
    ax.grid(alpha=0.25, linestyle="--")
    ax.legend(frameon=False, fontsize=9)
    fig.tight_layout()
    return fig


def rota_grafigi(koordinatlar, rota, adlar, baslik="En kısa ring rotası"):
    """Rotayı enlem/boylam düzleminde matplotlib ile çizer."""
    fig, ax = plt.subplots(figsize=(8, 6.5), dpi=120)

    kapali = list(rota) + [rota[0]]
    xs = [koordinatlar[i][1] for i in kapali]   # boylam
    ys = [koordinatlar[i][0] for i in kapali]   # enlem

    ax.plot(xs, ys, "-", color="#D62728", lw=1.8, zorder=1)
    ax.scatter(xs[:-1], ys[:-1], s=90, color="#1F77B4", zorder=2, edgecolor="white")
    ax.scatter([xs[0]], [ys[0]], s=170, color="#2CA02C", zorder=3,
               edgecolor="white", label="Başlangıç / bitiş")

    for sira, i in enumerate(rota, start=1):
        ax.annotate(f"{sira}. {adlar[i]}", (koordinatlar[i][1], koordinatlar[i][0]),
                    textcoords="offset points", xytext=(7, 5), fontsize=7.5)

    ax.set_xlabel("Boylam")
    ax.set_ylabel("Enlem")
    ax.set_title(baslik)
    ax.grid(alpha=0.25, linestyle="--")
    ax.legend(frameon=False, fontsize=9)
    fig.tight_layout()
    return fig


def figurleri_kaydet(rota_fig, yakinsama_fig):
    """figure/rota.png ve figure/convergence.png olarak kaydeder."""
    rota_yolu = config.FIGURE_DIR / "rota.png"
    yak_yolu = config.FIGURE_DIR / "convergence.png"
    rota_fig.savefig(rota_yolu, bbox_inches="tight")
    yakinsama_fig.savefig(yak_yolu, bbox_inches="tight")
    return str(rota_yolu), str(yak_yolu)
