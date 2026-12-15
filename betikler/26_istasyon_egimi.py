"""Adim 26 (Asama 4b, Gorev 1): Istasyona ozel yagis etkisi.
Okur : veri/model_veri.parquet (21), veri/tahmin_kiyas.parquet (22), veri/tahmin_lojistik.parquet,
       cikti/asama4/g2_ceza.csv (23), veri/tahmin_lightgbm.parquet (24)
Yazar: veri/tahmin_egim.parquet (sezon disarida tahminler), veri/lojistik_egim_katsayi.parquet (27 okur),
       cikti/asama4/g4b_egim.md, cikti/asama4/g4b_ceza.csv, sekiller/g21_istasyon_egimi.png
Kullanim: python betikler/26_istasyon_egimi.py   (yaklasik 30-40 dakika)
Model: 23'teki lojistik model + her istasyona iki katsayi daha:
  istasyon_yagis : istasyonun yagis sonrasi (0-10. gun) butun gunlerdeki log-odds farki
  istasyon_gec   : ayrica 4-10. gunlerdeki farki; istasyonun gec mi erken mi toparlandigini gosterir
Bu katsayilarin cezasi (EGIM_CEZA_IZGARASI) istasyon sabit etkisinin cezasindan buyuktur ve her test sezonu icin
yalniz egitim sezonlarinda ic capraz dogrulamayla secilir. Istasyon sabit etkisinin cezasi 23'tekiyle aynidir.
"""
import numpy as np
import pandas as pd
from joblib import Parallel, delayed
from sklearn.metrics import log_loss

from ayarlar import EGIM_CEZA_IZGARASI, IC_KAT, ISLEM_SAYISI, KURAL_GUN
from grafik import RENK, YAZI2, plt
from ortak import (ceza_vektoru, kalibrasyon_tablosu, kat_verisi, lojistik_kur, lojistik_olasilik, metin_yaz,
                   metrikleri_birlestir, parquet_yaz, sezon_metrikleri, sezon_ozeti, sorgu, tablo_md, tasarim_matrisi,
                   yol)

YONTEMLER = {"kural_72": "72 saat kurali", "lojistik": "Lojistik (Asama 4)",
             "lojistik_egim": "Lojistik + istasyon x yagis", "lightgbm": "LightGBM (Asama 4)"}
EGIM_ONEKLERI = ["istasyon_yagis", "istasyon_gec"]


# ---------------------------------------------------------------- ceza secimi ve capraz dogrulama
def egim_cezasi_sec(matris, satirlar, adlar, istasyon_cezasi):
    """Istasyona ozel yagis etkilerinin cezasini sezon gruplariyla ic capraz dogrulamada secer."""
    sezonlar = np.sort(satirlar["su_yili"].unique())
    grup = satirlar["su_yili"].map({sezon: sira % IC_KAT for sira, sezon in enumerate(sezonlar)}).to_numpy()
    asim = satirlar["asim"].to_numpy()
    kayiplar = np.zeros(len(EGIM_CEZA_IZGARASI))
    for kat in range(IC_KAT):
        egitim, sinama = np.where(grup != kat)[0], np.where(grup == kat)[0]
        katsayi = None
        # Buyuk cezadan kucuge gidilir; her cozum bir sonrakinin baslangici olur ve Newton daha az adim atar.
        for sira, egim_cezasi in enumerate(EGIM_CEZA_IZGARASI):
            ceza = ceza_vektoru(adlar, istasyon_cezasi, egim_cezasi)
            katsayi, _ = lojistik_kur(matris[egitim], asim[egitim], ceza, baslangic=katsayi)
            kayiplar[sira] += log_loss(asim[sinama], lojistik_olasilik(matris[sinama], katsayi), normalize=False)
    return EGIM_CEZA_IZGARASI[int(np.argmin(kayiplar))], kayiplar / len(satirlar)


