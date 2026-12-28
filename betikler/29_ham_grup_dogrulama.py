"""Adim 29 (Asama 4c, Gorev 2): Grup sonuclarinin ham veriyle dogrulanmasi.
Okur : veri/model_veri.parquet (21), veri/tahmin_lojistik.parquet (23), veri/tahmin_egim.parquet (26),
       veri/toparlanma_olasilik.parquet (27)
Yazar: veri/grup_toparlanma.parquet (grup toparlanma gunleri, butun veri ve bootstrap; 30 okur),
       cikti/asama4/g4c_ham_fark.csv, cikti/asama4/g4c_dogrulama.md, sekiller/g24_ham_model.png
Kullanim: python betikler/29_ham_grup_dogrulama.py   (once 26 ve 27)

Grup: istasyon tipi x yagis miktari sinifi x sezonun ilk yagisi mi. Yalniz Kasim-Mart satirlari kullanilir,
cunku toparlanma senaryolari (25-28) kis icin kuruldu.
  Ham fazla risk   : gun k'daki asim orani - ayni tipin kis kuru gun asim orani. Model kullanilmaz.
  Model fazla riski: ayni satirlarda sezon disarida tahminlerin ortalamasi - ayni tipin kuru satirlarindaki
                     tahmin ortalamasi. Boylece ham deger ile modeller ayni satirlarda karsilastirilir.
Guven araligi: istasyonlar tip icinde yerine koyarak yeniden orneklenir (istasyon kumeli bootstrap). Modellerin
araligi yalniz istasyon orneklemini kapsar, modelin yeniden kurulmasini kapsamaz.
Toparlanma gunu: grup egrisinin esigin altina ilk indigi gun (ortak.toparlanma_gunu); 11 = 10 gunde donmedi.
Sinanabilir grup: 0-10. gunlerin her birinde en az MIN_KATMAN_ISTASYON istasyonun olcumu var. Digerlerinde ham
egri birkac olcume dayandigi icin modeller ham veriyle sinanmaz.
"""
import numpy as np
import pandas as pd

from ayarlar import BOOT_GRUP, DELTA, KURAL_GUN, MIN_KATMAN_ISTASYON, MIN_KURU, SENARYOLAR, TOHUM_GRUP
from grafik import RENK, YAZI2, plt
from ortak import (GRUP_TIPLERI, GUN_SAYISI, MIKTAR_ADLARI, esik_listesi, metin_yaz, miktar_sinifi,
                   oran_toparlanma_gunu, parquet_yaz, sorgu, tablo_md, toparlanma_gunu, yol)

KAYNAKLAR = {"ham": "asim", "Asama 4": "asama4", "istasyon x yagis": "egim"}  # gorunen ad: veri sutunu
MODELLER = ["Asama 4", "istasyon x yagis"]
ILK_ADLARI = ["diger", "ilk yagis"]  # ilk_yagis = 0 ve 1
GEC_GUN = KURAL_GUN + 1              # 72 saat sonrasi: 4-10. gun


def veriyi_oku():
    """Kis satirlari, iki modelin sezon disarida tahminleriyle birlikte; miktar sinifi eklenmis."""
    model_dosyasi = yol("veri", "model_veri.parquet")
    satirlar = sorgu(f"""
        SELECT m.istasyon, m.tarih, m.olay_sonrasi, m.olay_id, m.gun, m.toplam_mm, m.ilk_yagis, m.tip, m.asim,
               l.lojistik AS asama4, e.lojistik_egim AS egim
        FROM '{model_dosyasi}' m
        JOIN '{yol('veri', 'tahmin_lojistik.parquet')}' l USING (istasyon, tarih)
        JOIN '{yol('veri', 'tahmin_egim.parquet')}' e USING (istasyon, tarih)
        WHERE m.mevsim = 'kis'
        ORDER BY m.istasyon, m.tarih""")
    kis_satiri = sorgu(f"SELECT COUNT(*) AS n FROM '{model_dosyasi}' WHERE mevsim = 'kis'")["n"].iloc[0]
    # Her satirin iki tahmini de olmali; birlestirme satir kaybederse karsilastirma ayni satirlarda olmaz.
    assert len(satirlar) == kis_satiri, "tahmin dosyalari model verisiyle birebir eslesmiyor"
    satirlar = satirlar[satirlar["tip"].isin(GRUP_TIPLERI)].copy()
    satirlar["miktar"] = miktar_sinifi(satirlar["toplam_mm"])
    return satirlar


