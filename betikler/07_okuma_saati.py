"""Adim 7 (Asama 3, Gorev 1): Yagis okuma saatleri ve tarih kaymasi kontrolu.
Sorun: Sabah 07:00'de okunan yagis, buyuk olcude bir onceki gune aittir. GHCN bunu okuma gunune yazar.
Bu betik okuma saatlerini (OBS-TIME) dokumler ve her kaynagin gercekten kaymis olup olmadigini sinar.
Okur : ghcn_cache/*.csv.gz, ghcn_cache/ghcnd-inventory.txt, veri/yagis_adaylar.parquet,
       veri/yagis_gunluk.parquet
Yazar: veri/kaynak_gecikme.parquet (03 betigi --hizalama dogrulanmis icin okur), cikti/asama3/g1_okuma_saati.md
Kullanim: python betikler/07_okuma_saati.py   (once: python betikler/03_yagis_eslestir.py --secim)
Sinama: Havaalani istasyonlari (USW) gunu gece yarisinda kapatir. Sabah okunan kaynagin yagisi, en yakin
havaalaninin ONCEKI gunuyle AYNI gununden daha uyumluysa kaynak kaymistir.
"""
import duckdb
import numpy as np
import pandas as pd

from ayarlar import EN_ERKEN_TARIH, HAVAALANI_MAX_KM, MIN_ORTAK_GUN, SABAH_SON_SAAT
from ortak import metin_yaz, parquet_yaz, sorgu, tablo_md, uzaklik_km, yol

SAAT_GRUBU_SQL = f"""CASE WHEN saat IS NULL THEN 'bos'
                          WHEN saat BETWEEN 1 AND {SABAH_SON_SAAT} THEN 'sabah (00:01-12:00)'
                          WHEN saat BETWEEN {SABAH_SON_SAAT + 1} AND 2359 THEN 'ogleden sonra/aksam'
                          ELSE 'gece yarisi (00:00 veya 24:00)' END"""


def okumalari_yukle():
    """Aday yagis istasyonlarinin kalite bayraksiz gunluk yagislarini gecici tabloya alir."""
    sutunlar = ["kaynak", "gun", "olcu", "deger", "olcum_notu", "kalite", "veri_kaynagi", "saat_metni"]
    duckdb.sql(f"""CREATE OR REPLACE TABLE okumalar AS
        SELECT kaynak, left(kaynak, 3) AS tip, strptime(gun, '%Y%m%d')::DATE AS tarih,
               deger::DOUBLE / 10 AS yagis_mm, TRY_CAST(saat_metni AS INTEGER) AS saat
        FROM read_csv('{yol('ghcn_cache')}/*.csv.gz', header=false, all_varchar=true, names={sutunlar})
        WHERE olcu = 'PRCP' AND kalite IS NULL AND gun >= '{EN_ERKEN_TARIH.replace('-', '')}'
          AND kaynak IN (SELECT gid FROM '{yol('veri', 'yagis_adaylar.parquet')}')""")


def saat_dagilimi():
    """Kaynak tipine gore okuma saati dagilimi: once butun adaylar, sonra ana seride kullanilan gunler."""
    adaylar = sorgu(f"""SELECT tip, {SAAT_GRUBU_SQL} AS okuma_saati, COUNT(*) AS gun,
                               COUNT(DISTINCT kaynak) AS kaynak_sayisi
                        FROM okumalar GROUP BY ALL ORDER BY tip, okuma_saati""")
    kullanilan = sorgu(f"""SELECT o.tip, {SAAT_GRUBU_SQL} AS okuma_saati, COUNT(*) AS plaj_gunu,
                                  COUNT(DISTINCT o.kaynak) AS kaynak_sayisi
                           FROM '{yol('veri', 'yagis_gunluk.parquet')}' AS seri
                           JOIN okumalar AS o ON o.kaynak = seri.kaynak AND o.tarih = seri.tarih::DATE
                           GROUP BY ALL ORDER BY o.tip, okuma_saati""")
    adaylar["tip_ici_pay"] = adaylar["gun"] / adaylar.groupby("tip")["gun"].transform("sum")
    kullanilan["toplam_pay"] = kullanilan["plaj_gunu"] / kullanilan["plaj_gunu"].sum()
    return adaylar, kullanilan


def havaalani_ciftleri():
    """Her kaynak icin HAVAALANI_MAX_KM icindeki havaalani istasyonlarini ve mesafelerini listeler."""
    envanter = pd.read_csv(yol("ghcn_cache", "ghcnd-inventory.txt"), sep=r"\s+", header=None,
                           names=["kaynak", "lat", "lon", "olcu", "ilk_yil", "son_yil"])
    konumlar = envanter[envanter["olcu"] == "PRCP"].set_index("kaynak")
    kaynaklar = sorgu("SELECT DISTINCT kaynak, tip FROM okumalar ORDER BY kaynak")
    havaalanlari = kaynaklar.loc[kaynaklar["tip"] == "USW", "kaynak"]
    digerleri = kaynaklar.loc[kaynaklar["tip"].isin(["US1", "USC"]), "kaynak"]
    ciftler = []
    for kaynak in digerleri:
        mesafeler = uzaklik_km(konumlar.lat[kaynak], konumlar.lon[kaynak],
                               konumlar.lat[havaalanlari].values, konumlar.lon[havaalanlari].values)
        for havaalani, mesafe in zip(havaalanlari, mesafeler):
            if mesafe <= HAVAALANI_MAX_KM:
                ciftler.append(dict(kaynak=kaynak, havaalani=havaalani, km=float(mesafe)))
    return pd.DataFrame(ciftler)


