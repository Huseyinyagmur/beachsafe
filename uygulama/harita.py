"""BeachSafe harita uygulamasi (Asama 5-6): istasyon kirliligi ve yagmur sonrasi onerilen bekleme.
Okur : uygulama_veri.py uzerinden cikti/ altindaki uc kucuk ozet tablo (ham veri okunmaz)
Yazar: hicbir sey
Kullanim: streamlit run uygulama/harita.py

Iki gorunum (varsayilan kirlilik seviyesi, cunku plaja ozel bilgi odur):
  Kirlilik seviyesi: renk kis kuru oranina gore kirlilik seviyesi; acilir kutuda secili yagis icin tipin sonucu da var.
  Onerilen bekleme : renk tipin ana tablodaki toparlanma gunu (sirali skala); belirsiz sonuc ici bos halka,
                     yuksek kirlilik kalin koyu kenar.
Ust uste binen noktalar MarkerCluster ile toplanir ve yakinlastirinca ayrilir.
"""
import html

import folium
import streamlit as st
from folium.plugins import MarkerCluster

from uygulama_veri import (BUYUK_YAGIS, GRI, GUN_RENKLERI, KIRLILIK_ADLARI, KIRLILIK_RENKLERI, NASIL_OKUNUR, UYARI,
                           YAGIS_SINIFLARI, ayrinti_metni, baslik_rengi, belirsizlik_notlari, gecmis_notu,
                           genel_oneri, grup_satiri, gun_etiketleri, gun_sinifi, kirli_plaj_uyarisi, kirlilik_metni,
                           kirlilik_rengi, NOKTA_BOYU, nokta_rengi, nokta_simgesi, oneri_basligi, ozet_hucre_bicimi,
                           ozet_hucresi, ozet_tablosu, sonuc_basligi, tablolari_oku)

KIRLILIK = "Kirlilik seviyesi"
BEKLEME = "Önerilen bekleme"
GORUNUMLER = [KIRLILIK, BEKLEME]
SECILI_YAKINLIK = 13
HARITA_YUKSEKLIGI = 620
# Yalniz gercekten ust uste binen noktalar toplansin; genis yaricap butun eyaleti tek renge boyardi.
KUME_YARICAPI = 20
KAYNAK_NOTU = ("Kaynak: Kaliforniya BeachWatch plaj ölçümleri (1998–2026) ve NOAA yağış verisi. "
               "Altlık: © OpenStreetMap katkıcıları.")
