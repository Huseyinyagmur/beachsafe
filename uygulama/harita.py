"""BeachSafe harita uygulamasi (Asama 5-6): yagmur sonrasi onerilen bekleme ve istasyon kirliligi.
Okur : uygulama_veri.py uzerinden cikti/ altindaki uc kucuk ozet tablo (ham veri okunmaz)
Yazar: hicbir sey
Kullanim: streamlit run uygulama/harita.py

Iki gorunum:
  Onerilen bekleme : renk ana sonuc tablosundaki sinif (istasyonun tipinin grup sonucu).
  Kirlilik seviyesi: renk kis kuru oranina gore kirlilik seviyesi; acilir kutuda kume adi da var.
Ust uste binen noktalar MarkerCluster ile toplanir ve yakinlastirinca ayrilir.
"""
import html

import folium
import streamlit as st
from folium.plugins import MarkerCluster

from uygulama_veri import (BUYUK_YAGIS, KIRLILIK_ADLARI, KIRLILIK_RENKLERI, NASIL_OKUNUR, SINIF_ADLARI, SINIF_RENKLERI,
                           UYARI, YAGIS_SINIFLARI, ayrinti_metni, baslik_rengi, belirsizlik_notlari, gecmis_notu,
                           genel_oneri, grup_satiri, kirli_plaj_uyarisi, kirlilik_metni, kirlilik_rengi,
                           oneri_basligi, ozet_tablosu, sinif_rengi, sonuc_basligi, tablolari_oku)

GORUNUMLER = ["Önerilen bekleme", "Kirlilik seviyesi"]
SECILI_YAKINLIK = 13
NOKTA_YARICAPI = 6
HARITA_YUKSEKLIGI = 620
# Yalniz gercekten ust uste binen noktalar toplansin; genis yaricap butun eyaleti griye boyardi.
KUME_YARICAPI = 20
KAYNAK_NOTU = ("Kaynak: Kaliforniya BeachWatch plaj ölçümleri (1998–2026) ve NOAA yağış verisi. "
               "Altlık: © OpenStreetMap katkıcıları.")
OZET_ISARETLERI = {"yetiyor": "✓", "yetmiyor": "✗", "belirsiz": "?"}
UYARI_KUTUSU = "margin:6px 0;padding:6px 8px;background:#fff3cd;border-left:4px solid #b45309;color:#3d2a00"
# Kume simgesi: icindeki noktalarin renk oranlarini gosteren bir halka, ortada istasyon sayisi.
# Varsayilan yesil-sari-turuncu simgeler bekleme gorunumundeki siniflarla karisirdi; duz gri ise eyalet
# gorunumunde butun renkleri saklardi.
KUME_SIMGESI = """
function(kume) {
    var sayilar = {};
    kume.getAllChildMarkers().forEach(function(nokta) {
        var renk = nokta.options.fillColor;
        sayilar[renk] = (sayilar[renk] || 0) + 1;
    });
    var toplam = kume.getChildCount(), bas = 0, dilimler = [];
    Object.keys(sayilar).sort().forEach(function(renk) {
        var son = bas + 360 * sayilar[renk] / toplam;
        dilimler.push(renk + ' ' + bas + 'deg ' + son + 'deg');
        bas = son;
    });
    return L.divIcon({
        html: '<div style="box-sizing:border-box;width:34px;height:34px;border-radius:50%;padding:5px;'
            + 'border:1px solid #333;background:conic-gradient(' + dilimler.join(',') + ')">'
            + '<div style="width:100%;height:100%;border-radius:50%;background:#fff;display:flex;'
            + 'align-items:center;justify-content:center;font:bold 11px sans-serif;color:#222">'
            + toplam + '</div></div>',
        className: '', iconSize: [34, 34]
    });
}
"""


@st.cache_data
def verileri_yukle():
    """Ozet tablolari bir kez okur; Streamlit her etkilesimde betigi bastan calistirir."""
    return tablolari_oku()


