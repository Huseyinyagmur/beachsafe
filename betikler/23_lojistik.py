"""Adim 23 (Asama 4, Gorev 2): Lojistik regresyon (ana model).
Okur : veri/model_veri.parquet, veri/olcum_gecmisi.parquet (21), veri/tahmin_kiyas.parquet (22)
Yazar: veri/tahmin_lojistik.parquet (sezon disarida tahminler), cikti/asama4/g2_lojistik.md,
       cikti/asama4/g2_odds.csv, cikti/asama4/g2_sezon.csv, cikti/asama4/g2_ceza.csv (25 betigi okur),
       sekiller/g14_lojistik_kalibrasyon.png, sekiller/g15_lojistik_odds.png
Kullanim: python betikler/23_lojistik.py   (yaklasik 10-15 dakika)
Model (ortak.tasarim_matrisi): yagis sonrasi gun spline'i, log(yagis), onceki kuru gun, ilk yagis, mevsim, tip, ilce,
  onceki olcum (sonucu, yasi, ikisinin carpimi), takip_supheli, yil; gun x log(yagis), gun x tip, gun x ilk yagis
  ve L2 cezali istasyon etkisi. Ceza her test sezonu icin yalniz egitim sezonlarindan secilir.
Guven araligi: hatalar ilce x sezon kumelerinde bagimli sayilir (kume saglam varyans); istasyon etkisinin
  belirsizligi de eklenir, cunku istasyon tipi yalniz istasyonlar arasi farktan ogrenilir.
Ek denemeler: laboratuvar gecikmesi LAB_GECIKME_DUYARLILIK gun; yalniz test sezonundan ONCEKI sezonlarla egitim.
"""
import numpy as np
import pandas as pd
from joblib import Parallel, delayed
from scipy.sparse import csr_matrix

from ayarlar import (CEZA_IZGARASI, ILCE_REFERANS, ILERI_ILK_SEZON, ISLEM_SAYISI, LAB_GECIKME_DUYARLILIK,
                     REFERANS_KURU_GUN, REFERANS_OLCUM_GUN, REFERANS_YAGIS_MM, REFERANS_YIL, TAKIP_GUN, TIP_REFERANS,
                     Z_95)
from grafik import YAZI2, cizgi, plt
from ortak import (GUN_SAYISI, ceza_vektoru, istasyon_cezasi_sec, kalibrasyon_tablosu, kat_verisi, lojistik_kur,
                   lojistik_olasilik, metin_yaz, metrikleri_birlestir, nowcast_tablosu, onceki_olcum_ekle, parquet_yaz,
                   sezon_metrikleri, sezon_ozeti, sorgu, tablo_md, takip_supheli_mi, tasarim_matrisi, yol)

YONTEMLER = {"kural_72": "72 saat kurali", "son_olcum": "Son olcum", "kuru_ref": "Kuru referans (onceki yillar)",
             "kuru_ref_tum_egitim": "Kuru referans (tum egitim)", "lojistik": "Lojistik",
             "lojistik_gecikme2": f"Lojistik (gecikme {LAB_GECIKME_DUYARLILIK} gun)"}
ODDS_TIPLERI = ["acik_plaj", "dere_drenaj", "kapali_koy"]


# ---------------------------------------------------------------- capraz dogrulama
def egit_ve_tahmin_et(matris, satirlar, adlar, egitim, test, ceza=None):
    """Ceza verilmemisse egitimden secer, modeli kurar, test satirlarinin olasiligini dondurur."""
    if ceza is None:
        ceza, _ = istasyon_cezasi_sec(matris[egitim], satirlar.iloc[egitim], adlar)
    katsayi, _ = lojistik_kur(matris[egitim], satirlar["asim"].to_numpy()[egitim], ceza_vektoru(adlar, ceza))
    return lojistik_olasilik(matris[test], katsayi), ceza


