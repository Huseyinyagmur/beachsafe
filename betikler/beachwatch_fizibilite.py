"""
BeachWatch fizibilite analizi: 4 kritik sayi  (surum 2 - NOAA GHCN-Daily yagis verisi)
=====================================================================================

Sorular:
  S1. Kac farkli plajda (ve istasyonda) yeterli Enterococcus olcumu var?
  S2. Kac bagimsiz yagis olayi tespit edilebiliyor?
  S3. Bu olaylarin kacinda sonraki 10 gun icinde olcum var?
  S4. Kac plajda "ilk 72 saat" ve "72 saat sonrasi" karsilastirmasi yapilabilecek kadar veri var?

Kullanim:
  pip install duckdb pandas requests
  python betikler/beachwatch_fizibilite.py      (girdiler: ham/beach-monitoring-*.csv)

Yagis verisi: NOAA GHCN-Daily yer istasyonlari (ucretsiz, istek limiti yok).
  Her plaj istasyonu icin MAX_KM icindeki en yakin, verisi yeterli yagis istasyonu secilir.
  Indirilen dosyalar ghcn_cache/ klasorunde saklanir; yarida kalirsa kaldigi yerden devam eder.

Ciktilar (cikti/ klasoru):
  ozet.txt                   -> 4 sayi ve kullanilan tanimlar
  istasyon_ozet.csv          -> istasyon bazinda olcum, eslesen yagis istasyonu, olay sayilari
  olay_istasyon.csv          -> her (yagis olayi, plaj istasyonu) cifti
  gun_bazinda_asim.csv       -> yagistan sonra 0..10. gunlerde sinir asim orani (ilk bakis)
"""

import argparse
import math
import os
import sys
import time

import duckdb
import numpy as np
import pandas as pd

from ayarlar import (EN_ERKEN_TARIH, ENT_SINIR, ERKEN_GUN, KURU_ESIK_MM, MAX_KM, MIN_KAPSAM, MIN_OLCUM,
                     MIN_YIL, ONCEKI_KURU_GUN, PENCERE_GUN, YAGIS_ESIK_MM)
from ayarlar import FIZ_ADAY as ADAY_SAYISI
from ayarlar import MIN_OLAY as MIN_KARSILASTIRMA_OLAY

ENT_PATTERN = "entero"        # Parameter alaninda bu metni iceren satirlar Enterococcus sayilir

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GHCN = "https://www.ncei.noaa.gov/pub/data/ghcn/daily"
CACHE = os.path.join(KOK, "ghcn_cache")


def sutun_bul(sutunlar, *adaylar, zorunlu=True):
    """Sutun adini buyuk/kucuk harf ve alt cizgiye duyarsiz bulur."""
    norm = {c.lower().replace("_", "").replace(" ", ""): c for c in sutunlar}
    for a in adaylar:
        k = a.lower().replace("_", "").replace(" ", "")
        if k in norm:
            return norm[k]
    for a in adaylar:  # kismi eslesme
        k = a.lower().replace("_", "").replace(" ", "")
        for nk, c in norm.items():
            if k in nk:
                return c
    if zorunlu:
        sys.exit(f"HATA: Sutun bulunamadi: {adaylar}. Mevcut sutunlar: {list(sutunlar)}")
    return None


