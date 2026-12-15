"""Adim 27 (Asama 4b, Gorev 2): Toparlanma olcusu kirlilik seviyesinden bagimsiz mi?
Okur : veri/model_veri.parquet (21), cikti/asama4/g4_toparlanma.csv (25), veri/kuru_referans.parquet (04),
       veri/lojistik_egim_katsayi.parquet, cikti/asama4/g4b_ceza.csv (26), cikti/asama4/g2_ceza.csv (23),
       cikti/istasyon_tipi_kontrol.csv
Yazar: veri/toparlanma_olasilik.parquet (iki modelin senaryo olasiliklari; 28 okur),
       cikti/asama4/g4b_olcu.md, sekiller/g22_olcu_kuru_seviye.png
Kullanim: python betikler/27_toparlanma_olcusu.py   (once 26)
Iki olcu:
  mutlak : P(gun k) - P(kuru) < DELTA      (Asama 4'teki olcu)
  goreli : P(gun k) / P(kuru) <= ORAN_ESIK
Kuru seviye olarak veri/kuru_referans.parquet'teki Kasim-Mart orani kullanilir. Bu tablo butun yillari kullanir;
yalniz betimsel karsilastirma icindir, hicbir modele girmez.
"""
import numpy as np
import pandas as pd
from scipy.stats import spearmanr

from ayarlar import DELTA, KURAL_GUN, KURU_GRUPLARI, MIN_KURU, ORAN_ESIK, SENARYOLAR
from grafik import RENK, YAZI2, plt
from ortak import (GUN_SAYISI, ceza_vektoru, fazla_riskler, istasyon_bilgisi, kuru_gun_medyanlari, lojistik_kur,
                   metin_yaz, oran_toparlanma_gunu, parquet_yaz, senaryo_satirlari, sorgu, tablo_md, tasarim_matrisi,
                   toparlanma_gunu, yol)

SINIFLAR = ["72 saatten once", "72 saatte", "72 saatten sonra"]


def gun_sinifi(gunler):
    """Toparlanma gununu 72 saate gore siniflar."""
    return np.select([gunler < KURAL_GUN, gunler == KURAL_GUN], SINIFLAR[:2], SINIFLAR[2])


def kuru_seviye_grubu(bilgi):
    """Istasyonun Kasim-Mart kuru hava orani ve besli dilimi; kuru gunu az olan ayri grup."""
    referans = sorgu(f"""SELECT istasyon, p0, n_kuru FROM '{yol('veri', 'kuru_referans.parquet')}'
                         WHERE mevsim = 'kis' ORDER BY istasyon""")
    yeterli = referans[referans["n_kuru"] >= MIN_KURU].set_index("istasyon")["p0"]
    tablo = bilgi[["istasyon"]].assign(kuru_oran=bilgi["istasyon"].map(yeterli))
    # Bir cok istasyonun orani 0; sira numarasi esitlikleri boler ve gruplar esit buyuklukte kalir.
    sira = tablo["kuru_oran"].rank(method="first")
    etiketler = [f"{sira + 1}. dilim" for sira in range(KURU_GRUPLARI)]
    tablo["kuru_grubu"] = pd.qcut(sira, KURU_GRUPLARI, labels=etiketler).astype(str)
    tablo.loc[tablo["kuru_oran"].isna(), "kuru_grubu"] = f"kuru gun < {MIN_KURU}"
    return tablo


def eski_siniflar_ve_kuru_seviye(kuru_seviye):
    """Asama 4, 30 mm: sinif ve bootstrap kesinligi kuru seviye dilimine gore."""
    eski = pd.read_csv(yol("cikti", "asama4", "g4_toparlanma.csv"))
    eski = eski[eski["senaryo"] == "30 mm"].merge(kuru_seviye, on="istasyon", validate="one_to_one")
    dilim_araligi = eski.groupby("kuru_grubu")["kuru_oran"].agg(["min", "max"])
    siniflar = pd.crosstab(eski["kuru_grubu"], eski["sinif"]).reindex(columns=SINIFLAR, fill_value=0)
    kesinlik = pd.crosstab(eski["kuru_grubu"], eski["kesinlik"])
    tablo = dilim_araligi.join(siniflar).join(kesinlik).reset_index()
    belirli = eski[eski["kuru_oran"].notna()]
    korelasyon = spearmanr(belirli["kuru_oran"], belirli["toparlanma_gunu"])
    return tablo, korelasyon.statistic, len(belirli)


def model_olasiliklari(model, bilgi, istasyon_egimi, katsayi):
    """Senaryo x istasyon x gun olasiliklari ve istasyonun kuru olasiligi."""
    ilceler, istasyonlar = sorted(model["ilce"].unique()), sorted(model["istasyon"].unique())
    satirlar = senaryo_satirlari(bilgi, kuru_gun_medyanlari(model))
    matris, _ = tasarim_matrisi(satirlar, ilceler, istasyonlar, istasyon_egimi=istasyon_egimi)
    kuru, fazla = fazla_riskler(matris, katsayi, len(bilgi))
    return kuru, fazla + kuru[None, :, None]


