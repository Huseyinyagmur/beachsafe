"""Adim 5: Gorev 3 (harita), 4 (kuru referans), 5 (istasyon ici egri), 6 (orneklem yanliligi).
Girdi : veri/*.parquet (01-04 betikleri)
Cikti : cikti/asama2/*.md tablolar, sekiller/*.png, veri/egri_*.parquet
Istasyon ici fark: her olay-sonrasi olcum, kendi istasyonunun AYNI MEVSIMDEKI kuru hava oranindan
cikarilir (fark = asim - p0). Mevsim referansinda >= MIN_KURU kuru gun olmayan olcumler disarida.
Guven araliklari: istasyon duzeyinde kume bootstrap (B=BOOT), yuzdelik %95.
"""
import os

import duckdb
import numpy as np
import pandas as pd

from ayarlar import (FIZ_ADAY, ILK_YAGIS_KURU_GUN, MAX_KM, MIKTAR_SINIRLARI, MIN_IST_GUN, MIN_KAPSAM,
                     MIN_KURU, TOHUM_EGRI, YAZ_AYLARI)
from ayarlar import BOOT_EGRI as BOOT
from grafik import RENK, YAZI2, cizgi, plt

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = lambda *a: os.path.join(KOK, *a).replace("\\", "/")
OUT = P("cikti", "asama2")
os.makedirs(OUT, exist_ok=True)
rng = np.random.default_rng(TOHUM_EGRI)
q = lambda s: duckdb.sql(s).df()


def yaz_md(ad, metin):
    with open(os.path.join(OUT, ad), "w", encoding="utf-8") as f:
        f.write(metin)


def tablo_md(d):
    d = d.astype(str)
    satir = ["| " + " | ".join(map(str, d.columns)) + " |", "|" + "---|" * len(d.columns)]
    satir += ["| " + " | ".join(r) + " |" for r in d.values.tolist()]
    return "\n".join(satir)


def md(df, fmt="{:.3f}"):
    d = df.copy()
    for c in d.columns:
        if d[c].dtype.kind == "f":
            d[c] = d[c].map(lambda v: "" if pd.isna(v) else fmt.format(v))
    return tablo_md(d) + "\n"


def parquet_yaz(df, ad, anahtar):
    """Anahtar sutunlara gore sirali yazar; satir sirasi tekrar uretilebilirligi etkiler."""
    duckdb.register("_df", df)
    duckdb.sql(f"COPY (SELECT * FROM _df ORDER BY {anahtar}) TO '{P('veri', ad)}' (FORMAT PARQUET)")
    duckdb.unregister("_df")


# ======================================================== GOREV 3: harita
tani = q(f"SELECT * FROM '{P('veri', 'yagis_istasyon_tani.parquet')}' ORDER BY istasyon")
ad = q(f"SELECT * FROM '{P('veri', 'yagis_adaylar.parquet')}' ORDER BY istasyon, sira")
eski = ad[(ad.sira <= FIZ_ADAY) & (ad.km <= MAX_KM) & (ad.kapsamA >= MIN_KAPSAM)].istasyon.unique()
yeni = q(f"SELECT istasyon FROM '{P('veri', 'yagis_eslesme.parquet')}' ORDER BY istasyon").istasyon.values
tani["durum"] = np.where(tani.istasyon.isin(yeni),
                         np.where(tani.istasyon.isin(eski), "her iki ayarda eslesti",
                                  "yalniz yeni ayarda eslesti"), "eslesmedi (yeni ayar)")
fig, ax = plt.subplots(figsize=(6, 7))
for i, d in enumerate(["her iki ayarda eslesti", "yalniz yeni ayarda eslesti", "eslesmedi (yeni ayar)"]):
    s = tani[tani.durum == d]
    ax.scatter(s.lon, s.lat, s=14, color=RENK[[0, 1, 7][i]], marker=["o", "s", "X"][i],
               label=f"{d} (n={len(s)})", edgecolor="white", linewidth=0.4)
ax.set_title("Plaj istasyonlari: yagis eslesmesi\nEski: en yakin 3 aday, tum donem kapsami (A) 20 km/0,7 | "
             "Yeni: birlesik seri (C) 20 km/0,7", fontsize=9)
