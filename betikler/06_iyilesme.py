"""Adim 6 (Gorev 7): Istasyon bazinda iyilesme gunu (on hesap).
Okur : veri/olay_olcum.parquet, veri/gun_yagis.parquet, veri/istasyon_tipi.parquet, veri/ent_gun.parquet,
       cikti/istasyon_ozet.csv (fizibilitenin 296 istasyonuyla karsilastirma icin)
Yazar: veri/iyilesme.parquet, cikti/asama2/g7.md, sekiller/g7_iyilesme_gunu.png
Kullanim: python betikler/06_iyilesme.py
Tanimlar (hesaplar ortak.py icinde, esikler ayarlar.py icinde)
  karsilastirilabilir istasyon: 0-3. gunde VE 4-10. gunde olcumu olan >= MIN_OLAY bagimsiz olay
  ana analiz   : Kasim-Mart olaylari, Kasim-Mart kuru hava referansi
  iyilesme gunu: asim oraninin kuru referansin Wilson %95 ust sinirina indigi ILK degerlendirilebilir gun;
                 hic yoksa 11 (">10")
  kalici donus : sonraki butun degerlendirilebilir gunlerde de kuru duzeyde kalinan ilk gun (duyarlilik)
  belirsiz     : kuru gun < MIN_KURU veya olay < MIN_OLAY veya 0-4. gunlerden < 3'u degerlendirilebilir
  bootstrap    : olaylar (kume) ve kuru gunler yeniden orneklenir, %2,5-%97,5 yuzdelik
  sinif        : <=2 -> 72 saatten once; 3 -> 72 saatte; >=4 -> 72 saatten sonra
"""
import numpy as np
import pandas as pd

from ayarlar import BOOT_IYILESME, MIN_OLAY, TOHUM_IYILESME
from grafik import RENK, YAZI2, plt
from ortak import SINIF_SIRASI, iyilesme_tablosu, metin_yaz, parquet_yaz, sinif_sayilari, sorgu, yol


def iyilesmeyi_hesapla(olay_olcum, gun_yagis):
    """Kis (ana analiz) ve tum yil senaryolarini ayni rastgele akisla hesaplar."""
    rastgele = np.random.default_rng(TOHUM_IYILESME)
    senaryolar = []
    for mevsim in ["kis", "tum_yil"]:
        print(f"  senaryo: {mevsim}")
        senaryolar.append(iyilesme_tablosu(olay_olcum, gun_yagis, mevsim, rastgele).assign(senaryo=mevsim))
    return pd.concat(senaryolar, ignore_index=True)


def istasyon_bilgisi_ekle(iyilesme, eski_istasyonlar):
    """Istasyon tipi, plaj adi, ilce ve fizibilite kumesinde olma bilgisini ekler."""
    tip = sorgu(f"SELECT istasyon, dere_drenaj FROM '{yol('veri', 'istasyon_tipi.parquet')}' ORDER BY istasyon")
    adlar = sorgu(f"""SELECT istasyon, ANY_VALUE(plaj_adi) plaj_adi, ANY_VALUE(ilce) ilce
                      FROM '{yol('veri', 'ent_gun.parquet')}' GROUP BY 1 ORDER BY 1""")
    tablo = iyilesme.merge(tip, on="istasyon", how="left").merge(adlar, on="istasyon", how="left")
    tablo["eski296"] = tablo["istasyon"].isin(eski_istasyonlar)
    return tablo


def sayi_tablosu_md(tablo, ilk_sutun):
    """Indeksli tabloyu Markdown'a cevirir; sayilar yuvarlanmadan yazilir."""
    metin = tablo.reset_index().rename(columns={"index": ilk_sutun}).astype(str)
    satirlar = ["| " + " | ".join(metin.columns) + " |", "|" + "---|" * len(metin.columns)]
    satirlar += ["| " + " | ".join(satir) + " |" for satir in metin.values.tolist()]
    return "\n".join(satirlar) + "\n"


def capraz_sayim(satir, sutun):
    """Iki sutunun capraz sayimi."""
    return pd.crosstab(satir, sutun).astype(int)


