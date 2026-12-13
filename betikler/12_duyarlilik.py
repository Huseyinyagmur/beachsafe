"""Adim 12 (Asama 3, Gorev 5): Ana sonuclarin tanim secimlerine duyarliligi, tek tabloda.
Her senaryoda ana analizin tek bir ogesi degisir; digerleri ayni kalir.
Okur : veri/ent_temiz.parquet, veri/ent_gun.parquet, veri/yagis_gunluk.parquet,
       veri/yagis_gunluk_B_30km_0.7.parquet, veri/yagis_gunluk_dogrulanmis.parquet
Yazar: cikti/asama3/g5_duyarlilik.md, cikti/asama3/g5_duyarlilik.csv, sekiller/g10_duyarlilik.png
Kullanim (sirayla):
  python betikler/03_yagis_eslestir.py --secim B --km 30
  python betikler/12_duyarlilik.py
"""
import numpy as np
import pandas as pd

from ayarlar import DUYARLILIK_KURU_PENCERE, ENT_SINIR, ENT_SINIR_DUYARLILIK, KURU_PENCERE
from grafik import RENK, YAZI2, plt
from ortak import metin_yaz, senaryo_calistir, sinif_sayilari, sorgu, tablo_md, yol

TABLO_GUNLERI = [2, 3, 4]
ANA = "ana analiz (Asama 2)"


def istasyon_gun_tablosu(sinir=ENT_SINIR, orange_esit=False):
    """Istasyon-gun asim oranini verilen sinirla temiz olcumlerden yeniden hesaplar.

    orange_esit: Orange'in '>=' satirlari olculen deger ('=') sayilir. Bu satirlarin degerleri cok dusuk
    (or. >=2), yani isaret buyuk olasilikla bir kodlama aliskanligi ve asim bilgisi bosuna kayboluyor."""
    olcumler = sorgu(f"""SELECT istasyon, tarih, ilce, qualifier, sonuc, sansur_tipi, log10_sonuc, yorum_takip
                         FROM '{yol('veri', 'ent_temiz.parquet')}'
                         ORDER BY istasyon, tarih, saat, qualifier, sonuc, yontem, birim""")
    sansur = olcumler["sansur_tipi"].copy()
    if orange_esit:
        degisen = (olcumler["ilce"] == "Orange") & (olcumler["qualifier"] == ">=")
        print(f"    '=' sayilan Orange satiri: {degisen.sum():,}")
        sansur[degisen] = "yok"
    sonuc = olcumler["sonuc"]
    # '>' ile verilen deger sinira esitse gercek deger sinirin ustundedir; '>=' icin bu kesin degildir.
    isaret = olcumler["qualifier"]
    kesin_ust = ((isaret == ">") & (sonuc >= sinir)) | ((isaret == ">=") & (sonuc > sinir))
    kosullar = [sansur == "alt", sansur == "yok", kesin_ust]
    olcumler["asim"] = np.select(kosullar, [0.0, (sonuc > sinir).astype(float), 1.0], np.nan)
    # Ortalama alinirken toplama sirasi sabit kalsin diye degerler siralanir (tekrar uretilebilirlik).
    gruplar = olcumler.sort_values(["istasyon", "tarih", "asim"]).groupby(["istasyon", "tarih"])
    return gruplar.agg(asim=("asim", "mean"), log10_ort=("log10_sonuc", "mean"), n_olcum=("sonuc", "size"),
                       yorum_takip=("yorum_takip", "max")).reset_index()


def yagis_oku(dosya):
    """Gunluk yagis serisini sabit sirayla okur."""
    return sorgu(f"SELECT istasyon, tarih, yagis_mm FROM '{yol('veri', dosya)}' ORDER BY istasyon, tarih")


def senaryolari_kur():
    """Senaryo adi -> (yagis serisi, istasyon-gun tablosu, kuru pencere)."""
    ana_yagis = yagis_oku("yagis_gunluk.parquet")
    ana_gun = istasyon_gun_tablosu()
    senaryolar = {
        ANA: (ana_yagis, ana_gun, KURU_PENCERE),
        f"sinir {ENT_SINIR_DUYARLILIK}": (ana_yagis, istasyon_gun_tablosu(sinir=ENT_SINIR_DUYARLILIK), KURU_PENCERE),
        "Orange '>=' satirlari '='": (ana_yagis, istasyon_gun_tablosu(orange_esit=True), KURU_PENCERE),
        "yagis ayari B / 30 km / 0,7": (yagis_oku("yagis_gunluk_B_30km_0.7.parquet"), ana_gun, KURU_PENCERE)}
    for pencere in DUYARLILIK_KURU_PENCERE:
        senaryolar[f"kuru gun tanimi {pencere} gun"] = (ana_yagis, ana_gun, pencere)
    senaryolar["yagis gunu dogrulanmis kaydirma (Gorev 1)"] = (
        yagis_oku("yagis_gunluk_dogrulanmis.parquet"), ana_gun, KURU_PENCERE)
    return senaryolar