def gecikme_hesapla(ciftler):
    """Kaynak ile en yakin havaalaninin ayni gun ve onceki gun korelasyonu (sabah ve diger okumalar ayri)."""
    duckdb.register("ciftler", ciftler)
    # Korelasyon paralel hesaplaninca son basamaklar degisir; yuvarlama ciktiyi sabitler.
    hepsi = sorgu(f"""
        SELECT o.tip, c.kaynak, c.havaalani, c.km, o.saat BETWEEN 1 AND {SABAH_SON_SAAT} AS sabah,
               COUNT(*) AS ortak_gun, ROUND(corr(o.yagis_mm, ayni.yagis_mm), 6) AS kor_ayni_gun,
               ROUND(corr(o.yagis_mm, onceki.yagis_mm), 6) AS kor_onceki_gun
        FROM ciftler AS c
        JOIN okumalar AS o ON o.kaynak = c.kaynak AND o.saat IS NOT NULL
        JOIN okumalar AS ayni ON ayni.kaynak = c.havaalani AND ayni.tarih = o.tarih
        JOIN okumalar AS onceki ON onceki.kaynak = c.havaalani AND onceki.tarih = o.tarih - 1
        GROUP BY ALL HAVING COUNT(*) >= {MIN_ORTAK_GUN}""")
    en_yakin = hepsi.sort_values(["kaynak", "sabah", "km"]).groupby(["kaynak", "sabah"]).head(1)
    return en_yakin.assign(onceki_gun_daha_uyumlu=en_yakin["kor_onceki_gun"] > en_yakin["kor_ayni_gun"])


def kaydirma_karari(gecikme):
    """Sabah okumasi olan her kaynak icin tarihin geri alinip alinmayacagini belirler."""
    kararlar = sorgu(f"""SELECT DISTINCT kaynak, tip FROM okumalar
                         WHERE saat BETWEEN 1 AND {SABAH_SON_SAAT} ORDER BY kaynak""")
    sinanan = gecikme[gecikme["sabah"]].drop(columns=["tip", "sabah"])
    kararlar = kararlar.merge(sinanan, on="kaynak", how="left")
    kararlar["sinandi"] = kararlar["ortak_gun"].notna()
    # Sinanamayan CoCoRaHS (US1) kaynagi kaydirilir: sinanan US1'lerin buyuk cogunlugu kaymis cikti.
    # Sinanamayan COOP (USC) oldugu gibi kalir: o grupta kaymis ve kaymamis kaynak sayisi yakin.
    uyumlu = kararlar["onceki_gun_daha_uyumlu"].eq(True)
    kararlar["kaydir"] = np.where(kararlar["sinandi"], uyumlu, kararlar["tip"] == "US1")
    return kararlar


def gecikme_ozeti(gecikme):
    """Kaynak tipi ve okuma zamanina gore kac kaynagin onceki gunle daha uyumlu oldugu."""
    tablo = gecikme.assign(okuma=np.where(gecikme["sabah"], "sabah", "ogleden sonra/gece"))
    return tablo.groupby(["tip", "okuma"]).agg(
        sinanan_kaynak=("kaynak", "size"), onceki_gunle_uyumlu=("onceki_gun_daha_uyumlu", "sum"),
        medyan_kor_ayni_gun=("kor_ayni_gun", "median"),
        medyan_kor_onceki_gun=("kor_onceki_gun", "median")).reset_index()


def main():
    print("1/4 Yagis okumalari yukleniyor...")
    okumalari_yukle()
    print("2/4 Okuma saati dagilimi...")
    adaylar, kullanilan = saat_dagilimi()
    print("3/4 Havaalaniyla gecikme sinamasi...")
    gecikme = gecikme_hesapla(havaalani_ciftleri())
    kararlar = kaydirma_karari(gecikme)
    karar_ozeti = kararlar.groupby(["tip", "sinandi", "kaydir"]).size().rename("kaynak_sayisi").reset_index()
    parquet_yaz(kararlar, "kaynak_gecikme.parquet", "kaynak")
    print("4/4 Tablolar yaziliyor...")
    coop_sabah = gecikme[(gecikme["tip"] == "USC") & gecikme["sabah"]].drop(columns=["tip", "sabah"])
    metin = ("### Okuma saati dagilimi: butun aday kaynaklar (1998 sonrasi)\n\n" + tablo_md(adaylar) +
             "\n### Okuma saati dagilimi: ana yagis serisinde kullanilan plaj-gunleri\n\n" + tablo_md(kullanilan) +
             f"\n### Havaalaniyla uyum (<= {HAVAALANI_MAX_KM} km, >= {MIN_ORTAK_GUN} ortak gun)\n\n" +
             tablo_md(gecikme_ozeti(gecikme)) +
             "\n### Sabah okunan kaynaklar icin kaydirma karari\n\n" + tablo_md(karar_ozeti) +
             "\n### Sabah okunan COOP (USC) kaynaklari tek tek\n\n" + tablo_md(coop_sabah))
    metin_yaz(yol("cikti", "asama3", "g1_okuma_saati.md"), metin)
    print(metin)


if __name__ == "__main__":
    main()