def sezonu_isle(sezon, matris, matris_gecikme2, satirlar, adlar):
    """Bir test sezonunun uc tahmini: ana model, 2 gun gecikme, yalniz onceki sezonlarla egitim."""
    sezonlar = satirlar["su_yili"].to_numpy()
    egitim, test = np.where(sezonlar != sezon)[0], np.where(sezonlar == sezon)[0]
    olasilik, ceza = egit_ve_tahmin_et(matris, satirlar, adlar, egitim, test)
    gecikmeli, _ = egit_ve_tahmin_et(matris_gecikme2, satirlar, adlar, egitim, test, ceza)
    sonuc = satirlar.iloc[test][["istasyon", "tarih"]].assign(lojistik=olasilik, lojistik_gecikme2=gecikmeli,
                                                              lojistik_ileri=np.nan)
    if sezon >= ILERI_ILK_SEZON:
        sonuc["lojistik_ileri"], _ = egit_ve_tahmin_et(matris, satirlar, adlar, np.where(sezonlar < sezon)[0], test)
    return sonuc, dict(test_sezonu=str(sezon), ceza=ceza)


def capraz_dogrula(model, gecmis, ilceler, istasyonlar):
    """Butun sezonlari paralel isler."""
    for sezon in model["su_yili"].unique():
        kat_verisi(model, sezon)  # ayni olay iki tarafa dusuyorsa hata verir
    gecikmeli = onceki_olcum_ekle(model, gecmis, LAB_GECIKME_DUYARLILIK)
    gecikmeli["takip_supheli"] = takip_supheli_mi(gecikmeli)
    matris, adlar = tasarim_matrisi(model, ilceler, istasyonlar)
    matris_gecikme2, _ = tasarim_matrisi(gecikmeli, ilceler, istasyonlar)
    satirlar = model[["istasyon", "tarih", "su_yili", "asim"]]
    sonuclar = Parallel(n_jobs=ISLEM_SAYISI)(
        delayed(sezonu_isle)(sezon, matris, matris_gecikme2, satirlar, adlar)
        for sezon in sorted(model["su_yili"].unique()))
    tahminler = pd.concat([tahmin for tahmin, _ in sonuclar], ignore_index=True)
    return tahminler, [secim for _, secim in sonuclar], matris, adlar


# ---------------------------------------------------------------- katsayilar
def katsayi_varyansi(matris, model, katsayi, ikinci_turev, ceza):
    """Kume saglam varyans matrisi: H^-1 (kumelerin egim carpimi + ceza) H^-1."""
    artik = model["asim"].to_numpy() - lojistik_olasilik(matris, katsayi)
    kumeler = model["ilce"] + "_" + model["su_yili"].astype(str)
    kume_sirasi = pd.factorize(kumeler)[0]
    kume_matrisi = csr_matrix((artik, (kume_sirasi, np.arange(len(model)))))
    kume_egimleri = (kume_matrisi @ matris).toarray()
    orta = kume_egimleri.T @ kume_egimleri + np.diag(ceza)
    ters = np.linalg.inv(ikinci_turev)
    return ters @ orta @ ters


def profil(istasyon, **degisiklik):
    """Karsilastirma icin tek satirlik ornek kosul; verilmeyen girdiler referans degerindedir."""
    kosul = dict(istasyon=istasyon, olay_sonrasi=0, gun=np.nan, log_yagis=np.nan, onceki_kuru_gun=np.nan,
                 ilk_yagis=np.nan, mevsim="kis", tip=TIP_REFERANS, ilce=ILCE_REFERANS, onceki_asim=0,
                 onceki_gun=REFERANS_OLCUM_GUN, takip_supheli=False, yil=REFERANS_YIL)
    if "gun" in degisiklik:
        kosul.update(olay_sonrasi=1, log_yagis=np.log(REFERANS_YAGIS_MM), onceki_kuru_gun=REFERANS_KURU_GUN, ilk_yagis=0)
    if "yagis_mm" in degisiklik:
        degisiklik["log_yagis"] = np.log(degisiklik.pop("yagis_mm"))
    kosul.update(degisiklik)
    return kosul


