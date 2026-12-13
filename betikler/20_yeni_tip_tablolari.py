"""Adim 20 (Asama 4, Gorev 0): Asama 2 tablolarinin son ayarlarla yeniden hesabi.
Uc senaryoyu ayni tanimlarla hesaplar ve yan yana koyar:
  eski       : ham yagis serisi, eslesen butun istasyonlar, eski otomatik dere/drenaj bayragi (Asama 2)
  ara        : dogrulanmis yagis serisi, eslesen butun istasyonlar (yalniz yagisin etkisini gosterir)
  yeni       : dogrulanmis yagis serisi, plaj_disi istasyonlar haric, son istasyon tipi
Okur : veri/yagis_gunluk.parquet, veri/yagis_gunluk_dogrulanmis.parquet, veri/ent_gun.parquet,
       veri/istasyon_tipi.parquet, cikti/istasyon_tipi_kontrol.csv
Yazar: cikti/asama4/g0_kuru_referans.md (Asama 2 Gorev 4), cikti/asama4/g0_gun_egrisi.md (Gorev 5),
       cikti/asama4/g0_iyilesme.md (Gorev 7), sekiller/g11_eski_yeni.png
Kullanim: python betikler/20_yeni_tip_tablolari.py
"""
import numpy as np
import pandas as pd

from ayarlar import (ERKEN_GUN, ILK_YAGIS_KURU_GUN, MIKTAR_SINIRLARI, MIN_IST_GUN, MIN_KATMAN_ISTASYON, MIN_KURU,
                     TOHUM_EGRI)
from grafik import YAZI2, cizgi, plt
from ortak import (gun_egrisi, ilk_yagis_durumu, istasyon_tipleri, kuru_referans_hesapla, metin_yaz,
                   senaryo_calistir, sinif_sayilari, sorgu, tablo_md, yol)

MIKTAR_ADLARI = ["2,5-10 mm", "10-25 mm", ">=25 mm"]


def tipleri_oku():
    """Eski otomatik bayragi ve son tipi, istasyon numarasiyla indekslenmis iki seri olarak verir."""
    bayrak = sorgu(f"SELECT istasyon, dere_drenaj FROM '{yol('veri', 'istasyon_tipi.parquet')}' ORDER BY istasyon")
    eski_tip = bayrak.set_index("istasyon")["dere_drenaj"].map({True: "dere/drenaj", False: "plaj noktasi"})
    son = istasyon_tipleri()
    yeni_tip = son.set_index("istasyon")["tip"].astype(str)
    plaj_disi = set(son.loc[son["plaj_disi"] == 1, "istasyon"])
    return eski_tip, yeni_tip, plaj_disi


def senaryolari_hesapla(plaj_disi):
    """Uc senaryonun butun ara tablolarini hesaplar."""
    olcumler = sorgu(f"SELECT * FROM '{yol('veri', 'ent_gun.parquet')}' ORDER BY istasyon, tarih")
    plaj_olcumleri = olcumler[~olcumler["istasyon"].isin(plaj_disi)]
    girdiler = {"eski": ("yagis_gunluk.parquet", olcumler),
                "ara": ("yagis_gunluk_dogrulanmis.parquet", olcumler),
                "yeni": ("yagis_gunluk_dogrulanmis.parquet", plaj_olcumleri)}
    sonuclar = {}
    for ad, (yagis_dosyasi, senaryo_olcumleri) in girdiler.items():
        print(f"  senaryo: {ad}")
        yagis = sorgu(f"SELECT istasyon, tarih, yagis_mm FROM '{yol('veri', yagis_dosyasi)}' "
                      "ORDER BY istasyon, tarih")
        # Olaylar yagis serisinden bulunur; plaj disi istasyonlar seride kalirsa olay sayisina karisir.
        yagis = yagis[yagis["istasyon"].isin(senaryo_olcumleri["istasyon"].unique())]
        sonuclar[ad] = senaryo_calistir(yagis, senaryo_olcumleri)
    return sonuclar


