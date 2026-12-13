"""Adim 25 (Asama 4, Gorev 4): Istasyon bazinda toparlanma suresi.
Okur : veri/model_veri.parquet (21), veri/tahmin_lojistik.parquet, cikti/asama4/g2_ceza.csv (23),
       cikti/istasyon_tipi_kontrol.csv
Yazar: cikti/asama4/g4_toparlanma.csv (istasyon x senaryo), cikti/asama4/g4_toparlanma.md,
       sekiller/g19_toparlanma.png, sekiller/g20_fazla_risk.png
Kullanim: python betikler/25_toparlanma.py   (once 23)
Senaryo kosullari: Kasim-Mart, TAHMIN_YILI, onceki olcum 7 gun once ve temiz. Onceki kuru gun sayisi, kis
  olaylarinin medyani (ilk yagis senaryosunda ilk yagislarin medyani).
Fazla risk     = P(asim, gun k) - P(asim, kuru gun), ayni istasyon ve ayni diger kosullar
Toparlanma gunu = fazla riskin ilk kez DELTA'nin altina indigi gun; 0-10. gunlerde inmezse 11
P(72 saat yeterli) = kume bootstrap tekrarlarinda toparlanma gunu <= KURAL_GUN cikanlarin orani. Kumeler firtina
  (yagis satirlari) ve ilce x hafta (kuru satirlar); model her tekrarda yeniden kurulur, istasyon cezasi sabittir.
"""
import time

import numpy as np
import pandas as pd
from joblib import Parallel, delayed

from ayarlar import (BOOT_TOPARLANMA, DELTA, DELTA_DUYARLILIK, ISLEM_SAYISI, KESINLIK, KURAL_GUN, MIKTAR_SINIRLARI,
                     MIN_KURU, REFERANS_OLCUM_GUN, SENARYOLAR, TAHMIN_YILI, TOHUM_TOPARLANMA)
from grafik import RENK, YAZI2, cizgi, plt
from ortak import (DONMEDI, GUN_SAYISI, ceza_vektoru, kontrol_listesi_oku, lojistik_kur, lojistik_olasilik,
                   metin_yaz, sorgu, tablo_md, tasarim_matrisi, toparlanma_gunu, yol)

SENARYO_ADLARI = [ad for ad, _, _ in SENARYOLAR]
SINIFLAR = ["72 saatten once", "72 saatte", "72 saatten sonra"]


# ---------------------------------------------------------------- senaryo satirlari
def istasyon_bilgisi(model):
    """Her istasyonun tipi, ilcesi, veri miktari ve koordinat isareti."""
    bilgi = model.groupby("istasyon").agg(tip=("tip", "first"), ilce=("ilce", "first"), satir=("asim", "size"),
                                          yagis_satiri=("olay_sonrasi", "sum")).reset_index()
    liste = kontrol_listesi_oku().rename(columns={"istasyon_id": "istasyon"})
    return bilgi.merge(liste[["istasyon", "ad", "koordinat_supheli"]], on="istasyon", how="left", validate="one_to_one")


def kuru_gun_medyanlari(model):
    """Kis olaylarinda, ilk yagis ve diger yagislar icin onceki kuru gun sayisinin medyani."""
    olaylar = model[(model["olay_sonrasi"] == 1) & (model["mevsim"] == "kis")].drop_duplicates("olay_id")
    return olaylar.groupby("ilk_yagis")["onceki_kuru_gun"].median().to_dict()