def karsilastirmalari_listele(model, ilceler):
    """(konu, aciklama, gun, A kosulu, B kosulu): odds orani A'nin B'ye oranidir."""
    istasyon = model["istasyon"].iloc[0]  # iki kosulda ayni istasyon oldugu icin etkisi birbirini goturur
    ilk_yagis_kuru_gun = model.loc[model["ilk_yagis"] == 1, "onceki_kuru_gun"].median()
    liste = []
    for tip in ODDS_TIPLERI:
        for gun in range(GUN_SAYISI):
            liste.append((f"yagis sonrasi gun ({tip})", f"{gun}. gun, {REFERANS_YAGIS_MM} mm / kuru gun", gun,
                          profil(istasyon, tip=tip, gun=gun), profil(istasyon, tip=tip)))
    for gun in range(GUN_SAYISI):
        liste.append(("yagis iki katina cikinca", f"{gun}. gun, {2 * REFERANS_YAGIS_MM} mm / {REFERANS_YAGIS_MM} mm", gun,
                      profil(istasyon, gun=gun, yagis_mm=2 * REFERANS_YAGIS_MM), profil(istasyon, gun=gun)))
    for gun in range(GUN_SAYISI):
        ilk = profil(istasyon, gun=gun, ilk_yagis=1, onceki_kuru_gun=ilk_yagis_kuru_gun)
        liste.append(("sezonun ilk yagisi", f"{gun}. gun, ilk yagis ({ilk_yagis_kuru_gun:.0f} kuru gun) / diger "
                      f"({REFERANS_KURU_GUN} kuru gun)", gun, ilk, profil(istasyon, gun=gun)))
    for tip in ODDS_TIPLERI[1:]:
        liste.append(("istasyon tipi (kuru gun)", f"{tip} / {TIP_REFERANS}", np.nan, profil(istasyon, tip=tip),
                      profil(istasyon)))
    for yas in (1, 3, 7, 14, 30):
        kirli = profil(istasyon, onceki_asim=1, onceki_gun=yas, takip_supheli=yas <= TAKIP_GUN)
        liste.append(("onceki olcum", f"{yas} gun once asim / {yas} gun once temiz", np.nan, kirli,
                      profil(istasyon, onceki_gun=yas)))
    liste.append(("mevsim (kuru gun)", "Kasim-Mart / Nisan-Ekim", np.nan, profil(istasyon), profil(istasyon, mevsim="yaz")))
    liste.append(("yil", "10 yil sonra / once", np.nan, profil(istasyon, yil=REFERANS_YIL + 10), profil(istasyon)))
    liste.append(("onceki kuru gun", f"{2 * REFERANS_KURU_GUN} / {REFERANS_KURU_GUN} gun (ilk yagis degil)", np.nan,
                  profil(istasyon, gun=1, onceki_kuru_gun=2 * REFERANS_KURU_GUN), profil(istasyon, gun=1)))
    for ilce in ilceler:
        if ilce != ILCE_REFERANS:
            liste.append(("ilce", f"{ilce} / {ILCE_REFERANS}", np.nan, profil(istasyon, ilce=ilce), profil(istasyon)))
    return liste


def odds_tablosu(liste, katsayi, varyans, ilceler, istasyonlar):
    """Her karsilastirmanin odds orani ve %95 guven araligi."""
    ilk, _ = tasarim_matrisi(pd.DataFrame([satir[3] for satir in liste]), ilceler, istasyonlar)
    ikinci, _ = tasarim_matrisi(pd.DataFrame([satir[4] for satir in liste]), ilceler, istasyonlar)
    fark = (ilk - ikinci).toarray()
    log_odds = fark @ katsayi
    hata = np.sqrt(np.einsum("ij,jk,ik->i", fark, varyans, fark))
    tablo = pd.DataFrame([satir[:3] for satir in liste], columns=["konu", "karsilastirma", "gun"])
    return tablo.assign(odds_orani=np.exp(log_odds), ga_alt=np.exp(log_odds - Z_95 * hata),
                        ga_ust=np.exp(log_odds + Z_95 * hata))


# ---------------------------------------------------------------- rapor
def ileri_karsilastirmasi(tahminler):
    """Yalniz gecmis sezonlarla egitilen model, ayni satirlarda digerleriyle."""
    secili = tahminler[tahminler["lojistik_ileri"].notna()]
    yontemler = {"kural_72": YONTEMLER["kural_72"], "kuru_ref": YONTEMLER["kuru_ref"], "lojistik": "Lojistik (sezon disarida)",
                 "lojistik_ileri": "Lojistik (yalniz onceki sezonlarla egitim)"}
    sezonlar = sezon_metrikleri(secili, yontemler)
    return metrikleri_birlestir(sezonlar), sezon_ozeti(sezonlar)