def olcumleri_oku(results_path):
    con = duckdb.connect()
    con.execute(f"CREATE VIEW raw AS SELECT * FROM read_csv_auto('{results_path}', "
                f"all_varchar=true, sample_size=-1, ignore_errors=true)")
    cols = [r[0] for r in con.execute("DESCRIBE raw").fetchall()]
    c_tarih = sutun_bul(cols, "SampleDate")
    c_param = sutun_bul(cols, "Parameter")
    c_sonuc = sutun_bul(cols, "Result")
    c_ist = sutun_bul(cols, "Station_id", "StationID")
    c_plaj = sutun_bul(cols, "BeachName_id", "Beach_id", zorunlu=False)
    c_qual = sutun_bul(cols, "Qualifier", zorunlu=False)

    toplam = con.execute("SELECT COUNT(*) FROM raw").fetchone()[0]
    param_dagilim = con.execute(
        f'SELECT "{c_param}" AS parameter, COUNT(*) AS n FROM raw GROUP BY 1 ORDER BY 2 DESC'
    ).df()

    sec = [f'"{c_tarih}" AS tarih', f'"{c_ist}" AS istasyon', f'"{c_sonuc}" AS sonuc_raw']
    sec.append(f'"{c_plaj}" AS plaj' if c_plaj else "NULL AS plaj")
    sec.append(f'"{c_qual}" AS qualifier' if c_qual else "NULL AS qualifier")
    df = con.execute(
        f"SELECT {', '.join(sec)} FROM raw WHERE lower(\"{c_param}\") LIKE '%{ENT_PATTERN}%'"
    ).df()

    df["tarih"] = pd.to_datetime(df["tarih"], errors="coerce").dt.normalize()
    df["sonuc"] = pd.to_numeric(
        df["sonuc_raw"].astype(str).str.replace(",", "").str.extract(r"([-+]?\d*\.?\d+)")[0],
        errors="coerce",
    )
    tarihsiz = int(df["tarih"].isna().sum())
    gecersiz = (df["tarih"] < pd.Timestamp(EN_ERKEN_TARIH)) | (df["tarih"] > pd.Timestamp.today())
    bilgi = {
        "toplam_satir": toplam,
        "ent_satir": len(df),
        "tarihsiz": tarihsiz,
        "gecersiz_tarih": int(gecersiz.sum()),
        "sonucsuz": int(df["sonuc"].isna().sum()),
        "qualifier_dagilim": df["qualifier"].fillna("(bos)").value_counts().head(15),
        "param_dagilim": param_dagilim.head(15),
    }
    df = df[~gecersiz].dropna(subset=["tarih", "istasyon"]).copy()
    df["plaj"] = df["plaj"].fillna(df["istasyon"])
    return df, bilgi


def istasyon_koordinat(stations_path):
    st = pd.read_csv(stations_path, dtype=str, encoding_errors="replace")
    c_ist = sutun_bul(st.columns, "Station_id", "StationID")
    c_lat = sutun_bul(st.columns, "Latitude", "Lat", "TargetLatitude")
    c_lon = sutun_bul(st.columns, "Longitude", "Lon", "Long", "TargetLongitude")
    st = st[[c_ist, c_lat, c_lon]].rename(columns={c_ist: "istasyon", c_lat: "lat", c_lon: "lon"})
    st["lat"] = pd.to_numeric(st["lat"], errors="coerce")
    st["lon"] = pd.to_numeric(st["lon"], errors="coerce")
    st = st.dropna().drop_duplicates("istasyon")
    # bazi kayitlarda boylam pozitif girilmis olabilir (Kaliforniya negatif boylamda)
    st.loc[st["lon"] > 0, "lon"] *= -1
    return st


# ------------------------------------------------------------------ GHCN yagis
def indir(url, hedef):
    import requests

    if os.path.exists(hedef):
        return True
    for deneme in range(4):
        try:
            r = requests.get(url, timeout=180)
            if r.status_code == 404:
                return False
            r.raise_for_status()
            with open(hedef + ".tmp", "wb") as f:
                f.write(r.content)
            os.replace(hedef + ".tmp", hedef)
            return True
        except Exception as e:  # ag hatasi: bekle, tekrar dene
            print(f"\n  uyari: {url} indirilemedi ({e}), tekrar deneniyor...")
            time.sleep(10 * (deneme + 1))
    return False


def ghcn_envanter():
    os.makedirs(CACHE, exist_ok=True)
    f = os.path.join(CACHE, "ghcnd-inventory.txt")
    if not indir(f"{GHCN}/ghcnd-inventory.txt", f):
        sys.exit("HATA: GHCN envanter dosyasi indirilemedi.")
    inv = pd.read_csv(f, sep=r"\s+", header=None,
                      names=["id", "lat", "lon", "element", "ilk_yil", "son_yil"])
    inv = inv[(inv["element"] == "PRCP")
              & inv["lat"].between(32.0, 42.5) & inv["lon"].between(-125.0, -116.0)]
    return inv.reset_index(drop=True)


