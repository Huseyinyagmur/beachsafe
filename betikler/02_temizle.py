"""Adim 2: Temiz Enterococcus tablosu.
Girdi : veri/ent_ham.parquet (01 betigi), ham/beach-monitoring-stations.csv
Cikti : veri/ent_temiz.parquet   (olcum duzeyi)
        veri/ent_gun.parquet     (istasyon-gun duzeyi; analizlerin birimi)
        veri/temizlik_log.csv    (her adimda kalan satir)
Kurallar:
  - Copies/100ml (ddPCR) disarida: 104 siniri kultur yontemleri icindir.
  - Tarih bos, 1998-01-01 oncesi veya bugunden sonra -> disarida.
  - Qualifier NA (analiz edilmedi), NS (orneklenmedi), P (var/yok), C, CG (koloni notlari) -> disarida.
  - Negatif sonuc (-99, -999.99, -88, -13, -1) -> kayip veri kodu, disarida.
  - SampleType 'Duplicate' ve 'QC Check' -> kalite kontrol tekrari, disarida.
  - Birebir ayni kayit (istasyon, tarih, saat, qualifier, sonuc, yontem, birim) -> tek kayit.
  - sansur_tipi: '<','<=','ND' -> alt ; '>','>=' -> ust ; digerleri ('=','E') -> yok
  - asim: alt -> 0 ; yok -> sonuc>104 ; ust -> '>' ise sonuc>=104, '>=' ise sonuc>104, aksi halde NULL (belirsiz)
  - log10_sonuc = log10(max(sonuc,1)) ; sansurlu degerlerde sinir degerinin logudur.
"""
import os
import duckdb

from ayarlar import EN_ERKEN_TARIH, ENT_SINIR as SINIR

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = lambda *a: os.path.join(KOK, *a).replace("\\", "/")

con = duckdb.connect()
log = []


def say(ad, tablo):
    n = con.execute(f"SELECT COUNT(*) FROM {tablo}").fetchone()[0]
    log.append((ad, n))
    print(f"{ad:55s} {n:>9,}")


con.execute(f"""CREATE TABLE t0 AS SELECT *,
    TRY_STRPTIME(SampleDate, '%m/%d/%Y')::DATE AS tarih,
    TRY_CAST(Result AS DOUBLE) AS sonuc
  FROM '{P('veri', 'ent_ham.parquet')}'""")
say("0. Enterococcus satiri", "t0")
con.execute("CREATE TABLE t1 AS SELECT * FROM t0 WHERE Unit IN ('MPN/100ml','CFU/100ml')")
say("1. ddPCR (Copies/100ml) cikarildi", "t1")
con.execute("CREATE TABLE t2 AS SELECT * FROM t1 WHERE tarih IS NOT NULL "
            f"AND tarih >= DATE '{EN_ERKEN_TARIH}' AND tarih <= current_date")
say("2. bos / 1998 oncesi / gelecek tarih cikarildi", "t2")
con.execute("CREATE TABLE t3 AS SELECT * FROM t2 WHERE Qualifier IN ('=','<','<=','>','>=','E','ND')")
say("3. NA, NS, P, C, CG qualifier cikarildi", "t3")
con.execute("CREATE TABLE t4 AS SELECT * FROM t3 WHERE sonuc >= 0 OR (Qualifier='ND' AND sonuc IS NOT NULL)")
say("4. negatif (kayip kodu) sonuc cikarildi (ND haric)", "t4")
con.execute("CREATE TABLE t5 AS SELECT * FROM t4 WHERE SampleType NOT IN ('Duplicate','QC Check')")
say("5. Duplicate / QC Check ornek tipi cikarildi", "t5")
con.execute("""CREATE TABLE t6 AS SELECT * FROM t5 QUALIFY ROW_NUMBER() OVER (
    PARTITION BY Station_id, tarih, StartTime, Qualifier, sonuc, AnalysisMethod, Unit
    ORDER BY TRY_CAST("RESULTS id" AS BIGINT)) = 1""")
say("6. birebir ayni kayitlar teklestirildi", "t6")

con.execute(f"""
CREATE TABLE st AS
SELECT TRY_CAST(Station_id AS INTEGER) AS istasyon,
       TRY_CAST(Station_UpperLat AS DOUBLE) AS lat,
       -abs(TRY_CAST(Station_UpperLon AS DOUBLE)) AS lon,
       CountyName AS ilce_st, Beach_Name AS plaj_adi
FROM read_csv('{P('ham', 'beach-monitoring-stations.csv')}', all_varchar=true, header=true)
QUALIFY ROW_NUMBER() OVER (PARTITION BY Station_id ORDER BY UpdateDate DESC) = 1
""")

