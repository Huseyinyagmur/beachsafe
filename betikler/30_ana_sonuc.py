"""Adim 30 (Asama 4c, Gorev 3): Ana sonuc tablosu, istasyon tipi x yagis senaryosu.
Okur : veri/grup_toparlanma.parquet, cikti/asama4/g4c_ham_fark.csv, cikti/asama4/g4c_yakinlik.csv (29)
Yazar: cikti/asama4/g4c_ana_sonuc.md
Kullanim: python betikler/30_ana_sonuc.py   (once 29)

Her senaryo, 29'daki ham yagis miktari sinifina eslenir (5 mm -> 2,5-10 mm, 30 mm -> >=25 mm ...).
Hucre degeri: grup egrisinin toparlanma gunu (ana olcu, fark < DELTA) ve %95 istasyon bootstrap araligi.
  Kaynak: ham veri. Grup ham veriyle sinanamiyorsa (29) ham veriye en yakin model; bu hucre "belirsiz" sayilir,
  cunku sonucu ham veri dogrulayamaz.
  72 saat yetiyor  : her mutlak esikte (DELTA ve DELTA_DUYARLILIK) butun veri gunu <= 3 ve ana esikte bootstrap
                     tekrarlarinin en az KESINLIK payi <= 3 (Asama 4'teki "guclu" tanimi).
  72 saat yetmiyor : ayni iki kosul, > 3 yonunde.
  belirsiz         : digerleri; sinif esige ya da istasyon ornekleme gore degisiyor.
Goreli olcu (oran <= ORAN_ESIK) yalniz duyarlilik icindir; ayri sutunda verilir, sinifi degistirmez.
"""
import numpy as np
import pandas as pd

from ayarlar import DELTA, KESINLIK, KURAL_GUN, ORAN_ESIK, SENARYOLAR
from ortak import (GRUP_TIPLERI, GUN_SAYISI, esik_listesi, metin_yaz, miktar_sinifi, sinanabilir_gruplar, sorgu,
                   tablo_md, yol)

ILK_ADLARI = ["diger", "ilk yagis"]  # 29 ile ayni; SENARYOLAR'daki ilk yagis bayragi 0 ve 1
ANA_ESIK = f"fark < {DELTA:g}"
GORELI_ESIK = f"oran <= {ORAN_ESIK:g}"


def senaryo_gruplari():
    """Her senaryonun eslendigi ham grup: (senaryo adi, miktar sinifi, ilk yagis adi)."""
    siniflar = miktar_sinifi(pd.Series([yagis_mm for _, yagis_mm, _ in SENARYOLAR])).astype(str)
    return [(ad, sinif, ILK_ADLARI[ilk]) for (ad, _, ilk), sinif in zip(SENARYOLAR, siniflar)]


def en_yakin_model():
    """29'da ham fazla riske olcum agirlikli ortalama uzakligi en kucuk olan model."""
    yakinlik = pd.read_csv(yol("cikti", "asama4", "g4c_yakinlik.csv"))
    return yakinlik.loc[yakinlik["uzaklik_0_10"].idxmin(), "model"]


def gun_yaz(gun):
    """Toparlanma gunu metni; 10 gunde donmeyen grup 'donmedi'."""
    return "donmedi" if gun >= GUN_SAYISI else str(int(gun))


def hucre_ozeti(gunler, kaynak, tip, miktar, ilk):
    """Bir hucrenin her esikteki butun veri gunu ve 72 saati asan tekrar payi."""
    secili = gunler[(gunler["kaynak"] == kaynak) & (gunler["tip"] == tip) & (gunler["miktar"] == miktar) &
                    (gunler["ilk"] == ilk)]
    ozet = {}
    for esik_adi, _, _ in esik_listesi():
        esik = secili[secili["esik"] == esik_adi]
        butun = esik.loc[esik["tekrar"] == 0, "toparlanma_gunu"].iloc[0]
        tekrarlar = esik.loc[esik["tekrar"] > 0, "toparlanma_gunu"]
        ozet[esik_adi] = {"gun": butun, "sonra_payi": (tekrarlar > KURAL_GUN).mean(),
                          "alt": tekrarlar.quantile(0.025, interpolation="lower"),
                          "ust": tekrarlar.quantile(0.975, interpolation="higher")}
    return ozet