def istasyon_toplamlari(satirlar):
    """Bir tipin istasyon basina toplamlari: yagis sonrasi (istasyon, miktar, ilk, gun), kuru (istasyon).

    Bootstrap istasyonlari yeniden orneklendigi icin her sey istasyon basina toplam olarak tutulur; bir
    yeniden orneklemin orani, agirlikli toplamlarin oranidir."""
    istasyonlar = np.sort(satirlar["istasyon"].unique())
    sira = np.searchsorted(istasyonlar, satirlar["istasyon"].to_numpy())
    # Ilk yagis bilgisi bos olan olaylar (oncesindeki kuru gun sayisi bilinmiyor) iki gruba da konmaz.
    yagisli = ((satirlar["olay_sonrasi"] == 1) & satirlar["ilk_yagis"].notna()).to_numpy()
    kuru = (satirlar["olay_sonrasi"] == 0).to_numpy()
    konum = (sira[yagisli],
             satirlar["miktar"].cat.codes.to_numpy()[yagisli],
             satirlar["ilk_yagis"].to_numpy()[yagisli].astype(int),
             satirlar["gun"].to_numpy()[yagisli].astype(int))
    assert konum[1].min() >= 0, "miktar sinifi bos olan yagis sonrasi satiri var"
    boyut = (len(istasyonlar), len(MIKTAR_ADLARI), len(ILK_ADLARI), GUN_SAYISI)

    toplamlar = {"istasyon": istasyonlar, "sayi": np.zeros(boyut),
                 "kuru_sayi": np.bincount(sira[kuru], minlength=len(istasyonlar)).astype(float),
                 "yagis": {}, "kuru": {}}
    np.add.at(toplamlar["sayi"], konum, 1)
    for ad, sutun in KAYNAKLAR.items():
        deger = satirlar[sutun].to_numpy(dtype=float)
        yagis_toplami = np.zeros(boyut)
        np.add.at(yagis_toplami, konum, deger[yagisli])
        toplamlar["yagis"][ad] = yagis_toplami
        toplamlar["kuru"][ad] = np.bincount(sira[kuru], weights=deger[kuru], minlength=len(istasyonlar))
    return toplamlar


def bootstrap_agirliklari(istasyon_sayisi, rastgele):
    """Satir 0 butun veri (her istasyon bir kez); sonraki BOOT_GRUP satir, istasyonlarin kac kez cekildigi."""
    agirlik = np.zeros((BOOT_GRUP + 1, istasyon_sayisi))
    agirlik[0] = 1
    secimler = rastgele.integers(0, istasyon_sayisi, size=(BOOT_GRUP, istasyon_sayisi))
    for tekrar in range(BOOT_GRUP):
        agirlik[tekrar + 1] = np.bincount(secimler[tekrar], minlength=istasyon_sayisi)
    return agirlik


def grup_oranlari(toplamlar, agirlik):
    """Her kaynak icin yagis sonrasi oran (tekrar, miktar, ilk, gun) ve kuru oran (tekrar,)."""
    sayi = np.tensordot(agirlik, toplamlar["sayi"], axes=1)
    kuru_sayi = agirlik @ toplamlar["kuru_sayi"]
    oranlar = {}
    for ad in KAYNAKLAR:
        # Bir yeniden ornekleme bir hucreye hic satir dusurmezse oran bos (NaN) kalir; sayisi ekrana yazilir.
        with np.errstate(invalid="ignore", divide="ignore"):
            yagisli = np.tensordot(agirlik, toplamlar["yagis"][ad], axes=1) / sayi
        kuru = (agirlik @ toplamlar["kuru"][ad]) / kuru_sayi
        oranlar[ad] = (yagisli, kuru)
    return oranlar, sayi