ax.set_xlabel("boylam"); ax.set_ylabel("enlem"); ax.legend(loc="lower left", fontsize=8)
ax.set_aspect(1.2)
fig.savefig(P("sekiller", "g3_eslesme_harita.png"), bbox_inches="tight"); plt.close(fig)

# ======================================================== GOREV 4: kuru hava referansi
ref = q(f"SELECT * FROM '{P('veri', 'kuru_referans.parquet')}' ORDER BY istasyon, mevsim")
gy = q(f"SELECT * FROM '{P('veri', 'gun_yagis.parquet')}' ORDER BY istasyon, tarih")
r4 = []
for mev in ["tum", "yaz", "kis"]:
    r = ref[(ref.mevsim == mev)]
    ry = r[r.n_kuru >= MIN_KURU]
    r4.append(dict(mevsim=mev, istasyon=len(r), **{f"istasyon_n_kuru>={MIN_KURU}": len(ry)},
                   kuru_gun=int(r.n_kuru.sum()),
                   havuz_oran=r.asim_k.sum() / r.n_kuru.sum(),
                   istasyon_medyan=ry.p0.median(), ceyrek1=ry.p0.quantile(.25), ceyrek3=ry.p0.quantile(.75),
                   p0_sifir_ist=int((ry.p0 == 0).sum())))
r4 = pd.DataFrame(r4)
# yagisli gunlerle kiyas (ayni istasyonlar)
gk = gy[gy.asim.notna() & ~gy.kuru_bilinmiyor]
yk = gk.groupby(["mevsim", "kuru"]).asim.agg(["mean", "size"]).reset_index()
yk["kosul"] = np.where(yk.kuru, "kuru (7 gun < 1 mm)", "yagisli (7 gunde >= 1 mm)")
# esli kis-yaz
pv = ref[ref.n_kuru >= MIN_KURU].pivot(index="istasyon", columns="mevsim", values="p0").dropna(subset=["yaz", "kis"])
fark = pv.kis - pv.yaz
# en yuksek referans
ad_ = q(f"SELECT istasyon, ANY_VALUE(plaj_adi) plaj_adi, ANY_VALUE(ilce) ilce FROM '{P('veri', 'ent_gun.parquet')}' GROUP BY 1 ORDER BY 1")
top = ref[(ref.mevsim == "tum") & (ref.n_kuru >= MIN_KURU)].merge(ad_, on="istasyon").nlargest(10, "p0")
yaz_md("g4.md", "### Kuru hava referansi (mevsime gore)\n\n" + md(r4) +
       "\n### Kuru ve yagisli gunlerde havuzlanmis asim orani\n\n" +
       md(yk[["mevsim", "kosul", "size", "mean"]].rename(columns={"size": "istasyon_gun", "mean": "asim_orani"})) +
       f"\n### Ayni istasyonda kis - yaz kuru hava farki (her iki mevsimde >= {MIN_KURU} kuru gun)\n\n"
       f"- istasyon: {len(pv)}\n- fark medyani: {fark.median():.3f} (ceyrekler {fark.quantile(.25):.3f} / {fark.quantile(.75):.3f})\n"
       f"- kisin daha yuksek oldugu istasyon: {(fark > 0).sum()} / {len(pv)}\n"
       "\n### Kuru hava referansi en yuksek 10 istasyon (tum yil)\n\n" +
       md(top[["istasyon", "plaj_adi", "ilce", "n_kuru", "p0", "ga_alt", "ga_ust"]]))
# istasyon tipi: aciklamada dere/drenaj ifadesi gecen noktalar sorf bolgesi plaj noktasi olmayabilir
sta = q(f"""SELECT TRY_CAST(Station_id AS INTEGER) istasyon, ANY_VALUE(Station_Description) aciklama,
          ANY_VALUE(pointZero) pointzero
          FROM read_csv('{P('ham', 'beach-monitoring-stations.csv')}', all_varchar=true, header=true) GROUP BY 1 ORDER BY 1""")
sta["dere_drenaj"] = sta.aciklama.fillna("").str.lower().str.contains(
    r"creek|drain|channel|outfall|river|culvert|storm|lagoon|estuary|upstream|\bmouth\b")