def secimleri_al(istasyonlar):
    """Kenar cubugundaki secimler: gorunum, yagis sinifi, ilk yagis ve aranan istasyon."""
    st.sidebar.header("Seçimler")
    gorunum = st.sidebar.radio("Görünüm", GORUNUMLER)
    # Kirlilik gorunumunde renkler yagisa bagli degil; secim soluk (kapali) gosterilir, son secim acilir kutuda kalir.
    kirlilik_gorunumu = gorunum == GORUNUMLER[1]
    yagis_adi = st.sidebar.radio("Yağış sınıfı", list(YAGIS_SINIFLARI), disabled=kirlilik_gorunumu)
    if kirlilik_gorunumu:
        st.sidebar.caption("Bu görünümde yağış seçimi renkleri değiştirmez; açılır kutudaki bekleme bilgisi "
                           "seçili yağışa göredir.")
    miktar = YAGIS_SINIFLARI[yagis_adi]
    # Ana sonuc tablosu sezonun ilk yagisini yalniz buyuk yagis icin veriyor; digerlerinde secim kapali.
    ilk_mi = st.sidebar.checkbox("Sezonun ilk yağışı", disabled=miktar != BUYUK_YAGIS or kirlilik_gorunumu)
    if miktar != BUYUK_YAGIS:
        st.sidebar.caption("Sezonun ilk yağışı ana sonuç tablosunda yalnızca büyük yağış için var.")
        ilk_mi = False
    secenekler = ["(hiçbiri)"] + [f"{ad} ({kod})" for ad, kod in zip(istasyonlar["ad"], istasyonlar["kod"])]
    aranan = st.sidebar.selectbox("İstasyon ara", secenekler)
    # Harita bir iframe icinde; tiklanan nokta Python'a geri gelmedigi icin secim yalniz bu kutudan yapilir.
    st.sidebar.caption("Haritayı seçilen istasyona götürür ve açılır kutusunu açar.")
    secili_sira = None if aranan == "(hiçbiri)" else secenekler.index(aranan) - 1
    return gorunum, yagis_adi, miktar, "ilk yagis" if ilk_mi else "diger", secili_sira


def ozet_goster(gruplar):
    """Kenar cubugunda ana sonuc tablosunun ozeti: tip x yagis, sinif rengi ve isareti."""
    # Kenar cubugu dar: dort yagis sutunu sigmadigi icin tablo cevrilir, satirlar yagis sinifi olur.
    ozet = ozet_tablosu(gruplar).T
    # Renk tek basina anlam tasimasin diye hucrede bir isaret de var.
    isaretler = ozet.apply(lambda sutun: sutun.map(OZET_ISARETLERI))
    renkler = ozet.apply(lambda sutun: sutun.map(lambda sinif: f"background-color:{SINIF_RENKLERI[sinif]};"
                                                                "color:#fff;text-align:center"))
    st.sidebar.subheader("Ana sonuç (72 saat)")
    st.sidebar.table(isaretler.style.apply(lambda _: renkler, axis=None))
    st.sidebar.caption("✓ yetiyor · ✗ yetmiyor · ? belirsiz")
    st.sidebar.subheader("Nasıl okunur?")
    st.sidebar.markdown(NASIL_OKUNUR)


def acilir_kutu(istasyon, satir, gorunum):
    """Bir istasyonun acilir kutu HTML'i. Bekleme gorunumunde ustte tek sonuc, kirlilik gorunumunde kirlilik
    seviyesi yer alir; yuksek kirlilik uyarisi hemen altindadir, ayrintilar en altta kucuk yazidir.
    Metinler kaynak tablodan geldigi icin kacirilir."""
    bolum = "margin:10px 0 2px;font-weight:bold"
    buyuk = "font-size:17px;font-weight:bold"
    sonuc = (f"<div style='{buyuk};color:{baslik_rengi(satir, istasyon['kirlilik'])}'>"
             f"{html.escape(sonuc_basligi(satir, istasyon['kirlilik']))}</div>")
    kirlilik = f"<div style='{buyuk};color:#222'>Kirlilik seviyesi: {KIRLILIK_ADLARI[istasyon['kirlilik']]}</div>"
    uyari_metni = kirli_plaj_uyarisi(istasyon)
    uyari = f"<div style='{UYARI_KUTUSU}'>{html.escape(uyari_metni)}</div>" if uyari_metni else ""
    ad = (f"<div style='color:#333'>{html.escape(str(istasyon['ad']))} ({html.escape(str(istasyon['kod']))}), "
          f"{html.escape(str(istasyon['ilce']))}</div>")
    baslik = oneri_basligi(istasyon["tip"], satir["miktar"], satir["ilk"]) if satir is not None else "Grup sonucu"
    oneri = (f"<p style='{bolum}'>{html.escape(baslik)}</p>"
             f"<div>{html.escape(genel_oneri(istasyon['tip'], satir))}</div>")
    gecmis = [f"Kirlilik seviyesi: {kirlilik_metni(istasyon)}", f"Küme: {istasyon['kume_adi']}"]
    ek_not = gecmis_notu(istasyon, satir)
    if ek_not:
        gecmis.append(ek_not)
    gecmis_html = "".join(f"<li>{html.escape(str(metin))}</li>" for metin in gecmis)
    gecmis_bolumu = f"<p style='{bolum}'>Bu plajın geçmişi</p><ul style='margin:0;padding-left:18px'>{gecmis_html}</ul>"
    kucuk = [ayrinti_metni(satir)] + belirsizlik_notlari(istasyon, satir)
    kucuk_html = "".join(f"<p style='margin:2px 0'>{html.escape(metin)}</p>" for metin in kucuk)
    ayrinti = f"<div style='margin-top:10px;font-size:11px;color:#555'>{kucuk_html}</div>"
    if gorunum == GORUNUMLER[0]:
        parcalar = [sonuc, uyari, ad, oneri, gecmis_bolumu, ayrinti]
    else:
        # Kirlilik gorunumu kirlilikle baslar; yagis sonrasi bilgi altta, kendi basligiyla gelir.
        yagis_bolumu = f"<p style='{bolum}'>Yağmur sonrası</p>" + sonuc.replace(buyuk, "font-weight:bold")
        parcalar = [kirlilik, uyari, ad, gecmis_bolumu, yagis_bolumu, oneri, ayrinti]
    return "<div style='font-family:sans-serif;font-size:13px;width:300px'>" + "".join(parcalar) + "</div>"


