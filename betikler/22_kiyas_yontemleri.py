"""Adim 22 (Asama 4, Gorev 1): Dogrulama duzeni ve kiyas yontemleri (model degil, kiyas cizgisi).
Okur : veri/model_veri.parquet, veri/olcum_gecmisi.parquet (21 betigi)
Yazar: veri/tahmin_kiyas.parquet (her satirin test sezonundayken aldigi olasiliklar),
       cikti/asama4/g1_kiyas.md, cikti/asama4/g1_sezon.csv,
       sekiller/g12_kiyas_kalibrasyon.png, sekiller/g13_kiyas_sezon.png
Kullanim: python betikler/22_kiyas_yontemleri.py
Dogrulama: her su yili bir kez test olur, kalan butun sezonlar egitimdir.
Metrikler: Brier ve log loss butun satirlardan; PR-AUC, ROC-AUC ve duyarlilik sezon icinde hesaplanip asim
sayisiyla agirliklanir. Duyarlilik, 72 saat kuralinin o sezondaki ozgullugunde okunur.
Yontemler:
  kural_72      (a) bagimsiz olaydan sonraki 0-3. gunlerde egitimdeki 0-3. gun asim orani, diger gunlerde kuru oran
  son_olcum     (b) onceki olcum <= SON_OLCUM_GUN gun once ve asimsa bir oran, degilse baska bir oran.
                    Onceki olcum yalniz egitim sezonlarindan gelir
  kuru_ref      (c) istasyonun kuru hava asim orani; yalniz egitim sezonlarinin olcumden onceki gunleri
Ek satirlar (kurallarin sonuca etkisini gostermek icin):
  son_olcum_guncel    onceki olcum test sezonundan da olabilir, ama kesin olarak daha eski tarihli
  kuru_ref_tum_egitim egitimdeki butun sezonlar (test sezonundan sonrakiler dahil)
"""
import numpy as np
import pandas as pd

from ayarlar import ERKEN_GUN, KURAL_GUN, MIN_KURU, NOWCAST_DUYARLILIK, NOWCAST_FARK, SON_OLCUM_GUN
from grafik import YAZI2, cizgi, plt
from ortak import (kalibrasyon_tablosu, kat_verisi, kuru_referans_oncesi, metin_yaz, metrikleri_birlestir,
                   parquet_yaz, sezon_metrikleri, sorgu, tablo_md, yol)

YONTEMLER = {"kural_72": "a) 72 saat kurali", "son_olcum": "b) Son olcum (yalniz egitim)",
             "kuru_ref": "c) Kuru referans (onceki yillar)",
             "son_olcum_guncel": "b*) Son olcum (guncel)", "kuru_ref_tum_egitim": "c*) Kuru referans (tum egitim)"}


# ---------------------------------------------------------------- yontemler
def kuralin_uyari_gunu(satirlar):
    """72 saat kurali uyari verir mi: bagimsiz olaydan sonraki 0-KURAL_GUN. gunler."""
    return (satirlar["olay_sonrasi"] == 1) & (satirlar["gun"] <= KURAL_GUN)


def son_olcum_asim_mi(satirlar):
    """Onceki olcum yeterince yeni ve asim mi."""
    return (satirlar["onceki_gun"] <= SON_OLCUM_GUN) & (satirlar["onceki_asim"] == 1)


def iki_oranli_tahmin(egitim, test, isaret):
    """Isaretli ve isaretsiz egitim satirlarinin asim oranini, ayni isaretli test satirlarina verir."""
    egitim_isareti = isaret(egitim)
    yuksek = egitim.loc[egitim_isareti, "asim"].mean()
    dusuk = egitim.loc[~egitim_isareti, "asim"].mean()
    return np.where(isaret(test), yuksek, dusuk)


def kural_tahmini(egitim, test):
    """a) Uyari gunlerinde egitimdeki yagis sonrasi oran, diger gunlerde egitimdeki kuru gun orani."""
    yagis_orani = egitim.loc[kuralin_uyari_gunu(egitim), "asim"].mean()
    kuru_oran = egitim.loc[egitim["kuru"], "asim"].mean()
    return np.where(kuralin_uyari_gunu(test), yagis_orani, kuru_oran)


