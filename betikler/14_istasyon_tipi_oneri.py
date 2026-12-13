"""Adim 14: Istasyon kontrol listesine tip onerisi yazar. elle_tip sutununa dokunmaz.
Okur : cikti/istasyon_tipi_kontrol.csv, veri/osm_ogeler.parquet (13 betigi)
Yazar: cikti/istasyon_tipi_kontrol.csv icinde oneri_tip, kontrol_et, oneri_gerekce; cikti/asama3/g3_tip_onerisi.md
Kullanim: python betikler/14_istasyon_tipi_oneri.py   (once 10 ve 13)

Hangi OSM etiketi neden kullaniliyor
  waterway=stream/river/canal/drain/ditch : karadan kirlilik tasiyan akarsu ve drenaj hatlari
  man_made=outfall                        : boru agzi; yagmur suyu desarjini dogrudan gosterir
  leisure=marina, landuse=harbour, harbour, seamark:type=harbour : dalgadan korunan, suyu yavas yenilenen liman
  natural=bay                             : koy ve korfez. Kaliforniya'da cogu ALAN degil NOKTA olarak cizilmis;
                                            nokta sinir vermedigi icin yalniz alan olanlar kullanilir
  man_made=breakwater                     : mendirek; denize bakisi kapatir
  natural=coastline                       : kiyi cizgisi. natural=bay boslugunu kapatmak icin istasyonun acik
                                            denize ne kadar actigi bundan olculur (asagida)
  natural=water                           : kiyi cizgisinin disinda kalan liman, lagun ve goletler (or. Newport)

Aciklik olcusu: Istasyonun onundeki suda bir noktadan her yone ACIKLIK_MENZIL_M boyunda isin cizilir. Kiyiya ya da
mendirege carpmadan giden isinlarin payi acikliktir. Duz kiyida ~0,5; liman ve kapali koyda ~0.

Karar sirasi: dere_drenaj > kapali_koy > acik_plaj. Isim ikinci kanittir.
kontrol_et = 1: isim ile OSM celisiyor ya da kanit zayif (uzak dere, sinirda aciklik, yetersiz veri).
Olculen kirlilik (kuru_referans) bilerek kullanilmaz: tip, sonradan kirliligi aciklamak icin kullanilacak.
"""
import numpy as np
import pandas as pd
import shapely
from shapely import STRtree

from ayarlar import (ACIKLIK_BASLANGIC_M, ACIKLIK_BELIRSIZ, ACIKLIK_ISIN, ACIKLIK_KAPALI, ACIKLIK_MENZIL_M,
                     KIYI_MAX_M, KORUNAKLI_ALAN_M, SU_ALANI_MAX_M, SU_YOLU_KESIN_M, SU_YOLU_MAX_M)
from ortak import (ISTASYON_TIPLERI, istasyon_tipleri, kontrol_listesi_oku, kontrol_listesi_yaz, metin_yaz, sorgu,
                   tablo_md, yol)

DERE_KELIMELERI = r"\b(?:creek|crk|drain|outfall|channel|river)s?\b"
KOY_KELIMELERI = r"\b(?:harbou?r|bay|cove|lagoon|marina)s?\b"
AKARSU_ALANLARI = {"river", "stream", "canal", "ditch", "drain"}  # natural=water icinde akarsu yatagi olanlar
METRE_ENLEM, METRE_BOYLAM = 110900, 111320  # bir derecenin metre karsiligi (boylam ekvatorda)


# ---------------------------------------------------------------- geometri
def ogeleri_oku():
    """OSM ogelerini turlerine gore ayirir ve hizli arama icin uzamsal dizin kurar."""
    tablo = sorgu(f"SELECT * FROM '{yol('veri', 'osm_ogeler.parquet')}' ORDER BY tur, geometri_tipi, osm_id, wkt")
    katmanlar = {}
    for tur, grup in tablo.groupby("tur"):
        if tur in ("korunakli_alan", "su_alani"):
            grup = grup[grup["geometri_tipi"] != "Point"]
        grup = grup.reset_index(drop=True)
        geometriler = shapely.from_wkt(grup["wkt"].to_numpy())
        katmanlar[tur] = (grup, geometriler, STRtree(geometriler))
    return katmanlar