def senaryo_satirlari(bilgi, kuru_medyanlari):
    """Satir sirasi: once butun istasyonlarin kuru gunu, sonra senaryo x istasyon x gun."""
    ortak_kosul = bilgi[["istasyon", "tip", "ilce"]].assign(mevsim="kis", onceki_asim=0, onceki_gun=REFERANS_OLCUM_GUN,
                                                            takip_supheli=False, yil=TAHMIN_YILI)
    parcalar = [ortak_kosul.assign(olay_sonrasi=0, gun=np.nan, log_yagis=np.nan, onceki_kuru_gun=np.nan,
                                   ilk_yagis=np.nan)]
    gunler = pd.DataFrame({"gun": range(GUN_SAYISI)})
    for _, yagis_mm, ilk_yagis in SENARYOLAR:
        parcalar.append(ortak_kosul.merge(gunler, how="cross").assign(
            olay_sonrasi=1, log_yagis=np.log(yagis_mm), ilk_yagis=ilk_yagis,
            onceki_kuru_gun=kuru_medyanlari[ilk_yagis]))
    return pd.concat(parcalar, ignore_index=True)


def fazla_riskler(matris, katsayi, istasyon_sayisi):
    """Kuru olasilik (istasyon) ve fazla risk dizisi (senaryo x istasyon x gun)."""
    olasilik = lojistik_olasilik(matris, katsayi)
    kuru = olasilik[:istasyon_sayisi]
    yagisli = olasilik[istasyon_sayisi:].reshape(len(SENARYOLAR), istasyon_sayisi, GUN_SAYISI)
    return kuru, yagisli - kuru[None, :, None]


# ---------------------------------------------------------------- bootstrap
def tekrar_agirliklari(kume_sirasi, yagis_kumesi, tekrar):
    """Kumeleri yerine koyarak ceker; bir satirin agirligi kumesinin kac kez cekildigidir."""
    rastgele = np.random.default_rng([TOHUM_TOPARLANMA, tekrar])
    sayilar = np.zeros(len(yagis_kumesi))
    for tur in (True, False):  # firtinalar ve kuru haftalar ayri cekilir; ikisinin payi sabit kalir
        kumeler = np.where(yagis_kumesi == tur)[0]
        cekilen = rastgele.choice(kumeler, len(kumeler), replace=True)
        sayilar += np.bincount(cekilen, minlength=len(yagis_kumesi))
    return sayilar[kume_sirasi]


def bir_tekrar(tekrar, matris, asim, ceza, katsayi, kume_sirasi, yagis_kumesi, senaryo_matrisi, istasyon_sayisi):
    """Modeli yeniden orneklenmis veriyle kurar, her senaryo ve istasyonun toparlanma gununu dondurur."""
    agirlik = tekrar_agirliklari(kume_sirasi, yagis_kumesi, tekrar)
    yeni_katsayi, _ = lojistik_kur(matris, asim, ceza, agirlik, baslangic=katsayi)
    _, fazla = fazla_riskler(senaryo_matrisi, yeni_katsayi, istasyon_sayisi)
    return toparlanma_gunu(fazla, DELTA)


def bootstrap(model, matris, ceza, katsayi, senaryo_matrisi, istasyon_sayisi):
    """Butun tekrarlarin toparlanma gunleri: tekrar x senaryo x istasyon."""
    kume_sirasi, kumeler = pd.factorize(model["kume"])
    yagis_kumesi = np.array([kume.startswith("firtina_") for kume in kumeler])
    print(f"  kume: {yagis_kumesi.sum():,} firtina, {(~yagis_kumesi).sum():,} ilce-hafta")
    baslangic = time.time()
    gunler = Parallel(n_jobs=ISLEM_SAYISI)(
        delayed(bir_tekrar)(tekrar, matris, model["asim"].to_numpy(), ceza, katsayi, kume_sirasi, yagis_kumesi,
                            senaryo_matrisi, istasyon_sayisi) for tekrar in range(BOOT_TOPARLANMA))
    print(f"  {BOOT_TOPARLANMA} tekrar {(time.time() - baslangic) / 60:.1f} dakika surdu")
    return np.array(gunler)