def eski_modeli_kur(model):
    """Asama 4'teki lojistik model (istasyon x yagis etkisi yok), ayni cezayla."""
    ilceler, istasyonlar = sorted(model["ilce"].unique()), sorted(model["istasyon"].unique())
    matris, adlar = tasarim_matrisi(model, ilceler, istasyonlar)
    cezalar = pd.read_csv(yol("cikti", "asama4", "g2_ceza.csv"), dtype={"test_sezonu": str})
    istasyon_cezasi = cezalar.set_index("test_sezonu")["ceza"]["tum_veri"]
    katsayi, _ = lojistik_kur(matris, model["asim"], ceza_vektoru(adlar, istasyon_cezasi))
    return katsayi


def olasilik_tablosu(bilgi, modeller):
    """Uzun tablo: model x senaryo x istasyon; kuru ve 0-10. gun olasiliklari."""
    parcalar = []
    for model_adi, (kuru, olasilik) in modeller.items():
        for sira, (senaryo, _, _) in enumerate(SENARYOLAR):
            tablo = bilgi[["istasyon", "tip", "ilce", "koordinat_supheli"]].assign(model=model_adi, senaryo=senaryo,
                                                                                    p_kuru=kuru)
            for gun in range(GUN_SAYISI):
                tablo[f"p_gun{gun}"] = olasilik[sira, :, gun]
            parcalar.append(tablo)
    return pd.concat(parcalar, ignore_index=True)


def iki_olcu_siniflari(olasiliklar, kuru_seviye):
    """30 mm senaryosunda her modelin iki olcuyle toparlanma gunu ve sinifi."""
    gun_sutunlari = [f"p_gun{gun}" for gun in range(GUN_SAYISI)]
    secili = olasiliklar[olasiliklar["senaryo"] == "30 mm"].merge(kuru_seviye, on="istasyon", validate="many_to_one")
    olasilik = secili[gun_sutunlari].to_numpy()
    kuru = secili["p_kuru"].to_numpy()
    secili["mutlak_gun"] = toparlanma_gunu(olasilik - kuru[:, None], DELTA)
    secili["goreli_gun"] = oran_toparlanma_gunu(olasilik, kuru, ORAN_ESIK)
    secili["mutlak_sinif"] = gun_sinifi(secili["mutlak_gun"])
    secili["goreli_sinif"] = gun_sinifi(secili["goreli_gun"])
    return secili


def sinif_sayilari(siniflar):
    """Model ve olcu basina sinif sayilari ve medyan gun."""
    satirlar = []
    for model_adi, grup in siniflar.groupby("model", sort=False):
        for olcu in ["mutlak", "goreli"]:
            sayilar = grup[f"{olcu}_sinif"].value_counts().reindex(SINIFLAR, fill_value=0)
            satirlar.append(dict(model=model_adi, olcu=olcu, **sayilar, medyan_gun=grup[f"{olcu}_gun"].median()))
    return pd.DataFrame(satirlar)


def tip_tablosu(siniflar):
    """Istasyon tipine gore iki olcunun sinif sayilari yan yana."""
    parcalar = []
    for olcu in ["mutlak", "goreli"]:
        sayilar = pd.crosstab(siniflar["tip"], siniflar[f"{olcu}_sinif"]).reindex(columns=SINIFLAR, fill_value=0)
        parcalar.append(sayilar.add_prefix(f"{olcu}: "))
    return pd.concat(parcalar, axis=1).reset_index()


def kuru_seviyeye_gore(siniflar):
    """Her olcude '72 saatten sonra' payi ve medyan gun, kuru seviye dilimine gore."""
    parcalar = []
    for olcu in ["mutlak", "goreli"]:
        gec = siniflar[f"{olcu}_sinif"] == SINIFLAR[2]
        ozet = siniflar.assign(gec=gec).groupby(["model", "kuru_grubu"]).agg(
            istasyon=("istasyon", "size"), sonra_payi=("gec", "mean"), medyan_gun=(f"{olcu}_gun", "median"))
        parcalar.append(ozet.add_prefix(f"{olcu}: "))
    tablo = pd.concat(parcalar, axis=1).reset_index()
    return tablo.drop(columns="goreli: istasyon").rename(columns={"mutlak: istasyon": "istasyon"})


def korelasyon_tablosu(siniflar):
    """Toparlanma gunu ile kuru seviye arasindaki Spearman sira korelasyonu."""
    satirlar = []
    for model_adi, grup in siniflar.groupby("model", sort=False):
        belirli = grup[grup["kuru_oran"].notna()]
        for olcu in ["mutlak", "goreli"]:
            satirlar.append(dict(model=model_adi, olcu=olcu, istasyon=len(belirli),
                                 spearman=spearmanr(belirli["kuru_oran"], belirli[f"{olcu}_gun"]).statistic))
    return pd.DataFrame(satirlar)