def sezonu_isle(sezon, matris, satirlar, adlar, istasyon_cezasi):
    """Bir test sezonu: cezayi egitimden sec, modeli kur, test satirlarini tahmin et."""
    sezonlar = satirlar["su_yili"].to_numpy()
    egitim, test = np.where(sezonlar != sezon)[0], np.where(sezonlar == sezon)[0]
    egim_cezasi, _ = egim_cezasi_sec(matris[egitim], satirlar.iloc[egitim], adlar, istasyon_cezasi)
    ceza = ceza_vektoru(adlar, istasyon_cezasi, egim_cezasi)
    katsayi, _ = lojistik_kur(matris[egitim], satirlar["asim"].to_numpy()[egitim], ceza)
    tahmin = satirlar.iloc[test][["istasyon", "tarih"]].assign(lojistik_egim=lojistik_olasilik(matris[test], katsayi))
    return tahmin, dict(test_sezonu=str(sezon), istasyon_cezasi=istasyon_cezasi, egim_cezasi=egim_cezasi)


def capraz_dogrula(model, matris, adlar, istasyon_cezalari):
    """Butun sezonlari paralel isler; istasyon sabit etkisinin cezasi 23'te o sezon icin secilendir."""
    for sezon in model["su_yili"].unique():
        kat_verisi(model, sezon)  # ayni olay iki tarafa dusuyorsa hata verir
    satirlar = model[["istasyon", "tarih", "su_yili", "asim"]]
    sonuclar = Parallel(n_jobs=ISLEM_SAYISI)(
        delayed(sezonu_isle)(sezon, matris, satirlar, adlar, istasyon_cezalari[str(sezon)])
        for sezon in sorted(model["su_yili"].unique()))
    return pd.concat([tahmin for tahmin, _ in sonuclar], ignore_index=True), [secim for _, secim in sonuclar]


# ---------------------------------------------------------------- etkilerin dagilimi
def egim_katsayilari(adlar, katsayi, bilgi):
    """Istasyon basina istasyon_yagis ve istasyon_gec katsayilari, istasyonun yagis satiri sayisiyla."""
    tablo = pd.DataFrame({"ad": adlar, "katsayi": katsayi})
    parcalar = tablo["ad"].str.split(" ", n=1, expand=True)
    tablo["etki"], tablo["istasyon"] = parcalar[0], pd.to_numeric(parcalar[1], errors="coerce")
    genis = tablo[tablo["etki"].isin(EGIM_ONEKLERI)].pivot(index="istasyon", columns="etki", values="katsayi")
    return genis.join(bilgi).reset_index()


def dagilim_tablosu(egimler):
    """Katsayilarin dagilimi ve odds'u en az 1,5 kat degistiren istasyon sayisi."""
    satirlar = []
    for (ceza, etki), grup in egimler.melt(id_vars=["ceza", "istasyon"], value_vars=EGIM_ONEKLERI,
                                           var_name="etki").groupby(["ceza", "etki"]):
        deger = grup["value"]
        satirlar.append(dict(ceza=ceza, etki=etki, std=deger.std(), yuzde5=deger.quantile(0.05),
                             medyan=deger.median(), yuzde95=deger.quantile(0.95),
                             odds_15_kat_ustu=int((deger.abs() >= np.log(1.5)).sum()), istasyon=len(deger)))
    return pd.DataFrame(satirlar)


def veri_miktarina_gore(egimler, secilen_ceza):
    """Secilen cezada etkilerin, istasyonun yagis sonrasi satir sayisina gore yayilimi."""
    secili = egimler[egimler["ceza"] == secilen_ceza].copy()
    secili["yagis_satiri_grubu"] = pd.qcut(secili["yagis_satiri"], 3, labels=["az", "orta", "cok"])
    return secili.groupby("yagis_satiri_grubu", observed=True).agg(
        istasyon=("istasyon", "size"), yagis_satiri_medyan=("yagis_satiri", "median"),
        istasyon_yagis_std=("istasyon_yagis", "std"), istasyon_gec_std=("istasyon_gec", "std")).reset_index()


def yari_bolme_tutarliligi(matris, model, adlar, istasyon_cezasi, egim_cezasi):
    """Model tek ve cift sezonlarda ayri kurulur; ayni istasyonun iki tahmini birbirini tutuyor mu?

    Istasyon etkisi gercekse iki yarida benzer cikar (yuksek sira korelasyonu); gurultuyse cikmaz."""
    ceza = ceza_vektoru(adlar, istasyon_cezasi, egim_cezasi)
    tek = (model["su_yili"] % 2 == 1).to_numpy()
    yarilar = []
    for secili in (tek, ~tek):
        katsayi, _ = lojistik_kur(matris[secili], model["asim"].to_numpy()[secili], ceza)
        yarilar.append(pd.Series(katsayi, index=adlar))
    satirlar = []
    for onek in ["istasyon"] + EGIM_ONEKLERI:
        secilen_adlar = [ad for ad in adlar if ad.startswith(onek + " ")]
        ilk, ikinci = yarilar[0][secilen_adlar], yarilar[1][secilen_adlar]
        satirlar.append(dict(etki=onek, istasyon=len(secilen_adlar), spearman=ilk.corr(ikinci, method="spearman"),
                             ilk_yari_std=ilk.std(), ikinci_yari_std=ikinci.std()))
    return pd.DataFrame(satirlar)