def katmanlari_ekle(sonuc, tipler):
    """Egri verisine yagis miktari, ilk yagis, istasyon tipi ve ilce sutunlarini ekler."""
    ilceler = sonuc["gun_yagis"].groupby("istasyon")["ilce"].first()
    veri = sonuc["egri_verisi"].copy()
    veri["miktar"] = pd.cut(veri["toplam_mm"], MIKTAR_SINIRLARI + [np.inf], right=False, labels=MIKTAR_ADLARI)
    durum = ilk_yagis_durumu(veri["onceki_kuru_gun"], veri["kuru_sayim_kesik"])
    # Durumu bilinmeyen birkac olcum bos kalir ve ilk yagis katmanlarina girmez.
    veri["ilk_yagis"] = durum.map({1: f"ilk yagis (>={ILK_YAGIS_KURU_GUN} kuru gun)", 0: "diger yagislar"})
    veri["tip"] = veri["istasyon"].map(tipler)
    veri["ilce"] = veri["istasyon"].map(ilceler)
    return veri


# ---------------------------------------------------------------- Gorev 4: kuru referans
def mevsim_ozeti(sonuclar):
    """Her senaryoda mevsime gore kuru hava asim orani."""
    satirlar = []
    for ad, sonuc in sonuclar.items():
        referans = kuru_referans_hesapla(sonuc["gun_yagis"])
        for mevsim in ["tum", "yaz", "kis"]:
            secili = referans[referans["mevsim"] == mevsim]
            yeterli = secili[secili["n_kuru"] >= MIN_KURU]
            satirlar.append(dict(mevsim=mevsim, senaryo=ad, istasyon=len(secili),
                                 yeterli_istasyon=len(yeterli), kuru_gun=int(secili["n_kuru"].sum()),
                                 havuz_oran=secili["asim_k"].sum() / secili["n_kuru"].sum(),
                                 istasyon_medyan=yeterli["p0"].median(), ceyrek1=yeterli["p0"].quantile(0.25),
                                 ceyrek3=yeterli["p0"].quantile(0.75), p0_sifir=int((yeterli["p0"] == 0).sum())))
    return pd.DataFrame(satirlar).sort_values("mevsim", kind="stable", ignore_index=True)


def tip_referansi(sonuc, tipler):
    """Istasyon tipine ve mevsime gore kuru referansin dagilimi."""
    referans = kuru_referans_hesapla(sonuc["gun_yagis"])
    yeterli = referans[referans["n_kuru"] >= MIN_KURU].copy()
    yeterli["tip"] = yeterli["istasyon"].map(tipler)
    gruplar = yeterli.groupby(["mevsim", "tip"])["p0"]
    ozet = gruplar.describe()[["count", "50%", "75%"]].reset_index()
    ozet.columns = ["mevsim", "tip", "istasyon", "medyan", "ceyrek3"]
    return ozet.astype({"istasyon": int})


def kuru_yagisli_ozeti(sonuclar):
    """Kuru ve yagisli gunlerde havuzlanmis asim orani."""
    parcalar = []
    for ad, sonuc in sonuclar.items():
        gunler = sonuc["gun_yagis"]
        gunler = gunler[gunler["asim"].notna() & ~gunler["kuru_bilinmiyor"]]
        ozet = gunler.groupby(["mevsim", "kuru"])["asim"].agg(["size", "mean"]).reset_index()
        ozet["kosul"] = np.where(ozet["kuru"], "kuru", "yagisli")
        ozet = ozet.set_index(["mevsim", "kosul"])[["size", "mean"]]
        ozet.columns = [f"{ad}: istasyon-gun", f"{ad}: asim orani"]
        parcalar.append(ozet)
    return pd.concat(parcalar, axis=1).reset_index()


