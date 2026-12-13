"""Adim 11 (Asama 3, Gorev 4): Resmi uyari kayitlarinin dokumu ve yagis olaylariyla eslesmesi.
Uyari verisi yalniz karsilastirma icindir; modele girdi olarak verilmez (bkz. CLAUDE.md).
Okur : ham/beach-advisories.csv, ham/beach-information-csv.csv, veri/ent_temiz.parquet,
       veri/ent_gun.parquet, veri/yagis_gunluk_dogrulanmis.parquet (08 betiginin kullandigi seri)
Yazar: cikti/asama3/g4_uyari.md, veri/uyari_yagmur.parquet
Kullanim: python betikler/11_uyari_verisi.py
Not: Dosyadaki Enterococcus sutunu olcum degeri degildir. Veri sozlugune gore "uyarinin nedeni
Enterococcus muydu?" bayragidir (1 evet, 0 hayir). Degerler bu yuzden olcum tablosundan bulunur.
"""
import duckdb
import numpy as np
import pandas as pd

from ayarlar import (ENT_SINIR, KURAL_GUN, RASTLANTI_KAYDIRMA, UYARI_OLCUM_GUN, UYARI_TOLERANS_GUN,
                     YAGIS_ESIK_MM)
from ortak import metin_yaz, olaylari_bul, parquet_yaz, sorgu, tablo_md, yol

DIGER_BAKTERILER = ["fekal", "toplam_koliform", "e_coli", "oran"]


def uyarilari_oku():
    """Uyari kayitlarini gerekli sutunlarla ve cozulmus tarihlerle okur."""
    uyarilar = sorgu(f"""
        SELECT "Advisory id" AS uyari_id, TRY_CAST(Station_id AS INTEGER) AS istasyon,
               COALESCE(County, CountyName) AS ilce, COALESCE(AdvisoryType, '(bos)') AS tur,
               TRY_STRPTIME(DateofAdvisory, '%m/%d/%Y') AS baslangic,
               TRY_STRPTIME(DateOpened, '%m/%d/%Y') AS bitis,
               COALESCE(Station_Name, '') LIKE 'All\\_%' ESCAPE '\\' AS ilce_geneli,
               TRY_CAST(Enterococcus AS INTEGER) AS ent, TRY_CAST("Fecal Coliforms" AS INTEGER) AS fekal,
               TRY_CAST("Total Coliforms" AS INTEGER) AS toplam_koliform,
               TRY_CAST("E.Coli" AS INTEGER) AS e_coli, TRY_CAST(Ratio AS INTEGER) AS oran
        FROM read_csv('{yol('ham', 'beach-advisories.csv')}', all_varchar=true, header=true, sample_size=-1)
        ORDER BY TRY_CAST("Advisory id" AS BIGINT)""")
    # Saat alanlari kullanilmiyor: cogu kayitta 12:00:00 veya 00:00 gibi varsayilan degerler var.
    uyarilar["sure_gun"] = (uyarilar["bitis"] - uyarilar["baslangic"]).dt.days
    # Bitisi baslangictan once olan kayitlar veri giris hatasidir; sureleri bilinmiyor sayilir.
    uyarilar.loc[uyarilar["sure_gun"] < 0, "sure_gun"] = np.nan
    # Bos bayrak NaN olsun: NaN == 1 karsilastirmasi False verir, yani bos bayrak "evet" sayilmaz.
    bayraklar = ["ent", *DIGER_BAKTERILER]
    uyarilar[bayraklar] = uyarilar[bayraklar].astype(float)
    return uyarilar


def tur_dokumu(uyarilar):
    """Uyari turune gore kayit sayisi, tarih araligi ve sure."""
    return uyarilar.groupby("tur").agg(
        kayit=("uyari_id", "size"), istasyon=("istasyon", "nunique"), ilk=("baslangic", "min"),
        son=("baslangic", "max"), suresi_bilinmeyen=("sure_gun", lambda sure: sure.isna().sum()),
        medyan_sure_gun=("sure_gun", "median")).reset_index()