# ---------------------------------------------------------------- tablolar
def sonuc_tablosu(bilgi, kuru, fazla, boot_gunler):
    """Istasyon x senaryo: olasiliklar, toparlanma gunu, araligi ve 72 saatin yeterli olma olasiligi."""
    parcalar = []
    for sira, ad in enumerate(SENARYO_ADLARI):
        tablo = bilgi.assign(senaryo=ad, p_kuru=kuru)
        for gun in range(GUN_SAYISI):
            tablo[f"p_gun{gun}"] = kuru + fazla[sira, :, gun]
        tablo["toparlanma_gunu"] = toparlanma_gunu(fazla[sira], DELTA)
        tablo["gun_ga_alt"], tablo["gun_ga_ust"] = np.percentile(boot_gunler[:, sira], [2.5, 97.5], axis=0)
        tablo["p_72_yeterli"] = (boot_gunler[:, sira] <= KURAL_GUN).mean(axis=0)
        parcalar.append(tablo)
    sonuc = pd.concat(parcalar, ignore_index=True)
    sonuc["sinif"] = gun_sinifi(sonuc["toparlanma_gunu"])
    sonuc["kesinlik"] = np.select([sonuc["p_72_yeterli"] >= KESINLIK, sonuc["p_72_yeterli"] <= 1 - KESINLIK],
                                  ["guclu: yeterli", "guclu: yetersiz"], "kararsiz")
    return sonuc


def gun_sinifi(gunler):
    """Toparlanma gununu 72 saate gore siniflar."""
    return np.select([gunler < KURAL_GUN, gunler == KURAL_GUN], SINIFLAR[:2], SINIFLAR[2])


def sayim(tablo, satir, sutun, sutun_sirasi):
    """Capraz sayim; senaryolar hep ayni sirada."""
    sayilar = pd.crosstab([tablo[ad] for ad in satir], tablo[sutun])
    sayilar = sayilar.reindex(columns=sutun_sirasi, fill_value=0).reset_index()
    sayilar["senaryo"] = pd.Categorical(sayilar["senaryo"], SENARYO_ADLARI)
    return sayilar.sort_values(["senaryo"] + [ad for ad in satir if ad != "senaryo"]).astype({"senaryo": str})


def ozet_tablosu(sonuc):
    """Senaryo basina sinif sayilari, medyan gun ve 72 saatin yeterliliginin kesinligi."""
    tablo = sayim(sonuc, ["senaryo"], "sinif", SINIFLAR).set_index("senaryo")
    gruplar = sonuc.groupby("senaryo")
    tablo["medyan_gun"] = gruplar["toparlanma_gunu"].median()
    tablo["10_gunde_donmedi"] = gruplar["toparlanma_gunu"].apply(lambda gun: int((gun == DONMEDI).sum()))
    kesinlik = pd.crosstab(sonuc["senaryo"], sonuc["kesinlik"])
    return tablo.join(kesinlik).reset_index()


def delta_tablosu(fazla):
    """DELTA'nin ve "ilk kez" kuralinin siniflara etkisi (nokta tahmini)."""
    satirlar = []
    for delta in sorted(DELTA_DUYARLILIK + [DELTA]):
        for sira, ad in enumerate(SENARYO_ADLARI):
            gunler = toparlanma_gunu(fazla[sira], delta)
            # Kalici donus: fazla riskin bir daha DELTA'yi asmadigi ilk gun.
            yuksek = fazla[sira] >= delta
            kalici = np.where(yuksek.any(axis=1), GUN_SAYISI - np.argmax(yuksek[:, ::-1], axis=1), 0)
            sayilar = pd.Series(gun_sinifi(gunler)).value_counts().reindex(SINIFLAR, fill_value=0)
            satirlar.append(dict(delta=f"{delta:g}", senaryo=ad, **sayilar, medyan_gun=float(np.median(gunler)),
                                 kalici_donus_72_saatten_sonra=int((kalici > KURAL_GUN).sum())))
    return pd.DataFrame(satirlar)