def toparlanma_gunleri(yagisli, kuru):
    """Her esik icin grup egrisinin toparlanma gunu: {esik adi: (miktar, ilk, tekrar)}."""
    # Tekrar eksenini sondan bir onceye almak, kuru oranin (tekrar,) ortak fonksiyonlarla yayilmasini saglar.
    egri = np.moveaxis(yagisli, 0, 2)
    gunler = {}
    for esik_adi, olcu, esik in esik_listesi():
        if olcu == "mutlak":
            gunler[esik_adi] = toparlanma_gunu(egri - kuru[:, None], esik)
        else:
            gunler[esik_adi] = oran_toparlanma_gunu(egri, kuru, esik)
    return gunler


def uzun_tablo(gunler, kaynak, tip):
    """Toparlanma gunlerini kaynak, tip, miktar, ilk, esik, tekrar satirlarina acar."""
    parcalar = []
    for esik_adi, dizi in gunler.items():
        miktar_sirasi, ilk_sirasi, tekrar = np.indices(dizi.shape)
        parcalar.append(pd.DataFrame({
            "kaynak": kaynak, "tip": tip,
            "miktar": np.array(MIKTAR_ADLARI)[miktar_sirasi.ravel()],
            "ilk": np.array(ILK_ADLARI)[ilk_sirasi.ravel()],
            "esik": esik_adi, "tekrar": tekrar.ravel(), "toparlanma_gunu": dizi.ravel()}))
    return pd.concat(parcalar, ignore_index=True)


def egri_tablosu(oranlar, sayi, toplamlar, tip):
    """Gun bazinda fazla risk: butun veri degeri ve %95 bootstrap araligi, her kaynak icin."""
    istasyon_sayisi = (toplamlar["sayi"] > 0).sum(axis=0)
    parcalar = []
    for ad, (yagisli, kuru) in oranlar.items():
        fark = yagisli - kuru[:, None, None, None]
        alt, ust = np.nanpercentile(fark[1:], [2.5, 97.5], axis=0)
        miktar_sirasi, ilk_sirasi, gun = np.indices(fark.shape[1:])
        parcalar.append(pd.DataFrame({
            "kaynak": ad, "tip": tip,
            "miktar": np.array(MIKTAR_ADLARI)[miktar_sirasi.ravel()],
            "ilk": np.array(ILK_ADLARI)[ilk_sirasi.ravel()],
            "gun": gun.ravel(), "olcum": sayi[0].ravel().astype(int), "istasyon": istasyon_sayisi.ravel(),
            "oran": yagisli[0].ravel(), "kuru_oran": kuru[0], "fazla_risk": fark[0].ravel(),
            "ga_alt": alt.ravel(), "ga_ust": ust.ravel()}))
    return pd.concat(parcalar, ignore_index=True)


def tip_hesabi(satirlar, tip, rastgele):
    """Bir tip icin bootstrap'li grup egrileri ve toparlanma gunleri."""
    toplamlar = istasyon_toplamlari(satirlar[satirlar["tip"] == tip])
    agirlik = bootstrap_agirliklari(len(toplamlar["istasyon"]), rastgele)
    oranlar, sayi = grup_oranlari(toplamlar, agirlik)
    bos_hucre = int(np.isnan(oranlar["ham"][0][1:]).sum())
    print(f"   {tip}: {len(toplamlar['istasyon'])} istasyon, satirsiz kalan bootstrap hucresi {bos_hucre}")
    gunler = pd.concat([uzun_tablo(toparlanma_gunleri(*oranlar[ad]), ad, tip) for ad in KAYNAKLAR],
                       ignore_index=True)
    return egri_tablosu(oranlar, sayi, toplamlar, tip), gunler