def dagilim_sekli(egimler, secilen_ceza, en_guclu_ceza):
    """Secilen ve en guclu cezada iki etkinin histogrami; cezanin etkileri ne kadar ciktigini gosterir."""
    fig, eksenler = plt.subplots(1, 2, figsize=(10, 3.6), sharey=True)
    kutular = np.linspace(-1.5, 1.5, 61)
    for eksen, etki in zip(eksenler, EGIM_ONEKLERI):
        for sira, ceza in enumerate([en_guclu_ceza, secilen_ceza]):
            degerler = egimler.loc[egimler["ceza"] == ceza, etki].clip(-1.5, 1.5)
            eksen.hist(degerler, bins=kutular, color=RENK[sira], alpha=0.6, label=f"ceza {ceza:g}")
        eksen.axvline(0, color=YAZI2, lw=1)
        for sinir in (-np.log(1.5), np.log(1.5)):
            eksen.axvline(sinir, color=YAZI2, lw=1, ls=":")
        eksen.set_title(etki)
        eksen.set_xlabel("katsayi (log-odds); noktali: odds x1,5")
        eksen.legend(fontsize=8)
    eksenler[0].set_ylabel("istasyon")
    fig.savefig(yol("sekiller", "g21_istasyon_egimi.png"), bbox_inches="tight")
    plt.close(fig)


# ---------------------------------------------------------------- rapor
def karsilastirma_metni(tahminler):
    """Butun satirlar, yagis sonrasi ve 4-10. gunlerde metrikler; sezon sezon kazanc."""
    metin = ""
    kumeler = {"butun satirlar": tahminler, "yagis sonrasi (0-10. gun)": tahminler[tahminler["olay_sonrasi"] == 1],
               f"yagis sonrasi {KURAL_GUN + 1}-10. gun": tahminler[tahminler["gun"] > KURAL_GUN]}
    for ad, kume in kumeler.items():
        metin += f"\n### {ad}\n\n" + tablo_md(metrikleri_birlestir(sezon_metrikleri(kume, YONTEMLER)), 4)
    sezonlar = sezon_metrikleri(tahminler, YONTEMLER)
    brier = sezonlar.pivot(index="su_yili", columns="yontem", values="brier")
    kayip = sezonlar.pivot(index="su_yili", columns="yontem", values="log_loss")
    eski, yeni = YONTEMLER["lojistik"], YONTEMLER["lojistik_egim"]
    metin += ("\n### Sezonlar arasi dagilim\n\n" + tablo_md(sezon_ozeti(sezonlar)) +
              f"\nYeni modelin Brier skorunun eski lojistikten dusuk oldugu sezon: {int((brier[yeni] < brier[eski]).sum())}"
              f" / {len(brier)}; log loss'u dusuk oldugu sezon: {int((kayip[yeni] < kayip[eski]).sum())} / {len(kayip)}\n"
              f"Sezon basina Brier farki (yeni - eski): medyan {(brier[yeni] - brier[eski]).median():.6f}, "
              f"en dusuk {(brier[yeni] - brier[eski]).min():.6f}, en yuksek {(brier[yeni] - brier[eski]).max():.6f}\n")
    for sutun in ["lojistik", "lojistik_egim"]:
        for ad, kume in list(kumeler.items())[1:]:
            metin += (f"\n### Kalibrasyon, {YONTEMLER[sutun]}, {ad}\n\n" +
                      tablo_md(kalibrasyon_tablosu(kume["asim"], kume[sutun])))
    return metin