def ana_analizi_dogrula(ana_gun):
    """Burada hesaplanan asim, 02 betiginin yazdigi tabloyla ayni olmali; degilse senaryolar kiyaslanamaz."""
    kayitli = sorgu(f"SELECT asim FROM '{yol('veri', 'ent_gun.parquet')}' ORDER BY istasyon, tarih")
    if not np.allclose(kayitli["asim"], ana_gun["asim"], equal_nan=True):
        raise ValueError("Ana analizin asim degerleri ent_gun.parquet ile uyusmuyor.")
    print("  ana analizin asim degerleri ent_gun.parquet ile ayni")


def senaryo_satiri(ad, sonuc):
    """Bir senaryonun tablo satiri: 2-4. gun farklari, medyanlar ve iyilesme siniflari."""
    egri = sonuc["egri"].set_index("gun")
    satir = dict(senaryo=ad, istasyon=sonuc["gun_yagis"]["istasyon"].nunique(), olcum=int(egri["n_olcum"].sum()))
    for gun in TABLO_GUNLERI:
        satir[f"fark_{gun}"] = egri["fark"][gun]
        satir[f"ga_alt_{gun}"] = egri["fark_ga_alt"][gun]
        satir[f"ga_ust_{gun}"] = egri["fark_ga_ust"][gun]
        satir[f"medyan_{gun}"] = egri["ist_medyan_fark"][gun]
    for sutun, onek in [("sinif", "nokta"), ("ga_sinif", "GA")]:
        for sinif, sayi in sinif_sayilari(sonuc["iyilesme"][sutun]).items():
            satir[f"{onek}: {sinif}"] = sayi
    return satir


def sekil_ciz(tablo):
    """Her senaryoda 2., 3. ve 4. gun farki ile guven araligi."""
    fig, eksen = plt.subplots(figsize=(8, 4))
    konum = np.arange(len(tablo))[::-1]
    for sira, gun in enumerate(TABLO_GUNLERI):
        fark = tablo[f"fark_{gun}"]
        hata = [fark - tablo[f"ga_alt_{gun}"], tablo[f"ga_ust_{gun}"] - fark]
        eksen.errorbar(fark, konum + (1 - sira) * 0.22, xerr=hata, fmt="o", color=RENK[sira],
                       label=f"{gun}. gun", lw=1.5)
    eksen.axvline(0, color=YAZI2, lw=1)
    eksen.set_yticks(konum, tablo["senaryo"])
    eksen.set_xlabel("asim orani - kuru referans (%95 GA)")
    eksen.set_title("Yagis sonrasi farkin tanim secimlerine duyarliligi")
    eksen.legend(fontsize=8, loc="upper left", bbox_to_anchor=(1, 1))
    fig.savefig(yol("sekiller", "g10_duyarlilik.png"), bbox_inches="tight")
    plt.close(fig)


def main():
    print("1/3 Senaryo girdileri hazirlaniyor...")
    senaryolar = senaryolari_kur()
    ana_analizi_dogrula(senaryolar[ANA][1])
    print("2/3 Senaryolar hesaplaniyor...")
    satirlar = []
    for ad, (yagis, istasyon_gun, pencere) in senaryolar.items():
        print(f"  {ad}")
        satirlar.append(senaryo_satiri(ad, senaryo_calistir(yagis, istasyon_gun, pencere)))
    tablo = pd.DataFrame(satirlar)
    print("3/3 Tablo ve sekil yaziliyor...")
    metin = "### Duyarlilik ozeti\n\n" + tablo_md(tablo)
    metin_yaz(yol("cikti", "asama3", "g5_duyarlilik.md"), metin)
    tablo.round(4).to_csv(yol("cikti", "asama3", "g5_duyarlilik.csv"), index=False)
    sekil_ciz(tablo)
    print(metin)


if __name__ == "__main__":
    main()