def eslesmeli_ham_fark(satirlar):
    """Bilesim sinamasi: her olcumden kendi istasyonunun kis kuru oranini cikarir, grup ortalamasini alir.

    Tipin ortak kuru orani, yagistan sonra daha cok olculen istasyonlar kirliyse fazla riski sisirebilir.
    Yalniz en az MIN_KURU kuru gunu olan istasyonlar kullanilir."""
    kuru = satirlar[satirlar["olay_sonrasi"] == 0]
    kuru_ozet = kuru.groupby("istasyon")["asim"].agg(["mean", "size"])
    kuru_oran = kuru_ozet.loc[kuru_ozet["size"] >= MIN_KURU, "mean"]
    yagisli = satirlar[(satirlar["olay_sonrasi"] == 1) & satirlar["ilk_yagis"].notna()].copy()
    yagisli["istasyon_kuru"] = yagisli["istasyon"].map(kuru_oran)
    yagisli = yagisli[yagisli["istasyon_kuru"].notna()]
    yagisli["fark"] = yagisli["asim"] - yagisli["istasyon_kuru"]
    yagisli["ilk"] = np.array(ILK_ADLARI)[yagisli["ilk_yagis"].astype(int)]
    yagisli["miktar"] = yagisli["miktar"].astype(str)
    ozet = yagisli.groupby(["tip", "miktar", "ilk", "gun"])["fark"].mean()
    egri = ozet.unstack("gun").reindex(columns=range(GUN_SAYISI))
    gunler = toparlanma_gunu(egri.to_numpy(), DELTA)
    return pd.Series(gunler, index=egri.index, name="ham (istasyon eslesmeli)")


def sinanabilir_gruplar(egriler):
    """Her gunde en az MIN_KATMAN_ISTASYON istasyonu olan gruplar (True) ve olmayanlar (False)."""
    ham = egriler[egriler["kaynak"] == "ham"]
    en_az_istasyon = ham.groupby(["tip", "miktar", "ilk"])["istasyon"].min()
    return en_az_istasyon >= MIN_KATMAN_ISTASYON


def nokta_ve_aralik(gunler):
    """Her grup ve esik icin butun veri toparlanma gunu, %95 araligi ve 72 saati asan tekrar payi."""
    anahtar = ["kaynak", "tip", "miktar", "ilk", "esik"]
    butun = gunler[gunler["tekrar"] == 0].set_index(anahtar)["toparlanma_gunu"].rename("gun")
    tekrarlar = gunler[gunler["tekrar"] > 0].copy()
    tekrarlar["sonra"] = tekrarlar["toparlanma_gunu"] > KURAL_GUN
    gruplu = tekrarlar.groupby(anahtar)
    ozet = pd.DataFrame({
        "gun": butun,
        "alt": gruplu["toparlanma_gunu"].quantile(0.025, interpolation="lower"),
        "ust": gruplu["toparlanma_gunu"].quantile(0.975, interpolation="higher"),
        "sonra_payi": gruplu["sonra"].mean()})
    return ozet.reset_index()


def gun_metni(satir):
    """'4 [3-6]' bicimi; 11 'donmedi' olarak yazilir."""
    def yaz(gun):
        return "donmedi" if gun >= GUN_SAYISI else str(int(gun))
    return f"{yaz(satir['gun'])} [{yaz(satir['alt'])}-{yaz(satir['ust'])}]"


def toparlanma_karsilastirmasi(ozet, eslesmeli, sinanabilir):
    """Ana esikte (fark < DELTA) her grup icin ham, eslesmeli ham ve iki modelin toparlanma gunu."""
    ana = ozet[ozet["esik"] == f"fark < {DELTA:g}"].copy()
    ana["metin"] = ana.apply(gun_metni, axis=1)
    tablo = ana.pivot_table(index=["tip", "miktar", "ilk"], columns="kaynak", values="metin", aggfunc="first")
    tablo = tablo[list(KAYNAKLAR)]
    tablo["ham (istasyon eslesmeli)"] = eslesmeli.reindex(tablo.index).map(
        lambda gun: "donmedi" if gun >= GUN_SAYISI else str(int(gun)))
    # Sinanamayan grupta ham deger birkac olcume dayanir; sayi olarak yazilirsa sonuc gibi okunur.
    yetersiz = ~sinanabilir.reindex(tablo.index)
    tablo.loc[yetersiz, ["ham", "ham (istasyon eslesmeli)"]] = "sinanamaz"
    return siralanmis(tablo.reset_index())


def siralanmis(tablo):
    """Tip, miktar ve ilk yagis sutunlarini dogal sirasina (kucuk yagistan buyuge) gore dizer."""
    sirali = tablo.copy()
    sirali["miktar"] = pd.Categorical(sirali["miktar"], MIKTAR_ADLARI)
    sirali["ilk"] = pd.Categorical(sirali["ilk"], ILK_ADLARI)
    sirali = sirali.sort_values(["tip", "miktar", "ilk"])
    return sirali.astype({"miktar": str, "ilk": str})


