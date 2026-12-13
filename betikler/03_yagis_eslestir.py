"""Adim 3: Plaj istasyonu <-> NOAA GHCN-Daily yagis eslesmesi.
Uc kapsam tanimi karsilastirilir:
  A: tek yagis istasyonu, 1998-2026 tum donemin gunlerine gore kapsam (fizibilite tanimi)
  B: tek yagis istasyonu, plaj istasyonunun kendi olcum donemine (ilk-son olcum) gore kapsam
  C: birlesik seri: MAX_KM icindeki adaylar yakindan uzaga; en yakininin eksik gunleri
     siradaki istasyondan doldurulur. Kapsam B'deki gibi plajin kendi doneminde.
Cikti:
  veri/yagis_grid_aday<ADAY>.csv MAX_KM x MIN_KAPSAM x tanim -> eslesen istasyon sayisi
  veri/yagis_istasyon_tani.parquet  her plaj istasyonu icin en yakin mesafe, kapsamlar
  veri/yagis_gunluk.parquet      secilen ayarla plaj istasyonu bazinda gunluk yagis (mm)
  veri/yagis_eslesme.parquet     secilen ayarla eslesme ozeti
Kullanim: python betikler/03_yagis_eslestir.py [--secim [A|B|C]] [--km 30] [--kapsam 0.5] [--aday 10]
                  [--hizalama yok|obs|dogrulanmis]
  Ana ayar disindaki her secim, dosya adina ek alir (or. yagis_gunluk_obs.parquet).
  --secim verilmezse yalniz izgara hesaplanir; degersiz --secim, ayarlar.py'deki secimi (C) kullanir.
"""
import argparse
import os
import time
from concurrent.futures import ThreadPoolExecutor

import duckdb
import numpy as np
import pandas as pd
import requests

from ayarlar import (ADAY, EN_ERKEN_TARIH, KAPSAM_LIST, KM_LIST, MAX_KM, MIN_KAPSAM, MIN_OLCUM, MIN_YIL,
                     OLCUM_DONEM_BAS, OLCUM_DONEM_BIT, SABAH_SON_SAAT, YAGIS_SECIM, YAGIS_SERI_BIT)
from ortak import uzaklik_km as km

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = lambda *a: os.path.join(KOK, *a)
CACHE = P("ghcn_cache")
GHCN = "https://www.ncei.noaa.gov/pub/data/ghcn/daily"


def parquet_yaz(df, yol, anahtar):
    """pyarrow gerektirmeden DuckDB ile, anahtar sutunlara gore sirali Parquet yazar."""
    duckdb.register("_df", df)
    duckdb.sql(f"COPY (SELECT * FROM _df ORDER BY {anahtar}) TO '{yol.replace(chr(92), '/')}' (FORMAT PARQUET)")
    duckdb.unregister("_df")


def indir(gid):
    f = os.path.join(CACHE, f"{gid}.csv.gz")
    if os.path.exists(f):
        return gid, True
    for k in range(4):
        try:
            r = requests.get(f"{GHCN}/by_station/{gid}.csv.gz", timeout=120)
            if r.status_code == 404:
                return gid, False
            r.raise_for_status()
            with open(f + ".tmp", "wb") as h:
                h.write(r.content)
            os.replace(f + ".tmp", f)
            return gid, True
        except Exception:
            time.sleep(5 * (k + 1))
    return gid, False


def sabah_okumalarini_kaydir(d):
    """Sabah okunan yagisi bir gun geri alir, cunku 24 saatin cogu onceki gune aittir."""
    saat = pd.to_numeric(d["saat"], errors="coerce")
    sabah = saat.between(1, SABAH_SON_SAAT)
    d["date"] = d["date"].where(~sabah, d["date"] - pd.Timedelta(days=1))
    # Okuma saati degisen gunlerde iki olcum ayni gune dusebilir; yagis kaybolmasin diye toplanir.
    return d.groupby("date", as_index=False)["mm"].sum(min_count=1)