parquet_yaz(sta, "istasyon_tipi.parquet", "istasyon")
rt = ref[(ref.n_kuru >= MIN_KURU)].merge(sta, on="istasyon")
tip = rt.groupby(["mevsim", "dere_drenaj"]).p0.agg(istasyon="size", medyan="median",
                                                    ceyrek3=lambda x: x.quantile(.75)).reset_index()
pz = sta[sta.istasyon.isin(gy.istasyon)].pointzero.value_counts().to_dict()
yaz_md("g4b.md", "### Istasyon tipine gore kuru hava referansi (aciklamada creek/drain/channel/outfall/river/"
       "culvert/storm/lagoon/estuary/upstream/mouth)\n\n" + md(tip) +
       f"\npointZero degerleri (eslesen istasyonlar): {pz}\n")
fig, ax = plt.subplots(figsize=(5, 5))
ax.scatter(pv.yaz, pv.kis, s=12, color=RENK[0], edgecolor="white", linewidth=0.4)
ax.plot([0, 1], [0, 1], color=YAZI2, lw=1, ls="--")
ax.set_xlim(0, max(pv.max()) * 1.05); ax.set_ylim(0, max(pv.max()) * 1.05)
ax.set_xlabel("Nisan-Ekim kuru hava asim orani"); ax.set_ylabel("Kasim-Mart kuru hava asim orani")
ax.set_title(f"Kuru hava referansi: kis vs yaz (istasyon basina, n={len(pv)})")
ax.text(0.98, 0.02, "kesikli cizgi: esitlik", transform=ax.transAxes, ha="right", color=YAZI2, fontsize=8)
fig.savefig(P("sekiller", "g4_kuru_referans_kis_yaz.png"), bbox_inches="tight"); plt.close(fig)

# ======================================================== GOREV 5: istasyon ici egri
oo = q(f"SELECT * FROM '{P('veri', 'olay_olcum.parquet')}' WHERE asim IS NOT NULL ORDER BY olay_id, tarih")
rs = ref[ref.mevsim != "tum"][["istasyon", "mevsim", "p0", "n_kuru"]]
oo = oo.merge(rs, on=["istasyon", "mevsim"], how="left")
n_once = len(oo)
oo = oo[oo.n_kuru >= MIN_KURU].copy()
oo["fark"] = oo.asim - oo.p0
oo["ilce"] = oo.istasyon.map(ad_.set_index("istasyon").ilce)
oo["miktar"] = pd.cut(oo.toplam_mm, MIKTAR_SINIRLARI + [np.inf], right=False, labels=["2,5-10 mm", "10-25 mm", ">25 mm"])
bilinir = (oo.onceki_kuru_gun >= ILK_YAGIS_KURU_GUN) | ~oo.kuru_sayim_kesik
oo["ilk_yagis"] = np.where(~bilinir, "bilinmiyor", np.where(oo.onceki_kuru_gun >= ILK_YAGIS_KURU_GUN, "sezonun ilk yagisi (>=60 kuru gun)", "diger yagislar"))
oo["onceki"] = np.select([oo.onceki_olcum_asim.isna(), oo.onceki_olcum_asim >= 0.5],
                         ["olay oncesi 30 gunde olcum yok", "onceki olcum asim"], "onceki olcum asim degil")
oo["istasyon_tipi"] = np.where(oo.istasyon.map(sta.set_index("istasyon").dere_drenaj).fillna(False),
                               "dere/drenaj noktasi", "plaj noktasi")
parquet_yaz(oo, "egri_olay_olcum.parquet", "olay_id, tarih")