def sekil_ciz(siniflar):
    """Yeni modelde kuru seviye dilimine gore '72 saatten sonra' payi, iki olcuyle."""
    yeni = siniflar[siniflar["model"] == "istasyon x yagis"]
    yeni = yeni[yeni["kuru_oran"].notna()]
    dilimler = sorted(yeni["kuru_grubu"].unique())
    fig, eksen = plt.subplots(figsize=(7, 3.8))
    genislik = 0.38
    for sira, olcu in enumerate(["mutlak", "goreli"]):
        paylar = [(yeni.loc[yeni["kuru_grubu"] == dilim, f"{olcu}_sinif"] == SINIFLAR[2]).mean() for dilim in dilimler]
        konum = np.arange(len(dilimler)) + (sira - 0.5) * genislik
        etiket = f"mutlak fark < {DELTA}" if olcu == "mutlak" else f"oran <= {ORAN_ESIK}"
        eksen.bar(konum, paylar, width=genislik, color=RENK[sira], label=etiket)
    eksen.set_xticks(range(len(dilimler)), [f"{dilim}\n(temiz -> kirli)" if dilim.startswith("1.") else dilim
                                           for dilim in dilimler])
    eksen.set_ylim(0, 1)
    eksen.set_ylabel("72 saatten sonra toparlanan pay")
    eksen.set_xlabel("istasyonun Kasim-Mart kuru hava asim orani, besli dilim")
    eksen.set_title("30 mm: toparlanma olcusu kirlilik seviyesine bagli mi?")
    eksen.axhline(0, color=YAZI2, lw=1)
    eksen.legend(fontsize=8)
    eksen.set_axisbelow(True)
    fig.savefig(yol("sekiller", "g22_olcu_kuru_seviye.png"), bbox_inches="tight")
    plt.close(fig)


def main():
    print("1/4 Veri okunuyor...")
    model = sorgu(f"SELECT * FROM '{yol('veri', 'model_veri.parquet')}' ORDER BY istasyon, tarih")
    bilgi = istasyon_bilgisi(model)
    kuru_seviye = kuru_seviye_grubu(bilgi)
    print("2/4 Asama 4 siniflari ve kuru seviye...")
    eski_tablo, eski_korelasyon, eski_n = eski_siniflar_ve_kuru_seviye(kuru_seviye)
    print("3/4 Iki modelin senaryo olasiliklari...")
    egim_katsayi = sorgu(f"SELECT * FROM '{yol('veri', 'lojistik_egim_katsayi.parquet')}'")
    ilceler, istasyonlar = sorted(model["ilce"].unique()), sorted(model["istasyon"].unique())
    _, adlar = tasarim_matrisi(model.head(1), ilceler, istasyonlar, istasyon_egimi=True)
    # Katsayi dosyasi ada gore sirali kaydedildi; matris sutun sirasina geri dizilir.
    egim_katsayi = egim_katsayi.set_index("ad").loc[adlar, "katsayi"].to_numpy()
    modeller = {"Asama 4": model_olasiliklari(model, bilgi, False, eski_modeli_kur(model)),
                "istasyon x yagis": model_olasiliklari(model, bilgi, True, egim_katsayi)}
    olasiliklar = olasilik_tablosu(bilgi, modeller)
    parquet_yaz(olasiliklar, "toparlanma_olasilik.parquet", "model, senaryo, istasyon")
    print("4/4 Iki olcuyle siniflar...")
    siniflar = iki_olcu_siniflari(olasiliklar, kuru_seviye)
    yeni = siniflar[siniflar["model"] == "istasyon x yagis"]
    capraz = pd.crosstab(yeni["mutlak_sinif"], yeni["goreli_sinif"]).reindex(index=SINIFLAR, columns=SINIFLAR,
                                                                               fill_value=0)
    metin = ("### Asama 4 (30 mm): sinif ve kesinlik, kuru seviye dilimine gore\n\n" + tablo_md(eski_tablo) +
             f"\nToparlanma gunu ile kuru seviye arasinda Spearman korelasyonu: {eski_korelasyon:.3f} "
             f"(istasyon {eski_n})\n"
             f"\n### 30 mm, iki olcu (mutlak: fark < {DELTA}; goreli: oran <= {ORAN_ESIK})\n\n" +
             tablo_md(sinif_sayilari(siniflar), 1) +
             "\n### Yeni model, 30 mm: mutlak sinif (satir) x goreli sinif (sutun)\n\n" +
             tablo_md(capraz.rename_axis("mutlak").reset_index()) +
             "\n### Yeni model, 30 mm: tipe gore\n\n" +
             tablo_md(tip_tablosu(yeni)) +
             "\n### Kuru seviye dilimine gore\n\n" + tablo_md(kuru_seviyeye_gore(siniflar)) +
             "\n### Toparlanma gunu ile kuru seviye: Spearman korelasyonu\n\n" + tablo_md(korelasyon_tablosu(siniflar)))
    metin_yaz(yol("cikti", "asama4", "g4b_olcu.md"), metin)
    sekil_ciz(siniflar)
    print(metin)


if __name__ == "__main__":
    main()