def yerel_metre(geometriler, enlem, boylam):
    """Dereceyi, istasyonun (0, 0) oldugu metre duzlemine cevirir."""
    boylam_metre = METRE_BOYLAM * np.cos(np.radians(enlem))
    return shapely.transform(geometriler, lambda nokta: np.column_stack(
        [(nokta[:, 0] - boylam) * boylam_metre, (nokta[:, 1] - enlem) * METRE_ENLEM]))


def yakindakiler(katmanlar, tur, enlem, boylam, menzil_m):
    """Istasyona menzil kadar yakin ogelerin satirlari ve metre duzlemindeki geometrileri."""
    if tur not in katmanlar:
        return pd.DataFrame(columns=["ad", "su_tipi"]), np.array([])
    tablo, geometriler, agac = katmanlar[tur]
    pay_enlem = menzil_m / METRE_ENLEM
    pay_boylam = menzil_m / (METRE_BOYLAM * np.cos(np.radians(enlem)))
    kutu = shapely.box(boylam - pay_boylam, enlem - pay_enlem, boylam + pay_boylam, enlem + pay_enlem)
    sira = np.sort(agac.query(kutu))
    return tablo.iloc[sira], yerel_metre(geometriler[sira], enlem, boylam)


def en_yakin(katmanlar, tur, enlem, boylam, menzil_m):
    """Turun en yakin ogesine mesafe (m) ve ogenin satiri; menzilde yoksa (sonsuz, None)."""
    satirlar, geometriler = yakindakiler(katmanlar, tur, enlem, boylam, menzil_m)
    if len(geometriler) == 0:
        return np.inf, None
    mesafeler = shapely.distance(geometriler, shapely.Point(0, 0))
    sira = int(np.argmin(mesafeler))
    return (float(mesafeler[sira]), satirlar.iloc[sira]) if mesafeler[sira] <= menzil_m else (np.inf, None)


def denizdeki_baslangic(kiyi):
    """En yakin kiyi parcasindan biraz denize itilmis nokta ve kiyiya mesafe."""
    istasyon = np.zeros(2)
    en_iyi = (np.inf, None)
    for cizgi in kiyi:
        noktalar = shapely.get_coordinates(cizgi)
        for bas, bit in zip(noktalar[:-1], noktalar[1:]):
            yon = bit - bas
            boy = np.hypot(*yon)
            if boy == 0:
                continue
            oran = np.clip(np.dot(istasyon - bas, yon) / boy ** 2, 0, 1)
            yakin_nokta = bas + oran * yon
            mesafe = np.hypot(*yakin_nokta)
            if mesafe < en_iyi[0]:
                # OSM kurali: kiyi cizgisi boyunca giderken deniz sagda kalir.
                deniz_yonu = np.array([yon[1], -yon[0]]) / boy
                en_iyi = (mesafe, yakin_nokta + ACIKLIK_BASLANGIC_M * deniz_yonu)
    return en_iyi


def aciklik_hesapla(katmanlar, enlem, boylam):
    """Kiyiya mesafe (m) ve denize acik isin payi. Kiyi uzaksa pay NaN olur."""
    menzil = ACIKLIK_MENZIL_M + KIYI_MAX_M
    _, kiyi = yakindakiler(katmanlar, "kiyi", enlem, boylam, menzil)
    if len(kiyi) == 0:
        return np.inf, np.nan
    mesafe, baslangic = denizdeki_baslangic(kiyi)
    if mesafe > KIYI_MAX_M:
        return mesafe, np.nan
    _, mendirek = yakindakiler(katmanlar, "mendirek", enlem, boylam, menzil)
    engeller = shapely.union_all(np.concatenate([kiyi, mendirek]))
    acilar = np.linspace(0, 2 * np.pi, ACIKLIK_ISIN, endpoint=False)
    uclar = baslangic + ACIKLIK_MENZIL_M * np.column_stack([np.cos(acilar), np.sin(acilar)])
    isinlar = [shapely.LineString([baslangic, uc]) for uc in uclar]
    return mesafe, float(1 - shapely.intersects(isinlar, engeller).mean())


