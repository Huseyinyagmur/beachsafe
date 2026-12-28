"""Adim 31 (Asama 4c, Gorev 4): Istasyon tablosu, tip ve kirlilik seviyesi.
Okur : veri/model_veri.parquet (21), veri/kuru_referans.parquet (04), cikti/istasyon_tipi_kontrol.csv
Yazar: cikti/asama4/g4c_istasyon.csv, cikti/asama4/g4c_istasyon.md
Kullanim: python betikler/31_istasyon_kirlilik.py

Istasyon duzeyinde toparlanma gunu verilmez: 4b'de gec toparlanma etkisi tek ve cift sezonlar arasinda zayif
tekrarlandi. Istasyon icin yalniz tipi ve kis (Kasim-Mart) kuru hava asim oranina gore kirlilik seviyesi verilir:
  dusuk < KIRLILIK_SINIRLARI[0] <= orta <= KIRLILIK_SINIRLARI[1] < yuksek
Kuru gunu MIN_KURU'dan az olan istasyon "veri yetersiz" sayilir. veri/kuru_referans.parquet butun yillari kullanir;
burada yalniz betimsel olarak kullanilir, hicbir modele girmez.
"""
import numpy as np

from ayarlar import KIRLILIK_SINIRLARI, MIN_KURU
from ortak import ISTASYON_TIPLERI, istasyon_bilgisi, kontrol_listesi_oku, metin_yaz, sorgu, tablo_md, yol

KIRLILIK_ADLARI = ["dusuk", "orta", "yuksek", "veri yetersiz"]


def kirlilik_seviyesi(kuru_oran, kuru_gun):
    """Kis kuru asim oranina gore seviye; kuru gunu yetmeyen istasyon 'veri yetersiz'."""
    dusuk_sinir, yuksek_sinir = KIRLILIK_SINIRLARI
    kosullar = [kuru_gun < MIN_KURU, kuru_oran < dusuk_sinir, kuru_oran > yuksek_sinir]
    return np.select(kosullar, ["veri yetersiz", "dusuk", "yuksek"], "orta")


def istasyon_tablosu(model):
    """Her istasyonun kodu, yer aciklamasi, ilcesi, tipi, kis kuru orani ve kirlilik seviyesi."""
    bilgi = istasyon_bilgisi(model).rename(columns={"ad": "kod"})
    # Kontrol listesindeki "ad" BeachWatch istasyon kodudur (bazilari sayi); okunur yer adi "aciklama"dadir.
    liste = kontrol_listesi_oku().rename(columns={"istasyon_id": "istasyon"})
    bilgi = bilgi.merge(liste[["istasyon", "aciklama"]], on="istasyon", how="left", validate="one_to_one")
    referans = sorgu(f"""SELECT istasyon, p0 AS kuru_oran, n_kuru AS kuru_gun
                         FROM '{yol('veri', 'kuru_referans.parquet')}' WHERE mevsim = 'kis'""")
    tablo = bilgi[["istasyon", "kod", "aciklama", "ilce", "tip", "koordinat_supheli"]].merge(
        referans, on="istasyon", how="left", validate="one_to_one")
    # Kis kuru gunu hic olmayan istasyon referans tablosunda yoktur; sifir gun olarak "veri yetersiz" olur.
    tablo["kuru_gun"] = tablo["kuru_gun"].fillna(0).astype(int)
    tablo["kirlilik"] = kirlilik_seviyesi(tablo["kuru_oran"].to_numpy(), tablo["kuru_gun"].to_numpy())
    return tablo.sort_values("istasyon").reset_index(drop=True)


def ozet_tablosu(tablo):
    """Tip x kirlilik seviyesi istasyon sayilari ve her tipin kuru oran medyani."""
    sayilar = tablo.pivot_table(index="tip", columns="kirlilik", values="istasyon", aggfunc="count", fill_value=0)
    sayilar = sayilar.reindex(index=ISTASYON_TIPLERI, columns=KIRLILIK_ADLARI, fill_value=0)
    sayilar["toplam"] = sayilar.sum(axis=1)
    sayilar.loc["toplam"] = sayilar.sum()
    yeterli = tablo[tablo["kirlilik"] != "veri yetersiz"]
    # Medyan sutunu toplam satirindan sonra eklenir; boylece sayi sutunlari tam sayi kalir.
    sayilar["kuru_oran_medyani"] = yeterli.groupby("tip")["kuru_oran"].median()
    return sayilar.reset_index()


def main():
    print("1/2 Veri okunuyor...")
    model = sorgu(f"SELECT istasyon, tip, ilce, asim, olay_sonrasi FROM '{yol('veri', 'model_veri.parquet')}'")
    tablo = istasyon_tablosu(model)
    print(f"   istasyon {len(tablo)}")

    print("2/2 Tablolar yaziliyor...")
    tablo.to_csv(yol("cikti", "asama4", "g4c_istasyon.csv"), index=False)
    ozet = ozet_tablosu(tablo)
    print(tablo_md(ozet))
    sinirlar = f"dusuk < {KIRLILIK_SINIRLARI[0]:g}, orta {KIRLILIK_SINIRLARI[0]:g}-{KIRLILIK_SINIRLARI[1]:g}, " \
               f"yuksek > {KIRLILIK_SINIRLARI[1]:g}; kis kuru gunu < {MIN_KURU}: veri yetersiz"
    metin = (f"Kirlilik seviyesi: kis (Kasim-Mart) kuru hava asim orani; {sinirlar}. Butun istasyonlar "
             "cikti/asama4/g4c_istasyon.csv dosyasinda.\n\n### Tip x kirlilik seviyesi (istasyon sayisi)\n\n" +
             tablo_md(ozet, 3))
    metin_yaz(yol("cikti", "asama4", "g4c_istasyon.md"), metin)


if __name__ == "__main__":
    main()
