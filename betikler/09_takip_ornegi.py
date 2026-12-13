"""Adim 9 (Asama 3, Gorev 2): Takip ornegi yanliligi.
Sorun: Asimdan sonra plaj daha sik yeniden olculuyor. Kirli gunler boylece veride fazla temsil edilebilir.
Okur : veri/ent_gun.parquet, veri/gun_yagis.parquet, veri/olay_olcum.parquet
Yazar: veri/takip_bayragi.parquet (her istasyon-gun icin takip_supheli), cikti/asama3/g2_takip.md,
       sekiller/g9_takip.png
Kullanim: python betikler/09_takip_ornegi.py   (once 02-04)
takip_supheli = ayni istasyonun onceki olcumu en fazla TAKIP_GUN gun once VE asim.
"""
import numpy as np
import pandas as pd

from ayarlar import ERKEN_GUN, GUN_ASIM_ESIGI, SIK_OLCUM_GUN, TAKIP_GUN, TOHUM_EGRI, TOHUM_IYILESME
from grafik import YAZI2, cizgi, plt
from ortak import (egri_verisi_hazirla, gun_egrisi, iyilesme_tablosu, kuru_referans_hesapla, metin_yaz,
                   parquet_yaz, sinif_sayilari, sorgu, tablo_md, yol)


def takip_bayragi_ekle(istasyon_gun):
    """Her olcum gununun onceki olcumunu bulur ve takip_supheli bayragini hesaplar."""
    tablo = istasyon_gun.sort_values(["istasyon", "tarih"]).copy()
    gruplar = tablo.groupby("istasyon")
    tarih = pd.to_datetime(tablo["tarih"])
    tablo["onceki_gun"] = (tarih - pd.to_datetime(gruplar["tarih"].shift(1))).dt.days
    tablo["onceki_asim"] = gruplar["asim"].shift(1)
    # Onceki olcumun asimi bilinmiyorsa (NaN) karsilastirma False verir; supheli sayilmaz.
    tablo["takip_supheli"] = (tablo["onceki_gun"] <= TAKIP_GUN) & (tablo["onceki_asim"] >= GUN_ASIM_ESIGI)
    return tablo[["istasyon", "tarih", "onceki_gun", "onceki_asim", "takip_supheli"]]


def secenekleri_hesapla(olay_olcum, gun_yagis):
    """Dort olcum seciminin egrisini ve iyilesme siniflarini hesaplar."""
    temiz_olcum = olay_olcum[~olay_olcum["takip_supheli"]]
    temiz_gun = gun_yagis[~gun_yagis["takip_supheli"]]
    onceki_temiz = olay_olcum[olay_olcum["onceki_olcum_asim"] < GUN_ASIM_ESIGI]
    # Supheliler yalniz yagis sonrasindan cikarilirsa kuru referans sismis kalir ve fark yapay olarak kuculur.
    # Bu yuzden asil secenekte iki taraftan da cikarilir; digeri Asama 2 ile karsilastirma icindir.
    secenekler = {"tum olcumler": (olay_olcum, gun_yagis),
                  "supheliler haric": (temiz_olcum, temiz_gun),
                  "onceki olcumu temiz olaylar": (onceki_temiz, gun_yagis),
                  "supheliler haric, referans ayni": (temiz_olcum, gun_yagis)}
    sonuclar = {}
    for ad, (olcumler, gunler) in secenekler.items():
        print(f"  secenek: {ad}")
        egri_verisi = egri_verisi_hazirla(olcumler, kuru_referans_hesapla(gunler))
        sonuclar[ad] = dict(egri=gun_egrisi(egri_verisi, np.random.default_rng(TOHUM_EGRI)),
                            iyilesme=iyilesme_tablosu(olcumler, gunler, "kis",
                                                      np.random.default_rng(TOHUM_IYILESME)))
    return sonuclar


def egri_tablosu(sonuclar):
    """Secenekleri alt alta, gun bazinda listeler."""
    parcalar = []
    for ad, sonuc in sonuclar.items():
        parca = sonuc["egri"][["gun", "n_olcum", "ham_oran", "kuru_ref", "fark", "fark_ga_alt", "fark_ga_ust",
                               "ist_medyan_fark"]].copy()
        parca.insert(0, "secenek", ad)
        parcalar.append(parca)
    return pd.concat(parcalar, ignore_index=True)