def km(lat1, lon1, lat2, lon2):
    lat1, lon1, lat2, lon2 = map(np.radians, (lat1, lon1, lat2, lon2))
    a = np.sin((lat2 - lat1) / 2) ** 2 + np.cos(lat1) * np.cos(lat2) * np.sin((lon2 - lon1) / 2) ** 2
    return 6371 * 2 * np.arcsin(np.sqrt(a))


def ghcn_istasyon_oku(gid):
    f = os.path.join(CACHE, f"{gid}.csv.gz")
    if not indir(f"{GHCN}/by_station/{gid}.csv.gz", f):
        return None
    d = pd.read_csv(f, header=None, usecols=[1, 2, 3, 5], names=["date", "el", "val", "q"],
                    dtype=str)
    d = d[(d["el"] == "PRCP") & d["q"].isna()]  # kalite bayragi olanlari at
    d["date"] = pd.to_datetime(d["date"], format="%Y%m%d", errors="coerce")
    d["precip_mm"] = pd.to_numeric(d["val"], errors="coerce") / 10.0  # 0.1 mm -> mm
    return d.dropna(subset=["date"])[["date", "precip_mm"]]


def yagis_eslestir(st, bas, bit):
    """Her plaj istasyonuna yakin ve verisi yeterli bir GHCN istasyonu atar."""
    inv = ghcn_envanter()
    inv = inv[(inv["son_yil"] >= bas.year + 2) & (inv["ilk_yil"] <= bit.year - 2)]
    gun_sayisi = (bit - bas).days + 1
    seri, kapsam = {}, {}
    atama = []
    for i, r in enumerate(st.itertuples(), 1):
        print(f"  yagis istasyonu eslestirme: {i}/{len(st)}", end="\r")
        mesafe = km(r.lat, r.lon, inv["lat"].to_numpy(), inv["lon"].to_numpy())
        sira = np.argsort(mesafe)[:ADAY_SAYISI]
        secim = None
        for j in sira:
            if mesafe[j] > MAX_KM:
                break
            gid = inv.iloc[j]["id"]
            if gid not in seri:
                d = ghcn_istasyon_oku(gid)
                if d is not None:
                    d = d[(d["date"] >= bas) & (d["date"] <= bit)]
                seri[gid] = d
                kapsam[gid] = 0.0 if d is None else len(d) / gun_sayisi
            if kapsam[gid] >= MIN_KAPSAM:
                secim = (gid, float(mesafe[j]), kapsam[gid])
                break
        if secim:
            atama.append(dict(istasyon=r.istasyon, cell_id=secim[0],
                              yagis_km=round(secim[1], 1), yagis_kapsam=round(secim[2], 2)))
    print()
    atama = pd.DataFrame(atama, columns=["istasyon", "cell_id", "yagis_km", "yagis_kapsam"])
    kullanilan = atama["cell_id"].unique()
    yagis = pd.concat(
        [seri[g].assign(cell_id=g) for g in kullanilan], ignore_index=True
    ) if len(kullanilan) else pd.DataFrame(columns=["date", "precip_mm", "cell_id"])
    return atama, yagis