# ---------------------------------------------------------------- yagmur uyarilari
def sure_ozeti(kayitlar, gruplar):
    """Uyari suresinin 3 gunden kisa, tam 3 gun ve uzun olma paylari."""
    bilinen = kayitlar[kayitlar["sure_gun"].notna()].copy()
    bilinen["kisa"] = bilinen["sure_gun"] < KURAL_GUN
    bilinen["tam"] = bilinen["sure_gun"] == KURAL_GUN
    bilinen["uzun"] = bilinen["sure_gun"] > KURAL_GUN
    return bilinen.groupby(gruplar).agg(
        uyari_donemi=("sure_gun", "size"), medyan_gun=("sure_gun", "median"),
        ceyrek1=("sure_gun", lambda sure: sure.quantile(0.25)),
        ceyrek3=("sure_gun", lambda sure: sure.quantile(0.75)),
        pay_3_gunden_kisa=("kisa", "mean"), pay_tam_3_gun=("tam", "mean"),
        pay_3_gunden_uzun=("uzun", "mean")).reset_index()


def duzey_ozeti(yagmur):
    """Kayitlarin ilce geneli mi istasyon bazinda mi oldugu, yila gore."""
    tablo = yagmur.assign(yil=yagmur["baslangic"].dt.year)
    ozet = tablo.groupby("yil").agg(kayit=("uyari_id", "size"), ilce_geneli=("ilce_geneli", "sum"))
    ozet["istasyon_bazinda"] = ozet["kayit"] - ozet["ilce_geneli"]
    return ozet.reset_index()


def ilce_yagis_serileri():
    """Her ilce icin plaj istasyonlarinin gunluk medyan yagisi.

    Uyarilarin cogu ilce geneli oldugu icin yagis da ilce duzeyinde ozetlenir."""
    return sorgu(f"""
        SELECT yer.ilce, seri.tarih, MEDIAN(seri.yagis_mm)::DOUBLE AS yagis_mm
        FROM '{yol('veri', 'yagis_gunluk_dogrulanmis.parquet')}' AS seri
        JOIN (SELECT istasyon, ANY_VALUE(ilce) AS ilce FROM '{yol('veri', 'ent_gun.parquet')}'
              GROUP BY istasyon) AS yer USING (istasyon)
        GROUP BY yer.ilce, seri.tarih ORDER BY yer.ilce, seri.tarih""")


def ilce_olaylari(seriler):
    """Ilce medyan serilerindeki bagimsiz yagis olaylari (Asama 2'deki olay tanimi)."""
    parcalar = []
    for ilce, seri in seriler.groupby("ilce"):
        gunler = seri["tarih"].to_numpy("datetime64[D]")
        parcalar.append(olaylari_bul(gunler, seri["yagis_mm"].to_numpy(float)).assign(ilce=ilce))
    return pd.concat(parcalar, ignore_index=True)


def eslesme_orani(donemler, olaylar, seriler, kaydirma=0):
    """Uyari donemlerinin yagisla eslesme oranlari. kaydirma: rastlanti karsilastirmasi icin gun."""
    duckdb.register("donemler", donemler.assign(gun=donemler["baslangic"] + pd.Timedelta(days=kaydirma)))
    duckdb.register("olaylar", olaylar)
    duckdb.register("seriler", seriler)
    tolerans = UYARI_TOLERANS_GUN
    satir = sorgu(f"""
        SELECT AVG(EXISTS(SELECT 1 FROM olaylar AS olay WHERE olay.ilce = donemler.ilce
                          AND donemler.gun::DATE BETWEEN olay.olay_bas::DATE - {tolerans}
                                                     AND olay.olay_bit::DATE + {tolerans})::INT) AS bagimsiz_olay,
               AVG(EXISTS(SELECT 1 FROM seriler AS seri WHERE seri.ilce = donemler.ilce
                          AND seri.yagis_mm >= {YAGIS_ESIK_MM}
                          AND seri.tarih::DATE BETWEEN donemler.gun::DATE - {tolerans}
                                                   AND donemler.gun::DATE + {tolerans})::INT) AS yagisli_gun
        FROM donemler""")
    return satir.iloc[0]


def eslesme_tablosu(donemler, olaylar, seriler):
    """Gercek tarihle ve rastlanti icin kaydirilmis tarihlerle eslesme oranlari."""
    durumlar = [("gercek tarih", 0), (f"{RASTLANTI_KAYDIRMA} gun once", -RASTLANTI_KAYDIRMA),
                (f"{RASTLANTI_KAYDIRMA} gun sonra", RASTLANTI_KAYDIRMA)]
    satirlar = []
    for ad, kaydirma in durumlar:
        oranlar = eslesme_orani(donemler, olaylar, seriler, kaydirma)
        satirlar.append(dict(uyari_tarihi=ad, donem=len(donemler),
                             bagimsiz_olayla_eslesen=oranlar["bagimsiz_olay"],
                             yagisli_gunle_eslesen=oranlar["yagisli_gun"]))
    return pd.DataFrame(satirlar)