def kuru_referans_metni(sonuclar, eski_tip, yeni_tip):
    """Gorev 4 tablolarini birlestirir."""
    return ("### Kuru hava referansi (mevsime gore)\n\n" + tablo_md(mevsim_ozeti(sonuclar)) +
            "\n### Kuru ve yagisli gunlerde havuzlanmis asim orani\n\n" + tablo_md(kuru_yagisli_ozeti(sonuclar)) +
            f"\n### Istasyon tipine gore, eski bayrak (senaryo: eski; >= {MIN_KURU} kuru gun)\n\n" +
            tablo_md(tip_referansi(sonuclar["eski"], eski_tip)) +
            f"\n### Istasyon tipine gore, son tip (senaryo: yeni; >= {MIN_KURU} kuru gun)\n\n" +
            tablo_md(tip_referansi(sonuclar["yeni"], yeni_tip)))


# ---------------------------------------------------------------- Gorev 5: gun egrisi
def ana_egri_tablosu(sonuclar):
    """Butun olaylarda gun bazinda fark, guven araligi ve istasyon medyani."""
    parcalar = []
    for ad, sonuc in sonuclar.items():
        egri = sonuc["egri"].set_index("gun")
        egri = egri[["n_olcum", "ham_oran", "kuru_ref", "fark", "fark_ga_alt", "fark_ga_ust", "ist_medyan_fark"]]
        parcalar.append(egri.add_prefix(f"{ad}: "))
    return pd.concat(parcalar, axis=1).reset_index()


def katman_egrileri(veri, sutun):
    """Bir sutunun her degeri icin ayri gun egrisi."""
    parcalar = []
    for deger, grup in veri.groupby(sutun, observed=True):
        # Birkac istasyonluk katmanda bootstrap araligi anlamsiz derecede dar cikiyor.
        if grup["istasyon"].nunique() < MIN_KATMAN_ISTASYON:
            print(f"  atlanan katman: {sutun} = {deger} ({grup['istasyon'].nunique()} istasyon, {len(grup)} olcum)")
            continue
        egri = gun_egrisi(grup, np.random.default_rng(TOHUM_EGRI))
        egri.insert(0, sutun, str(deger))
        parcalar.append(egri)
    return pd.concat(parcalar, ignore_index=True)


def katman_karsilastirmasi(eski_egri, yeni_egri, sutun):
    """Ayni katmanlari olan iki senaryoyu yan yana koyar."""
    sutunlar = ["n_olcum", "fark", "fark_ga_alt", "fark_ga_ust", "ist_medyan_fark"]
    eski = eski_egri.set_index([sutun, "gun"])[sutunlar].add_prefix("eski: ")
    yeni = yeni_egri.set_index([sutun, "gun"])[sutunlar].add_prefix("yeni: ")
    return eski.join(yeni, how="outer", sort=False).reset_index()


def ilce_tablosu(eski_veri, yeni_veri):
    """Ilcelerin gun gruplarina gore ortalama farki, eski ve yeni yan yana."""
    parcalar = []
    for ad, veri in [("eski", eski_veri), ("yeni", yeni_veri)]:
        gruplu = veri.assign(gun_grubu=pd.cut(veri["gun"], [-1, 1, 3, 6, 10], labels=["0-1", "2-3", "4-6", "7-10"]))
        farklar = gruplu.pivot_table(index="ilce", columns="gun_grubu", values="fark", aggfunc="mean", observed=True)
        farklar.columns = [f"{ad}: gun {grup}" for grup in farklar.columns]
        farklar.insert(0, f"{ad}: olcum", gruplu.groupby("ilce").size())
        parcalar.append(farklar)
    tablo = pd.concat(parcalar, axis=1).sort_values("yeni: olcum", ascending=False)
    return tablo.rename_axis("ilce").reset_index()