def kalibrasyon_sekli(kalibrasyonlar):
    """Butun satirlar ve yagis sonrasi satirlar icin kalibrasyon egrisi."""
    fig, eksen = plt.subplots(figsize=(5.5, 5))
    for sira, (ad, tablo) in enumerate(kalibrasyonlar.items()):
        cizgi(eksen, tablo["ortalama_tahmin"].values, tablo["gerceklesen"].values, sira, ad, son_etiket=False)
    eksen.plot([0, 0.8], [0, 0.8], color=YAZI2, lw=1, ls="--")
    eksen.set_xlabel("ortalama tahmin olasiligi")
    eksen.set_ylabel("gerceklesen asim orani")
    eksen.set_title("Lojistik model: kalibrasyon (kesikli: kusursuz)")
    eksen.legend(fontsize=8)
    fig.savefig(yol("sekiller", "g14_lojistik_kalibrasyon.png"), bbox_inches="tight")
    plt.close(fig)


def odds_sekli(odds):
    """Solda gun etkisi (tipe gore), sagda yagisin iki katina cikmasi ve ilk yagis."""
    fig, (sol, sag) = plt.subplots(1, 2, figsize=(10, 3.8))
    paneller = [(sol, [f"yagis sonrasi gun ({tip})" for tip in ODDS_TIPLERI], f"{REFERANS_YAGIS_MM} mm sonrasi / kuru gun"),
                (sag, ["yagis iki katina cikinca", "sezonun ilk yagisi"], "Yagis miktari ve ilk yagis")]
    for eksen, konular, baslik in paneller:
        for sira, konu in enumerate(konular):
            grup = odds[odds["konu"] == konu]
            cizgi(eksen, grup["gun"].values, grup["odds_orani"].values, sira, konu, grup["ga_alt"].values,
                  grup["ga_ust"].values, son_etiket=False)
        eksen.axhline(1, color=YAZI2, lw=1)
        eksen.set_yscale("log")
        eksen.set_yticks([1, 2, 5, 10] if eksen is sol else [0.5, 1, 2], labels=None)
        eksen.yaxis.set_major_formatter(plt.FuncFormatter(lambda deger, _: f"{deger:g}"))
        eksen.yaxis.set_minor_formatter(plt.NullFormatter())
        eksen.set_xticks(range(GUN_SAYISI))
        eksen.set_xlabel("olay bitisinden sonraki gun")
        eksen.set_title(baslik)
        eksen.legend(fontsize=8)
    sol.set_ylabel("odds orani (log olcek, %95 GA)")
    fig.savefig(yol("sekiller", "g15_lojistik_odds.png"), bbox_inches="tight")
    plt.close(fig)