def sinif_ver(ozet, ham_mi):
    """Butun mutlak esiklerde ayni sinif ve ana esikte guclu bootstrap sonucu varsa 'yetiyor'/'yetmiyor'."""
    if not ham_mi:
        return "belirsiz"
    gunler = [ozet[esik_adi]["gun"] for esik_adi, olcu, _ in esik_listesi() if olcu == "mutlak"]
    ana_pay = ozet[ANA_ESIK]["sonra_payi"]
    # Esik belirsizligi nokta tahminleriyle, ornekleme belirsizligi ana esikteki bootstrap ile sinanir;
    # bootstrap'i her esikte istemek ayni belirsizligi iki kez saymak olur.
    if all(gun > KURAL_GUN for gun in gunler) and ana_pay >= KESINLIK:
        return "yetmiyor"
    if all(gun <= KURAL_GUN for gun in gunler) and ana_pay <= 1 - KESINLIK:
        return "yetiyor"
    return "belirsiz"


def ayrinti_tablosu(gunler, sinanabilir, yedek_model):
    """Her tip x senaryo hucresi icin kaynak, esik esik gun ve pay, sinif."""
    satirlar = []
    for tip in GRUP_TIPLERI:
        for senaryo, miktar, ilk in senaryo_gruplari():
            ham_mi = bool(sinanabilir.loc[(tip, miktar, ilk)])
            kaynak = "ham" if ham_mi else yedek_model
            ozet = hucre_ozeti(gunler, kaynak, tip, miktar, ilk)
            satir = {"tip": tip, "senaryo": senaryo, "ham_grup": f"{miktar}, {ilk}", "kaynak": kaynak}
            for esik_adi, olcu, _ in esik_listesi():
                if olcu == "mutlak" or esik_adi == GORELI_ESIK:
                    satir[f"gun ({esik_adi})"] = gun_yaz(ozet[esik_adi]["gun"])
            for esik_adi, olcu, _ in esik_listesi():
                if olcu == "mutlak":
                    satir[f"72 saat sonrasi payi ({esik_adi})"] = ozet[esik_adi]["sonra_payi"]
            ana = ozet[ANA_ESIK]
            satir["ana_metin"] = f"{gun_yaz(ana['gun'])} [{gun_yaz(ana['alt'])}-{gun_yaz(ana['ust'])}]"
            satir["sinif"] = sinif_ver(ozet, ham_mi)
            satirlar.append(satir)
    return pd.DataFrame(satirlar)


def ana_tablo(ayrinti):
    """Satir tip, sutun senaryo; hucre 'gun [aralik], sinif'. Model kaynakli hucreye isaret konur."""
    ayrinti = ayrinti.copy()
    isaret = np.where(ayrinti["kaynak"] == "ham", "", "*")
    ayrinti["hucre"] = ayrinti["ana_metin"] + isaret + ", " + ayrinti["sinif"]
    tablo = ayrinti.pivot(index="tip", columns="senaryo", values="hucre")
    return tablo[[ad for ad, _, _ in SENARYOLAR]].reset_index()


def main():
    print("1/3 29'un ciktilari okunuyor...")
    gunler = sorgu(f"SELECT * FROM '{yol('veri', 'grup_toparlanma.parquet')}'")
    egriler = pd.read_csv(yol("cikti", "asama4", "g4c_ham_fark.csv"))
    sinanabilir = sinanabilir_gruplar(egriler)
    yedek_model = en_yakin_model()
    print(f"   ham veriye en yakin model: {yedek_model}")

    print("2/3 Hucreler siniflaniyor...")
    ayrinti = ayrinti_tablosu(gunler, sinanabilir, yedek_model)
    tablo = ana_tablo(ayrinti)
    print(tablo_md(tablo))
    print(ayrinti["sinif"].value_counts().to_string())

    print("3/3 Rapor yaziliyor...")
    eslesme = pd.DataFrame(senaryo_gruplari(), columns=["senaryo", "ham miktar sinifi", "ilk yagis"])
    metin = (f"Ana olcu: fazla risk < {DELTA:g}. Hucre: toparlanma gunu [%95 istasyon bootstrap araligi], sinif. "
             f"* = grup ham veriyle sinanamadi, deger '{yedek_model}' modelinin ayni satirlardaki tahmini; bu hucre "
             "belirsiz sayilir.\n\n### Ana sonuc\n\n" + tablo_md(tablo) +
             "\n### Senaryo ile ham grup eslesmesi\n\n" + tablo_md(eslesme) +
             "\n### Ayrinti: esik esik toparlanma gunu ve 72 saati asan bootstrap tekrari payi\n\n" +
             tablo_md(ayrinti.drop(columns=["ana_metin"]), 3))
    metin_yaz(yol("cikti", "asama4", "g4c_ana_sonuc.md"), metin)


if __name__ == "__main__":
    main()
