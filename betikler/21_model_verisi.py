"""Adim 21 (Asama 4, Gorev 0): Model veri seti (satir = istasyon-gun).
Okur : veri/yagis_gunluk_dogrulanmis.parquet, veri/ent_gun.parquet, cikti/istasyon_tipi_kontrol.csv
Yazar:
  veri/model_veri.parquet     model satirlari, girdiler ve hedef
  veri/olcum_gecmisi.parquet  ana analizdeki istasyonlarin sonucu bilinen butun olcum gunleri ve sezonu;
                              "onceki olcum" baska bir laboratuvar gecikmesiyle buradan yeniden bulunur
  cikti/asama4/g0_model_verisi.md
Kullanim: python betikler/21_model_verisi.py
Satirlar:
  olay_sonrasi = 1 : bagimsiz bir olaydan sonraki 0-10. gunler (yeni yagista pencere kapanir)
  olay_sonrasi = 0 : kuru gun olup yukaridaki pencerelere girmeyen olcumler; gun ve yagis girdileri bostur
  Iki tanima da uyan gunler (7-10. gunler, kuru = True) bir kez, olay_sonrasi = 1 olarak yer alir.
Onceki olcum: sonucu o gun bilinen son olcum (en az LAB_GECIKME_GUN gun once). takip_supheli de buna gore.
kume: bootstrap birimi. Yagis satirlarinda ilcedeki firtina, kuru satirlarda ilce x hafta; ayni firtinayi
  goren komsu istasyonlar bagimsiz sayilmaz.
Hedef: asim = 1, gunun olcumlerinin en az GUN_ASIM_ESIGI kadari 104'u asiyorsa.
Sezon: su yili. Olay satirlarinin sezonu firtinanin ilk gununden gelir (ortak.firtina_sezonu); bir olay
  ve ayni ilcedeki ayni firtina iki sezona bolunmez.
"""
import numpy as np
import pandas as pd

from ayarlar import GUN_ASIM_ESIGI
from ortak import (firtina_numarasi, firtina_sezonu, ilk_yagis_durumu, istasyon_tipleri, metin_yaz, olay_olcum_tablosu,
                   olay_ve_gun_tablolari, onceki_olcum_ekle, parquet_yaz, sorgu, su_yili, tablo_md, takip_supheli_mi, yol)

SUTUNLAR = ["istasyon", "tarih", "su_yili", "yil", "olay_sonrasi", "olay_id", "gun", "toplam_mm", "log_yagis",
            "onceki_kuru_gun", "ilk_yagis", "mevsim", "tip", "ilce", "onceki_asim", "onceki_gun", "takip_supheli",
            "kuru", "asim", "kume"]


def girdileri_oku():
    """Ana analizdeki istasyonlarin yagis serisini ve olcum gunlerini okur."""
    tipler = istasyon_tipleri()
    plajlar = tipler[tipler["plaj_disi"] == 0]
    yagis = sorgu(f"""SELECT istasyon, tarih, yagis_mm FROM '{yol('veri', 'yagis_gunluk_dogrulanmis.parquet')}'
                      ORDER BY istasyon, tarih""")
    olcumler = sorgu(f"SELECT * FROM '{yol('veri', 'ent_gun.parquet')}' ORDER BY istasyon, tarih")
    yagis = yagis[yagis["istasyon"].isin(plajlar["istasyon"])]
    olcumler = olcumler[olcumler["istasyon"].isin(yagis["istasyon"].unique())]
    return yagis, olcumler, plajlar.set_index("istasyon")["tip"].astype(str)


def sezonlari_ekle(olaylar, gun_yagis):
    """Olay tablosuna ilceyi, firtina numarasini ve firtina sezonunu ekler."""
    ilceler = gun_yagis.groupby("istasyon")["ilce"].first()
    olaylar = olaylar.assign(ilce=olaylar["istasyon"].map(ilceler))
    return olaylar.assign(firtina=firtina_numarasi(olaylar), olay_sezonu=firtina_sezonu(olaylar))