def gun_kalibrasyonu(model):
    """Sezon disarida tahminler, gun ve yagis miktarina gore gerceklesen oranla uyusuyor mu?"""
    tahmin = sorgu(f"SELECT istasyon, tarih, lojistik FROM '{yol('veri', 'tahmin_lojistik.parquet')}'")
    veri = model[model["olay_sonrasi"] == 1].merge(tahmin, on=["istasyon", "tarih"], validate="one_to_one")
    veri["miktar"] = pd.cut(veri["toplam_mm"], MIKTAR_SINIRLARI + [np.inf], right=False,
                            labels=["2,5-10 mm", "10-25 mm", ">=25 mm"])
    ozet = veri.groupby(["gun", "miktar"], observed=True).agg(gerceklesen=("asim", "mean"), tahmin=("lojistik", "mean"))
    genis = ozet.unstack("miktar")
    genis.columns = [f"{miktar}: {olcu}" for olcu, miktar in genis.columns]
    return genis.reset_index().astype({"gun": int})


def ham_olcum_sinamasi(sonuc, model):
    """30 mm senaryosundaki gruplarin ham olcumleri: kisin >= 25 mm sonrasi oran, kendi kuru oranindan farki.

    Model yagmurun etkisini ayni tipte ortak sayar; bu tablo gruplarin farkini modelden bagimsiz gosterir."""
    grup = sonuc[sonuc["senaryo"] == "30 mm"].set_index("istasyon")["kesinlik"]
    kis = model[model["mevsim"] == "kis"].assign(grup=model["istasyon"].map(grup))
    kuru_gunler = kis[kis["kuru"]].groupby("istasyon")["asim"].agg(["mean", "size"])
    yeterli = kuru_gunler[kuru_gunler["size"] >= MIN_KURU]["mean"]
    buyuk_yagis = kis[(kis["olay_sonrasi"] == 1) & (kis["toplam_mm"] >= MIKTAR_SINIRLARI[-1])].copy()
    buyuk_yagis["kuru_oran"] = buyuk_yagis["istasyon"].map(yeterli)
    buyuk_yagis = buyuk_yagis[buyuk_yagis["kuru_oran"].notna()]
    buyuk_yagis["gunler"] = pd.cut(buyuk_yagis["gun"], [-1, 1, 3, 6, 10], labels=["0-1", "2-3", "4-6", "7-10"])
    ozet = buyuk_yagis.groupby(["grup", "gunler"], observed=True).agg(
        istasyon=("istasyon", "nunique"), olcum=("asim", "size"), asim_orani=("asim", "mean"),
        kuru_oran=("kuru_oran", "mean")).reset_index()
    return ozet.assign(fark=ozet["asim_orani"] - ozet["kuru_oran"])


def kuru_seviye_tablosu(sonuc):
    """Siniflarin kuru hava olasiligi: toparlanma gunu ne kadar kuru seviyeden geliyor?"""
    otuz = sonuc[sonuc["senaryo"] == "30 mm"]
    return otuz.groupby("kesinlik")["p_kuru"].describe()[["count", "25%", "50%", "75%"]].reset_index()


