"""Adim 4: Yagis olaylari, istasyon-gun yagis bayraklari ve kuru hava referansi.
Girdi : veri/ent_gun.parquet, veri/yagis_gunluk.parquet (03 betigi, secim C 20 km 0.7)
Cikti :
  veri/gun_yagis.parquet     eslesen istasyonlarin her olcum gunu + son 7 gun yagis + kuru bayragi
  veri/olaylar.parquet       plaj istasyonu bazinda bagimsiz yagis olaylari
  veri/olay_olcum.parquet    olay x olcum (olay bitisinden 0..10 gun sonra; sonraki yagista kesilir)
  veri/kuru_referans.parquet istasyon x mevsim kuru hava asim orani + Wilson %95 GA
Tanimlar:
  kuru gun: olcum gunu dahil son KURU_PENCERE gunun hicbirinde >= KURU_ESIK mm yok ve hicbiri eksik degil
  mevsim : yaz = Nisan-Ekim, kis = Kasim-Mart
  olay   : gunluk >= 2.5 mm ile baslar, ardisik >= 1 mm gunlerle uzar; oncesindeki 3 gun eksiksiz ve < 1 mm
  gun k  : olcum tarihi - olay bitis tarihi (0..10). Olay bitisinden sonra yeni bir >= 2.5 mm gun
           gelirse, o gun ve sonrasi bu olayin penceresine alinmaz.
"""
import os
import sys

import duckdb
import numpy as np
import pandas as pd

from ayarlar import KURU_ESIK_MM as KURU_ESIK
from ayarlar import KURU_PENCERE as VARSAYILAN_KURU_PENCERE
from ayarlar import ONCEKI_KURU_GUN as ONCEKI_KURU
from ayarlar import ONCEKI_OLCUM_GUN, YAZ_AYLARI, Z_95
from ayarlar import PENCERE_GUN as PENCERE
from ayarlar import YAGIS_ESIK_MM as YAGIS_ESIK

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = lambda *a: os.path.join(KOK, *a).replace("\\", "/")
KURU_PENCERE = int(sys.argv[1]) if len(sys.argv) > 1 else VARSAYILAN_KURU_PENCERE


def parquet_yaz(df, yol, anahtar):
    """Anahtar sutunlara gore sirali yazar; satir sirasi bootstrap sonucunu etkiler."""
    duckdb.register("_df", df)
    duckdb.sql(f"COPY (SELECT * FROM _df ORDER BY {anahtar}) TO '{yol}' (FORMAT PARQUET)")
    duckdb.unregister("_df")


def wilson(k, n, z=Z_95):
    n = np.asarray(n, float)
    p = np.where(n > 0, k / np.maximum(n, 1e-9), np.nan)
    d = 1 + z * z / n
    m = (p + z * z / (2 * n)) / d
    h = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return m - h, m + h


yag = duckdb.sql(f"SELECT istasyon, tarih, yagis_mm FROM '{P('veri', 'yagis_gunluk.parquet')}' "
                 "ORDER BY istasyon, tarih").df()
gun = duckdb.sql(f"""SELECT * FROM '{P('veri', 'ent_gun.parquet')}'
                     WHERE istasyon IN (SELECT DISTINCT istasyon FROM '{P('veri', 'yagis_gunluk.parquet')}')
                     ORDER BY istasyon, tarih""").df()

olay_l, gy_l, oo_l = [], [], []
for ist, y in yag.groupby("istasyon", sort=False):
    t = y["tarih"].to_numpy("datetime64[D]")
    p = y["yagis_mm"].to_numpy(float)
    n = len(p)
    # son KURU_PENCERE gun (olcum gunu dahil) toplam yagis ve eksik sayisi
    pz = np.nan_to_num(p)
    eks = np.isnan(p).astype(int)
    cs, ce = np.concatenate([[0], np.cumsum(pz)]), np.concatenate([[0], np.cumsum(eks)])
    w = KURU_PENCERE
    idx = np.arange(n)
    lo = np.maximum(idx - w + 1, 0)
    maxw = pd.Series(pz).rolling(w, min_periods=1).max().to_numpy()
    yag_w = cs[idx + 1] - cs[lo]
    eks_w = ce[idx + 1] - ce[lo] + (idx - w + 1 < 0) * (w - (idx - lo + 1))
    # olaylar
    olaylar, i = [], 0
    while i < n:
        if p[i] >= YAGIS_ESIK:
            b = i
            while i + 1 < n and p[i + 1] >= KURU_ESIK:
                i += 1
            e = i
            onc = p[max(0, b - ONCEKI_KURU):b]
            bag = b >= ONCEKI_KURU and np.all(np.isfinite(onc)) and np.all(onc < KURU_ESIK)
            j = b - 1
            while j >= 0 and np.isfinite(p[j]) and p[j] < KURU_ESIK:
                j -= 1
            # sonraki >= 2.5 mm gun
            nx = e + 1
            while nx < n and not (p[nx] >= YAGIS_ESIK):
                nx += 1
            olaylar.append((b, e, bag, float(np.nansum(p[b:e + 1])), b - j - 1, j < 0, nx))
        i += 1
    ol = pd.DataFrame(olaylar, columns=["b", "e", "bagimsiz", "toplam_mm", "onceki_kuru_gun",
                                        "kuru_sayim_kesik", "sonraki_yagis_i"])
    ol["istasyon"] = ist
    ol["olay_bas"], ol["olay_bit"] = t[ol.b.values], t[ol.e.values]
    ol["sonraki_yagis"] = np.where(ol.sonraki_yagis_i < n, t[np.minimum(ol.sonraki_yagis_i, n - 1)],
                                   t[-1] + np.timedelta64(1, "D"))
    olay_l.append(ol)

    g = gun[gun.istasyon == ist]
    if len(g):
        gi = np.searchsorted(t, g["tarih"].to_numpy("datetime64[D]"))
        ok = (gi < n) & (t[np.minimum(gi, n - 1)] == g["tarih"].to_numpy("datetime64[D]"))
        gi = np.minimum(gi, n - 1)
        gg = g.assign(yag_w=np.where(ok, yag_w[gi], np.nan), eksik_w=np.where(ok, eks_w[gi], w),
                      yag_gun=np.where(ok, p[gi], np.nan), max_w=np.where(ok, maxw[gi], np.nan))
        gy_l.append(gg)

