"""Adim 8 (Asama 3, Gorev 1): Yagis gunu hizalamasinin sonuclara etkisi.
Uc yagis serisiyle ayni hesabi yapar ve yan yana koyar:
  ham         : 03'un ana serisi (Asama 2), tarihler GHCN'de yazdigi gibi
  obs         : sabah okunan BUTUN olcumler bir gun geri alinmis
  dogrulanmis : yalniz havaalani karsilastirmasinda kaymis cikan kaynaklar geri alinmis (07 betigi)
Okur : veri/yagis_gunluk.parquet, veri/yagis_gunluk_obs.parquet, veri/yagis_gunluk_dogrulanmis.parquet,
       veri/kaynak_gecikme.parquet, veri/ent_gun.parquet
Yazar: cikti/asama3/g1_hizalama.md, sekiller/g8_hizalama.png
Kullanim (sirayla):
  python betikler/03_yagis_eslestir.py --secim --hizalama obs
  python betikler/03_yagis_eslestir.py --secim --hizalama dogrulanmis
  python betikler/08_hizalama.py
"""
import pandas as pd

from ayarlar import ERKEN_GUN, KAYAN_PAY
from grafik import YAZI2, cizgi, plt
from ortak import gun_egrisi, metin_yaz, senaryo_calistir, sinif_sayilari, sorgu, tablo_md, yol

SERILER = {"ham": "yagis_gunluk.parquet", "obs": "yagis_gunluk_obs.parquet",
           "dogrulanmis": "yagis_gunluk_dogrulanmis.parquet"}


def serileri_hesapla():
    """Her yagis serisi icin egri ve iyilesme tablolarini hesaplar."""
    istasyon_gun = sorgu(f"SELECT * FROM '{yol('veri', 'ent_gun.parquet')}' ORDER BY istasyon, tarih")
    sonuclar = {}
    for ad, dosya in SERILER.items():
        print(f"  seri: {ad}")
        yagis = sorgu(f"SELECT istasyon, tarih, yagis_mm FROM '{yol('veri', dosya)}' ORDER BY istasyon, tarih")
        sonuclar[ad] = senaryo_calistir(yagis, istasyon_gun)
    return sonuclar


def egri_karsilastirmasi(sonuclar):
    """Gun bazinda fark, guven araligi ve istasyon medyani; her seri icin ayri sutunlar."""
    tablo = None
    for ad, sonuc in sonuclar.items():
        egri = sonuc["egri"][["gun", "n_olcum", "fark", "fark_ga_alt", "fark_ga_ust", "ist_medyan_fark"]]
        egri = egri.set_index("gun").add_prefix(f"{ad}: ")
        tablo = egri if tablo is None else tablo.join(egri)
    return tablo.reset_index()


def iyilesme_karsilastirmasi(sonuclar):
    """Kis analizinde sinif sayilari: nokta tahmini, bootstrap araligi ve kalici donus."""
    sutunlar = {}
    for ad, sonuc in sonuclar.items():
        iyilesme = sonuc["iyilesme"]
        sutunlar[f"{ad}: nokta"] = sinif_sayilari(iyilesme["sinif"])
        sutunlar[f"{ad}: GA"] = sinif_sayilari(iyilesme["ga_sinif"])
        sutunlar[f"{ad}: kalici"] = sinif_sayilari(iyilesme["kalici_sinif"])
    return pd.DataFrame(sutunlar).reset_index(names="sinif")


def seri_ozeti(sonuclar):
    """Her serinin istasyon, olay ve olcum sayilari ile medyan iyilesme gunu."""
    satirlar = []
    for ad, sonuc in sonuclar.items():
        belirli = sonuc["iyilesme"][~sonuc["iyilesme"]["belirsiz"]]
        satirlar.append(dict(seri=ad, istasyon=sonuc["gun_yagis"]["istasyon"].nunique(),
                             bagimsiz_olay=len(sonuc["olaylar"]), egri_olcumu=len(sonuc["egri_verisi"]),
                             belirsiz_olmayan_istasyon=len(belirli),
                             medyan_iyilesme_gunu=float(belirli["gun"].median())))
    return pd.DataFrame(satirlar)