# ---------------------------------------------------------------- kanitlar ve karar
def osm_kanitlari(katmanlar, enlem, boylam):
    """Bir istasyonun OSM kanitlari."""
    su_yolu_m, su_yolu = en_yakin(katmanlar, "su_yolu", enlem, boylam, SU_YOLU_MAX_M)
    desarj_m, _ = en_yakin(katmanlar, "desarj", enlem, boylam, SU_YOLU_MAX_M)
    korunakli_m, korunakli = en_yakin(katmanlar, "korunakli_alan", enlem, boylam, KORUNAKLI_ALAN_M)
    kiyi_m, aciklik = aciklik_hesapla(katmanlar, enlem, boylam)
    # Golet ve liman suyu yalniz denizden uzak istasyonda anlamli; plajin arkasindaki golet plaji kapatmaz.
    su_alani_m, su_alani = np.inf, None
    if kiyi_m > KIYI_MAX_M:
        su_alani_m, su_alani = en_yakin(katmanlar, "su_alani", enlem, boylam, SU_ALANI_MAX_M)
    akarsu_yatagi = su_alani is not None and su_alani["su_tipi"] in AKARSU_ALANLARI
    if akarsu_yatagi and su_alani_m < su_yolu_m:
        su_yolu_m, su_yolu = su_alani_m, su_alani
    return dict(akarsu_m=min(su_yolu_m, desarj_m), akarsu_adi=su_yolu["ad"] if su_yolu is not None else None,
                korunakli_m=korunakli_m, korunakli_adi=korunakli["ad"] if korunakli is not None else None,
                kiyi_m=kiyi_m, aciklik=aciklik, su_alani_m=np.inf if akarsu_yatagi else su_alani_m)


def osm_tahmini(kanit):
    """Yalniz OSM'ye gore tip ve tahminin zayif olup olmadigi."""
    kapali = (kanit["korunakli_m"] <= KORUNAKLI_ALAN_M or kanit["su_alani_m"] <= SU_ALANI_MAX_M
              or kanit["aciklik"] < ACIKLIK_KAPALI)
    if kanit["akarsu_m"] <= SU_YOLU_MAX_M:
        # Korunakli suya dokulen dere iki tipe de uyar; secim insan karari ister.
        return "dere_drenaj", kanit["akarsu_m"] > SU_YOLU_KESIN_M or kapali
    if kapali:
        alt, _ = ACIKLIK_BELIRSIZ
        kesin_alan = min(kanit["korunakli_m"], kanit["su_alani_m"]) <= SU_ALANI_MAX_M
        return "kapali_koy", not kesin_alan and kanit["aciklik"] >= alt
    if np.isnan(kanit["aciklik"]):
        return "belirsiz", True
    return "acik_plaj", kanit["aciklik"] <= ACIKLIK_BELIRSIZ[1]


def karar_ver(kanit, isim_dere, isim_koy):
    """OSM tahmini ile ismi birlestirir: (oneri_tip, kontrol_et)."""
    tahmin, zayif = osm_tahmini(kanit)
    if isim_dere:
        # Istasyonu olcen kurumun "drain" demesi, OSM'de cizilmemis kucuk drenajlar icin daha guvenilir.
        return "dere_drenaj", int(tahmin != "dere_drenaj")
    if isim_koy:
        uyusuyor = tahmin == "kapali_koy"
        return tahmin, int(not uyusuyor)
    return tahmin, int(zayif)