def satirlari_sec(olay_olcum, olaylar, gun_yagis):
    """Olay sonrasi olcumleri ve pencere disi kuru gunleri tek tabloda birlestirir."""
    olay_olcum = olay_olcum.merge(olaylar[["olay_id", "firtina", "olay_sezonu"]], on="olay_id", validate="many_to_one")
    olay_sutunlari = ["istasyon", "tarih", "olay_id", "firtina", "olay_sezonu", "gun", "toplam_mm", "onceki_kuru_gun",
                      "kuru_sayim_kesik"]
    # Pencere yeni yagista kapandigi icin bir olcum en fazla bir olaya aittir; validate bunu denetler.
    tablo = gun_yagis.merge(olay_olcum[olay_sutunlari], on=["istasyon", "tarih"], how="left", validate="one_to_one")
    tablo["olay_sonrasi"] = tablo["olay_id"].notna().astype(int)
    modelde = (tablo["olay_sonrasi"] == 1) | tablo["kuru"]
    return tablo.assign(modelde=modelde)


def kume_adi(tablo):
    """Bootstrap kumesi: yagis satirlarinda firtina, kuru satirlarda ilce x hafta."""
    hafta = tablo["tarih"].dt.to_period("W").dt.start_time.dt.strftime("%Y-%m-%d")
    kuru_kume = "hafta_" + tablo["ilce"] + "_" + hafta
    firtina_kume = "firtina_" + tablo["firtina"].astype("Int64").astype("string")
    return firtina_kume.where(tablo["olay_sonrasi"] == 1, kuru_kume)


def girdileri_ekle(tablo, tipler):
    """Hedefi, sezonu ve olcumden once bilinen girdileri hesaplar."""
    tablo = tablo.copy()
    tablo["asim"] = (tablo["asim"] >= GUN_ASIM_ESIGI).astype(int)
    tablo["tarih"] = pd.to_datetime(tablo["tarih"])
    tablo["yil"] = tablo["tarih"].dt.year
    tablo["su_yili"] = tablo["olay_sezonu"].fillna(su_yili(tablo["tarih"])).astype(int)
    tablo["log_yagis"] = np.log(tablo["toplam_mm"])
    kesik = tablo["kuru_sayim_kesik"].eq(True)
    tablo["ilk_yagis"] = ilk_yagis_durumu(tablo["onceki_kuru_gun"], kesik).where(tablo["olay_sonrasi"] == 1)
    tablo["tip"] = tablo["istasyon"].map(tipler)
    tablo = onceki_olcum_ekle(tablo, tablo)
    tablo["takip_supheli"] = takip_supheli_mi(tablo)
    tablo["kume"] = kume_adi(tablo)
    return tablo


def secim_ozeti(gun_yagis, tablo):
    """Hangi olcum gunlerinin model disinda kaldigini sayar."""
    disarida = tablo[~tablo["modelde"]]
    satirlar = [("yagisla eslesen istasyon-gun", len(gun_yagis)),
                ("sonucu belirsiz ('<' veya '>=' kaydi), disarida", int(gun_yagis["asim"].isna().sum())),
                ("yagis penceresi eksik, disarida", int(disarida["kuru_bilinmiyor"].sum())),
                ("son 7 gunde yagis var ama bagimsiz olay penceresinde degil, disarida",
                 int((~disarida["kuru_bilinmiyor"]).sum())),
                ("model satiri", int(tablo["modelde"].sum()))]
    return pd.DataFrame(satirlar, columns=["asama", "istasyon_gun"])


def grup_ozeti(model, sutunlar):
    """Satir, asim, istasyon ve olay sayilari."""
    ozet = model.groupby(sutunlar, dropna=False).agg(
        satir=("asim", "size"), asim=("asim", "sum"), asim_orani=("asim", "mean"),
        istasyon=("istasyon", "nunique"), olay=("olay_id", "nunique"))
    return ozet.reset_index()