def yakinlik_tablosu(egriler, sinanabilir):
    """Her grup ve model icin, modelin fazla riskinin ham fazla riskten ortalama mutlak uzakligi.

    Gunler olcum sayisiyla agirliklanir; 'aralikta' modelin ham %95 araligina dustugu gun sayisidir."""
    ham = egriler[egriler["kaynak"] == "ham"].set_index(["tip", "miktar", "ilk", "gun"])
    gecerli = sinanabilir.reindex(ham.index.droplevel("gun")).to_numpy()
    ham = ham[gecerli]
    satirlar = []
    for model in MODELLER:
        tahmin = egriler[egriler["kaynak"] == model].set_index(["tip", "miktar", "ilk", "gun"])
        birlesik = ham[["olcum", "fazla_risk", "ga_alt", "ga_ust"]].join(tahmin["fazla_risk"].rename("model"))
        birlesik["uzaklik"] = (birlesik["model"] - birlesik["fazla_risk"]).abs()
        birlesik["aralikta"] = birlesik["model"].between(birlesik["ga_alt"], birlesik["ga_ust"])
        birlesik = birlesik.reset_index()
        for anahtar, grup in birlesik.groupby(["tip", "miktar", "ilk"], observed=True):
            gec = grup[grup["gun"] >= GEC_GUN]
            satirlar.append(dict(zip(["tip", "miktar", "ilk"], anahtar), model=model,
                                 uzaklik_0_10=np.average(grup["uzaklik"], weights=grup["olcum"]),
                                 uzaklik_4_10=np.average(gec["uzaklik"], weights=gec["olcum"]),
                                 aralikta_gun=int(grup["aralikta"].sum())))
    return pd.DataFrame(satirlar)


def yakinlik_ozeti(yakinlik):
    """Iki modelin yan yana uzakligi ve hangisinin ham veriye daha yakin oldugu."""
    genis = yakinlik.pivot_table(index=["tip", "miktar", "ilk"], columns="model",
                                 values=["uzaklik_0_10", "uzaklik_4_10", "aralikta_gun"])
    genis.columns = [f"{olcu}: {model}" for olcu, model in genis.columns]
    for model in MODELLER:
        genis[f"aralikta_gun: {model}"] = genis[f"aralikta_gun: {model}"].astype(int)
    genis = genis.reset_index()
    genis["daha yakin (0-10)"] = np.where(
        genis[f"uzaklik_0_10: {MODELLER[0]}"] < genis[f"uzaklik_0_10: {MODELLER[1]}"], MODELLER[0], MODELLER[1])
    return siralanmis(genis)


def genel_yakinlik(yakinlik, egriler, yakinlik_genis):
    """Butun gruplarin olcum sayisiyla agirlikli ortalama uzakligi ve daha yakin oldugu grup sayisi."""
    olcum = egriler[(egriler["kaynak"] == "ham")].groupby(["tip", "miktar", "ilk"], observed=True)["olcum"].sum()
    birlesik = yakinlik.join(olcum.rename("olcum"), on=["tip", "miktar", "ilk"])
    satirlar = []
    for model, grup in birlesik.groupby("model"):
        satirlar.append({"model": model,
                         "uzaklik_0_10": np.average(grup["uzaklik_0_10"], weights=grup["olcum"]),
                         "uzaklik_4_10": np.average(grup["uzaklik_4_10"], weights=grup["olcum"]),
                         "aralikta_gun": int(grup["aralikta_gun"].sum()),
                         "toplam_gun": len(grup) * GUN_SAYISI,
                         "daha_yakin_grup": int((yakinlik_genis["daha yakin (0-10)"] == model).sum())})
    return pd.DataFrame(satirlar)