UYARI_KUTUSU = "margin:6px 0;padding:6px 8px;background:#fff3cd;border-left:4px solid #b45309;color:#3d2a00"
# Kume simgesi: icindeki noktalarin renk oranlarini gosteren bir halka, ortada istasyon sayisi. Renk her noktanin
# simgesindeki data-renk degerinden okunur; boylece kume, haritadaki noktalarla ayni renkleri kullanir.
KUME_SIMGESI = """
function(kume) {
    var sayilar = {};
    kume.getAllChildMarkers().forEach(function(nokta) {
        var renk = nokta.options.icon.options.html.match(/data-renk="([^"]+)"/)[1];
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
    yagis_adi = st.sidebar.radio("Yağış sınıfı", list(YAGIS_SINIFLARI))
    if gorunum == KIRLILIK:
        st.sidebar.caption("Bu görünümde yağış seçimi renkleri değiştirmez; açılır kutudaki bekleme bilgisi "
                           "seçili yağışa göredir.")
    miktar = YAGIS_SINIFLARI[yagis_adi]
    # Ana sonuc tablosu sezonun ilk yagisini yalniz buyuk yagis icin veriyor; digerlerinde secim kapali.
    ilk_mi = st.sidebar.checkbox("Sezonun ilk yağışı", disabled=miktar != BUYUK_YAGIS)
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
    """Kenar cubugunda ana sonuc tablosunun ozeti: tip x yagis, sinif isareti ve gun, gun renginde."""
    # Kenar cubugu dar: dort yagis sutunu sigmadigi icin tablo cevrilir, satirlar yagis sinifi olur.
    metinler = ozet_tablosu(gruplar, ozet_hucresi).T
    bicimler = ozet_tablosu(gruplar, ozet_hucre_bicimi).T
    st.sidebar.subheader("Ana sonuç (72 saat)")
    st.sidebar.table(metinler.style.apply(lambda _: bicimler, axis=None))
    st.sidebar.caption("✓ yetiyor · ✗ yetmiyor · ? belirsiz; sayı toparlanma günü. Renkler haritadaki gün renkleri.")
    st.sidebar.subheader("Nasıl okunur?")
    st.sidebar.markdown(NASIL_OKUNUR)


def noktalar(istasyonlar, gruplar, gorunum, miktar, ilk):
    """Her istasyonun haritadaki gorunusu: grup satiri, renk ve belirsiz mi. Harita ve lejant ayni listeyi kullanir,
    boylece ikisi hicbir senaryoda ayrismaz."""
    liste = []
    for sira, istasyon in istasyonlar.iterrows():
        satir = grup_satiri(gruplar, istasyon["tip"], miktar, ilk)
        if gorunum == BEKLEME:
            renk = nokta_rengi(satir)
            belirsiz = satir is not None and satir["sinif"] == "belirsiz"
        else:
            renk = kirlilik_rengi(istasyon["kirlilik"])
            belirsiz = False
        liste.append({"sira": sira, "istasyon": istasyon, "satir": satir, "renk": renk, "belirsiz": belirsiz})
    return liste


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
    if gorunum == BEKLEME:
        parcalar = [sonuc, uyari, ad, oneri, gecmis_bolumu, ayrinti]
    else:
        # Kirlilik gorunumu kirlilikle baslar; secili yagis icin tipin sonucu altta, kendi basligiyla gelir.
        yagis_bolumu = f"<p style='{bolum}'>Yağmur sonrası</p>" + sonuc.replace(buyuk, "font-weight:bold")
        parcalar = [kirlilik, uyari, ad, gecmis_bolumu, yagis_bolumu, oneri, ayrinti]
    return "<div style='font-family:sans-serif;font-size:13px;width:300px'>" + "".join(parcalar) + "</div>"


def harita_kur(istasyonlar, nokta_listesi, gorunum, secili_sira):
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
    for nokta in nokta_listesi:
        istasyon, satir = nokta["istasyon"], nokta["satir"]
        # Kirlilik kenarla yalniz bekleme gorunumunde gosterilir; kirlilik gorunumunde zaten dolgu rengidir.
        yuksek = gorunum == BEKLEME and istasyon["kirlilik"] == "yuksek"
        simge = folium.DivIcon(html=nokta_simgesi(nokta["renk"], nokta["belirsiz"], yuksek),
                               icon_size=(NOKTA_BOYU, NOKTA_BOYU), icon_anchor=(NOKTA_BOYU // 2, NOKTA_BOYU // 2),
                               class_name="")
        if gorunum == BEKLEME:
            ipucu = f"{istasyon['ad']}: {sonuc_basligi(satir, istasyon['kirlilik'])}"
        else:
            ipucu = f"{istasyon['ad']}: kirlilik {KIRLILIK_ADLARI[istasyon['kirlilik']]}"
        secili_mi = nokta["sira"] == secili_sira
        kutu = folium.Popup(acilir_kutu(istasyon, satir, gorunum), max_width=340, show=secili_mi)
        isaret = folium.Marker(location=[istasyon["enlem"], istasyon["boylam"]], icon=simge,
                               tooltip=html.escape(ipucu), popup=kutu)
        # Secili istasyon kumeye girmez: kume noktalari haritaya sonradan ekledigi icin kutusu acilamazdi.
        isaret.add_to(harita if secili_mi else kume)
    return harita


def lejant_ogesi(simge, ad, sayi=None):
    """Lejantta tek oge: nokta simgesi, ad ve varsa istasyon sayisi."""
    sayi_metni = "" if sayi is None else f" ({sayi})"
    return f"<span style='margin:0 4px 0 12px;vertical-align:middle'>{simge}</span>{html.escape(ad)}{sayi_metni}"


def gosterge(nokta_listesi, gorunum):
    """Renk aciklamasi ve her renkteki istasyon sayisi; bekleme gorunumunde dolu/bos ve kenar aciklamasi da."""
    if gorunum == BEKLEME:
        siniflar = [None if nokta["satir"] is None else gun_sinifi(nokta["satir"]["ana_gun"]) for nokta in nokta_listesi]
        ogeler = [lejant_ogesi(nokta_simgesi(renk, False, False), etiket, siniflar.count(sira))
                  for sira, (renk, etiket) in enumerate(zip(GUN_RENKLERI, gun_etiketleri()))]
        ogeler.append(lejant_ogesi(nokta_simgesi(GRI, False, False), "gün sayısı yok", siniflar.count(None)))
        belirsiz_sayisi = sum(nokta["belirsiz"] for nokta in nokta_listesi)
        # Gun sayisi olmayan (gri) istasyonlar ne kesin ne belirsiz sayilir.
        kesin_sayisi = len(nokta_listesi) - belirsiz_sayisi - siniflar.count(None)
        yuksek_sayisi = sum(nokta["istasyon"]["kirlilik"] == "yuksek" for nokta in nokta_listesi)
        ikinci_satir = [lejant_ogesi(nokta_simgesi("#555555", False, False), "dolu: kesin sonuç", kesin_sayisi),
                        lejant_ogesi(nokta_simgesi("#555555", True, False), "boş halka: belirsiz", belirsiz_sayisi),
                        lejant_ogesi(nokta_simgesi("#ffffff", False, True), "kalın koyu kenar: yüksek kirlilik",
                                     yuksek_sayisi)]
        st.markdown("".join(ogeler), unsafe_allow_html=True)
        st.markdown("".join(ikinci_satir), unsafe_allow_html=True)
    else:
        seviyeler = [nokta["istasyon"]["kirlilik"] for nokta in nokta_listesi]
        ogeler = [lejant_ogesi(nokta_simgesi(renk, False, False), KIRLILIK_ADLARI[seviye], seviyeler.count(seviye))
                  for seviye, renk in KIRLILIK_RENKLERI.items()]
        st.markdown("".join(ogeler), unsafe_allow_html=True)
    st.caption("Üst üste binen noktalar halkalı bir simgede toplanır: halkanın renkleri içindeki istasyonların "
               "oranı, ortadaki sayı istasyon sayısı. Yakınlaştırınca ayrılır.")


def harita_anahtari(gorunum, miktar, ilk, secili_sira):
    """Her senaryoya ayri bir kap anahtari. Anahtar degisince tarayici iframe'i bastan kurar; eski haritanin
    yeni lejantla birlikte ekranda kalmasi boylece onlenir."""
    yagis_sirasi = list(YAGIS_SINIFLARI.values()).index(miktar)
    return f"harita-{GORUNUMLER.index(gorunum)}-{yagis_sirasi}-{ilk == 'ilk yagis'}-{secili_sira}"


def main():
    st.set_page_config(page_title="BeachSafe harita", layout="wide")
    st.title("BeachSafe: yağmur sonrası bekleme haritası")
    # Uyari haritanin ustunde, her secimde gorunur kalsin diye secimlerden once yazilir.
    st.warning(UYARI)
    gruplar, istasyonlar = verileri_yukle()
    gorunum, yagis_adi, miktar, ilk, secili_sira = secimleri_al(istasyonlar)
    ozet_goster(gruplar)
    senaryo_adi = yagis_adi + (", sezonun ilk yağışı" if ilk == "ilk yagis" else "")
    # Harita lejanttan once kurulur: yavas adim bitmeden yeni lejant eski haritanin ustunde gorunmesin.
    nokta_listesi = noktalar(istasyonlar, gruplar, gorunum, miktar, ilk)
    harita_html = harita_kur(istasyonlar, nokta_listesi, gorunum, secili_sira).get_root().render()
    with st.container(key=harita_anahtari(gorunum, miktar, ilk, secili_sira)):
        if gorunum == BEKLEME:
            st.markdown(f"**{gorunum}**: {senaryo_adi}. Renk tipin toparlanma günü. Noktaya tıklayınca "
                        "ayrıntılar açılır.")
        else:
            st.markdown(f"**{gorunum}**: kış kuru günlerindeki aşım oranına göre. Noktaya tıklayınca ayrıntılar "
                        f"açılır; açılır kutuda seçili yağış ({senaryo_adi}) için bekleme sonucu da var.")
        gosterge(nokta_listesi, gorunum)
        # Harita kendi HTML'imiz (metinler kacirildi); tiklama Python'a geri gelmedigi icin iframe yeterli.
        st.iframe(harita_html, height=HARITA_YUKSEKLIGI,
                  alt=f"Kaliforniya plaj istasyonları haritası: {gorunum.lower()}, {senaryo_adi}")
    if gorunum == BEKLEME:
        renk_notu = ("Renkler istasyonun tipine ait grup sonucundaki toparlanma gününden gelir (yalnız kış yağışları, "
                     "Kasım–Mart). ")
    else:
        renk_notu = "Renkler istasyonun kış kuru günlerindeki aşım oranından gelir; yağış seçimi renkleri değiştirmez. "
    st.caption(renk_notu + KAYNAK_NOTU)


main()