def girdi_ozeti(model):
    """Her girdinin bos satir payi ve dagilimi."""
    satirlar = []
    for ad, grup in [("yagis sonrasi", model[model["olay_sonrasi"] == 1]), ("kuru", model[model["olay_sonrasi"] == 0])]:
        sutunlar = ["onceki_gun", "onceki_asim", "takip_supheli"]
        if ad == "yagis sonrasi":  # kuru satirlarda yagis girdileri tanim geregi bostur
            sutunlar = ["toplam_mm", "onceki_kuru_gun", "ilk_yagis"] + sutunlar
        for sutun in sutunlar:
            degerler = grup[sutun].astype(float)
            satirlar.append(dict(satirlar=ad, girdi=sutun, bos_pay=degerler.isna().mean(), ortalama=degerler.mean(),
                                 ceyrek1=degerler.quantile(0.25), medyan=degerler.median(),
                                 ceyrek3=degerler.quantile(0.75)))
    return pd.DataFrame(satirlar)


def rapor_metni(model, secim):
    """g0_model_verisi.md icerigi."""
    olaylar = model[model["olay_sonrasi"] == 1]
    gruplu = model.assign(satirlar=np.where(model["olay_sonrasi"] == 1, "yagis sonrasi", "kuru"))
    toplam = grup_ozeti(gruplu.assign(satirlar="toplam"), ["satirlar"])
    eylul_ekim = olaylar[olaylar["su_yili"] != su_yili(olaylar["tarih"])]
    return ("### Satir secimi\n\n" + tablo_md(secim) +
            "\n### Satir, asim orani, istasyon ve olay sayisi\n\n" +
            tablo_md(pd.concat([grup_ozeti(gruplu, ["satirlar"]), toplam])) +
            f"\nOlay sonrasi satirlardan ayni zamanda kuru gun olan (7-10. gunler): {olaylar['kuru'].sum():,}\n"
            f"Sezon sinirini asan (eylulde baslayan firtinanin ekim olcumu) satir: {len(eylul_ekim)}, "
            f"olay: {eylul_ekim['olay_id'].nunique()}\n"
            "\n### Gun bazinda (yagis sonrasi)\n\n" + tablo_md(grup_ozeti(olaylar, ["gun"]).astype({"gun": int})) +
            "\n### Istasyon tipi\n\n" + tablo_md(grup_ozeti(gruplu, ["tip", "satirlar"])) +
            "\n### Mevsim\n\n" + tablo_md(grup_ozeti(gruplu, ["mevsim", "satirlar"])) +
            "\n### Ilce\n\n" + tablo_md(grup_ozeti(model, ["ilce"])) +
            "\n### Sezon (su yili)\n\n" + tablo_md(grup_ozeti(model, ["su_yili"])) +
            "\n### Girdiler\n\n" + tablo_md(girdi_ozeti(model)))


def main():
    print("1/4 Girdiler okunuyor...")
    yagis, olcumler, tipler = girdileri_oku()
    print("2/4 Yagis olaylari ve kuru gunler bulunuyor...")
    olaylar, gun_yagis = olay_ve_gun_tablolari(yagis, olcumler)
    olaylar = sezonlari_ekle(olaylar, gun_yagis)
    olay_olcum = olay_olcum_tablosu(olaylar, gun_yagis)
    print("3/4 Satirlar seciliyor, girdiler ekleniyor...")
    # Sonucu bilinmeyen olcum ne hedef ne de "onceki olcum" olabilir.
    tablo = satirlari_sec(olay_olcum, olaylar, gun_yagis[gun_yagis["asim"].notna()])
    secim = secim_ozeti(gun_yagis, tablo)
    tablo = girdileri_ekle(tablo, tipler)
    model = tablo[tablo["modelde"]]
    print("4/4 Tablolar yaziliyor...")
    parquet_yaz(model[SUTUNLAR], "model_veri.parquet", "istasyon, tarih")
    parquet_yaz(tablo[["istasyon", "tarih", "su_yili", "asim"]], "olcum_gecmisi.parquet", "istasyon, tarih")
    metin = rapor_metni(model, secim)
    metin_yaz(yol("cikti", "asama4", "g0_model_verisi.md"), metin)
    print(metin)


if __name__ == "__main__":
    main()