def son_yagistan_acilisa(donemler, seriler):
    """Uyari kaldirilmadan onceki son yagisli gunden acilisa kadar gecen gun.

    72 saat kurali yagisin bitisinden sayilir; toplam uyari suresi yagisli gunleri de icerir."""
    duckdb.register("donemler", donemler)
    duckdb.register("seriler", seriler)
    return sorgu(f"""
        SELECT donem.ilce, donem.baslangic, donem.bitis,
               date_diff('day', MAX(seri.tarih)::DATE, donem.bitis::DATE) AS sure_gun
        FROM donemler AS donem
        JOIN seriler AS seri ON seri.ilce = donem.ilce AND seri.yagis_mm >= {YAGIS_ESIK_MM}
             AND seri.tarih::DATE BETWEEN donem.baslangic::DATE - {UYARI_TOLERANS_GUN} AND donem.bitis::DATE
        WHERE donem.sure_gun IS NOT NULL
        GROUP BY donem.ilce, donem.baslangic, donem.bitis
        ORDER BY donem.ilce, donem.baslangic, donem.bitis""")


def olaylarin_uyarisi(olaylar, donemler):
    """Ters yon: bagimsiz yagis olaylarinin ne kadari icin yagmur uyarisi kaydi var?

    Yalniz o ilcenin en az bir uyari kaydettigi yillar sayilir; digerleri kayit eksigi olabilir."""
    duckdb.register("olaylar", olaylar)
    duckdb.register("donemler", donemler)
    return sorgu(f"""
        WITH aktif AS (SELECT DISTINCT ilce, year(baslangic) AS yil FROM donemler)
        SELECT CASE WHEN toplam_mm < 10 THEN '2,5-10 mm' WHEN toplam_mm < 25 THEN '10-25 mm'
                    ELSE '>25 mm' END AS yagis_miktari, COUNT(*) AS olay,
               AVG(EXISTS(SELECT 1 FROM donemler AS donem WHERE donem.ilce = olay.ilce
                   AND donem.baslangic::DATE BETWEEN olay.olay_bas::DATE - {UYARI_TOLERANS_GUN}
                                                 AND olay.olay_bit::DATE + {UYARI_TOLERANS_GUN})::INT) AS uyarili_pay
        FROM olaylar AS olay JOIN aktif ON aktif.ilce = olay.ilce AND aktif.yil = year(olay.olay_bas)
        GROUP BY 1 ORDER BY MIN(toplam_mm)""")


# ---------------------------------------------------------------- bakteri uyarilari (Posting)
def neden_grubu(posting):
    """Bakteri bayraklarina gore uyarinin nedeni."""
    diger_var = (posting[DIGER_BAKTERILER] == 1).any(axis=1)
    ent_evet = posting["ent"] == 1
    ent_hayir = posting["ent"] == 0
    kosullar = [ent_evet & ~diger_var, ent_evet & diger_var, ent_hayir & diger_var, ~ent_evet & diger_var]
    adlar = ["yalniz Enterococcus", "Enterococcus ve baska bakteri", "yalniz baska bakteri (ent=0)",
             "baska bakteri (ent bos)"]
    return np.select(kosullar, adlar, "bakteri bayragi yok")


def posting_olcumleri(uyarilar):
    """Her Posting kaydini, ayni istasyonda uyaridan onceki en yakin Enterococcus olcum gunune baglar.

    En yakin olcum bazen uyariyi baslatan degil, sonraki tekrar olcumudur; bu yuzden penceredeki
    herhangi bir asim da ayrica tutulur."""
    posting = uyarilar[uyarilar["tur"] == "Posting"].copy()
    posting["neden"] = neden_grubu(posting)
    duckdb.register("posting", posting)
    return sorgu(f"""
        WITH gunluk AS (SELECT istasyon, tarih, MAX(asim) AS asim, MAX(sonuc) AS en_yuksek
                        FROM '{yol('veri', 'ent_temiz.parquet')}' GROUP BY istasyon, tarih)
        SELECT posting.uyari_id, posting.neden, gunluk.asim, gunluk.en_yuksek,
               MAX(gunluk.asim) OVER (PARTITION BY posting.uyari_id) AS pencerede_asim
        FROM posting LEFT JOIN gunluk ON gunluk.istasyon = posting.istasyon
             AND gunluk.tarih BETWEEN posting.baslangic::DATE - {UYARI_OLCUM_GUN} AND posting.baslangic::DATE
        QUALIFY ROW_NUMBER() OVER (PARTITION BY posting.uyari_id ORDER BY gunluk.tarih DESC NULLS LAST) = 1
        ORDER BY posting.uyari_id""")