def senaryo_medyanlari():
    """27'nin senaryo olasiliklarindan, istasyonlar uzerinden medyan toparlanma gunu (fark < DELTA)."""
    olasilik = sorgu(f"SELECT * FROM '{yol('veri', 'toparlanma_olasilik.parquet')}'")
    olasilik = olasilik[olasilik["tip"].isin(GRUP_TIPLERI)]
    gun_sutunlari = [f"p_gun{gun}" for gun in range(GUN_SAYISI)]
    fark = olasilik[gun_sutunlari].to_numpy() - olasilik["p_kuru"].to_numpy()[:, None]
    olasilik = olasilik.assign(gun=toparlanma_gunu(fark, DELTA))
    tablo = olasilik.groupby(["tip", "senaryo", "model"])["gun"].median().unstack("model").reset_index()
    tablo["senaryo"] = pd.Categorical(tablo["senaryo"], [ad for ad, _, _ in SENARYOLAR])
    return tablo.sort_values(["tip", "senaryo"]).astype({"senaryo": str})


def olay_buyuklukleri(satirlar):
    """Her tip ve miktar sinifinda olay sayisi ve olay toplam yagisinin medyani (senaryolarla kiyas icin)."""
    olaylar = satirlar[(satirlar["olay_sonrasi"] == 1) & satirlar["ilk_yagis"].notna()].drop_duplicates("olay_id")
    olaylar = olaylar.assign(ilk=np.array(ILK_ADLARI)[olaylar["ilk_yagis"].astype(int)],
                             miktar=olaylar["miktar"].astype(str))
    ozet = olaylar.groupby(["tip", "miktar", "ilk"]).agg(istasyon_olay=("olay_id", "size"),
                                                          medyan_mm=("toplam_mm", "median"))
    return siralanmis(ozet.reset_index())


def gun_tablosu(egriler, tip, miktar):
    """Bir tip ve miktar icin gun gun ham fazla risk (%95 aralik) ve iki modelin tahmini."""
    secili = egriler[(egriler["tip"] == tip) & (egriler["miktar"] == miktar)]
    ham = secili[secili["kaynak"] == "ham"].set_index(["ilk", "gun"])
    tablo = ham[["olcum", "istasyon", "fazla_risk", "ga_alt", "ga_ust"]].rename(columns={"fazla_risk": "ham"})
    for model in MODELLER:
        tablo[model] = secili[secili["kaynak"] == model].set_index(["ilk", "gun"])["fazla_risk"]
    return tablo.reset_index()


def sekil_ciz(egriler):
    """>=25 mm: ham fazla risk (%95 aralikla) ve iki modelin tahmini; satir ilk yagis, sutun tip."""
    miktar = MIKTAR_ADLARI[-1]
    fig, eksenler = plt.subplots(len(ILK_ADLARI), len(GRUP_TIPLERI), figsize=(11, 6.4), sharex=True, sharey=True)
    for satir, ilk in enumerate(ILK_ADLARI):
        for sutun, tip in enumerate(GRUP_TIPLERI):
            eksen = eksenler[satir, sutun]
            secili = egriler[(egriler["tip"] == tip) & (egriler["miktar"] == miktar) & (egriler["ilk"] == ilk)]
            ham = secili[secili["kaynak"] == "ham"]
            eksen.fill_between(ham["gun"], ham["ga_alt"], ham["ga_ust"], color=RENK[0], alpha=0.2, lw=0)
            eksen.plot(ham["gun"], ham["fazla_risk"], color=RENK[0], marker="o", ms=3, label="ham (%95 aralik)")
            for sira, model in enumerate(MODELLER):
                tahmin = secili[secili["kaynak"] == model]
                eksen.plot(tahmin["gun"], tahmin["fazla_risk"], color=RENK[sira + 1], lw=1.6, label=model)
            eksen.axhline(DELTA, color=YAZI2, lw=1, ls=":")
            eksen.axvline(KURAL_GUN, color=YAZI2, lw=1, ls="--")
            eksen.set_title(f"{tip}, {ilk}", fontsize=10)
            if satir == len(ILK_ADLARI) - 1:
                eksen.set_xlabel("yagistan sonraki gun")
        eksenler[satir, 0].set_ylabel("fazla risk")
    eksenler[0, 0].legend(fontsize=8)
    fig.suptitle(f"{miktar} sonrasi, kis: ham fazla risk ve modeller (noktali: DELTA, kesikli: 72 saat)",
                 fontsize=11)
    fig.savefig(yol("sekiller", "g24_ham_model.png"), bbox_inches="tight")
    plt.close(fig)