def rapor_metni(sonuc, fazla, model, kuru_medyanlari):
    """g4_toparlanma.md icerigi."""
    supheli = sonuc[sonuc["koordinat_supheli"] == 1]
    en_uzun = sonuc[(sonuc["senaryo"] == "30 mm") & (sonuc["kesinlik"] == "guclu: yetersiz")]
    en_uzun = en_uzun.sort_values(["p_72_yeterli", "toparlanma_gunu", "istasyon"], ascending=[True, False, True]).head(25)
    sutunlar = ["istasyon", "ad", "ilce", "tip", "yagis_satiri", "p_kuru", "p_gun3", "toparlanma_gunu", "gun_ga_alt",
                "gun_ga_ust", "p_72_yeterli", "koordinat_supheli"]
    tip_gun = sonuc.groupby(["senaryo", "tip"])["toparlanma_gunu"].median().unstack("tip").reindex(SENARYO_ADLARI)
    gun_orta = sonuc.groupby(["senaryo", "tip"])[["p_kuru"] + [f"p_gun{gun}" for gun in range(GUN_SAYISI)]].median()
    return (f"Istasyon: {sonuc['istasyon'].nunique()}; DELTA = {DELTA}; bootstrap: {BOOT_TOPARLANMA} tekrar\n"
            f"Onceki kuru gun: {kuru_medyanlari[0]:.0f} (ilk yagis senaryosunda {kuru_medyanlari[1]:.0f})\n"
            f"Guclu: tekrarlarin en az %{KESINLIK * 100:.0f}'i ayni sonucu veriyor\n"
            "\n### Senaryo ozeti\n\n" + tablo_md(ozet_tablosu(sonuc), 1) +
            "\n### Istasyon tipine gore sinif sayilari\n\n" + tablo_md(sayim(sonuc, ["senaryo", "tip"], "sinif", SINIFLAR)) +
            "\n### Istasyon tipine gore medyan toparlanma gunu\n\n" + tablo_md(tip_gun.reset_index(), 1) +
            "\n### Medyan istasyonun asim olasiligi\n\n" + tablo_md(gun_orta.reset_index()) +
            "\n### DELTA duyarliligi (nokta tahmini)\n\n" + tablo_md(delta_tablosu(fazla), 1) +
            "\n### Ilceye gore, 30 mm\n\n" +
            tablo_md(sayim(sonuc[sonuc["senaryo"] == "30 mm"], ["senaryo", "ilce"], "kesinlik",
                           ["guclu: yeterli", "kararsiz", "guclu: yetersiz"])) +
            "\n### 72 saatin yetersiz oldugu en kesin 25 istasyon, 30 mm\n\n" + tablo_md(en_uzun[sutunlar]) +
            "\n### koordinat_supheli = 1 olan istasyonlar\n\n" + tablo_md(supheli[["senaryo"] + sutunlar[:-1]]) +
            "\n### 30 mm gruplarinin kuru hava asim olasiligi (model)\n\n" + tablo_md(kuru_seviye_tablosu(sonuc)) +
            f"\n### Sinama: 30 mm gruplarinin ham olcumleri (kis, >= {MIKTAR_SINIRLARI[-1]} mm sonrasi)\n\n" +
            tablo_md(ham_olcum_sinamasi(sonuc, model)) +
            "\n### Sinama: sezon disarida tahmin ve gerceklesen oran\n\n" + tablo_md(gun_kalibrasyonu(model)))


# ---------------------------------------------------------------- sekiller
def sinif_sekli(sonuc):
    """Solda sinif sayilari, sagda 72 saatin yeterli olma olasiliginin dagilimi."""
    fig, (sol, sag) = plt.subplots(1, 2, figsize=(10, 3.8))
    sayilar = sayim(sonuc, ["senaryo"], "sinif", SINIFLAR).set_index("senaryo")
    taban = np.zeros(len(sayilar))
    for sinif, renk in zip(SINIFLAR, [RENK[2], RENK[3], RENK[1]]):
        sol.barh(sayilar.index, sayilar[sinif], left=taban, color=renk, label=sinif, edgecolor="white")
        taban += sayilar[sinif].values
    sol.invert_yaxis()
    sol.set_xlabel("istasyon")
    sol.set_title("Toparlanma gunu, nokta tahmini", pad=24)
    sol.legend(fontsize=8, ncol=3, loc="lower left", bbox_to_anchor=(0, 1))
    for sira, ad in enumerate(SENARYO_ADLARI):
        degerler = np.sort(sonuc.loc[sonuc["senaryo"] == ad, "p_72_yeterli"])
        sag.plot(np.linspace(0, 100, len(degerler)), degerler, color=RENK[sira], label=ad)
    for sinir in (1 - KESINLIK, KESINLIK):
        sag.axhline(sinir, color=YAZI2, lw=1, ls=":")
    sag.set_xlabel("istasyonlarin yuzdesi (siralanmis)")
    sag.set_ylabel("P(72 saat yeterli)")
    sag.set_title("72 saatin yeterli olma olasiligi", pad=24)
    sag.legend(fontsize=8)
    fig.tight_layout()
    fig.savefig(yol("sekiller", "g19_toparlanma.png"), bbox_inches="tight")
    plt.close(fig)