def kuru_referans_tahmini(egitim, test):
    """c) Istasyonun olcumden onceki kuru gunlerinden oran: once ayni mevsim, yetmezse butun yil.

    Ikisi de yetmezse (ilk sezonlar, yeni istasyonlar) egitimdeki genel kuru oran kullanilir."""
    kuru_gunler = egitim[egitim["kuru"]]
    mevsimlik = kuru_referans_oncesi(test, kuru_gunler, ["istasyon", "mevsim"], MIN_KURU)
    butun_yil = kuru_referans_oncesi(test, kuru_gunler, ["istasyon"], MIN_KURU)
    kaynak = np.select([mevsimlik.notna(), butun_yil.notna()], ["istasyon x mevsim", "istasyon"], "genel oran")
    return mevsimlik.fillna(butun_yil).fillna(kuru_gunler["asim"].mean()), kaynak


def kuru_referans_tum_egitim(egitim, test):
    """c*) Ayni oran, tarih kosulu olmadan egitimdeki butun kuru gunlerden."""
    kuru_gunler = egitim[egitim["kuru"]]
    tahmin = pd.Series(np.nan, index=test.index)
    for gruplar in (["istasyon", "mevsim"], ["istasyon"]):
        oranlar = kuru_gunler.groupby(gruplar)["asim"].agg(["mean", "size"]).reset_index()
        oranlar = oranlar[oranlar["size"] >= MIN_KURU]
        eslesen = test[gruplar].merge(oranlar, on=gruplar, how="left")["mean"].set_axis(test.index)
        tahmin = tahmin.fillna(eslesen)
    return tahmin.fillna(kuru_gunler["asim"].mean())


def capraz_dogrula(model, gecmis):
    """Her sezonu bir kez test yapar; butun yontemlerin olasiliklarini toplar."""
    parcalar = []
    for sezon in sorted(model["su_yili"].unique()):
        egitim, test = kat_verisi(model, gecmis, sezon)
        # model tablosundaki onceki olcum, butun gecmisten ama yalniz daha eski tarihlerden hesaplanmisti (21).
        egitim_guncel, test_guncel = model.loc[egitim.index], model.loc[test.index]
        kuru_ref, kuru_kaynak = kuru_referans_tahmini(egitim, test)
        parcalar.append(test[["istasyon", "tarih", "su_yili", "olay_sonrasi", "gun", "asim"]].assign(
            uyari_gunu=kuralin_uyari_gunu(test), son_asim=son_olcum_asim_mi(test),
            son_asim_guncel=son_olcum_asim_mi(test_guncel),
            son_yeni=test["onceki_gun"] <= SON_OLCUM_GUN, son_yeni_guncel=test_guncel["onceki_gun"] <= SON_OLCUM_GUN,
            kuru_kaynak=kuru_kaynak,
            kural_72=kural_tahmini(egitim, test),
            son_olcum=iki_oranli_tahmin(egitim, test, son_olcum_asim_mi),
            kuru_ref=kuru_ref,
            son_olcum_guncel=iki_oranli_tahmin(egitim_guncel, test_guncel, son_olcum_asim_mi),
            kuru_ref_tum_egitim=kuru_referans_tum_egitim(egitim, test)))
        print(f"  sezon {sezon}: egitim {len(egitim):,}, test {len(test):,}")
    return pd.concat(parcalar, ignore_index=True)


# ---------------------------------------------------------------- degerlendirme
def isaret_basarisi(gercek, isaret):
    """Evet/hayir uyarisinin duyarliligi ve ozgullugu."""
    asim = gercek == 1
    return dict(duyarlilik=isaret[asim].mean(), ozgulluk=(~isaret[~asim]).mean())


def nowcast_tablosu(metrikler):
    """NowCast olcutu: duyarlilik esigi ve mevcut yontemden (72 saat kurali) fark."""
    tablo = metrikler[["yontem", "duyarlilik", "ozgulluk"]].copy()
    tablo["kuraldan_fark"] = tablo["duyarlilik"] - tablo["duyarlilik"].iloc[0]
    yeterli = tablo["duyarlilik"] >= NOWCAST_DUYARLILIK
    daha_iyi = tablo["kuraldan_fark"] >= NOWCAST_FARK
    tablo["duyarlilik_yeterli"] = np.where(yeterli, "evet", "hayir")
    tablo["olcut"] = np.where(yeterli & daha_iyi, "karsiliyor", "karsilamiyor")
    tablo.loc[0, "olcut"] = "(mevcut yontem)"
    return tablo


