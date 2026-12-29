"""BeachSafe harita uygulamasi (Asama 5, Gorev 2): yagmur sonrasi onerilen bekleme ve istasyon kirliligi.
Okur : uygulama_veri.py uzerinden cikti/ altindaki uc kucuk ozet tablo (ham veri okunmaz)
Yazar: hicbir sey
Kullanim: streamlit run uygulama/harita.py

Iki gorunum:
  Onerilen bekleme : renk ana sonuc tablosundaki sinif (istasyonun tipinin grup sonucu), acilir kutuda gun.
  Kirlilik ve kume: renk kis kuru referansina gore kirlilik seviyesi, acilir kutuda kume adi.
"""
import html

import folium
import streamlit as st
import streamlit.components.v1 as bilesenler

from uygulama_veri import (BUYUK_YAGIS, KIRLILIK_ADLARI, KIRLILIK_RENKLERI, SINIF_ADLARI, SINIF_RENKLERI,
                           TIP_ADLARI, UYARI, YAGIS_SINIFLARI, belirsizlik_notlari, bekleme_metni, grup_satiri,
                           kirlilik_metni, kirlilik_rengi, sinif_rengi, tablolari_oku)

GORUNUMLER = ["Önerilen bekleme", "Kirlilik ve küme"]
SECILI_YAKINLIK = 13
NOKTA_YARICAPI = 6
HARITA_YUKSEKLIGI = 620


@st.cache_data
def verileri_yukle():
    """Ozet tablolari bir kez okur; Streamlit her etkilesimde betigi bastan calistirir."""
    return tablolari_oku()


def secimleri_al(istasyonlar):
    """Kenar cubugundaki secimler: gorunum, yagis sinifi, ilk yagis ve aranan istasyon."""
    st.sidebar.header("Seçimler")
    gorunum = st.sidebar.radio("Görünüm", GORUNUMLER)
    yagis_adi = st.sidebar.radio("Yağış sınıfı", list(YAGIS_SINIFLARI))
    miktar = YAGIS_SINIFLARI[yagis_adi]
    # Ana sonuc tablosu sezonun ilk yagisini yalniz buyuk yagis icin veriyor; digerlerinde secim kapali.
    ilk_mi = st.sidebar.checkbox("Sezonun ilk yağışı", disabled=miktar != BUYUK_YAGIS)
    if miktar != BUYUK_YAGIS:
        st.sidebar.caption("Sezonun ilk yağışı ana sonuç tablosunda yalnızca büyük yağış için var.")
        ilk_mi = False
    secenekler = ["(hiçbiri)"] + [f"{ad} ({kod})" for ad, kod in zip(istasyonlar["ad"], istasyonlar["kod"])]
    aranan = st.sidebar.selectbox("İstasyon ara", secenekler)
    secili_sira = None if aranan == "(hiçbiri)" else secenekler.index(aranan) - 1
    return gorunum, yagis_adi, miktar, "ilk yagis" if ilk_mi else "diger", secili_sira


def acilir_kutu(istasyon, satir, senaryo_adi):
    """Bir istasyonun acilir kutu HTML'i. Metinler kaynak tablodan geldigi icin kacirilir."""
    notlar = "".join(f"<li>{html.escape(not_metni)}</li>" for not_metni in belirsizlik_notlari(istasyon, satir))
    satirlar = [
        ("Ad", f"{istasyon['ad']} ({istasyon['kod']}), {istasyon['ilce']}"),
        ("Tip", TIP_ADLARI[istasyon["tip"]]),
        ("Kirlilik", kirlilik_metni(istasyon)),
        ("Küme", istasyon["kume_adi"]),
        ("Senaryo", senaryo_adi),
        ("Önerilen bekleme", bekleme_metni(satir)),
    ]
    govde = "".join(f"<tr><th style='text-align:left;padding-right:8px;vertical-align:top'>{html.escape(baslik)}"
                    f"</th><td>{html.escape(str(deger))}</td></tr>" for baslik, deger in satirlar)
    return (f"<div style='font-family:sans-serif;font-size:13px;width:300px'><table>{govde}</table>"
            f"<p style='margin:8px 0 2px'><b>Belirsizlik notu</b></p>"
            f"<ul style='margin:0;padding-left:18px'>{notlar}</ul></div>")