def fazla_risk_sekli(sonuc, fazla):
    """Istasyon tipine gore medyan istasyonun fazla risk egrisi."""
    tipler = sonuc.loc[sonuc["senaryo"] == SENARYO_ADLARI[0], "tip"].to_numpy()
    fig, eksenler = plt.subplots(1, 3, figsize=(11, 3.6), sharey=True)
    for eksen, tip in zip(eksenler, ["acik_plaj", "dere_drenaj", "kapali_koy"]):
        for sira, ad in enumerate(SENARYO_ADLARI):
            cizgi(eksen, np.arange(GUN_SAYISI), np.median(fazla[sira][tipler == tip], axis=0), sira, ad, son_etiket=False)
        eksen.axhline(DELTA, color=YAZI2, lw=1, ls="--")
        eksen.axvline(KURAL_GUN, color=YAZI2, lw=1, ls=":")
        eksen.set_title(f"{tip} (n={(tipler == tip).sum()})")
        eksen.set_xlabel("olay bitisinden sonraki gun")
        eksen.set_xticks(range(GUN_SAYISI))
    eksenler[0].set_ylabel("fazla risk, istasyon medyani")
    eksenler[0].legend(fontsize=8)
    fig.savefig(yol("sekiller", "g20_fazla_risk.png"), bbox_inches="tight")
    plt.close(fig)


def main():
    print("1/4 Veri okunuyor...")
    model = sorgu(f"SELECT * FROM '{yol('veri', 'model_veri.parquet')}' ORDER BY istasyon, tarih")
    bilgi = istasyon_bilgisi(model)
    ilceler, istasyonlar = sorted(model["ilce"].unique()), sorted(model["istasyon"].unique())
    kuru_medyanlari = kuru_gun_medyanlari(model)
    print("2/4 Lojistik model butun veriyle kuruluyor...")
    matris, adlar = tasarim_matrisi(model, ilceler, istasyonlar)
    cezalar = pd.read_csv(yol("cikti", "asama4", "g2_ceza.csv"), dtype={"test_sezonu": str}).set_index("test_sezonu")["ceza"]
    ceza = ceza_vektoru(adlar, cezalar["tum_veri"])
    katsayi, _ = lojistik_kur(matris, model["asim"], ceza)
    senaryo_matrisi, _ = tasarim_matrisi(senaryo_satirlari(bilgi, kuru_medyanlari), ilceler, istasyonlar)
    kuru, fazla = fazla_riskler(senaryo_matrisi, katsayi, len(bilgi))
    print("3/4 Kume bootstrap...")
    boot_gunler = bootstrap(model, matris, ceza, katsayi, senaryo_matrisi, len(bilgi))
    print("4/4 Tablolar ve sekiller...")
    sonuc = sonuc_tablosu(bilgi, kuru, fazla, boot_gunler)
    sonuc.round(4).to_csv(yol("cikti", "asama4", "g4_toparlanma.csv"), index=False, encoding="utf-8")
    metin = rapor_metni(sonuc, fazla, model, kuru_medyanlari)
    metin_yaz(yol("cikti", "asama4", "g4_toparlanma.md"), metin)
    sinif_sekli(sonuc)
    fazla_risk_sekli(sonuc, fazla)
    print(metin)


if __name__ == "__main__":
    main()