def gerekce_yaz(kanit, isim_dere, isim_koy):
    """Elle kontrolu hizlandirmak icin kararin kisa gerekcesi."""
    parcalar = []
    if np.isfinite(kanit["akarsu_m"]):
        parcalar.append(f"akarsu {kanit['akarsu_m']:.0f} m ({kanit['akarsu_adi'] or 'adsiz'})")
    if np.isfinite(kanit["korunakli_m"]):
        parcalar.append(f"liman/marina/koy alani ({kanit['korunakli_adi'] or 'adsiz'})")
    if np.isfinite(kanit["su_alani_m"]):
        parcalar.append("kiyidan uzak su alani")
    if np.isnan(kanit["aciklik"]):
        parcalar.append(f"kiyi cizgisi {KIYI_MAX_M} m'den uzak")
    else:
        parcalar.append(f"aciklik {kanit['aciklik']:.2f}")
    isimler = [ad for ad, var in [("dere", isim_dere), ("koy", isim_koy)] if var]
    parcalar.append("isim: " + ("+".join(isimler) if isimler else "ipucu yok"))
    return "; ".join(parcalar)


def oneri_tablosu(liste, katmanlar):
    """Butun istasyonlar icin oneri, kontrol bayragi ve gerekce."""
    isimler = (liste["ad"].fillna("") + " " + liste["aciklama"].fillna("")).str.lower()
    isim_dere = isimler.str.contains(DERE_KELIMELERI)
    isim_koy = isimler.str.contains(KOY_KELIMELERI)
    satirlar = []
    for sira, (enlem, boylam) in enumerate(zip(liste["enlem"], liste["boylam"])):
        kanit = osm_kanitlari(katmanlar, enlem, boylam)
        tip, kontrol = karar_ver(kanit, isim_dere.iloc[sira], isim_koy.iloc[sira])
        satirlar.append(dict(oneri_tip=tip, kontrol_et=kontrol,
                             oneri_gerekce=gerekce_yaz(kanit, isim_dere.iloc[sira], isim_koy.iloc[sira])))
    return pd.DataFrame(satirlar)


def main():
    print("1/3 Liste ve OSM ogeleri okunuyor...")
    liste = kontrol_listesi_oku()
    katmanlar = ogeleri_oku()
    print("2/3 Oneriler hesaplaniyor...")
    oneriler = oneri_tablosu(liste, katmanlar)
    for sutun in oneriler.columns:
        liste[sutun] = oneriler[sutun]
    print("3/3 Yaziliyor...")
    kontrol_listesi_yaz(liste)
    sayilar = pd.crosstab(liste["oneri_tip"], liste["kontrol_et"], margins=True, margins_name="toplam")
    sayilar = sayilar.reindex([*ISTASYON_TIPLERI, "toplam"]).fillna(0).astype(int)
    sayilar.columns = ["kontrol_et=0", "kontrol_et=1", "toplam"]
    eski_bayrak = pd.crosstab(liste["oneri_tip"], liste["otomatik_bayrak"]).add_prefix("otomatik_bayrak=")
    metin = ("### Oneri sayilari\n\n" + tablo_md(sayilar.reset_index(names="oneri_tip")) +
             "\n### Oneri ve eski otomatik bayrak\n\n" + tablo_md(eski_bayrak.reset_index()) +
             "\nKaynak: (c) OpenStreetMap katkicilari, ODbL.\n")
    metin_yaz(yol("cikti", "asama3", "g3_tip_onerisi.md"), metin)
    print(metin)
    print(f"kontrol_et = 1: {liste['kontrol_et'].sum()} / {len(liste)} satir")
    print("analizlerin kullanacagi tiplerin kaynagi:", istasyon_tipleri()["kaynak"].value_counts().to_dict())


if __name__ == "__main__":
    main()