def egri(d, boot=True):
    """gun bazinda: ham oran, ortalama referans, fark (olcum agirlikli), oran, istasyon medyani + bootstrap GA."""
    a = d.groupby(["istasyon", "gun"]).agg(s_asim=("asim", "sum"), s_p0=("p0", "sum"), n=("asim", "size")).reset_index()
    tab = a.groupby("gun")[["s_asim", "s_p0", "n"]].sum()
    out = pd.DataFrame({"n_olcum": tab.n, "ham_oran": tab.s_asim / tab.n, "kuru_ref": tab.s_p0 / tab.n})
    out["fark"] = out.ham_oran - out.kuru_ref
    out["oran"] = out.ham_oran / out.kuru_ref
    a["f"] = (a.s_asim - a.s_p0) / a.n
    sm = a[a.n >= MIN_IST_GUN].groupby("gun").f.agg(["median", "size"])
    out["ist_medyan_fark"], out["n_ist"] = sm["median"], sm["size"]
    if boot:
        ist = a.istasyon.unique()
        W = a.pivot_table(index="istasyon", columns="gun", values=["s_asim", "s_p0", "n"], aggfunc="sum", fill_value=0)
        S, R, N = W["s_asim"].values, W["s_p0"].values, W["n"].values
        bs = []
        for _ in range(BOOT):
            ix = rng.integers(0, len(ist), len(ist))
            bs.append((S[ix].sum(0) - R[ix].sum(0)) / np.maximum(N[ix].sum(0), 1))
        bs = np.array(bs)
        out["fark_ga_alt"] = pd.Series(np.percentile(bs, 2.5, axis=0), index=W["n"].columns)
        out["fark_ga_ust"] = pd.Series(np.percentile(bs, 97.5, axis=0), index=W["n"].columns)
    return out.reset_index()


ana = egri(oo)
sat = [f"Olay-sonrasi olcum (asim belirli): {n_once:,}; ayni mevsim kuru referansi >= {MIN_KURU} gun olan: "
       f"{len(oo):,} (istasyon {oo.istasyon.nunique()}, istasyon-olay {oo.olay_id.nunique():,})\n"]
g5 = "### Yagis sonrasi gun bazinda asim orani ve istasyon ici fark (tum olaylar)\n\n" + sat[0] + "\n" + md(ana)
kat = {}
for kol, ad_k in [("miktar", "Yagis miktari"), ("ilk_yagis", "Sezonun ilk yagisi"), ("onceki", "Olay oncesi son olcum"),
                  ("istasyon_tipi", "Istasyon tipi")]:
    parts = []
    for v, d in oo.groupby(kol, observed=True):
        e = egri(d); e.insert(0, kol, v); parts.append(e)
    kat[kol] = pd.concat(parts)
    if kol != "onceki":
        g5 += f"\n### {ad_k} katmanlari\n\n" + md(kat[kol][[kol, "gun", "n_olcum", "ham_oran", "kuru_ref", "fark", "fark_ga_alt", "fark_ga_ust", "oran"]])
# ilce: gun gruplari
oo["gun_grubu"] = pd.cut(oo.gun, [-1, 1, 3, 6, 10], labels=["0-1", "2-3", "4-6", "7-10"])
il = oo.groupby(["ilce", "gun_grubu"], observed=True).agg(n=("fark", "size"), fark=("fark", "mean")).reset_index()
ilp = il.pivot(index="ilce", columns="gun_grubu", values="fark")
ilp.columns = [f"fark_gun_{c}" for c in ilp.columns]
iln = oo.groupby("ilce").agg(istasyon=("istasyon", "nunique"), n_olcum=("fark", "size"))
ilp = iln.join(ilp).reset_index().sort_values("n_olcum", ascending=False)
g5 += "\n### Ilceye gore istasyon ici fark (olcum agirlikli ortalama)\n\n" + md(ilp)
yaz_md("g5.md", g5)
parquet_yaz(pd.concat([ana.assign(katman="tum")] + [k.rename(columns={c: "deger"}).assign(katman=c)
                                                     for c, k in kat.items()]), "egri_ozet.parquet", "katman, deger, gun")


def ciz(ad_dosya, tablo, kol, sira, baslik):
    fig, ax = plt.subplots(figsize=(7, 4))
    for i, v in enumerate(sira):
        d = tablo[tablo[kol] == v] if kol else tablo
        cizgi(ax, d.gun.values, d.fark.values, i, f"{v} (n={int(d.n_olcum.sum()):,})", d.fark_ga_alt.values, d.fark_ga_ust.values,
              son_etiket=False)
    ax.axhline(0, color=YAZI2, lw=1)
    ax.axvline(3, color=YAZI2, lw=1, ls=":")
    ax.text(3.05, ax.get_ylim()[1] * 0.95, "72 saat", color=YAZI2, fontsize=8, va="top")
    ax.set_xlabel("olay bitisinden sonraki gun"); ax.set_ylabel("asim orani - kendi kuru referansi")
    ax.set_xticks(range(11)); ax.set_xlim(-0.3, 10.3); ax.set_title(baslik)
    ax.legend(loc="upper right", fontsize=8)
    fig.savefig(P("sekiller", ad_dosya), bbox_inches="tight"); plt.close(fig)


