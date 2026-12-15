"""Adim 28 (Asama 4b, Gorev 3): Toparlanma gununun esige duyarliligi, istasyon tipi x yagis senaryosu.
Okur : veri/toparlanma_olasilik.parquet (27)
Yazar: cikti/asama4/g4b_esik.md, sekiller/g23_esik_duyarlilik.png
Kullanim: python betikler/28_esik_duyarlilik.py   (once 27)
Model: istasyona ozel yagis etkili lojistik model (26). Her esikte her istasyonun toparlanma gunu bulunur,
sonra tip x senaryo grubunun medyani alinir. 11 = 10 gunde donmedi.
"""
import numpy as np
import pandas as pd

from ayarlar import DELTA, DELTA_DUYARLILIK, KURAL_GUN, ORAN_ESIK, ORAN_ESIK_DUYARLILIK, SENARYOLAR
from grafik import RENK, YAZI2, plt
from ortak import GUN_SAYISI, metin_yaz, oran_toparlanma_gunu, sorgu, tablo_md, toparlanma_gunu, yol

TIPLER = ["acik_plaj", "dere_drenaj", "kapali_koy"]  # 4 istasyonluk "belirsiz" tip grup sonucu vermez
SENARYO_ADLARI = [ad for ad, _, _ in SENARYOLAR]


def esik_listesi():
    """(sutun adi, olcu, esik) uclusu; ana ayar ortada."""
    esikler = [(f"fark < {delta:g}", "mutlak", delta) for delta in sorted(DELTA_DUYARLILIK + [DELTA])]
    esikler += [(f"oran <= {oran:g}", "goreli", oran) for oran in sorted(ORAN_ESIK_DUYARLILIK + [ORAN_ESIK])]
    return esikler


def toparlanma_gunleri(olasiliklar):
    """Her istasyon ve senaryo icin, her esikte toparlanma gunu."""
    gun_sutunlari = [f"p_gun{gun}" for gun in range(GUN_SAYISI)]
    olasilik = olasiliklar[gun_sutunlari].to_numpy()
    kuru = olasiliklar["p_kuru"].to_numpy()
    gunler = olasiliklar[["istasyon", "tip", "senaryo"]].copy()
    for ad, olcu, esik in esik_listesi():
        if olcu == "mutlak":
            gunler[ad] = toparlanma_gunu(olasilik - kuru[:, None], esik)
        else:
            gunler[ad] = oran_toparlanma_gunu(olasilik, kuru, esik)
    return gunler


def medyan_tablosu(gunler):
    """Tip x senaryo: her esikte medyan gun, en kucuk-en buyuk arasi ve 72 saate gore sinifin degisip degismedigi."""
    esik_adlari = [ad for ad, _, _ in esik_listesi()]
    secili = gunler[gunler["tip"].isin(TIPLER)]
    tablo = secili.groupby(["tip", "senaryo"])[esik_adlari].median()
    tablo["istasyon"] = secili.groupby(["tip", "senaryo"]).size()
    tablo["en_kucuk"], tablo["en_buyuk"] = tablo[esik_adlari].min(axis=1), tablo[esik_adlari].max(axis=1)
    siniflar = np.sign(tablo[esik_adlari] - KURAL_GUN)  # -1: once, 0: 72 saatte, 1: sonra
    tablo["72_saat_sinifi_ayni"] = np.where(siniflar.nunique(axis=1) == 1, "evet", "hayir")
    # Sinif tek bir esikte bile degisince "hayir" cikar; kac esigin 72 saati astigini saymak daha cok bilgi verir.
    tablo["72_saatten_sonra_esik"] = (siniflar == 1).sum(axis=1)
    tablo = tablo.reset_index()
    tablo["senaryo"] = pd.Categorical(tablo["senaryo"], SENARYO_ADLARI)
    return tablo.sort_values(["tip", "senaryo"]).astype({"senaryo": str})


def sira_tablosu(medyanlar):
    """Her esikte tip x senaryo gruplarinin siralamasi ana esiktekiyle ne kadar uyusuyor (Spearman)."""
    esik_adlari = [ad for ad, _, _ in esik_listesi()]
    ana = f"fark < {DELTA:g}"
    korelasyon = medyanlar[esik_adlari].corr(method="spearman")[ana]
    return korelasyon.rename("ana_esikle_spearman").rename_axis("esik").reset_index()


def sekil_ciz(medyanlar):
    """Her tip x senaryo icin alti esikteki medyan gun."""
    esikler = esik_listesi()
    fig, eksenler = plt.subplots(1, len(TIPLER), figsize=(11, 3.8), sharey=True)
    for eksen, tip in zip(eksenler, TIPLER):
        grup = medyanlar[medyanlar["tip"] == tip]
        for sira, (ad, olcu, _) in enumerate(esikler):
            isaret = "o" if olcu == "mutlak" else "s"
            konum = np.arange(len(grup)) + (sira - 2.5) * 0.12
            eksen.scatter(konum, grup[ad], color=RENK[sira], marker=isaret, label=ad, s=22, zorder=3)
        eksen.axhline(KURAL_GUN, color=YAZI2, lw=1, ls=":")
        eksen.set_xticks(range(len(grup)), grup["senaryo"], rotation=20, fontsize=8)
        eksen.set_title(tip)
    eksenler[0].set_ylabel("medyan toparlanma gunu (11 = donmedi)")
    eksenler[-1].legend(fontsize=7, loc="upper left")
    fig.savefig(yol("sekiller", "g23_esik_duyarlilik.png"), bbox_inches="tight")
    plt.close(fig)


def main():
    print("1/2 Olasiliklar okunuyor...")
    olasiliklar = sorgu(f"""SELECT * FROM '{yol('veri', 'toparlanma_olasilik.parquet')}'
                            WHERE model = 'istasyon x yagis' ORDER BY senaryo, istasyon""")
    print("2/2 Esikler hesaplaniyor...")
    medyanlar = medyan_tablosu(toparlanma_gunleri(olasiliklar))
    metin = ("### Medyan toparlanma gunu, tip x senaryo x esik (istasyona ozel yagis etkili model)\n\n" +
             tablo_md(medyanlar, 1) +
             "\n### Gruplarin siralamasi esikten esige korunuyor mu?\n\n" + tablo_md(sira_tablosu(medyanlar)))
    metin_yaz(yol("cikti", "asama4", "g4b_esik.md"), metin)
    sekil_ciz(medyanlar)
    print(metin)


if __name__ == "__main__":
    main()