def egri_metni(sonuclar, eski_tip, yeni_tip):
    """Gorev 5 tablolarini birlestirir."""
    eski_veri = katmanlari_ekle(sonuclar["eski"], eski_tip)
    yeni_veri = katmanlari_ekle(sonuclar["yeni"], yeni_tip)
    sayilar = []
    for ad, sonuc in sonuclar.items():
        veri = sonuc["egri_verisi"]
        sayilar.append(dict(senaryo=ad, bagimsiz_olay=len(sonuc["olaylar"]), egri_olcumu=len(veri),
                            istasyon=veri["istasyon"].nunique(), istasyon_olay=veri["olay_id"].nunique()))
    metin = ("### Veri buyuklugu\n\n" + tablo_md(pd.DataFrame(sayilar)) +
             f"\n### Butun olaylar (ist_medyan_fark: gunde >= {MIN_IST_GUN} olcumu olan istasyonlarin medyani)\n\n" +
             tablo_md(ana_egri_tablosu(sonuclar)))
    for sutun, baslik in [("miktar", "Yagis miktari"), ("ilk_yagis", "Sezonun ilk yagisi")]:
        tablo = katman_karsilastirmasi(katman_egrileri(eski_veri, sutun), katman_egrileri(yeni_veri, sutun), sutun)
        metin += f"\n### {baslik}\n\n" + tablo_md(tablo)
    tip_sutunlari = ["tip", "gun", "n_olcum", "ham_oran", "kuru_ref", "fark", "fark_ga_alt", "fark_ga_ust",
                     "ist_medyan_fark"]
    yeni_tip_egrisi = katman_egrileri(yeni_veri, "tip")
    metin += ("\n### Istasyon tipi, eski bayrak (senaryo: eski)\n\n" +
              tablo_md(katman_egrileri(eski_veri, "tip")[tip_sutunlari]) +
              "\n### Istasyon tipi, son tip (senaryo: yeni)\n\n" + tablo_md(yeni_tip_egrisi[tip_sutunlari]) +
              "\n### Ilceye gore ortalama fark\n\n" + tablo_md(ilce_tablosu(eski_veri, yeni_veri)))
    return metin, yeni_tip_egrisi


# ---------------------------------------------------------------- Gorev 7: iyilesme gunu
def sinif_kirilimi(sonuclar, sutun):
    """Senaryolarin sinif sayilarini yan yana koyar."""
    sayilar = {ad: sinif_sayilari(sonuc["iyilesme"][sutun]) for ad, sonuc in sonuclar.items()}
    return pd.DataFrame(sayilar).reset_index(names="sinif")


def gun_dagilimi(sonuclar):
    """Belirsiz olmayan istasyonlarin iyilesme gunu dagilimi."""
    dagilimlar = {}
    for ad, sonuc in sonuclar.items():
        belirli = sonuc["iyilesme"][~sonuc["iyilesme"]["belirsiz"]]
        dagilimlar[ad] = belirli["gun"].astype(int).value_counts()
    return pd.DataFrame(dagilimlar).fillna(0).astype(int).sort_index().rename_axis("gun").reset_index()


def grup_siniflari(sonuc, gruplar, grup_adi):
    """Iyilesme siniflarinin istasyon tipi veya ilce kirilimi ve grubun medyan gunu."""
    iyilesme = sonuc["iyilesme"].copy()
    iyilesme[grup_adi] = iyilesme["istasyon"].map(gruplar)
    sayilar = pd.crosstab(iyilesme[grup_adi], iyilesme["sinif"])
    belirli = iyilesme[~iyilesme["belirsiz"]]
    sayilar["medyan gun"] = belirli.groupby(grup_adi)["gun"].median()
    return sayilar.reset_index()