def rapor_metni(tahminler, sezonlar, cezalar, ceza_kayiplari, odds, istasyon_etkisi, kalibrasyonlar):
    """g2_lojistik.md icerigi."""
    yagis_sonrasi = tahminler[tahminler["olay_sonrasi"] == 1]
    butun = metrikleri_birlestir(sezonlar)
    yagis = metrikleri_birlestir(sezon_metrikleri(yagis_sonrasi, YONTEMLER))
    ileri_metrik, ileri_sezon = ileri_karsilastirmasi(tahminler)
    cezalar = pd.DataFrame(cezalar)
    ceza_sayimi = cezalar[cezalar["test_sezonu"] != "tum_veri"]["ceza"].value_counts().sort_index()
    metin = ("### Butun satirlar\n\n" + tablo_md(butun, 4) + "\n### Yalniz yagis sonrasi satirlar\n\n" + tablo_md(yagis, 4) +
             "\n### NowCast olcutu, butun satirlar\n\n" + tablo_md(nowcast_tablosu(butun)) +
             "\n### NowCast olcutu, yalniz yagis sonrasi\n\n" + tablo_md(nowcast_tablosu(yagis)) +
             "\n### Sezonlar arasi dagilim\n\n" + tablo_md(sezon_ozeti(sezonlar)) +
             f"\n### Yalniz gecmisle egitim ({ILERI_ILK_SEZON} ve sonraki sezonlar)\n\n" + tablo_md(ileri_metrik, 4) +
             "\n" + tablo_md(ileri_sezon))
    for ad, tablo in kalibrasyonlar.items():
        metin += f"\n### Kalibrasyon, {ad}\n\n" + tablo_md(tablo)
    metin += ("\n### Istasyon cezasi: secildigi test sezonu sayisi\n\n" +
              tablo_md(ceza_sayimi.rename("sezon").rename_axis("ceza").reset_index(), 1) +
              "\n### Istasyon cezasi: butun veride ic dogrulama log loss'u\n\n" +
              tablo_md(pd.DataFrame({"ceza": CEZA_IZGARASI, "log_loss": ceza_kayiplari}), 5) +
              f"\nIstasyon katsayilarinin standart sapmasi (log-odds): {istasyon_etkisi.std():.3f}; "
              f"ceyrekler {np.quantile(istasyon_etkisi, 0.25):.3f} / {np.quantile(istasyon_etkisi, 0.75):.3f}\n"
              "\n### Odds oranlari (butun veriyle kurulan model)\n\n" + tablo_md(odds.drop(columns="gun"), 2))
    return metin


def main():
    print("1/4 Veri okunuyor...")
    model = sorgu(f"SELECT * FROM '{yol('veri', 'model_veri.parquet')}' ORDER BY istasyon, tarih")
    gecmis = sorgu(f"SELECT * FROM '{yol('veri', 'olcum_gecmisi.parquet')}' ORDER BY istasyon, tarih")
    kiyas = sorgu(f"SELECT * FROM '{yol('veri', 'tahmin_kiyas.parquet')}' ORDER BY istasyon, tarih")
    ilceler, istasyonlar = sorted(model["ilce"].unique()), sorted(model["istasyon"].unique())
    print("2/4 Sezon disarida capraz dogrulama (ceza secimi dahil)...")
    tahminler, cezalar, matris, adlar = capraz_dogrula(model, gecmis, ilceler, istasyonlar)
    parquet_yaz(tahminler, "tahmin_lojistik.parquet", "istasyon, tarih")
    tahminler = kiyas.merge(tahminler, on=["istasyon", "tarih"], how="left", validate="one_to_one")
    print("3/4 Butun veriyle son model ve odds oranlari...")
    secilen, ceza_kayiplari = istasyon_cezasi_sec(matris, model, adlar)
    cezalar.append(dict(test_sezonu="tum_veri", ceza=secilen))
    ceza = ceza_vektoru(adlar, secilen)
    katsayi, ikinci_turev = lojistik_kur(matris, model["asim"], ceza)
    varyans = katsayi_varyansi(matris, model, katsayi, ikinci_turev, ceza)
    odds = odds_tablosu(karsilastirmalari_listele(model, ilceler), katsayi, varyans, ilceler, istasyonlar)
    print("4/4 Tablolar ve sekiller...")
    sezonlar = sezon_metrikleri(tahminler, YONTEMLER)
    yagis_sonrasi = tahminler[tahminler["olay_sonrasi"] == 1]
    kalibrasyonlar = {"butun satirlar": kalibrasyon_tablosu(tahminler["asim"], tahminler["lojistik"]),
                      "yagis sonrasi": kalibrasyon_tablosu(yagis_sonrasi["asim"], yagis_sonrasi["lojistik"])}
    metin = rapor_metni(tahminler, sezonlar, cezalar, ceza_kayiplari, odds, katsayi[-len(istasyonlar):], kalibrasyonlar)
    metin_yaz(yol("cikti", "asama4", "g2_lojistik.md"), metin)
    for tablo, dosya in [(odds, "g2_odds.csv"), (sezonlar, "g2_sezon.csv"), (pd.DataFrame(cezalar), "g2_ceza.csv")]:
        tablo.round(6).to_csv(yol("cikti", "asama4", dosya), index=False)
    kalibrasyon_sekli(kalibrasyonlar)
    odds_sekli(odds)
    print(metin)


if __name__ == "__main__":
    main()
