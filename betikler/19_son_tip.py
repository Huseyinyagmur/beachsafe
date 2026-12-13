"""Adim 19: Analizlerde kullanilacak son istasyon tiplerinin dagilimi ve kiyidan uzak istasyonlar.
Okur : cikti/istasyon_tipi_kontrol.csv, veri/osm_ogeler.parquet (once 18)
Yazar: cikti/asama3/g3_son_tip.md
Kullanim: python betikler/19_son_tip.py
Son tip ayarlar.TIP_ONCELIGI sirasiyla belirlenir (ortak.istasyon_tipleri).
Kiyidan uzak istasyonlar yalniz listelenir. plaj_disi isareti ayarlar.py'deki kurala gore elle konur: liman ve
lagun istasyonlari da acik deniz kiyisindan uzaktadir ama analizde kalir.
"""
import numpy as np
import pandas as pd
import shapely
from shapely import STRtree

from ayarlar import CIKIS_NOKTASI_IFADESI, KIYIDAN_UZAK_M
from ortak import ISTASYON_TIPLERI, istasyon_tipleri, kontrol_listesi_oku, metin_yaz, sorgu, tablo_md, yol

METRE_ENLEM, METRE_BOYLAM = 110900, 111320  # bir derecenin metre karsiligi (boylam ekvatorda)
ARAMA_PAYI = 0.25                           # kiyi cizgisi istasyonun bu kadar derece cevresinde aranir


def kiyi_uzakliklari(liste):
    """Her istasyonun OSM kiyi cizgisine metre olarak uzakligi."""
    kiyi = sorgu(f"SELECT wkt FROM '{yol('veri', 'osm_ogeler.parquet')}' WHERE tur = 'kiyi' ORDER BY osm_id, wkt")
    cizgiler = shapely.from_wkt(kiyi["wkt"].to_numpy())
    dizin = STRtree(cizgiler)
    uzakliklar = []
    for enlem, boylam in zip(liste["enlem"], liste["boylam"]):
        kutu = shapely.box(boylam - ARAMA_PAYI, enlem - ARAMA_PAYI, boylam + ARAMA_PAYI, enlem + ARAMA_PAYI)
        # Derece cinsinden uzaklik enlem ve boylamda farkli olur; metreye cevirip olcmek gerekir.
        olcek = np.array([METRE_BOYLAM * np.cos(np.radians(enlem)), METRE_ENLEM])
        merkez = np.array([boylam, enlem])
        yakinlar = shapely.transform(cizgiler[dizin.query(kutu)], lambda nokta: (nokta - merkez) * olcek)
        uzakliklar.append(shapely.distance(yakinlar, shapely.Point(0, 0)).min(initial=np.inf))
    return np.array(uzakliklar)


def dagilim_tablosu(tipler):
    """Son tiplerin sayisi: butun istasyonlar, plaj disi olanlar ve ana analizde kalanlar."""
    tablo = pd.DataFrame({"toplam": tipler["tip"].value_counts(),
                          "plaj_disi": tipler.loc[tipler["plaj_disi"] == 1, "tip"].value_counts()})
    tablo = tablo.reindex(ISTASYON_TIPLERI).fillna(0).astype(int)
    tablo["ana_analiz"] = tablo["toplam"] - tablo["plaj_disi"]
    tablo.loc["toplam"] = tablo.sum()
    return tablo.reset_index(names="son_tip")


def cikis_noktasi_istasyonlari(liste):
    """Aciklamasinda CIKIS_NOKTASI_IFADESI gecen istasyonlar; son tipi dere_drenaj olmayan varsa uyarir."""
    secilen = liste[liste["aciklama"].fillna("").str.contains(CIKIS_NOKTASI_IFADESI, case=False, regex=False)]
    aykiri = secilen.loc[secilen["son_tip"] != "dere_drenaj", "ad"].tolist()
    if aykiri:
        print(f"  UYARI: isim kuralina uymayan istasyonlar: {aykiri}")
    sutunlar = ["istasyon_id", "ad", "aciklama", "son_tip", "elle_kaynak", "uydu_gerekce"]
    return secilen[sutunlar].fillna("").sort_values("istasyon_id")


def main():
    print("1/3 Son tipler belirleniyor...")
    liste = kontrol_listesi_oku()
    tipler = istasyon_tipleri()
    liste["son_tip"] = tipler["tip"]
    kaynaklar = tipler["kaynak"].value_counts().rename_axis("kaynak").reset_index(name="istasyon")
    print("2/3 Kiyi uzakliklari olculuyor...")
    liste["kiyi_m"] = kiyi_uzakliklari(liste).round().astype(int)
    uzaklar = liste[(liste["kiyi_m"] > KIYIDAN_UZAK_M) & (liste["plaj_disi"] == 0)]
    uzaklar = uzaklar.sort_values(["kiyi_m", "istasyon_id"], ascending=[False, True])
    cikis_noktalari = cikis_noktasi_istasyonlari(liste)
    elle_kaynaklar = liste["elle_kaynak"].value_counts().rename_axis("elle_kaynak").reset_index(name="istasyon")
    bakilmayan = int(((liste["kontrol_et"] == 1) & liste["uydu_tip"].isna() & liste["elle_tip"].isna()).sum())
    print("3/3 Yaziliyor...")
    sutunlar = ["istasyon_id", "ad", "aciklama", "ilce", "kiyi_m", "son_tip", "koordinat_supheli"]
    metin = ("### Son tip dagilimi\n\n" + tablo_md(dagilim_tablosu(tipler)) +
             "\n### Son tipin kaynagi\n\n" + tablo_md(kaynaklar) +
             "\n### elle_tip etiketlerinin kaynagi\n\n" + tablo_md(elle_kaynaklar) +
             f"\n### Isim kurali, aciklamada '{CIKIS_NOKTASI_IFADESI}': {len(cikis_noktalari)} istasyon\n\n" +
             tablo_md(cikis_noktalari) +
             f"\nkoordinat_supheli = 1: {liste['koordinat_supheli'].sum()} istasyon\n" +
             f"\nkontrol_et = 1 olup hic bakilmamis (son tip hala otomatik oneri): {bakilmayan} istasyon\n" +
             f"\n### Kiyi cizgisine {KIYIDAN_UZAK_M} m'den uzak, plaj_disi isaretlenmemis: {len(uzaklar)} istasyon\n\n" +
             tablo_md(uzaklar[sutunlar]) + "\nKiyi cizgisi: (c) OpenStreetMap katkicilari, ODbL.\n")
    metin_yaz(yol("cikti", "asama3", "g3_son_tip.md"), metin)
    print(metin)


if __name__ == "__main__":
    main()