def harita_kur(istasyonlar, gruplar, gorunum, miktar, ilk, secili_sira):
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
    # Secili istasyonun yakinliginda kumeleme kapanir, boylece komsu noktalar da ayri gorunur.
    kume = MarkerCluster(icon_create_function=KUME_SIMGESI,
                         options={"disableClusteringAtZoom": SECILI_YAKINLIK, "showCoverageOnHover": False,
                                  "maxClusterRadius": KUME_YARICAPI})
    kume.add_to(harita)
    for sira, istasyon in istasyonlar.iterrows():
        satir = grup_satiri(gruplar, istasyon["tip"], miktar, ilk)
        if gorunum == GORUNUMLER[0]:
            renk = sinif_rengi(None if satir is None else satir["sinif"])
            ipucu = f"{istasyon['ad']}: {sonuc_basligi(satir, istasyon['kirlilik'])}"
        else:
            renk = kirlilik_rengi(istasyon["kirlilik"])
            ipucu = f"{istasyon['ad']}: kirlilik {KIRLILIK_ADLARI[istasyon['kirlilik']]}"
        secili_mi = sira == secili_sira
        kutu = folium.Popup(acilir_kutu(istasyon, satir, gorunum), max_width=340, show=secili_mi)
        nokta = folium.CircleMarker(location=[istasyon["enlem"], istasyon["boylam"]], radius=NOKTA_YARICAPI,
                                    color="#333333", weight=1, fill=True, fill_color=renk, fill_opacity=0.9,
                                    tooltip=html.escape(ipucu), popup=kutu)
        # Secili istasyon kumeye girmez: kume noktalari haritaya sonradan ekledigi icin kutusu acilamazdi.
        nokta.add_to(harita if secili_mi else kume)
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
    st.caption("Üst üste binen noktalar halkalı bir simgede toplanır: halkanın renkleri içindeki istasyonların "
               "oranı, ortadaki sayı istasyon sayısı. Yakınlaştırınca ayrılır.")


def main():
    st.set_page_config(page_title="BeachSafe harita", layout="wide")
    st.title("BeachSafe: yağmur sonrası bekleme haritası")
    # Uyari haritanin ustunde, her secimde gorunur kalsin diye secimlerden once yazilir.
    st.warning(UYARI)
    gruplar, istasyonlar = verileri_yukle()
    gorunum, yagis_adi, miktar, ilk, secili_sira = secimleri_al(istasyonlar)
    ozet_goster(gruplar)
    senaryo_adi = yagis_adi + (", sezonun ilk yağışı" if ilk == "ilk yagis" else "")
    if gorunum == GORUNUMLER[0]:
        st.markdown(f"**{gorunum}**: {senaryo_adi}. Noktaya tıklayınca ayrıntılar açılır.")
    else:
        st.markdown(f"**{gorunum}**: kış kuru günlerindeki aşım oranına göre. Noktaya tıklayınca ayrıntılar açılır.")
    gosterge(istasyonlar, gruplar, gorunum, miktar, ilk)
    harita = harita_kur(istasyonlar, gruplar, gorunum, miktar, ilk, secili_sira)
    # Harita kendi HTML'imiz (metinler kacirildi); tiklama Python'a geri gelmedigi icin iframe yeterli.
    st.iframe(harita.get_root().render(), height=HARITA_YUKSEKLIGI,
              alt=f"Kaliforniya plaj istasyonları haritası: {gorunum.lower()}, {senaryo_adi}")
    if gorunum == GORUNUMLER[0]:
        renk_notu = "Renkler istasyonun tipine ait grup sonucundan gelir (yalnız kış yağışları, Kasım–Mart). "
    else:
        renk_notu = "Renkler istasyonun kış kuru günlerindeki aşım oranından gelir; yağış seçimi renkleri değiştirmez. "
    st.caption(renk_notu + KAYNAK_NOTU)


main()