def kaydirilacak_kaynaklar(hizalama, kaynaklar):
    """Hizalama secimine gore tarihi geri alinacak yagis istasyonlari."""
    if hizalama == "yok":
        return set()
    if hizalama == "obs":
        return set(kaynaklar)
    karar = duckdb.sql(f"SELECT kaynak FROM '{P('veri', 'kaynak_gecikme.parquet')}' WHERE kaydir").df()
    return set(karar["kaynak"])


def oku(gid, gunler, kaydir=False):
    f = os.path.join(CACHE, f"{gid}.csv.gz")
    d = pd.read_csv(f, header=None, usecols=[1, 2, 3, 5, 7], names=["date", "el", "val", "q", "saat"],
                    dtype=str)
    d = d[(d["el"] == "PRCP") & d["q"].isna()]
    d["date"] = pd.to_datetime(d["date"], format="%Y%m%d", errors="coerce")
    d = d.dropna(subset=["date"]).drop_duplicates("date")
    d["mm"] = pd.to_numeric(d["val"], errors="coerce") / 10.0
    if kaydir:
        d = sabah_okumalarini_kaydir(d)
    return d.set_index("date")["mm"].reindex(gunler).to_numpy(dtype=np.float32)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--secim", nargs="?", default=None, const=YAGIS_SECIM, choices=["A", "B", "C"])
    ap.add_argument("--km", type=float, default=MAX_KM)
    ap.add_argument("--kapsam", type=float, default=MIN_KAPSAM)
    ap.add_argument("--aday", type=int, default=ADAY)
    ap.add_argument("--grid_cikti", default=None, help="varsayilan: yagis_grid_aday<ADAY>.csv")
    ap.add_argument("--hizalama", default="yok", choices=["yok", "obs", "dogrulanmis"],
                    help="sabah okumalarini bir gun geri al: hicbiri, hepsi veya 07'nin dogruladiklari")
    a = ap.parse_args()
    # Ana seri disindaki secimler ayri dosyaya yazilir; 04-06'nin girdisi degismez.
    ek = "" if a.hizalama == "yok" else f"_{a.hizalama}"
    a.grid_cikti = a.grid_cikti or f"yagis_grid_aday{a.aday}{ek}.csv"
    if a.aday != ADAY:
        ek += f"_aday{a.aday}"
    if a.secim and (a.secim, a.km, a.kapsam) != (YAGIS_SECIM, MAX_KM, MIN_KAPSAM):
        ek += f"_{a.secim}_{a.km:g}km_{a.kapsam:g}"

    g = duckdb.sql(f"""SELECT istasyon, ANY_VALUE(plaj) plaj, ANY_VALUE(ilce) ilce,
        ANY_VALUE(lat) lat, ANY_VALUE(lon) lon, COUNT(*) n, COUNT(DISTINCT year(tarih)) yil,
        MIN(tarih) ilk, MAX(tarih) son
        FROM '{P('veri', 'ent_gun.parquet')}' GROUP BY 1 ORDER BY 1""").df()
    g = g[(g.n >= MIN_OLCUM) & (g.yil >= MIN_YIL)].reset_index(drop=True)
    koordinatsiz = int(g.lat.isna().sum())
    g = g.dropna(subset=["lat"]).reset_index(drop=True)
    gunler = pd.date_range(EN_ERKEN_TARIH, YAGIS_SERI_BIT)
    bas_t, bit_t = pd.Timestamp(OLCUM_DONEM_BAS), pd.Timestamp(OLCUM_DONEM_BIT)

    inv = pd.read_csv(P("ghcn_cache", "ghcnd-inventory.txt"), sep=r"\s+", header=None,
                      names=["id", "lat", "lon", "el", "y1", "y2"])
    inv = inv[(inv.el == "PRCP") & inv.lat.between(32, 42.5) & inv.lon.between(-125, -116)
              & (inv.y2 >= 1998)].reset_index(drop=True)

    adaylar = {}
    for r in g.itertuples():
        m = km(r.lat, r.lon, inv.lat.values, inv.lon.values)
        ok = np.where((m <= max(KM_LIST)) & (inv.y2.values >= r.ilk.year) & (inv.y1.values <= r.son.year))[0]
        ok = ok[np.argsort(m[ok])][:a.aday]
        adaylar[r.istasyon] = [(inv.id[j], float(m[j])) for j in ok]
    gereken = sorted({gid for v in adaylar.values() for gid, _ in v})
    print(f"plaj istasyonu: {len(g)} (koordinatsiz atlandi: {koordinatsiz}) | aday yagis ist.: {len(gereken)}")
    with ThreadPoolExecutor(8) as ex:
        sonuc = dict(ex.map(indir, gereken))
    gereken = [x for x in gereken if sonuc[x]]
    print(f"indirilebilen: {len(gereken)}")

    kaydirilan = kaydirilacak_kaynaklar(a.hizalama, gereken)
    seri = {gid: oku(gid, gunler, gid in kaydirilan) for gid in gereken}
    ti = (gunler >= bas_t) & (gunler <= bit_t)

    tani, grid = [], []
    for r in g.itertuples():
        di = (gunler >= pd.Timestamp(r.ilk)) & (gunler <= pd.Timestamp(r.son))
        cand = [(gid, d) for gid, d in adaylar[r.istasyon] if gid in seri]
        kA = {gid: float(np.isfinite(seri[gid][ti]).mean()) for gid, _ in cand}
        kB = {gid: float(np.isfinite(seri[gid][di]).mean()) for gid, _ in cand}
        satir = dict(istasyon=r.istasyon, ilce=r.ilce, lat=r.lat, lon=r.lon, ilk=r.ilk, son=r.son,
                     en_yakin_km=cand[0][1] if cand else np.nan,
                     en_yakin_id=cand[0][0] if cand else None,
                     en_yakin_kapsamA=kA[cand[0][0]] if cand else np.nan,
                     en_yakin_kapsamB=kB[cand[0][0]] if cand else np.nan)
        for MK in KM_LIST:
            c = [(gid, d) for gid, d in cand if d <= MK]
            satir[f"maxA_{MK}"] = max([kA[x] for x, _ in c], default=0)
            satir[f"maxB_{MK}"] = max([kB[x] for x, _ in c], default=0)
            dol = np.zeros(di.sum(), bool)
            for gid, _ in c:
                dol |= np.isfinite(seri[gid][di])
            satir[f"C_{MK}"] = float(dol.mean()) if len(dol) else 0
        tani.append(satir)
    tani = pd.DataFrame(tani)
    uzun = []
    for r in g.itertuples():
        di = (gunler >= pd.Timestamp(r.ilk)) & (gunler <= pd.Timestamp(r.son))
        for sira, (gid, d) in enumerate([c for c in adaylar[r.istasyon] if c[0] in seri], 1):
            uzun.append(dict(istasyon=r.istasyon, sira=sira, gid=gid, tip=gid[:3], km=d,
                             kapsamA=float(np.isfinite(seri[gid][ti]).mean()),
                             kapsamB=float(np.isfinite(seri[gid][di]).mean())))
    parquet_yaz(pd.DataFrame(uzun), P("veri", f"yagis_adaylar{ek}.parquet"), "istasyon, sira")
    parquet_yaz(tani, P("veri", f"yagis_istasyon_tani{ek}.parquet"), "istasyon")

    for MK in KM_LIST:
        for KP in KAPSAM_LIST:
            grid.append(dict(MAX_KM=MK, MIN_KAPSAM=KP,
                             A_tek_tum_donem=int((tani[f"maxA_{MK}"] >= KP).sum()),
                             B_tek_kendi_donemi=int((tani[f"maxB_{MK}"] >= KP).sum()),
                             C_birlesik_kendi_donemi=int((tani[f"C_{MK}"] >= KP).sum())))
    grid = pd.DataFrame(grid)
    grid.to_csv(P("veri", a.grid_cikti), index=False)
    print(grid.to_string(index=False))

    if not a.secim:
        return
    # ---- secilen ayarla gunluk yagis serisi
    MK, KP = a.km, a.kapsam
    kol = {"A": f"maxA_{int(MK)}", "B": f"maxB_{int(MK)}", "C": f"C_{int(MK)}"}[a.secim]
    parcalar, ozet = [], []
    for r in g.itertuples():
        if tani.loc[tani.istasyon == r.istasyon, kol].iloc[0] < KP:
            continue
        cand = [(gid, d) for gid, d in adaylar[r.istasyon] if gid in seri and d <= MK]
        di = (gunler >= pd.Timestamp(r.ilk) - pd.Timedelta(days=60)) & (gunler <= pd.Timestamp(r.son))
        mm = np.full(di.sum(), np.nan, np.float32)
        kaynak = np.full(di.sum(), None, object)
        mesafe = np.full(di.sum(), np.nan, np.float32)
        if a.secim == "C":
            # ana kaynak: kendi doneminde kapsami >= KP olan en yakin istasyon (varsa); digerleri
            # yalnizca onun bos gunlerini mesafe sirasiyla doldurur -> gereksiz kaynak degisimi olmaz
            dk = (gunler >= pd.Timestamp(r.ilk)) & (gunler <= pd.Timestamp(r.son))
            ana = [c for c in cand if np.isfinite(seri[c[0]][dk]).mean() >= KP][:1]
            if not ana:  # yoksa kendi doneminde en yuksek kapsamli aday
                ana = sorted(cand, key=lambda c: -np.isfinite(seri[c[0]][dk]).mean())[:1]
            for gid, d in ana + [c for c in cand if c not in ana]:
                v = seri[gid][di]
                yeni = np.isnan(mm) & np.isfinite(v)
                mm[yeni], kaynak[yeni], mesafe[yeni] = v[yeni], gid, d
        else:  # tek istasyon: esigi gecen en yakin
            kk = {"A": ti, "B": (gunler >= pd.Timestamp(r.ilk)) & (gunler <= pd.Timestamp(r.son))}[a.secim]
            for gid, d in cand:
                if np.isfinite(seri[gid][kk]).mean() >= KP:
                    mm, kaynak[:], mesafe[:] = seri[gid][di].copy(), gid, d
                    break
        parcalar.append(pd.DataFrame(dict(istasyon=r.istasyon, tarih=gunler[di], yagis_mm=mm,
                                          kaynak=kaynak, kaynak_km=mesafe)))
        ks = pd.Series(kaynak[np.isfinite(mm)])
        ozet.append(dict(istasyon=r.istasyon, n_kaynak=ks.nunique(),
                         ana_kaynak=ks.mode().iloc[0] if len(ks) else None,
                         ana_kaynak_pay=float(ks.value_counts(normalize=True).iloc[0]) if len(ks) else 0,
                         ort_km=float(np.nanmean(mesafe)) if np.isfinite(mesafe).any() else np.nan))
    parquet_yaz(pd.concat(parcalar), P("veri", f"yagis_gunluk{ek}.parquet"), "istasyon, tarih")
    oz = pd.DataFrame(ozet)
    parquet_yaz(oz, P("veri", f"yagis_eslesme{ek}.parquet"), "istasyon")
    print(f"\nsecim {a.secim} {MK} km {KP}: eslesen {len(oz)} | farkli NOAA ana kaynak: {oz.ana_kaynak.nunique()}")
    print(oz[["n_kaynak", "ana_kaynak_pay", "ort_km"]].describe().round(2).to_string())


if __name__ == "__main__":
    main()