def yagis_olaylari(yagis, bas, bit):
    """Ardisik yagisli gunleri tek olay sayar. Eksik gunler NaN kalir:
    oncesinde eksik gun olan olay 'bagimsiz' sayilmaz."""
    olaylar = []
    tum_gunler = pd.date_range(bas, bit)
    for cell, g in yagis.groupby("cell_id"):
        s = g.drop_duplicates("date").set_index("date")["precip_mm"].reindex(tum_gunler)
        p = s.to_numpy(dtype=float)
        tarih = s.index
        i, n = 0, len(p)
        while i < n:
            if p[i] >= YAGIS_ESIK_MM:
                bas_i = i
                while i + 1 < n and p[i + 1] >= KURU_ESIK_MM:
                    i += 1
                bit_i = i
                onceki = p[max(0, bas_i - ONCEKI_KURU_GUN):bas_i]
                bagimsiz = bas_i >= ONCEKI_KURU_GUN and bool((onceki < KURU_ESIK_MM).all())
                j = bas_i - 1
                while j >= 0 and p[j] < KURU_ESIK_MM:
                    j -= 1
                olaylar.append(dict(cell_id=cell, olay_bas=tarih[bas_i], olay_bit=tarih[bit_i],
                                    toplam_mm=float(np.nansum(p[bas_i:bit_i + 1])),
                                    onceki_kuru_gun=bas_i - j - 1, bagimsiz=bagimsiz))
            i += 1
    return pd.DataFrame(olaylar, columns=["cell_id", "olay_bas", "olay_bit", "toplam_mm",
                                          "onceki_kuru_gun", "bagimsiz"])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--results", default=os.path.join(KOK, "ham", "beach-monitoring-results.csv"))
    ap.add_argument("--stations", default=os.path.join(KOK, "ham", "beach-monitoring-stations.csv"))
    ap.add_argument("--out", default=os.path.join(KOK, "cikti"))
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)

    print("1/4 Olcumler okunuyor (buyuk dosya, birkac dakika surebilir)...")
    ent, bilgi = olcumleri_oku(a.results)
    bas, bit = ent["tarih"].min(), ent["tarih"].max()

    # ---------------- S1
    ist = ent.groupby("istasyon").agg(
        plaj=("plaj", "first"), n_olcum=("tarih", "size"),
        n_yil=("tarih", lambda s: s.dt.year.nunique()),
        ilk=("tarih", "min"), son=("tarih", "max"),
        asim_orani=("sonuc", lambda s: (s > ENT_SINIR).mean()),
    ).reset_index()
    ist["yeterli"] = (ist["n_olcum"] >= MIN_OLCUM) & (ist["n_yil"] >= MIN_YIL)
    s1_ist = int(ist["yeterli"].sum())
    s1_plaj = ist.loc[ist["yeterli"], "plaj"].nunique()

    print("2/4 Istasyon koordinatlari ve NOAA yagis verisi (ilk seferde 10-30 dk surebilir)...")
    st = istasyon_koordinat(a.stations)
    st_yeterli = st[st["istasyon"].isin(ist.loc[ist["yeterli"], "istasyon"])]
    koordinatsiz = s1_ist - len(st_yeterli)
    atama, yagis = yagis_eslestir(st_yeterli, bas, bit)
    yagissiz = len(st_yeterli) - len(atama)
    ist = ist.merge(atama, on="istasyon", how="left")

    print("3/4 Yagis olaylari...")
    olay = yagis_olaylari(yagis, bas, bit)
    olay_b = olay[olay["bagimsiz"]].copy()
    olay_b["olay_id"] = range(len(olay_b))
    s2 = len(olay_b)

    print("4/4 Olay-olcum eslestirme...")
    cift = olay_b.merge(atama[["istasyon", "cell_id"]], on="cell_id")
    e = ent[ent["istasyon"].isin(atama["istasyon"])][["istasyon", "tarih", "sonuc"]]
    m = cift.merge(e, on="istasyon")
    m["gun"] = (m["tarih"] - m["olay_bit"]).dt.days
    m = m[(m["gun"] >= 0) & (m["gun"] <= PENCERE_GUN)]

    ozet_cift = m.groupby(["olay_id", "istasyon"]).agg(
        n_olcum=("gun", "size"),
        erken=("gun", lambda g: (g <= ERKEN_GUN).any()),
        gec=("gun", lambda g: (g > ERKEN_GUN).any()),
    ).reset_index()
    cift = cift.merge(ozet_cift, on=["olay_id", "istasyon"], how="left")
    cift["n_olcum"] = cift["n_olcum"].fillna(0)
    cift["erken"] = cift["erken"].astype("boolean").fillna(False).astype(bool)
    cift["gec"] = cift["gec"].astype("boolean").fillna(False).astype(bool)

    s3_olay = int(cift.groupby("olay_id")["n_olcum"].max().gt(0).sum()) if len(cift) else 0
    s3_cift = int((cift["n_olcum"] > 0).sum())

    cift["karsilastirilabilir"] = cift["erken"] & cift["gec"]
    ist_k = cift.groupby("istasyon")["karsilastirilabilir"].sum().rename("n_karsilastirma_olay")
    ist = ist.merge(ist_k, on="istasyon", how="left").fillna({"n_karsilastirma_olay": 0})
    uygun = ist["n_karsilastirma_olay"] >= MIN_KARSILASTIRMA_OLAY
    s4_ist = int(uygun.sum())
    s4_plaj = ist.loc[uygun, "plaj"].nunique()

    gun_tab = m.groupby("gun").agg(n=("sonuc", "size"),
                                   asim_orani=("sonuc", lambda s: (s > ENT_SINIR).mean()))
    ay_tab = olay_b.assign(ay=olay_b["olay_bit"].dt.month).groupby("ay").size().rename("olay")

    ist.to_csv(os.path.join(a.out, "istasyon_ozet.csv"), index=False)
    cift.to_csv(os.path.join(a.out, "olay_istasyon.csv"), index=False)
    gun_tab.to_csv(os.path.join(a.out, "gun_bazinda_asim.csv"))

    satirlar = [
        "=== BeachWatch fizibilite: 4 sayi ===",
        f"Toplam satir: {bilgi['toplam_satir']:,} | Enterococcus satiri: {bilgi['ent_satir']:,}",
        f"Tarih araligi (Ent, gecerli): {bas.date()} - {bit.date()}",
        f"Tarihi okunamayan: {bilgi['tarihsiz']:,} | {EN_ERKEN_TARIH} oncesi/gelecek tarihli: "
        f"{bilgi['gecersiz_tarih']:,} | Sayisal sonucu okunamayan: {bilgi['sonucsuz']:,}",
        "",
        f"S1. Yeterli Ent olcumu olan istasyon: {s1_ist}  (plaj: {s1_plaj})",
        f"    [tanim: >= {MIN_OLCUM} olcum ve >= {MIN_YIL} farkli yil]",
        f"    koordinati bulunamayan: {koordinatsiz} | {MAX_KM} km icinde yeterli yagis istasyonu "
        f"olmayan: {yagissiz} | yagisla eslesen: {len(atama)} "
        f"({atama['cell_id'].nunique()} farkli NOAA istasyonu)",
        f"S2. Bagimsiz yagis olayi (NOAA istasyonu bazinda): {s2}",
        f"    [tanim: gunluk >= {YAGIS_ESIK_MM} mm, oncesinde >= {ONCEKI_KURU_GUN} gun < {KURU_ESIK_MM} mm]",
        f"S3. Sonraki {PENCERE_GUN} gunde en az bir olcumu olan olay: {s3_olay} / {s2}",
        f"    (olay-plaj istasyonu cifti bazinda: {s3_cift} / {len(cift)})",
        f"S4. 72s oncesi/sonrasi karsilastirmasina uygun istasyon: {s4_ist}  (plaj: {s4_plaj})",
        f"    [tanim: 0-{ERKEN_GUN}. gunde VE {ERKEN_GUN + 1}-{PENCERE_GUN}. gunde olcumu olan "
        f">= {MIN_KARSILASTIRMA_OLAY} olay]",
        "",
        f"Yagistan sonraki gune gore asim orani (Ent > {ENT_SINIR}):",
        gun_tab.to_string(),
        "",
        "Bagimsiz yagis olaylarinin aylara dagilimi:",
        ay_tab.to_string(),
        "",
        "Parameter dagilimi (ilk 15):",
        bilgi["param_dagilim"].to_string(index=False),
        "",
        "Qualifier dagilimi (Ent, ilk 15):",
        bilgi["qualifier_dagilim"].to_string(),
    ]
    metin = "\n".join(satirlar)
    with open(os.path.join(a.out, "ozet.txt"), "w", encoding="utf-8") as f:
        f.write(metin)
    print(metin)


if __name__ == "__main__":
    main()
