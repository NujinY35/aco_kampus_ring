"""
main.py
-------
SENARYO 7 - Kampüs Ring Otobüsü Rota Optimizasyonu (Streamlit arayüzü)

Veri kaynağı: OpenStreetMap
  * Nominatim -> durak koordinatları
  * OSRM      -> duraklar arası karayolu mesafe ve süre matrisi
API anahtarı gerekmez.

Çalıştırmak için:  streamlit run main.py
"""

import numpy as np
import pandas as pd
import streamlit as st

import config
from core.ant_algorithm import KarincaKolonisi, en_yakin_komsu
from core.matrix_utils import matrisleri_olustur
from data.coordinates import DURAKLAR, durak_adlari, koordinatlari_getir
from visual.plotting import (figurleri_kaydet, rota_grafigi, rota_haritasi,
                             yakinsama_grafigi)

st.set_page_config(page_title="Kampüs Ring Rota Optimizasyonu", page_icon="🚌",
                   layout="wide")


@st.cache_data(show_spinner="OpenStreetMap'ten koordinatlar ve mesafeler alınıyor...")
def veriyi_hazirla(cevrimici):
    """Koordinatları ve mesafe/süre matrislerini bir kez hazırlar."""
    koordinatlar, adresler, koordinat_kaynagi, eksikler = koordinatlari_getir(cevrimici)
    mesafe, sure, matris_kaynagi = matrisleri_olustur(koordinatlar, cevrimici)
    return koordinatlar, adresler, koordinat_kaynagi, eksikler, mesafe, sure, matris_kaynagi


# ---------------------------------------------------------------- #
# Başlık
# ---------------------------------------------------------------- #
st.title("🚌 Kampüs Ring Otobüsü Rota Optimizasyonu")
st.caption(f"Senaryo {config.SENARYO_NO} — {config.SENARYO_METNI}")

# ---------------------------------------------------------------- #
# Kenar çubuğu
# ---------------------------------------------------------------- #
with st.sidebar:
    st.header("🌍 Veri Kaynağı")
    cevrimici = st.checkbox(
        "OpenStreetMap'ten canlı veri çek", value=True,
        help="Kapalıyken internet gerekmez; kuş uçuşu mesafelerle çalışılır.",
    )

    st.divider()
    st.header("⚙️ ACO Parametreleri")

    karinca_sayisi = st.slider("Karınca sayısı", 5, 100, config.KARINCA_SAYISI, 1,
                               help="Her iterasyonda tur kuran karınca adedi.")
    iterasyon_sayisi = st.slider("İterasyon sayısı", 10, 500, config.ITERASYON_SAYISI, 10,
                                 help="Koloninin kaç tur deneyeceği.")
    alpha = st.slider("α — feromon ağırlığı", 0.1, 5.0, config.ALPHA, 0.1,
                      help="Büyüdükçe karıncalar geçmiş deneyime daha çok güvenir.")
    beta = st.slider("β — mesafe ağırlığı", 0.1, 10.0, config.BETA, 0.1,
                     help="Büyüdükçe karıncalar yakın durağı seçmeye yönelir.")
    buharlasma = st.slider("ρ — buharlaşma oranı", 0.05, 0.95, config.BUHARLASMA, 0.05,
                           help="Her iterasyonda feromonun ne kadarının yok olacağı.")
    Q = st.slider("Q — feromon sabiti", 10.0, 500.0, config.Q, 10.0,
                  help="Bırakılan feromon miktarını ölçekler.")

    st.divider()
    hedef = st.radio("Optimizasyon hedefi", ["Mesafe (km)", "Süre (dakika)"])

    sabit_tohum = st.checkbox("Sabit rastgelelik tohumu", value=True,
                              help="Açıkken her çalıştırmada aynı sonuç üretilir.")
    tohum = st.number_input("Tohum", 0, 9999, config.TOHUM, disabled=not sabit_tohum)

    st.divider()
    calistir = st.button("🐜 Rotayı Hesapla", type="primary", width="stretch")

# ---------------------------------------------------------------- #
# Veri
# ---------------------------------------------------------------- #
(koordinatlar, adresler, koordinat_kaynagi, eksikler,
 mesafe_m, sure_m, matris_kaynagi) = veriyi_hazirla(cevrimici)
adlar = durak_adlari()

if matris_kaynagi == "osrm":
    st.success(
        "Koordinatlar **OpenStreetMap Nominatim**, duraklar arası karayolu mesafeleri "
        "**OSRM** servisinden alındı."
    )
else:
    st.warning(
        f"Çevrimiçi servislere ulaşılamadı veya kapalı. Uygulama kuş uçuşu (Haversine) "
        f"mesafeleri × {config.YOL_KATSAYISI} katsayısı ile çalışıyor."
    )

if eksikler:
    st.info(
        "OpenStreetMap'te bulunamayan ve yedek konumla temsil edilen duraklar: "
        + ", ".join(eksikler)
    )

sekme_duraklar, sekme_matris, sekme_sonuc = st.tabs(
    ["📍 Duraklar", "📊 Mesafe Matrisi", "🗺️ Sonuç"]
)

# --- Duraklar sekmesi ---
with sekme_duraklar:
    st.subheader("Ring hattının 10 durağı")
    st.dataframe(
        pd.DataFrame({
            "No": range(1, len(DURAKLAR) + 1),
            "Durak": adlar,
            "Tür": [d["tur"] for d in DURAKLAR],
            "Enlem": [round(c[0], 6) for c in koordinatlar],
            "Boylam": [round(c[1], 6) for c in koordinatlar],
            "OSM adresi": adresler,
        }),
        width="stretch", hide_index=True,
    )
    st.caption(f"Başlangıç ve bitiş durağı: **{adlar[config.BASLANGIC_DURAGI]}**")