def uyari_tablosu(tahminler):
    """Evet/hayir uyarisi veren yontemlerin kendi calisma noktasi."""
    isaretler = {"a) 72 saat kurali": "uyari_gunu", "b) Son olcum (yalniz egitim)": "son_asim",
                 "b*) Son olcum (guncel)": "son_asim_guncel"}
    satirlar = []
    for ad, sutun in isaretler.items():
        isaret = tahminler[sutun]
        satirlar.append(dict(yontem=ad, uyari_satiri=int(isaret.sum()), uyari_payi=isaret.mean(),
                             uyarida_asim_orani=tahminler.loc[isaret, "asim"].mean(),
                             **isaret_basarisi(tahminler["asim"], isaret)))
    return pd.DataFrame(satirlar)


def sezon_ozeti(sezonlar):
    """Sezonlar arasindaki dagilim ve kuraldan iyi olunan sezon sayisi."""
    ozet = sezonlar.groupby("yontem", sort=False).agg(
        brier_medyan=("brier", "median"), brier_en_dusuk=("brier", "min"), brier_en_yuksek=("brier", "max"),
        skill_medyan=("brier_skill", "median"), roc_auc_medyan=("roc_auc", "median"),
        pr_auc_medyan=("pr_auc", "median"), duyarlilik_medyan=("duyarlilik", "median"),
        kuraldan_iyi_sezon=("brier_skill", lambda skill: int((skill > 0).sum())), sezon=("su_yili", "size"))
    return ozet.reset_index()


def sezon_genis(sezonlar, metrik):
    """Satiri sezon, sutunu yontem olan tablo."""
    genis = sezonlar.pivot(index=["su_yili", "satir", "asim_orani"], columns="yontem", values=metrik)
    return genis[list(YONTEMLER.values())].reset_index()


def kalibrasyonlari_hesapla(tahminler):
    """Butun yontemlerin kalibrasyon kutulari."""
    parcalar = []
    for sutun, ad in YONTEMLER.items():
        tablo = kalibrasyon_tablosu(tahminler["asim"], tahminler[sutun])
        tablo.insert(0, "yontem", ad)
        parcalar.append(tablo)
    return pd.concat(parcalar, ignore_index=True)


def veri_kaynagi_tablosu(tahminler):
    """Sizinti kurallari yuzunden kac satirda yakin olcum veya istasyon referansi bulunamadigi."""
    kaynaklar = tahminler["kuru_kaynak"].value_counts(normalize=True)
    satirlar = [("b) onceki olcum <= 7 gun once (yalniz egitim)", tahminler["son_yeni"].mean()),
                ("b*) onceki olcum <= 7 gun once (guncel)", tahminler["son_yeni_guncel"].mean())]
    satirlar += [(f"c) referansin kaynagi: {kaynak}", pay) for kaynak, pay in kaynaklar.items()]
    return pd.DataFrame(satirlar, columns=["durum", "satir_payi"])


# ---------------------------------------------------------------- sekiller
def kalibrasyon_sekli(kalibrasyon):
    """Ortalama tahmine karsi gerceklesen oran."""
    fig, eksen = plt.subplots(figsize=(5.5, 5))
    for sira, (ad, grup) in enumerate(kalibrasyon.groupby("yontem", sort=False)):
        cizgi(eksen, grup["ortalama_tahmin"].values, grup["gerceklesen"].values, sira, ad, son_etiket=False)
    ust = kalibrasyon[["ortalama_tahmin", "gerceklesen"]].max().max() * 1.05
    eksen.plot([0, ust], [0, ust], color=YAZI2, lw=1, ls="--")
    eksen.set_xlabel("ortalama tahmin olasiligi")
    eksen.set_ylabel("gerceklesen asim orani")
    eksen.set_title("Kalibrasyon (kesikli cizgi: kusursuz)")
    eksen.legend(fontsize=8)
    fig.savefig(yol("sekiller", "g12_kiyas_kalibrasyon.png"), bbox_inches="tight")
    plt.close(fig)


