"""Adim 6 (Gorev 7): Istasyon bazinda iyilesme gunu (on hesap).
Tanimlar
  karsilastirilabilir istasyon: 0-3. gunde VE 4-10. gunde olcumu olan >= 5 bagimsiz olay (fizibilite S4 tanimi,
      yeni eslesme ve sonraki yagista kesilen pencerelerle yeniden hesaplandi)
  ana analiz : Kasim-Mart olaylari, Kasim-Mart kuru hava referansi (7 gun < 1 mm)
  r_k        : olay bitisinden k gun sonraki olcumlerin asim orani (k=0..10)
  degerlendirilebilir gun: n_k >= MIN_N
  iyilesme gunu: r_k <= kuru referans Wilson %95 GA ust siniri olan ILK degerlendirilebilir gun;
      hic yoksa 11 (">10")
  belirsiz   : kuru referans gun sayisi < MIN_KURU veya olcumlu olay < MIN_OLAY
               veya 0-4. gunlerden < 3'u degerlendirilebilir
  bootstrap  : olaylar (kume) ve kuru gunler yeniden orneklenir, B tekrar, %2,5-%97,5 yuzdelik
  sinif      : nokta tahmini <=2 -> 72 saatten once; 3 -> 72 saatte; >=4 -> 72 saatten sonra
  GA sinifi  : GA ust <=2 -> once; GA alt >=4 -> sonra; GA tamamen 3 -> 72 saatte; diger -> GA genis
Kullanim: python betikler/06_iyilesme.py [B]
"""
import os
import sys

import duckdb
import numpy as np
import pandas as pd

from ayarlar import BOOT_IYILESME, ERKEN_GUN, MIN_KURU, MIN_N, MIN_OLAY, PENCERE_GUN, TOHUM_IYILESME, Z_95
from grafik import RENK, YAZI2, plt

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = lambda *a: os.path.join(KOK, *a).replace("\\", "/")
B = int(sys.argv[1]) if len(sys.argv) > 1 else BOOT_IYILESME
K = PENCERE_GUN + 1  # 0..PENCERE_GUN
rng = np.random.default_rng(TOHUM_IYILESME)
q = lambda s: duckdb.sql(s).df()


def wilson_ust(p, n, z=Z_95):
    d = 1 + z * z / n
    return ((p + z * z / (2 * n)) + z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n))) / d


def iyilesme(S, C, kuru_p, kuru_n):
    """S, C: (..., K) gun bazinda asim toplami ve sayisi; kuru_p, kuru_n: referans. -> iyilesme gunu."""
    r = S / np.maximum(C, 1)
    ust = wilson_ust(kuru_p, kuru_n)[..., None]
    ok = (C >= MIN_N) & (r <= ust)
    return np.where(ok.any(-1), ok.argmax(-1), K)


def istasyon_analiz(ev, kuru):
    """ev: DataFrame(olay_id, gun, asim); kuru: asim dizisi."""
    olaylar = ev.olay_id.unique()
    ix = {o: i for i, o in enumerate(olaylar)}
    S = np.zeros((len(olaylar), K)); C = np.zeros((len(olaylar), K))
    np.add.at(S, (ev.olay_id.map(ix).values, ev.gun.values), ev.asim.values)
    np.add.at(C, (ev.olay_id.map(ix).values, ev.gun.values), 1)
    s, c = S.sum(0), C.sum(0)
    n0 = len(kuru); p0 = kuru.mean() if n0 else np.nan
    deg = c >= MIN_N
    sonuc = dict(n_olay=len(olaylar), n_kuru=n0, p0=p0, p0_ga_ust=wilson_ust(p0, n0) if n0 else np.nan,
                 deg_gun_0_4=int(deg[:5].sum()), n_olcum=int(c.sum()),
                 **{f"r{k}": (s[k] / c[k] if c[k] else np.nan) for k in range(K)},
                 **{f"n{k}": int(c[k]) for k in range(K)})
    belirsiz = n0 < MIN_KURU or len(olaylar) < MIN_OLAY or deg[:5].sum() < 3
    sonuc["belirsiz"] = belirsiz
    if n0 == 0:
        sonuc.update(gun=np.nan, ga_alt=np.nan, ga_ust=np.nan)
        return sonuc
    sonuc["gun"] = int(iyilesme(s, c, p0, n0))
    # duyarlilik: kalici donus = sonraki tum degerlendirilebilir gunler de GA icinde kalan ilk gun
    ust = wilson_ust(p0, n0)
    kotu = deg & (s / np.maximum(c, 1) > ust)
    son_kotu = np.where(kotu)[0]
    sonuc["kalici_gun"] = int(son_kotu.max() + 1) if len(son_kotu) else int(np.argmax(deg)) if deg.any() else K
    bi = rng.integers(0, len(olaylar), (B, len(olaylar)))
    Sb, Cb = S[bi].sum(1), C[bi].sum(1)
    kb = kuru[rng.integers(0, n0, (B, n0))].mean(1)
    gb = iyilesme(Sb, Cb, kb, n0)
    sonuc.update(ga_alt=float(np.percentile(gb, 2.5)), ga_ust=float(np.percentile(gb, 97.5)),
                 boot_ort=float(gb.mean()))
    return sonuc