def harita_kur(istasyonlar, gruplar, gorunum, miktar, ilk, senaryo_adi, secili_sira):
    """OpenStreetMap altligi uzerinde her istasyon bir nokta. Secili istasyon ortalanir ve kutusu acik gelir."""
    # folium'un varsayilan OpenStreetMap katmani atif satirini (© OpenStreetMap contributors) kendisi ekler.
    if secili_sira is None:
        harita = folium.Map(tiles="OpenStreetMap")
        # Kuzey ve guney kiyisindaki butun istasyonlar ilk acilista gorunsun.
        harita.fit_bounds([[istasyonlar["enlem"].min(), istasyonlar["boylam"].min()],
                           [istasyonlar["enlem"].max(), istasyonlar["boylam"].max()]])
    else:
        secili = istasyonlar.iloc[secili_sira]
        harita = folium.Map(location=[secili["enlem"], secili["boylam"]], zoom_start=SECILI_YAKINLIK,
                            tiles="OpenStreetMap")
    for sira, istasyon in istasyonlar.iterrows():
        satir = grup_satiri(gruplar, istasyon["tip"], miktar, ilk)
        if gorunum == GORUNUMLER[0]:
            renk = sinif_rengi(None if satir is None else satir["sinif"])
            ipucu = f"{istasyon['ad']}: {bekleme_metni(satir)}"
        else:
            renk = kirlilik_rengi(istasyon["kirlilik"])
            ipucu = f"{istasyon['ad']}: kirlilik {KIRLILIK_ADLARI[istasyon['kirlilik']]}, {istasyon['kume_adi']}"
        kutu = folium.Popup(acilir_kutu(istasyon, satir, senaryo_adi), max_width=340, show=sira == secili_sira)
        folium.CircleMarker(location=[istasyon["enlem"], istasyon["boylam"]], radius=NOKTA_YARICAPI, color="#333333",
                            weight=1, fill=True, fill_color=renk, fill_opacity=0.9, tooltip=html.escape(ipucu),
                            popup=kutu).add_to(harita)
    return harita


def gosterge(istasyonlar, gruplar, gorunum, miktar, ilk):
    """Renk aciklamasi ve her renkteki istasyon sayisi."""
    if gorunum == GORUNUMLER[0]:
        siniflar = [grup_satiri(gruplar, tip, miktar, ilk) for tip in istasyonlar["tip"]]
        etiketler = ["grup sonucu yok" if satir is None else satir["sinif"] for satir in siniflar]
        sayilar = {sinif: etiketler.count(sinif) for sinif in SINIF_RENKLERI}
        ogeler = [(SINIF_RENKLERI[sinif], SINIF_ADLARI[sinif], sayilar[sinif]) for sinif in SINIF_RENKLERI]
        tipsiz = etiketler.count("grup sonucu yok")
        if tipsiz:
            ogeler.append((sinif_rengi(None), "tipi belirlenemedi", tipsiz))
    else:
        sayilar = istasyonlar["kirlilik"].value_counts()
        ogeler = [(renk, KIRLILIK_ADLARI[seviye], int(sayilar.get(seviye, 0)))
                  for seviye, renk in KIRLILIK_RENKLERI.items()]
    parcalar = [f"<span style='display:inline-block;width:12px;height:12px;border-radius:50%;background:{renk};"
                f"border:1px solid #333;margin:0 4px 0 12px;vertical-align:middle'></span>{ad} ({sayi})"
                for renk, ad, sayi in ogeler]
    st.markdown("".join(parcalar), unsafe_allow_html=True)


def main():
    st.set_page_config(page_title="BeachSafe harita", layout="wide")
    st.title("BeachSafe: yağmur sonrası bekleme haritası")
    # Uyari haritanin ustunde, her secimde gorunur kalsin diye secimlerden once yazilir.
    st.warning(UYARI)
    gruplar, istasyonlar = verileri_yukle()
    gorunum, yagis_adi, miktar, ilk, secili_sira = secimleri_al(istasyonlar)
    senaryo_adi = yagis_adi + (", sezonun ilk yağışı" if ilk == "ilk yagis" else "")
    st.markdown(f"**{gorunum}**: {senaryo_adi}. Noktaya tıklayınca ayrıntılar açılır.")
    gosterge(istasyonlar, gruplar, gorunum, miktar, ilk)
    harita = harita_kur(istasyonlar, gruplar, gorunum, miktar, ilk, senaryo_adi, secili_sira)
    # Uygulama haritadan geri veri almadigi icin folium'un kendi HTML'i yeterli; ek bilesen gerekmez.
    bilesenler.html(harita.get_root().render(), height=HARITA_YUKSEKLIGI)
    st.caption("Renkler istasyonun tipine ait grup sonucundan gelir (yalnız kış yağışları, Kasım–Mart). "
               "Kaynak: raporlar/rapor_asama4.md (4c) ve raporlar/rapor_asama5.md. "
               "Altlık: © OpenStreetMap katkıcıları.")


main()