# --- Matris sekmesi ---
with sekme_matris:
    st.subheader("Duraklar arası karayolu mesafe matrisi (km)")
    st.dataframe(pd.DataFrame(np.round(mesafe_m, 3), index=adlar, columns=adlar),
                 width="stretch")

    kenarlar = mesafe_m[mesafe_m > 0]
    k1, k2, k3, k4 = st.columns(4)
    k1.metric("En kısa kenar", f"{kenarlar.min():.2f} km")
    k2.metric("En uzun kenar", f"{kenarlar.max():.2f} km")
    k3.metric("Ortalama kenar", f"{kenarlar.mean():.2f} km")
    simetrik = np.allclose(mesafe_m, mesafe_m.T, atol=1e-6)
    k4.metric("Matris simetrik mi?", "Evet" if simetrik else "Hayır")
    if not simetrik:
        st.caption(
            "Karayolu mesafeleri tek yönlü yollar nedeniyle simetrik değil; "
            "ACO uygulaması bu durumu desteklemektedir."
        )

    with st.expander("Süre matrisi (dakika)"):
        st.dataframe(pd.DataFrame(np.round(sure_m, 2), index=adlar, columns=adlar),
                     width="stretch")

# --- Sonuç sekmesi ---
with sekme_sonuc:
    if not calistir:
        st.info("Soldaki panelden parametreleri ayarlayıp **🐜 Rotayı Hesapla** düğmesine basın.")
    else:
        sure_modu = hedef.startswith("Süre")
        maliyet_matrisi = sure_m if sure_modu else mesafe_m
        birim = "dakika" if sure_modu else "km"

        cubuk = st.progress(0.0, text="Karıncalar yola çıkıyor...")

        def ilerleme(adim, toplam, en_iyi):
            cubuk.progress(adim / toplam,
                           text=f"İterasyon {adim}/{toplam} — en iyi tur: {en_iyi:.3f} {birim}")

        koloni = KarincaKolonisi(
            maliyet_matrisi,
            karinca_sayisi=karinca_sayisi,
            iterasyon_sayisi=iterasyon_sayisi,
            alpha=alpha, beta=beta, buharlasma=buharlasma, Q=Q,
            tohum=int(tohum) if sabit_tohum else None,
        )
        sonuc = koloni.calistir(ilerleme=ilerleme)
        cubuk.empty()

        greedy = en_yakin_komsu(maliyet_matrisi)
        greedy_maliyet = koloni.tur_maliyeti(greedy)
        kazanc = (greedy_maliyet - sonuc["maliyet"]) / greedy_maliyet * 100

        m1, m2, m3, m4 = st.columns(4)
        m1.metric(f"ACO en kısa tur ({birim})", f"{sonuc['maliyet']:.3f}")
        m2.metric(f"En yakın komşu ({birim})", f"{greedy_maliyet:.3f}")
        m3.metric("Kazanç", f"%{kazanc:.1f}")
        m4.metric("Hesaplama süresi", f"{sonuc['sure_sn']:.2f} sn")

        st.subheader("Önerilen ring sırası")
        st.markdown(
            "  →  ".join(f"**{i+1}.** {adlar[d]}" for i, d in enumerate(sonuc["rota"]))
            + f"  →  **{adlar[sonuc['rota'][0]]}** (başa dönüş)"
        )

        st.subheader("En kısa yolun harita üzerinde gösterimi")
        try:
            from streamlit_folium import st_folium
            st_folium(rota_haritasi(DURAKLAR, koordinatlar, sonuc["rota"]),
                      height=520, use_container_width=True, returned_objects=[])
        except ImportError:
            st.error("`streamlit-folium` kurulu değil:  pip install streamlit-folium")

        st.subheader("İterasyonlara göre en kısa mesafenin değişimi")
        yak_fig = yakinsama_grafigi(sonuc, birim)
        st.pyplot(yak_fig, width="stretch")

        with st.expander("Rotanın statik çizimi ve grafikleri kaydetme"):
            rot_fig = rota_grafigi(koordinatlar, sonuc["rota"], adlar)
            st.pyplot(rot_fig, width="stretch")
            if st.button("figure/ klasörüne PNG olarak kaydet"):
                yollar = figurleri_kaydet(rot_fig, yak_fig)
                st.success(f"Kaydedildi: {yollar[0]} , {yollar[1]}")

        with st.expander("İterasyon bazlı sonuç tablosu"):
            st.dataframe(
                pd.DataFrame({
                    "İterasyon": range(1, len(sonuc["genel_en_iyi"]) + 1),
                    f"İterasyonun en iyisi ({birim})": np.round(sonuc["iterasyon_en_iyi"], 4),
                    f"Karınca ortalaması ({birim})": np.round(sonuc["ortalama"], 4),
                    f"Genel en iyi ({birim})": np.round(sonuc["genel_en_iyi"], 4),
                }),
                width="stretch", hide_index=True,
            )

st.divider()
st.caption(
    "Karınca Kolonisi Optimizasyonu ile Gezgin Satıcı Problemi çözümü • "
    "Veri: © OpenStreetMap katkıcıları (Nominatim & OSRM)"
)
