"""Adim 10 (Asama 3, Gorev 3): Dere/drenaj bayragini elle kontrol etmek icin istasyon listesi.
Okur : ham/beach-monitoring-stations.csv, veri/istasyon_tipi.parquet, veri/kuru_referans.parquet,
       veri/ent_gun.parquet
Yazar: cikti/istasyon_tipi_kontrol.csv
Kullanim: python betikler/10_istasyon_kontrol_listesi.py   (once 02-05)
Dosya Turkce Excel'de dogru acilsin diye noktali virgul ve ondalik virgul kullanir.
Betik yeniden calisirsa daha once doldurulan elle_tip degerleri korunur.
"""
import os

import numpy as np
import pandas as pd

from ayarlar import KONTROL_ILK_N, MIN_KURU
from ortak import sorgu, yol

CIKTI = yol("cikti", "istasyon_tipi_kontrol.csv")


def istasyonlari_oku():
    """Yagisla eslesen istasyonlarin adi, aciklamasi, konumu, bayragi ve tum yil kuru referansi."""
    return sorgu(f"""
        SELECT tip.istasyon AS istasyon_id, ham.Station_Name AS ad, ham.Station_Description AS aciklama,
               gun.ilce, gun.lat AS enlem, gun.lon AS boylam, tip.dere_drenaj::INT AS otomatik_bayrak,
               referans.p0 AS kuru_referans, referans.n_kuru
        FROM '{yol('veri', 'kuru_referans.parquet')}' AS referans
        JOIN '{yol('veri', 'istasyon_tipi.parquet')}' AS tip USING (istasyon)
        JOIN read_csv('{yol('ham', 'beach-monitoring-stations.csv')}', all_varchar=true, header=true) AS ham
             ON TRY_CAST(ham.Station_id AS INTEGER) = tip.istasyon
        JOIN (SELECT istasyon, ANY_VALUE(ilce) AS ilce, ANY_VALUE(lat) AS lat, ANY_VALUE(lon) AS lon
              FROM '{yol('veri', 'ent_gun.parquet')}' GROUP BY istasyon) AS gun ON gun.istasyon = tip.istasyon
        WHERE referans.mevsim = 'tum'
        ORDER BY tip.istasyon""")


def oncelik_sirala(tablo):
    """Once bayragi 1 olanlar, sonra bayragi 0 olup referansi en yuksek KONTROL_ILK_N, sonra digerleri."""
    bayraksiz = tablo[(tablo["otomatik_bayrak"] == 0) & (tablo["n_kuru"] >= MIN_KURU)]
    yuksek_referansli = bayraksiz.nlargest(KONTROL_ILK_N, "kuru_referans")["istasyon_id"]
    oncelik = np.select([tablo["otomatik_bayrak"] == 1, tablo["istasyon_id"].isin(yuksek_referansli)], [1, 2], 3)
    sirali = tablo.assign(oncelik=oncelik).sort_values(
        ["oncelik", "kuru_referans", "istasyon_id"], ascending=[True, False, True])
    print(f"  bayrak 1: {(oncelik == 1).sum()} | bayrak 0, yuksek referans: {(oncelik == 2).sum()} "
          f"| diger: {(oncelik == 3).sum()}")
    return sirali.drop(columns=["oncelik", "n_kuru"])


def elle_tipleri_koru(tablo):
    """Var olan dosyadaki elle_tip degerlerini tasir; yoksa sutunu bos acar."""
    if not os.path.exists(CIKTI):
        return tablo.assign(elle_tip="")
    onceki = pd.read_csv(CIKTI, sep=None, engine="python", encoding="utf-8-sig", dtype=str)
    doldurulan = onceki.assign(istasyon_id=onceki["istasyon_id"].astype(int)).set_index("istasyon_id")["elle_tip"]
    print(f"  korunan elle_tip degeri: {doldurulan.notna().sum()}")
    return tablo.assign(elle_tip=tablo["istasyon_id"].map(doldurulan).fillna(""))


def main():
    print("1/2 Istasyonlar okunuyor...")
    tablo = oncelik_sirala(istasyonlari_oku())
    tablo["google_maps"] = [f"https://www.google.com/maps?q={enlem},{boylam}"
                            for enlem, boylam in zip(tablo["enlem"], tablo["boylam"])]
    tablo["kuru_referans"] = tablo["kuru_referans"].round(3)
    print("2/2 Liste yaziliyor...")
    tablo = elle_tipleri_koru(tablo)
    # utf-8-sig: Excel, isaret olmadan dosyayi UTF-8 saymiyor ve harfleri bozuyor.
    tablo.to_csv(CIKTI, index=False, sep=";", decimal=",", encoding="utf-8-sig")
    print(f"{len(tablo)} istasyon -> cikti/istasyon_tipi_kontrol.csv")


if __name__ == "__main__":
    main()