con.execute(f"""
CREATE TABLE temiz AS
SELECT TRY_CAST(t.Station_id AS INTEGER) AS istasyon,
       TRY_CAST(t.BeachName_id AS INTEGER) AS plaj,
       COALESCE(st.plaj_adi, t.Beach_Name) AS plaj_adi,
       COALESCE(NULLIF(t.CountyName,''), st.ilce_st, t.County) AS ilce,
       st.lat, st.lon,
       t.tarih, t.StartTime AS saat, (t.StartTime = '00:00:00') AS saat_bilinmiyor,
       t.Qualifier AS qualifier, t.sonuc, t.Unit AS birim, t.AnalysisMethod AS yontem,
       t.SampleType AS ornek_tipi, t."Results Comments" AS yorum,
       regexp_matches(lower(COALESCE(t."Results Comments",'')),
                      're-?sampl|retake|re-?test|follow[ -]?up') AS yorum_takip,
       t.AB411Beach AS ab411, t.WaterBodyType AS su_tipi,
       CASE WHEN t.Qualifier IN ('<','<=','ND') THEN 'alt'
            WHEN t.Qualifier IN ('>','>=') THEN 'ust' ELSE 'yok' END AS sansur_tipi,
       CASE WHEN t.Qualifier IN ('<','<=','ND') THEN 0
            WHEN t.Qualifier IN ('=','E') THEN (t.sonuc > {SINIR})::INT
            WHEN t.Qualifier = '>'  AND t.sonuc >= {SINIR} THEN 1
            WHEN t.Qualifier = '>=' AND t.sonuc >  {SINIR} THEN 1
            ELSE NULL END AS asim,
       log10(greatest(t.sonuc, 1)) AS log10_sonuc
FROM t6 t LEFT JOIN st ON st.istasyon = TRY_CAST(t.Station_id AS INTEGER)
""")
con.execute("""CREATE TABLE temiz2 AS SELECT *,
  COUNT(*) OVER (PARTITION BY istasyon, tarih) AS ayni_gun_n FROM temiz""")
# Sira sabitlenir: ara tablolarin satir sirasi sonraki bootstrap adimlarini etkiler.
con.execute(f"COPY (SELECT * FROM temiz2 ORDER BY istasyon, tarih, saat, qualifier, sonuc, yontem, birim) TO '{P('veri', 'ent_temiz.parquet')}' (FORMAT PARQUET, COMPRESSION ZSTD)")
say("7. ent_temiz.parquet", "temiz2")

# istasyon-gun tablosu: ayni gun birden cok sonuc -> asim orani (0-1), log10 ortalamasi
con.execute(f"""
COPY (
  SELECT istasyon, ANY_VALUE(plaj) plaj, ANY_VALUE(plaj_adi) plaj_adi, ANY_VALUE(ilce) ilce,
         ANY_VALUE(lat) lat, ANY_VALUE(lon) lon, tarih,
         COUNT(*) n_olcum, AVG(asim ORDER BY asim) asim, COUNT(asim) n_asim_belirli,
         AVG(log10_sonuc ORDER BY log10_sonuc) log10_ort, MAX(log10_sonuc) log10_max,
         BOOL_OR(yorum_takip) yorum_takip
  FROM temiz2 GROUP BY istasyon, tarih ORDER BY istasyon, tarih
) TO '{P('veri', 'ent_gun.parquet')}' (FORMAT PARQUET)
""")
say("8. ent_gun.parquet (istasyon-gun)", f"'{P('veri', 'ent_gun.parquet')}'")

import csv
with open(P("veri", "temizlik_log.csv"), "w", newline="", encoding="utf-8") as f:
    csv.writer(f).writerows([("adim", "kalan_satir")] + log)

def q(s):
    print(con.execute(s).df().to_string(index=False)); print("-" * 50)

print()
q("SELECT sansur_tipi, qualifier, COUNT(*) n, SUM(asim) asim1, COUNT(*)-COUNT(asim) asim_belirsiz FROM temiz2 GROUP BY ALL ORDER BY 1,2")
q("SELECT birim, COUNT(*) n FROM temiz2 GROUP BY ALL")
q("SELECT yontem, birim, COUNT(*) n FROM temiz2 GROUP BY ALL ORDER BY n DESC LIMIT 12")
q("SELECT COUNT(*) FILTER (WHERE lat IS NULL) koordinatsiz, COUNT(*) FILTER (WHERE ilce IS NULL) ilcesiz, "
  "COUNT(*) FILTER (WHERE saat_bilinmiyor) saatsiz, SUM(yorum_takip::INT) yorum_takip, "
  "COUNT(*) FILTER (WHERE ayni_gun_n>1) cok_olcumlu_gun_satiri, COUNT(*) FILTER (WHERE sonuc>=1e6) milyon_ustu FROM temiz2")
q("SELECT ayni_gun_n, COUNT(*)/ayni_gun_n AS istasyon_gun FROM temiz2 GROUP BY 1 ORDER BY 1")
q("SELECT Qualifier, COUNT(*) n FROM t6 WHERE (Station_id, tarih, StartTime) IN "
  "(SELECT (Station_id, tarih, StartTime) FROM t6 GROUP BY ALL HAVING COUNT(*)>1) GROUP BY 1 ORDER BY 2 DESC")
q("SELECT MIN(tarih), MAX(tarih), COUNT(DISTINCT istasyon) ist, COUNT(DISTINCT plaj) plaj FROM temiz2")
q("SELECT ilce, COUNT(*) n FROM temiz2 GROUP BY 1 ORDER BY 2 DESC")
