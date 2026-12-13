"""Adim 1: Ham CSV'den Enterococcus satirlarini (tum metin olarak) Parquet'e aktar.
Ham CSV degistirilmez. Cikti: veri/ent_ham.parquet
Kullanim: python betikler/01_ent_ham_parquet.py
"""
import os
import duckdb

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CSV = os.path.join(KOK, "ham", "beach-monitoring-results.csv").replace("\\", "/")
OUT = os.path.join(KOK, "veri", "ent_ham.parquet").replace("\\", "/")

SUTUNLAR = ["RESULTS id", "SampleDate", "StartTime", "StartTimeInd", "Parameter", "QualifierId",
            "Qualifier", "QualifierDescription", "Result", "Unit", "LabCode_id", "AnalysisMethodId",
            "AnalysisMethod", "SampleTypeId", "SampleType", "Results Comments", "County", "Weather",
            "StormDrainFlow", "RL", "MDL", "Dilution", "Station_id", "BeachName_id", "Station_Name",
            "Beach_Name", "Station_UpperLat", "Station_UpperLon", "CountyName", "Beach_County",
            "AB411Beach", "pointZero", "WaterBodyType", "Result Record Create Date", "upload_ts"]

con = duckdb.connect()
con.execute("SET memory_limit='6GB'")
sec = ", ".join(f'"{c}"' for c in SUTUNLAR)
con.execute(f"""
COPY (
  SELECT {sec} FROM read_csv('{CSV}', all_varchar=true, header=true, sample_size=-1,
                             ignore_errors=true, store_rejects=false)
  WHERE "Parameter" = 'Enterococcus'
) TO '{OUT}' (FORMAT PARQUET, COMPRESSION ZSTD)
""")
toplam = con.execute(f"SELECT COUNT(*) FROM read_csv('{CSV}', all_varchar=true, header=true, "
                     f"sample_size=-1, ignore_errors=true)").fetchone()[0]
n = con.execute(f"SELECT COUNT(*) FROM '{OUT}'").fetchone()[0]
print(f"toplam satir okunan: {toplam:,} | Enterococcus: {n:,}")