fig, (a1, a2) = plt.subplots(1, 2, figsize=(10, 3.8))
cizgi(a1, ana.gun.values, ana.ham_oran.values, 0, "yagis sonrasi olcumler", son_etiket=False)
cizgi(a1, ana.gun.values, ana.kuru_ref.values, 1, "ayni istasyon-mevsim kuru referansi", son_etiket=False)
a1.legend(fontsize=8)
a1.set_title("Ham asim orani ve ayni olcumlerin kuru referansi"); a1.set_xlabel("gun"); a1.set_ylabel("asim orani")
a1.set_xlim(-0.3, 10.3); a1.set_ylim(0, None); a1.set_xticks(range(11))
cizgi(a2, ana.gun.values, ana.fark.values, 0, "fark", ana.fark_ga_alt.values, ana.fark_ga_ust.values, son_etiket=False)
a2.plot(ana.gun, ana.ist_medyan_fark, color=RENK[2], marker="^", label=f"istasyon medyani (gunde >= {MIN_IST_GUN} olcum)")
a2.axhline(0, color=YAZI2, lw=1); a2.axvline(3, color=YAZI2, lw=1, ls=":")
a2.set_title("Istasyon ici fark (%95 GA, istasyon bootstrap)"); a2.set_xlabel("gun"); a2.set_xticks(range(11))
a2.legend(fontsize=8)
fig.savefig(P("sekiller", "g5_gun_egrisi.png"), bbox_inches="tight"); plt.close(fig)
ciz("g5_yagis_miktari.png", kat["miktar"], "miktar", ["2,5-10 mm", "10-25 mm", ">25 mm"], "Yagis miktarina gore istasyon ici fark")
ciz("g5_ilk_yagis.png", kat["ilk_yagis"], "ilk_yagis", ["sezonun ilk yagisi (>=60 kuru gun)", "diger yagislar"], "Sezonun ilk yagisi ve digerleri")
ciz("g6_onceki_olcum.png", kat["onceki"], "onceki", ["onceki olcum asim", "onceki olcum asim degil", "olay oncesi 30 gunde olcum yok"],
    "Olay oncesi son olcume gore istasyon ici fark")

# ======================================================== GOREV 6: orneklem yanliligi
g6 = "### Olay oncesi son olcume gore egri\n\n" + md(kat["onceki"][["onceki", "gun", "n_olcum", "ham_oran", "kuru_ref", "fark", "fark_ga_alt", "fark_ga_ust"]])
# takip ornegi davranisi: kuru gunlerde, asimdan sonra bir sonraki olcume kadar gecen gun
s = gy.sort_values(["istasyon", "tarih"]).copy()
s["sonraki_gun"] = (pd.to_datetime(s.groupby("istasyon").tarih.shift(-1)) - pd.to_datetime(s.tarih)).dt.days
s["onceki_gun"] = (pd.to_datetime(s.tarih) - pd.to_datetime(s.groupby("istasyon").tarih.shift(1))).dt.days
s["onceki_asim"] = s.groupby("istasyon").asim.shift(1)
k = s[s.asim.notna() & s.sonraki_gun.notna()]
tk = k.assign(durum=np.where(k.asim >= 0.5, "asim", "asim degil"), kos=np.where(k.kuru, "kuru", np.where(k.kuru_bilinmiyor, "bilinmiyor", "yagisli"))) \
    .groupby(["kos", "durum"]).agg(n=("sonraki_gun", "size"), sonraki_olcum_1_3_gun=("sonraki_gun", lambda x: (x <= 3).mean()),
                                   sonraki_olcum_medyan_gun=("sonraki_gun", "median")).reset_index()