def posting_ozeti(eslesen):
    """Neden grubuna gore kayit, olcumu bulunan kayit ve sinirin asilma payi."""
    ozet = eslesen.groupby("neden").agg(kayit=("uyari_id", "size"), olcumu_bulunan=("asim", "count"),
                                        en_yakin_sinir_ustu=("asim", "mean"),
                                        pencerede_sinir_ustu=("pencerede_asim", "mean"),
                                        medyan_deger=("en_yuksek", "median")).reset_index()
    ozet["kayit_payi"] = ozet["kayit"] / ozet["kayit"].sum()
    return ozet.sort_values("kayit", ascending=False)


def main():
    print("1/4 Uyarilar okunuyor...")
    uyarilar = uyarilari_oku()
    sutun_sayisi = len(pd.read_csv(yol("ham", "beach-advisories.csv"), nrows=0, encoding_errors="replace").columns)
    plajlar = pd.read_csv(yol("ham", "beach-information-csv.csv"), dtype=str, encoding_errors="replace")
    print("2/4 Yagmur uyarilari...")
    yagmur = uyarilar[uyarilar["tur"] == "Rain"].copy()
    # Ayni ilcede ayni gun baslayip biten kayitlar tek uyaridir; 14 istasyona yazilmasi 14 uyari demek degil.
    donemler = yagmur.drop_duplicates(["ilce", "baslangic", "bitis"])[
        ["ilce", "baslangic", "bitis", "sure_gun", "ilce_geneli"]].reset_index(drop=True)
    parquet_yaz(donemler, "uyari_yagmur.parquet", "ilce, baslangic, bitis")
    seriler = ilce_yagis_serileri()
    olaylar = ilce_olaylari(seriler)
    seri_olan = donemler[donemler["ilce"].isin(seriler["ilce"].unique())]
    acilis = son_yagistan_acilisa(seri_olan, seriler)
    print("3/4 Bakteri uyarilari...")
    posting = posting_ozeti(posting_olcumleri(uyarilar))
    print("4/4 Tablolar yaziliyor...")
    yillik = donemler.assign(yil=donemler["baslangic"].dt.year)
    metin = (f"Uyari dosyasi: {len(uyarilar):,} kayit, {sutun_sayisi} sutun. Plaj bilgisi dosyasi: "
             f"{len(plajlar):,} plaj, {len(plajlar.columns)} sutun.\n"
             "\n### Uyari turleri\n\n" + tablo_md(tur_dokumu(uyarilar), 1) +
             f"\n### Yagmur uyarisi: {len(yagmur):,} kayit, {len(donemler):,} ayri uyari donemi "
             "(ilce + baslangic + bitis)\n"
             "\n#### Kayit duzeyi\n\n" + tablo_md(duzey_ozeti(yagmur)) +
             "\n#### Toplam sure: hepsi\n\n" + tablo_md(sure_ozeti(donemler.assign(kapsam="hepsi"), ["kapsam"]), 2) +
             "\n#### Toplam sure: ilceye gore\n\n" + tablo_md(sure_ozeti(donemler, ["ilce"]), 2) +
             "\n#### Toplam sure: yila gore\n\n" + tablo_md(sure_ozeti(yillik, ["yil"]), 2) +
             "\n#### Son yagisli gunden acilisa kadar gecen gun: hepsi\n\n" +
             tablo_md(sure_ozeti(acilis.assign(kapsam="hepsi"), ["kapsam"]), 2) +
             "\n#### Son yagisli gunden acilisa kadar gecen gun: ilceye gore\n\n" +
             tablo_md(sure_ozeti(acilis, ["ilce"]), 2) +
             f"\n#### Yagisla eslesme (+-{UYARI_TOLERANS_GUN} gun)\n\n" +
             tablo_md(eslesme_tablosu(seri_olan, olaylar, seriler)) +
             "\n#### Bagimsiz yagis olaylarinin uyari alma payi\n\n" + tablo_md(olaylarin_uyarisi(olaylar, donemler)) +
             f"\n### Posting: neden ve uyaridan onceki en yakin olcum (<= {UYARI_OLCUM_GUN} gun, sinir {ENT_SINIR})\n\n" +
             tablo_md(posting))
    metin_yaz(yol("cikti", "asama3", "g4_uyari.md"), metin)
    print(metin)


if __name__ == "__main__":
    main()