def siklik_tablosu(olay_olcum, takip):
    """Supheli olcumler gercekten takip mi? Zaten her gun olculen istasyonlarda bayrak takip anlamina gelmez."""
    aralik = takip.groupby("istasyon")["onceki_gun"].median()
    sik_istasyonlar = aralik[aralik <= SIK_OLCUM_GUN].index
    belirli = olay_olcum[olay_olcum["asim"].notna()].copy()
    sik_mi = belirli["istasyon"].isin(sik_istasyonlar)
    belirli["olcum_sikligi"] = np.where(sik_mi, f"sik (medyan aralik <= {SIK_OLCUM_GUN} gun)", "seyrek")
    ozet = belirli.groupby(["olcum_sikligi", "takip_supheli"]).agg(
        istasyon=("istasyon", "nunique"), olcum=("asim", "size"), asim_orani=("asim", "mean")).reset_index()
    ozet["grup_ici_pay"] = ozet["olcum"] / ozet.groupby("olcum_sikligi")["olcum"].transform("sum")
    return ozet


def sekil_ciz(sonuclar):
    """Istenen uc secenegin egrisini cizer."""
    fig, eksen = plt.subplots(figsize=(7, 4))
    for sira, ad in enumerate(["tum olcumler", "supheliler haric", "onceki olcumu temiz olaylar"]):
        egri = sonuclar[ad]["egri"]
        cizgi(eksen, egri.gun.values, egri.fark.values, sira, ad, egri.fark_ga_alt.values,
              egri.fark_ga_ust.values, son_etiket=False)
    eksen.axhline(0, color=YAZI2, lw=1)
    eksen.axvline(ERKEN_GUN, color=YAZI2, lw=1, ls=":")
    eksen.set_xticks(range(11))
    eksen.set_xlabel("olay bitisinden sonraki gun")
    eksen.set_ylabel("asim orani - kuru referans")
    eksen.set_title("Takip ornegi secimine gore istasyon ici fark (%95 GA)")
    eksen.legend(fontsize=8)
    fig.savefig(yol("sekiller", "g9_takip.png"), bbox_inches="tight")
    plt.close(fig)


def main():
    print("1/3 Takip bayragi hesaplaniyor...")
    istasyon_gun = sorgu(f"SELECT istasyon, tarih, asim FROM '{yol('veri', 'ent_gun.parquet')}' "
                         "ORDER BY istasyon, tarih")
    takip = takip_bayragi_ekle(istasyon_gun)
    parquet_yaz(takip, "takip_bayragi.parquet", "istasyon, tarih")
    print(f"  supheli: {takip['takip_supheli'].sum():,} / {len(takip):,} istasyon-gun")
    print("2/3 Egriler ve iyilesme siniflari...")
    olay_olcum = sorgu(f"SELECT * FROM '{yol('veri', 'olay_olcum.parquet')}' ORDER BY olay_id, tarih")
    gun_yagis = sorgu(f"SELECT * FROM '{yol('veri', 'gun_yagis.parquet')}' ORDER BY istasyon, tarih")
    bayrak = takip[["istasyon", "tarih", "takip_supheli"]]
    olay_olcum = olay_olcum.merge(bayrak, on=["istasyon", "tarih"], how="left", validate="many_to_one")
    gun_yagis = gun_yagis.merge(bayrak, on=["istasyon", "tarih"], how="left", validate="one_to_one")
    sonuclar = secenekleri_hesapla(olay_olcum, gun_yagis)
    print("3/3 Tablolar ve sekil yaziliyor...")
    siniflar = pd.DataFrame({ad: sinif_sayilari(sonuc["iyilesme"]["sinif"]) for ad, sonuc in sonuclar.items()})
    kuru = gun_yagis[gun_yagis["kuru"]]
    metin = (f"Takip supheli istasyon-gun: {takip['takip_supheli'].sum():,} / {len(takip):,}\n"
             f"Kuru gunlerde supheli payi: {kuru['takip_supheli'].mean():.3f}; supheli kuru gunlerde asim orani "
             f"{kuru.loc[kuru['takip_supheli'], 'asim'].mean():.3f}, digerlerinde "
             f"{kuru.loc[~kuru['takip_supheli'], 'asim'].mean():.3f}\n"
             "\n### Olay sonrasi olcumlerde bayrak ve olcum sikligi\n\n" +
             tablo_md(siklik_tablosu(olay_olcum, takip)) +
             "\n### Istasyon ici fark egrisi\n\n" + tablo_md(egri_tablosu(sonuclar)) +
             "\n### Iyilesme siniflari (Kasim-Mart, nokta tahmini)\n\n" +
             tablo_md(siniflar.reset_index(names="sinif")))
    metin_yaz(yol("cikti", "asama3", "g2_takip.md"), metin)
    sekil_ciz(sonuclar)
    print(metin)


if __name__ == "__main__":
    main()