ol = pd.concat(olay_l, ignore_index=True)
ol = ol[ol.bagimsiz].reset_index(drop=True)
ol["olay_id"] = np.arange(len(ol))
gy = pd.concat(gy_l, ignore_index=True)
gy["kuru"] = (gy.eksik_w == 0) & (gy.max_w < KURU_ESIK)
gy["kuru_bilinmiyor"] = gy.eksik_w > 0
gy["ay"] = pd.to_datetime(gy.tarih).dt.month
gy["mevsim"] = np.where(gy.ay.between(*YAZ_AYLARI), "yaz", "kis")

# olay x olcum
m = ol[["olay_id", "istasyon", "olay_bas", "olay_bit", "sonraki_yagis", "toplam_mm",
        "onceki_kuru_gun", "kuru_sayim_kesik"]].merge(
    gy[["istasyon", "tarih", "asim", "log10_ort", "n_olcum", "yorum_takip", "mevsim"]], on="istasyon")
m["gun"] = (pd.to_datetime(m.tarih) - pd.to_datetime(m.olay_bit)).dt.days
m = m[(m.gun >= 0) & (m.gun <= PENCERE) & (pd.to_datetime(m.tarih) < pd.to_datetime(m.sonraki_yagis))]
oo = m.drop(columns=["sonraki_yagis"]).reset_index(drop=True)
oo["olay_mevsim"] = np.where(pd.to_datetime(oo.olay_bit).dt.month.between(*YAZ_AYLARI), "yaz", "kis")

# yagis oncesi son olcum (olay basindan once, en fazla 30 gun geri): sinir asimi mi?
onc = ol[["olay_id", "istasyon", "olay_bas"]].merge(gy[["istasyon", "tarih", "asim"]], on="istasyon")
onc = onc[(pd.to_datetime(onc.tarih) < pd.to_datetime(onc.olay_bas))
          & (pd.to_datetime(onc.tarih) >= pd.to_datetime(onc.olay_bas) - pd.Timedelta(days=ONCEKI_OLCUM_GUN))]
onc = onc.sort_values("tarih").groupby("olay_id").tail(1)
onc = onc.assign(onceki_olcum_asim=onc.asim, onceki_olcum_gun_once=(pd.to_datetime(onc.olay_bas)
                 - pd.to_datetime(onc.tarih)).dt.days)[["olay_id", "onceki_olcum_asim", "onceki_olcum_gun_once"]]
oo = oo.merge(onc, on="olay_id", how="left")
ol = ol.merge(onc, on="olay_id", how="left")

# kuru hava referansi
k = gy[gy.kuru & gy.asim.notna()]
ref = []
for (ist, mev), d in list(k.groupby(["istasyon", "mevsim"])) + [((i, "tum"), d) for i, d in k.groupby("istasyon")]:
    ref.append(dict(istasyon=ist, mevsim=mev, n_kuru=len(d), asim_k=float(d.asim.sum())))
ref = pd.DataFrame(ref)
ref["p0"] = ref.asim_k / ref.n_kuru
ref["ga_alt"], ref["ga_ust"] = wilson(ref.asim_k.values, ref.n_kuru.values)

parquet_yaz(gy.drop(columns=["max_w"]), P("veri", "gun_yagis.parquet"), "istasyon, tarih")
parquet_yaz(ol.drop(columns=["b", "e", "sonraki_yagis_i", "bagimsiz"]), P("veri", "olaylar.parquet"), "olay_id")
parquet_yaz(oo, P("veri", "olay_olcum.parquet"), "olay_id, tarih")
parquet_yaz(ref, P("veri", "kuru_referans.parquet"), "istasyon, mevsim")

print(f"KURU_PENCERE={KURU_PENCERE} gun")
print(f"eslesen istasyon: {gy.istasyon.nunique()} | istasyon-gun: {len(gy):,}")
print(f"  kuru: {gy.kuru.sum():,} | yagisli (pencerede >=1 mm): {(~gy.kuru & ~gy.kuru_bilinmiyor).sum():,} "
      f"| pencerede eksik yagis: {gy.kuru_bilinmiyor.sum():,}")
print(f"bagimsiz olay: {len(ol):,} | 0-10 gunde olcumu olan olay: {oo.olay_id.nunique():,} "
      f"| olay-olcum satiri: {len(oo):,}")