g6 += "\n### Asimdan sonra takip ornegi izi: bir sonraki olcume kadar gecen sure\n\n" + md(tk)
# olay sonrasi 0-3. gun olcumlerinin ne kadari 'onceki olcum 1-3 gun once ve asim' durumunda?
oo2 = oo.merge(s[["istasyon", "tarih", "onceki_gun", "onceki_asim"]], on=["istasyon", "tarih"], how="left")
oo2["takip_suphe"] = (oo2.onceki_gun <= 3) & (oo2.onceki_asim >= 0.5)
ts = oo2.groupby("gun").agg(n=("asim", "size"), takip_suphesi_pay=("takip_suphe", "mean"),
                            yorum_takip=("yorum_takip", "sum")).reset_index()
e_ts = egri(oo2[~oo2.takip_suphe], boot=False)[["gun", "n_olcum", "ham_oran", "fark"]].rename(
    columns={"n_olcum": "n_supheli_haric", "ham_oran": "ham_oran_supheli_haric", "fark": "fark_supheli_haric"})
ts = ts.merge(e_ts, on="gun").merge(ana[["gun", "fark"]], on="gun")
g6 += ("\n### Olay sonrasi olcumlerde takip ornegi suphesi (onceki olcum <= 3 gun once ve asim)\n\n" + md(ts))
# kis olculen vs yalniz yaz olculen istasyonlar
temiz = q(f"""SELECT istasyon, ANY_VALUE(ilce) ilce, ANY_VALUE(ab411) ab411, ANY_VALUE(su_tipi) su_tipi,
        COUNT(*) n, AVG((month(tarih) NOT BETWEEN {YAZ_AYLARI[0]} AND {YAZ_AYLARI[1]})::INT) kis_payi
        FROM '{P('veri', 'ent_temiz.parquet')}' GROUP BY 1 ORDER BY 1""")
temiz["grup"] = pd.cut(temiz.kis_payi, [-0.01, 0.05, 0.2, 1], labels=["yalniz yaz (<%5 kis)", "az kis (%5-20)", "kis olculen (>=%20)"])
temiz = temiz[temiz.istasyon.isin(gy.istasyon.unique())]
ry = ref[(ref.mevsim == "yaz") & (ref.n_kuru >= MIN_KURU)][["istasyon", "p0"]].rename(columns={"p0": "yaz_kuru_p0"})
ya = gy[gy.mevsim == "yaz"].groupby("istasyon").asim.mean().rename("yaz_asim").reset_index()
t6 = temiz.merge(ry, on="istasyon", how="left").merge(ya, on="istasyon", how="left")
gr = t6.groupby("grup", observed=True).agg(istasyon=("istasyon", "size"), medyan_olcum=("n", "median"),
                                           ab411_evet=("ab411", lambda x: (x.str.lower() == "yes").mean()),
                                           yaz_kuru_p0_medyan=("yaz_kuru_p0", "median"), yaz_asim_medyan=("yaz_asim", "median"),
                                           yaz_kuru_p0_n=("yaz_kuru_p0", "count")).reset_index()
from scipy.stats import mannwhitneyu  # noqa: E402
a_ = t6[t6.grup == "yalniz yaz (<%5 kis)"].yaz_kuru_p0.dropna(); b_ = t6[t6.grup == "kis olculen (>=%20)"].yaz_kuru_p0.dropna()
mw = mannwhitneyu(a_, b_) if len(a_) and len(b_) else None
ilc = pd.crosstab(t6.ilce, t6.grup)
su = pd.crosstab(t6.su_tipi.fillna("(bos)"), t6.grup)
g6 += ("\n### Kis olculen ve yalniz yaz olculen istasyonlar (yagisla eslesen istasyonlar)\n\n" + md(gr) +
       (f"\nYaz kuru hava p0, yalniz yaz vs kis olculen: Mann-Whitney U={mw.statistic:.0f}, p={mw.pvalue:.3g} "
        f"(n={len(a_)} / {len(b_)})\n" if mw else "") +
       "\n#### Ilce dagilimi\n\n" + tablo_md(ilc.reset_index()) +
       "\n\n#### Su kutlesi tipi\n\n" + tablo_md(su.reset_index()) + "\n")
yaz_md("g6.md", g6)
parquet_yaz(t6.astype({"grup": str}), "istasyon_mevsim_grubu.parquet", "istasyon")
print(open(os.path.join(OUT, "g4.md"), encoding="utf-8").read()[:3000])
print(md(ana))