def siniflandir(d):
    nokta = np.select([d.gun <= 2, d.gun == 3], ["72 saatten once", "72 saatte"], "72 saatten sonra")
    d["sinif"] = np.where(d.belirsiz, "belirsiz (yetersiz ornek)", nokta)
    gas = np.select([d.ga_ust <= 2, d.ga_alt >= 4, (d.ga_alt == 3) & (d.ga_ust == 3)],
                    ["72 saatten once", "72 saatten sonra", "72 saatte"], "GA genis (karar verilemez)")
    d["ga_sinif"] = np.where(d.belirsiz, "belirsiz (yetersiz ornek)", gas)
    kal = np.select([d.kalici_gun <= 2, d.kalici_gun == 3], ["72 saatten once", "72 saatte"], "72 saatten sonra")
    d["kalici_sinif"] = np.where(d.belirsiz, "belirsiz (yetersiz ornek)", kal)
    return d


oo = q(f"SELECT istasyon, olay_id, gun, asim, mevsim, olay_mevsim FROM '{P('veri', 'olay_olcum.parquet')}' WHERE asim IS NOT NULL ORDER BY olay_id, tarih")
gy = q(f"SELECT istasyon, asim, mevsim FROM '{P('veri', 'gun_yagis.parquet')}' WHERE kuru AND asim IS NOT NULL ORDER BY istasyon, tarih")
tip = q(f"SELECT istasyon, dere_drenaj FROM '{P('veri', 'istasyon_tipi.parquet')}' ORDER BY istasyon")
adlar = q(f"SELECT istasyon, ANY_VALUE(plaj_adi) plaj_adi, ANY_VALUE(ilce) ilce FROM '{P('veri', 'ent_gun.parquet')}' GROUP BY 1 ORDER BY 1")

k = oo.groupby(["istasyon", "olay_id"]).gun.agg(erken=lambda g: (g <= ERKEN_GUN).any(), gec=lambda g: (g > ERKEN_GUN).any())
kars = (k.erken & k.gec).groupby("istasyon").sum()
kars_ist = kars[kars >= MIN_OLAY].index
eski = pd.read_csv(P("cikti", "istasyon_ozet.csv"))
eski296 = set(eski.loc[eski.n_karsilastirma_olay >= MIN_OLAY, "istasyon"])

satirlar = []
for senaryo, ev_f, kuru_f in [("kis", oo.olay_mevsim == "kis", gy.mevsim == "kis"),
                              ("tum_yil", np.ones(len(oo), bool), np.ones(len(gy), bool))]:
    ev_all, kuru_all = oo[ev_f], gy[kuru_f]
    kg = dict(tuple(kuru_all.groupby("istasyon").asim))
    for ist, ev in ev_all[ev_all.istasyon.isin(kars_ist)].groupby("istasyon"):
        kuru = kg.get(ist, pd.Series(dtype=float)).to_numpy(float)
        satirlar.append(dict(senaryo=senaryo, istasyon=ist, **istasyon_analiz(ev, kuru)))
    eksik = sorted(set(kars_ist) - set(ev_all.istasyon))
    for ist in eksik:
        satirlar.append(dict(senaryo=senaryo, istasyon=ist, belirsiz=True, n_olay=0, gun=np.nan,
                             ga_alt=np.nan, ga_ust=np.nan))
d = siniflandir(pd.DataFrame(satirlar))
d = d.merge(tip, on="istasyon", how="left").merge(adlar, on="istasyon", how="left")
d["eski296"] = d.istasyon.isin(eski296)
duckdb.register("_d", d)
duckdb.sql(f"COPY (SELECT * FROM _d ORDER BY senaryo, istasyon) TO '{P('veri', 'iyilesme.parquet')}' (FORMAT PARQUET)")

SIRA = ["72 saatten once", "72 saatte", "72 saatten sonra", "GA genis (karar verilemez)", "belirsiz (yetersiz ornek)"]


def sayim(x, kol):
    return x[kol].value_counts().reindex(SIRA).dropna().astype(int)