def iyilesme_metni(sonuclar, eski_tip, yeni_tip):
    """Gorev 7 tablolarini birlestirir."""
    ozet = []
    for ad, sonuc in sonuclar.items():
        iyilesme = sonuc["iyilesme"]
        belirli = iyilesme[~iyilesme["belirsiz"]]
        ozet.append(dict(senaryo=ad, karsilastirilabilir_istasyon=len(iyilesme), belirsiz_olmayan=len(belirli),
                         medyan_gun=belirli["gun"].median(), ceyrek1=belirli["gun"].quantile(0.25),
                         ceyrek3=belirli["gun"].quantile(0.75)))
    ilceler = sonuclar["yeni"]["gun_yagis"].groupby("istasyon")["ilce"].first()
    return ("### Ozet (Kasim-Mart)\n\n" + tablo_md(pd.DataFrame(ozet), 1) +
            "\n### Sinif sayilari, nokta tahmini\n\n" + tablo_md(sinif_kirilimi(sonuclar, "sinif")) +
            "\n### Sinif sayilari, bootstrap araligi\n\n" + tablo_md(sinif_kirilimi(sonuclar, "ga_sinif")) +
            "\n### Sinif sayilari, kalici donus\n\n" + tablo_md(sinif_kirilimi(sonuclar, "kalici_sinif")) +
            "\n### Iyilesme gunu dagilimi (11 = 10 gunde donmedi)\n\n" + tablo_md(gun_dagilimi(sonuclar)) +
            "\n### Istasyon tipine gore, eski bayrak (senaryo: eski)\n\n" +
            tablo_md(grup_siniflari(sonuclar["eski"], eski_tip, "tip"), 1) +
            "\n### Istasyon tipine gore, son tip (senaryo: yeni)\n\n" +
            tablo_md(grup_siniflari(sonuclar["yeni"], yeni_tip, "tip"), 1) +
            "\n### Ilceye gore (senaryo: yeni)\n\n" + tablo_md(grup_siniflari(sonuclar["yeni"], ilceler, "ilce"), 1))


def sekil_ciz(sonuclar, tip_egrisi):
    """Solda eski ve yeni istasyon medyani, sagda son tiplere gore ortalama fark."""
    fig, (sol, sag) = plt.subplots(1, 2, figsize=(10, 3.8))
    for sira, ad in enumerate(["eski", "yeni"]):
        egri = sonuclar[ad]["egri"]
        cizgi(sol, egri.gun.values, egri.ist_medyan_fark.values, sira, ad, son_etiket=False)
    for sira, tip in enumerate(["acik_plaj", "dere_drenaj", "kapali_koy"]):
        egri = tip_egrisi[tip_egrisi["tip"] == tip]
        cizgi(sag, egri.gun.values, egri.fark.values, sira, tip, egri.fark_ga_alt.values,
              egri.fark_ga_ust.values, son_etiket=False)
    for eksen, baslik in [(sol, "Istasyon medyani: eski ve yeni ayar"),
                          (sag, "Son tipe gore ortalama fark (%95 GA)")]:
        eksen.axhline(0, color=YAZI2, lw=1)
        eksen.axvline(ERKEN_GUN, color=YAZI2, lw=1, ls=":")
        eksen.set_title(baslik)
        eksen.set_xlabel("olay bitisinden sonraki gun")
        eksen.set_xticks(range(11))
        eksen.legend(fontsize=8)
    sol.set_ylabel("asim orani - kuru referans")
    fig.savefig(yol("sekiller", "g11_eski_yeni.png"), bbox_inches="tight")
    plt.close(fig)


def main():
    print("1/3 Istasyon tipleri okunuyor...")
    eski_tip, yeni_tip, plaj_disi = tipleri_oku()
    print("2/3 Senaryolar hesaplaniyor...")
    sonuclar = senaryolari_hesapla(plaj_disi)
    print("3/3 Tablolar ve sekil yaziliyor...")
    referans_metni = kuru_referans_metni(sonuclar, eski_tip, yeni_tip)
    gun_metni, yeni_tip_egrisi = egri_metni(sonuclar, eski_tip, yeni_tip)
    gunler_metni = iyilesme_metni(sonuclar, eski_tip, yeni_tip)
    metin_yaz(yol("cikti", "asama4", "g0_kuru_referans.md"), referans_metni)
    metin_yaz(yol("cikti", "asama4", "g0_gun_egrisi.md"), gun_metni)
    metin_yaz(yol("cikti", "asama4", "g0_iyilesme.md"), gunler_metni)
    sekil_ciz(sonuclar, yeni_tip_egrisi)
    print(referans_metni + gun_metni + gunler_metni)


if __name__ == "__main__":
    main()