def etkilenen_istasyonlar():
    """Yagis serisinin cogu tarihi kaymis kaynaklardan gelen plaj istasyonlari."""
    paylar = sorgu(f"""SELECT istasyon, AVG(COALESCE(karar.kaydir, FALSE)::INT) AS kayan_pay
                       FROM '{yol('veri', 'yagis_gunluk.parquet')}' AS seri
                       LEFT JOIN '{yol('veri', 'kaynak_gecikme.parquet')}' AS karar USING (kaynak)
                       WHERE seri.yagis_mm IS NOT NULL GROUP BY istasyon ORDER BY istasyon""")
    return paylar.loc[paylar["kayan_pay"] >= KAYAN_PAY, "istasyon"]


def etkilenenlerde_egri(sonuclar, istasyonlar):
    """Hizalama etkisi yalniz kayan kaynakli istasyonlarda gorulur; digerleri ortalamayi seyreltir."""
    tablo = None
    for ad, sonuc in sonuclar.items():
        veri = sonuc["egri_verisi"]
        egri = gun_egrisi(veri[veri["istasyon"].isin(istasyonlar)])
        egri = egri.set_index("gun")[["n_olcum", "fark", "ist_medyan_fark", "n_ist"]].add_prefix(f"{ad}: ")
        tablo = egri if tablo is None else tablo.join(egri)
    return tablo.reset_index()


def sekil_ciz(sonuclar):
    """Solda olcum agirlikli fark, sagda istasyon medyani."""
    fig, (sol, sag) = plt.subplots(1, 2, figsize=(10, 3.8))
    for sira, (ad, sonuc) in enumerate(sonuclar.items()):
        egri = sonuc["egri"]
        cizgi(sol, egri.gun.values, egri.fark.values, sira, ad, egri.fark_ga_alt.values,
              egri.fark_ga_ust.values, son_etiket=False)
        cizgi(sag, egri.gun.values, egri.ist_medyan_fark.values, sira, ad, son_etiket=False)
    for eksen, baslik in [(sol, "Ortalama fark (%95 GA)"), (sag, "Istasyon medyani farki")]:
        eksen.axhline(0, color=YAZI2, lw=1)
        eksen.axvline(ERKEN_GUN, color=YAZI2, lw=1, ls=":")
        eksen.set_title(baslik)
        eksen.set_xlabel("olay bitisinden sonraki gun")
        eksen.set_xticks(range(11))
        eksen.legend(title="yagis serisi", fontsize=8)
    sol.set_ylabel("asim orani - kuru referans")
    fig.savefig(yol("sekiller", "g8_hizalama.png"), bbox_inches="tight")
    plt.close(fig)


def main():
    print("1/2 Uc yagis serisi hesaplaniyor...")
    sonuclar = serileri_hesapla()
    etkilenen = etkilenen_istasyonlar()
    print("2/2 Tablolar ve sekil yaziliyor...")
    metin = ("### Seri ozeti\n\n" + tablo_md(seri_ozeti(sonuclar)) +
             "\n### Istasyon ici fark egrisi\n\n" + tablo_md(egri_karsilastirmasi(sonuclar)) +
             f"\n### Yalniz etkilenen istasyonlar (n={len(etkilenen)}; yagis gunlerinin >= %{KAYAN_PAY * 100:.0f}'i "
             "kayan kaynaktan)\n\n" + tablo_md(etkilenenlerde_egri(sonuclar, etkilenen)) +
             "\n### Iyilesme siniflari (Kasim-Mart)\n\n" + tablo_md(iyilesme_karsilastirmasi(sonuclar)))
    metin_yaz(yol("cikti", "asama3", "g1_hizalama.md"), metin)
    sekil_ciz(sonuclar)
    print(metin)


if __name__ == "__main__":
    main()