def sezon_sekli(sezonlar):
    """Sezon sezon Brier skill score (0 = 72 saat kurali)."""
    fig, eksen = plt.subplots(figsize=(9, 4))
    digerleri = [ad for sutun, ad in YONTEMLER.items() if sutun != "kural_72"]
    for sira, ad in enumerate(digerleri):
        grup = sezonlar[sezonlar["yontem"] == ad]
        cizgi(eksen, grup["su_yili"].values, grup["brier_skill"].values, sira, ad, son_etiket=False)
    eksen.axhline(0, color=YAZI2, lw=1)
    eksen.set_xlabel("test sezonu (su yili)")
    eksen.set_ylabel("Brier skill score")
    eksen.set_title("72 saat kuralina gore basari (0'in ustu: kuraldan iyi)")
    eksen.legend(fontsize=8)
    fig.savefig(yol("sekiller", "g13_kiyas_sezon.png"), bbox_inches="tight")
    plt.close(fig)


def rapor_metni(tahminler, sezonlar, kalibrasyon):
    """g1_kiyas.md icerigi."""
    yagis_sonrasi = tahminler[tahminler["olay_sonrasi"] == 1]
    metrikler = metrikleri_birlestir(sezonlar)
    yagis_metrikleri = metrikleri_birlestir(sezon_metrikleri(yagis_sonrasi, YONTEMLER))
    return (f"Sezon: {tahminler['su_yili'].nunique()}, satir: {len(tahminler):,}, "
            f"yagis sonrasi satir: {len(yagis_sonrasi):,}\n"
            "\n### Butun satirlar\n\n" + tablo_md(metrikler, 4) +
            f"\n### Yalniz yagis sonrasi satirlar (0-10. gun; kural 0-{ERKEN_GUN}. gunlerde uyarir)\n\n" +
            tablo_md(yagis_metrikleri, 4) +
            "\n### Evet/hayir uyarisinin kendi calisma noktasi, butun satirlar\n\n" +
            tablo_md(uyari_tablosu(tahminler)) +
            "\n### NowCast olcutu, butun satirlar\n\n" + tablo_md(nowcast_tablosu(metrikler)) +
            "\n### NowCast olcutu, yalniz yagis sonrasi\n\n" + tablo_md(nowcast_tablosu(yagis_metrikleri)) +
            "\n### Sizinti kurallarinin biraktigi bilgi\n\n" + tablo_md(veri_kaynagi_tablosu(tahminler)) +
            "\n### Sezonlar arasi dagilim\n\n" + tablo_md(sezon_ozeti(sezonlar)) +
            "\n### Sezon sezon Brier skoru\n\n" + tablo_md(sezon_genis(sezonlar, "brier"), 4) +
            "\n### Sezon sezon Brier skill score\n\n" + tablo_md(sezon_genis(sezonlar, "brier_skill")) +
            "\n### Sezon sezon ROC-AUC\n\n" + tablo_md(sezon_genis(sezonlar, "roc_auc")) +
            "\n### Sezon sezon duyarlilik (kuralin ozgullugunde)\n\n" +
            tablo_md(sezon_genis(sezonlar, "duyarlilik")) +
            "\n### Kalibrasyon\n\n" + tablo_md(kalibrasyon))


def main():
    print("1/3 Model verisi okunuyor...")
    model = sorgu(f"SELECT * FROM '{yol('veri', 'model_veri.parquet')}' ORDER BY istasyon, tarih")
    gecmis = sorgu(f"SELECT * FROM '{yol('veri', 'olcum_gecmisi.parquet')}' ORDER BY istasyon, tarih")
    print("2/3 Sezon disarida capraz dogrulama...")
    tahminler = capraz_dogrula(model, gecmis)
    parquet_yaz(tahminler, "tahmin_kiyas.parquet", "istasyon, tarih")
    print("3/3 Metrikler, tablolar ve sekiller...")
    sezonlar = sezon_metrikleri(tahminler, YONTEMLER)
    sezonlar.round(6).to_csv(yol("cikti", "asama4", "g1_sezon.csv"), index=False)
    kalibrasyon = kalibrasyonlari_hesapla(tahminler)
    kalibrasyon_sekli(kalibrasyon)
    sezon_sekli(sezonlar)
    metin = rapor_metni(tahminler, sezonlar, kalibrasyon)
    metin_yaz(yol("cikti", "asama4", "g1_kiyas.md"), metin)
    print(metin)


if __name__ == "__main__":
    main()