tab = pd.DataFrame({
    "kis: nokta": sayim(d[d.senaryo == "kis"], "sinif"),
    "kis: GA": sayim(d[d.senaryo == "kis"], "ga_sinif"),
    "kis, eski 296 alt kumesi: nokta": sayim(d[(d.senaryo == "kis") & d.eski296], "sinif"),
    "tum yil: nokta": sayim(d[d.senaryo == "tum_yil"], "sinif"),
    "tum yil: GA": sayim(d[d.senaryo == "tum_yil"], "ga_sinif"),
    "kis: kalici donus": sayim(d[d.senaryo == "kis"], "kalici_sinif"),
}).reindex(SIRA).fillna(0).astype(int)
dk = d[d.senaryo == "kis"]
tip_tab = pd.crosstab(dk.sinif, dk.dere_drenaj.map({True: "dere/drenaj", False: "plaj noktasi"})).reindex(SIRA).dropna(how="all").fillna(0).astype(int)
gun_dag = dk[~dk.belirsiz].gun.value_counts().sort_index()
il = pd.crosstab(dk.ilce, dk.sinif).reindex(columns=[s for s in SIRA if s in dk.sinif.unique()]).fillna(0).astype(int)


def tmd(x, idx="sinif"):
    x = x.reset_index().rename(columns={"index": idx}).astype(str)
    return "\n".join(["| " + " | ".join(x.columns) + " |", "|" + "---|" * len(x.columns)] +
                     ["| " + " | ".join(r) + " |" for r in x.values.tolist()]) + "\n"


ornek = dk[~dk.belirsiz].sort_values(["gun", "istasyon"])
ornek_tab = pd.concat([ornek.head(5), ornek.tail(8)])[["istasyon", "plaj_adi", "ilce", "n_olay", "n_kuru", "p0",
                                                       "p0_ga_ust", "r0", "r1", "r2", "r3", "r4", "gun", "ga_alt", "ga_ust", "kalici_gun"]].round(3)
metin = (f"Karsilastirilabilir istasyon (>= {MIN_OLAY} olayda 0-3. ve 4-10. gun olcumu): {len(kars_ist)} "
         f"(fizibilitedeki 296 ile kesisim: {len(set(kars_ist) & eski296)}; eski 296'dan yeni kumede olmayan: "
         f"{len(eski296 - set(kars_ist))})\nBootstrap tekrar: {B}\n\n### Sinif sayilari\n\n" + tmd(tab) +
         "\n### Kis senaryosu: istasyon tipine gore\n\n" + tmd(tip_tab) +
         "\n### Kis senaryosu: belirsiz olmayan istasyonlarda iyilesme gunu dagilimi (11 = 10 gunde donmedi)\n\n" +
         tmd(gun_dag.rename("istasyon"), "gun") +
         "\n### Kis senaryosu: ilceye gore\n\n" + tmd(il, "ilce") +
         "\n### Ornek istasyonlar (en erken 5 ve en gec 8)\n\n" + tmd(ornek_tab.set_index("istasyon"), "istasyon"))
with open(P("cikti", "asama2", "g7.md"), "w", encoding="utf-8") as f:
    f.write(metin)
print(metin)

fig, ax = plt.subplots(figsize=(7, 3.6))
x = np.arange(12)
y = gun_dag.reindex(x, fill_value=0).values
renk = [RENK[2] if i <= 2 else (RENK[3] if i == 3 else RENK[1]) for i in x]
ax.bar(x, y, color=renk, width=0.8, edgecolor="white", linewidth=2)
for xi, yi in zip(x, y):
    if yi:
        ax.text(xi, yi, str(yi), ha="center", va="bottom", fontsize=8, color=YAZI2)
ax.set_xticks(x, [str(i) for i in range(11)] + [">10"])
ax.axvline(2.5, color=YAZI2, lw=1, ls=":"); ax.axvline(3.5, color=YAZI2, lw=1, ls=":")
ax.text(1, max(y) * 1.13, "72 saatten once", ha="center", fontsize=8, color=YAZI2)
ax.text(3, max(y) * 1.13, "72 s", ha="center", fontsize=8, color=YAZI2)
ax.text(7, max(y) * 1.13, "72 saatten sonra", ha="center", fontsize=8, color=YAZI2)
ax.set_xlabel("iyilesme gunu (nokta tahmini)"); ax.set_ylabel("istasyon")
ax.set_title(f"Kasim-Mart olaylari: istasyonlarin kuru referansa donus gunu (belirsiz olmayan n={int(y.sum())})")
ax.set_ylim(0, max(y) * 1.2); ax.set_axisbelow(True)
fig.savefig(P("sekiller", "g7_iyilesme_gunu.png"), bbox_inches="tight"); plt.close(fig)