def main():
    print("1/5 Veri okunuyor...")
    satirlar = veriyi_oku()
    yagisli = satirlar[satirlar["olay_sonrasi"] == 1]
    print(f"   kis satiri {len(satirlar)}, yagis sonrasi {len(yagisli)}, "
          f"ilk yagis bilgisi bos {int(yagisli['ilk_yagis'].isna().sum())}")

    print(f"2/5 Istasyon kumeli bootstrap ({BOOT_GRUP} tekrar)...")
    rastgele = np.random.default_rng(TOHUM_GRUP)
    egri_parcalari, gun_parcalari = [], []
    for tip in GRUP_TIPLERI:
        egri, gunler = tip_hesabi(satirlar, tip, rastgele)
        egri_parcalari.append(egri)
        gun_parcalari.append(gunler)
    egriler = pd.concat(egri_parcalari, ignore_index=True)
    gunler = pd.concat(gun_parcalari, ignore_index=True)
    parquet_yaz(gunler, "grup_toparlanma.parquet", "kaynak, tip, miktar, ilk, esik, tekrar")
    egriler.to_csv(yol("cikti", "asama4", "g4c_ham_fark.csv"), index=False)

    print("3/5 Toparlanma gunleri ve yakinlik...")
    ozet = nokta_ve_aralik(gunler)
    eslesmeli = eslesmeli_ham_fark(satirlar)
    sinanabilir = sinanabilir_gruplar(egriler)
    print(f"   sinanabilir grup {int(sinanabilir.sum())} / {len(sinanabilir)}")
    karsilastirma = toparlanma_karsilastirmasi(ozet, eslesmeli, sinanabilir)
    yakinlik = yakinlik_tablosu(egriler, sinanabilir)
    yakinlik_genis = yakinlik_ozeti(yakinlik)
    genel = genel_yakinlik(yakinlik, egriler, yakinlik_genis)
    print(tablo_md(genel, 4))

    print("4/5 Senaryo medyanlari ve sekil...")
    medyanlar = senaryo_medyanlari()
    sekil_ciz(egriler)

    print("5/5 Rapor yaziliyor...")
    kuru = egriler[egriler["gun"] == 0].drop_duplicates(["kaynak", "tip"])
    kuru = kuru.pivot_table(index="tip", columns="kaynak", values="kuru_oran")[list(KAYNAKLAR)].reset_index()
    olcum = egriler[egriler["kaynak"] == "ham"].groupby(["tip", "miktar", "ilk"], observed=True).agg(
        olcum=("olcum", "sum"), en_az_gunluk_olcum=("olcum", "min"), en_cok_istasyon=("istasyon", "max"))
    metin = (f"Kis (Kasim-Mart) satirlari. Esik: fazla risk < {DELTA:g}. Gun metni: butun veri degeri "
             f"[%95 bootstrap araligi], {BOOT_GRUP} istasyon kumeli tekrar. 'donmedi' = 10 gunde esigin altina "
             "inmedi.\n\n### Grup buyuklukleri (ham)\n\n" + tablo_md(siralanmis(olcum.reset_index())) +
             "\n### Olay sayisi ve medyan olay buyuklugu\n\n" + tablo_md(olay_buyuklukleri(satirlar), 1) +
             "\n### Kuru gun asim orani, tip basina\n\n" + tablo_md(kuru, 4) +
             "\n### Toparlanma gunu, ham ve modeller\n\n" + tablo_md(karsilastirma) +
             "\n### Modelin ham fazla riske uzakligi (olcum agirlikli ortalama mutlak fark)\n\n" +
             tablo_md(yakinlik_genis, 4) +
             "\n### Sinanabilir gruplarin hepsi\n\n" + tablo_md(genel, 4) +
             "\n### Senaryo medyanlari (27, istasyonlar uzerinden medyan, fark < " + f"{DELTA:g})\n\n" +
             tablo_md(medyanlar, 1))
    for tip in GRUP_TIPLERI:
        metin += (f"\n### {tip}, {MIKTAR_ADLARI[-1]}: gun gun fazla risk\n\n" +
                  tablo_md(gun_tablosu(egriler, tip, MIKTAR_ADLARI[-1]), 3))
    metin_yaz(yol("cikti", "asama4", "g4c_dogrulama.md"), metin)
    print(tablo_md(karsilastirma))


if __name__ == "__main__":
    main()