def rapor_metni(iyilesme, eski_istasyonlar):
    """g7.md icerigini ve belirsiz olmayan istasyonlarin gun dagilimini kurar."""
    kis = iyilesme[iyilesme["senaryo"] == "kis"]
    tum_yil = iyilesme[iyilesme["senaryo"] == "tum_yil"]
    istasyonlar = set(kis["istasyon"])
    siniflar = pd.DataFrame({
        "kis: nokta": sinif_sayilari(kis["sinif"]),
        "kis: GA": sinif_sayilari(kis["ga_sinif"]),
        "kis, eski 296 alt kumesi: nokta": sinif_sayilari(kis.loc[kis["eski296"], "sinif"]),
        "tum yil: nokta": sinif_sayilari(tum_yil["sinif"]),
        "tum yil: GA": sinif_sayilari(tum_yil["ga_sinif"]),
        "kis: kalici donus": sinif_sayilari(kis["kalici_sinif"])})
    tip_adi = kis["dere_drenaj"].map({True: "dere/drenaj", False: "plaj noktasi"})
    var_olan = [sinif for sinif in SINIF_SIRASI if sinif in kis["sinif"].unique()]
    tipler = capraz_sayim(kis["sinif"], tip_adi).reindex(var_olan)
    ilceler = capraz_sayim(kis["ilce"], kis["sinif"])[var_olan]
    belirli = kis[~kis["belirsiz"]].sort_values(["gun", "istasyon"])
    gun_dagilimi = belirli["gun"].value_counts().sort_index()
    ornek_sutunlari = ["istasyon", "plaj_adi", "ilce", "n_olay", "n_kuru", "p0", "p0_ga_ust", "r0", "r1", "r2",
                       "r3", "r4", "gun", "ga_alt", "ga_ust", "kalici_gun"]
    ornekler = pd.concat([belirli.head(5), belirli.tail(8)])[ornek_sutunlari].round(3)
    metin = (f"Karsilastirilabilir istasyon (>= {MIN_OLAY} olayda 0-3. ve 4-10. gun olcumu): {len(istasyonlar)} "
             f"(fizibilitedeki 296 ile kesisim: {len(istasyonlar & eski_istasyonlar)}; eski 296'dan yeni kumede "
             f"olmayan: {len(eski_istasyonlar - istasyonlar)})\nBootstrap tekrar: {BOOT_IYILESME}\n"
             "\n### Sinif sayilari\n\n" + sayi_tablosu_md(siniflar, "sinif") +
             "\n### Kis senaryosu: istasyon tipine gore\n\n" + sayi_tablosu_md(tipler, "sinif") +
             "\n### Kis senaryosu: belirsiz olmayan istasyonlarda iyilesme gunu dagilimi "
             "(11 = 10 gunde donmedi)\n\n" + sayi_tablosu_md(gun_dagilimi.rename("istasyon"), "gun") +
             "\n### Kis senaryosu: ilceye gore\n\n" + sayi_tablosu_md(ilceler, "ilce") +
             "\n### Ornek istasyonlar (en erken 5 ve en gec 8)\n\n" +
             sayi_tablosu_md(ornekler.set_index("istasyon"), "istasyon"))
    return metin, gun_dagilimi


def sekil_ciz(gun_dagilimi):
    """Iyilesme gunu dagilimini, 72 saatin oncesi ve sonrasi ayri renklerle cizer."""
    gunler = np.arange(12)
    sayilar = gun_dagilimi.reindex(gunler, fill_value=0).values
    renkler = [RENK[2] if gun <= 2 else (RENK[3] if gun == 3 else RENK[1]) for gun in gunler]
    fig, ax = plt.subplots(figsize=(7, 3.6))
    ax.bar(gunler, sayilar, color=renkler, width=0.8, edgecolor="white", linewidth=2)
    for gun, sayi in zip(gunler, sayilar):
        if sayi:
            ax.text(gun, sayi, str(sayi), ha="center", va="bottom", fontsize=8, color=YAZI2)
    ax.set_xticks(gunler, [str(gun) for gun in range(11)] + [">10"])
    ust = max(sayilar)
    for sinir in (2.5, 3.5):
        ax.axvline(sinir, color=YAZI2, lw=1, ls=":")
    for konum, yazi in [(1, "72 saatten once"), (3, "72 s"), (7, "72 saatten sonra")]:
        ax.text(konum, ust * 1.13, yazi, ha="center", fontsize=8, color=YAZI2)
    ax.set_xlabel("iyilesme gunu (nokta tahmini)")
    ax.set_ylabel("istasyon")
    ax.set_title("Kasim-Mart olaylari: istasyonlarin kuru referansa donus gunu "
                 f"(belirsiz olmayan n={int(sayilar.sum())})")
    ax.set_ylim(0, ust * 1.2)
    ax.set_axisbelow(True)
    fig.savefig(yol("sekiller", "g7_iyilesme_gunu.png"), bbox_inches="tight")
    plt.close(fig)


def main():
    print("1/3 Girdiler okunuyor...")
    olay_olcum = sorgu(f"SELECT * FROM '{yol('veri', 'olay_olcum.parquet')}' ORDER BY olay_id, tarih")
    gun_yagis = sorgu(f"SELECT * FROM '{yol('veri', 'gun_yagis.parquet')}' ORDER BY istasyon, tarih")
    fizibilite = pd.read_csv(yol("cikti", "istasyon_ozet.csv"))
    eski_istasyonlar = set(fizibilite.loc[fizibilite["n_karsilastirma_olay"] >= MIN_OLAY, "istasyon"])
    print("2/3 Iyilesme gunleri hesaplaniyor...")
    iyilesme = istasyon_bilgisi_ekle(iyilesmeyi_hesapla(olay_olcum, gun_yagis), eski_istasyonlar)
    parquet_yaz(iyilesme, "iyilesme.parquet", "senaryo, istasyon")
    print("3/3 Tablo ve sekil yaziliyor...")
    metin, gun_dagilimi = rapor_metni(iyilesme, eski_istasyonlar)
    metin_yaz(yol("cikti", "asama2", "g7.md"), metin)
    sekil_ciz(gun_dagilimi)
    print(metin)


if __name__ == "__main__":
    main()