def main():
    print("1/4 Veri okunuyor...")
    model = sorgu(f"SELECT * FROM '{yol('veri', 'model_veri.parquet')}' ORDER BY istasyon, tarih")
    onceki = sorgu(f"""SELECT * FROM '{yol('veri', 'tahmin_kiyas.parquet')}'
                       JOIN '{yol('veri', 'tahmin_lojistik.parquet')}' USING (istasyon, tarih)
                       JOIN '{yol('veri', 'tahmin_lightgbm.parquet')}' USING (istasyon, tarih)
                       ORDER BY istasyon, tarih""")
    cezalar = pd.read_csv(yol("cikti", "asama4", "g2_ceza.csv"), dtype={"test_sezonu": str})
    istasyon_cezalari = cezalar.set_index("test_sezonu")["ceza"].to_dict()
    ilceler, istasyonlar = sorted(model["ilce"].unique()), sorted(model["istasyon"].unique())
    matris, adlar = tasarim_matrisi(model, ilceler, istasyonlar, istasyon_egimi=True)
    print(f"  satir {matris.shape[0]:,}, sutun {matris.shape[1]:,}")
    print("2/4 Sezon disarida capraz dogrulama (ceza secimi dahil)...")
    tahminler, secimler = capraz_dogrula(model, matris, adlar, istasyon_cezalari)
    parquet_yaz(tahminler, "tahmin_egim.parquet", "istasyon, tarih")
    tahminler = onceki.merge(tahminler, on=["istasyon", "tarih"], how="left", validate="one_to_one")
    print("3/4 Butun veriyle model ve etkilerin dagilimi...")
    tum_istasyon_cezasi = istasyon_cezalari["tum_veri"]
    secilen, kayiplar = egim_cezasi_sec(matris, model, adlar, tum_istasyon_cezasi)
    secimler.append(dict(test_sezonu="tum_veri", istasyon_cezasi=tum_istasyon_cezasi, egim_cezasi=secilen))
    bilgi = model.groupby("istasyon").agg(tip=("tip", "first"), yagis_satiri=("olay_sonrasi", "sum"))
    parcalar, onceki_katsayi = [], None
    for ceza in EGIM_CEZA_IZGARASI:
        katsayi, _ = lojistik_kur(matris, model["asim"], ceza_vektoru(adlar, tum_istasyon_cezasi, ceza),
                                  baslangic=onceki_katsayi)
        parcalar.append(egim_katsayilari(adlar, katsayi, bilgi).assign(ceza=ceza))
        if ceza == secilen:
            parquet_yaz(pd.DataFrame({"ad": adlar, "katsayi": katsayi}), "lojistik_egim_katsayi.parquet", "ad")
        onceki_katsayi = katsayi
    egimler = pd.concat(parcalar, ignore_index=True)
    tutarlilik = yari_bolme_tutarliligi(matris, model, adlar, tum_istasyon_cezasi, secilen)
    print("4/4 Tablolar ve sekil...")
    secim_tablosu = pd.DataFrame(secimler)
    secim_tablosu.to_csv(yol("cikti", "asama4", "g4b_ceza.csv"), index=False)
    sezon_secimleri = secim_tablosu[secim_tablosu["test_sezonu"] != "tum_veri"]["egim_cezasi"]
    metin = (karsilastirma_metni(tahminler) +
             "\n### Egim cezasi: secildigi test sezonu sayisi\n\n" +
             tablo_md(sezon_secimleri.value_counts().sort_index().rename("sezon").rename_axis("ceza").reset_index()) +
             "\n### Egim cezasi: butun veride ic dogrulama log loss'u\n\n" +
             tablo_md(pd.DataFrame({"ceza": EGIM_CEZA_IZGARASI, "log_loss": kayiplar}), 6) +
             f"\nButun veride secilen ceza: {secilen}\n"
             "\n### Istasyona ozel etkilerin dagilimi (log-odds), her ceza icin\n\n" + tablo_md(dagilim_tablosu(egimler)) +
             "\n### Secilen cezada, istasyonun yagis sonrasi veri miktarina gore yayilim\n\n" +
             tablo_md(veri_miktarina_gore(egimler, secilen)) +
             f"\n### Tek ve cift sezonlarla ayri kurulan modellerin uyumu (ceza {secilen})\n\n" + tablo_md(tutarlilik))
    metin_yaz(yol("cikti", "asama4", "g4b_egim.md"), metin)
    dagilim_sekli(egimler, secilen, max(EGIM_CEZA_IZGARASI))
    print(metin)


if __name__ == "__main__":
    main()
