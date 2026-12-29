"""Adim 32 (Asama 5, Gorev 1): Istasyonlarin kumelenmesi.
Okur : veri/model_veri.parquet (21), cikti/istasyon_tipi_kontrol.csv (koordinatlar),
       cikti/asama4/g4c_istasyon.csv (31; kirlilik seviyesi ile kume karsilastirmasi)
Yazar: cikti/asama5/k1_ozellikler.csv, cikti/asama5/k1_kumeleme.md, sekiller/g25_kume_siluet.png,
       sekiller/g26_kume_harita.png
Kullanim: python betikler/32_kumeleme.py

1. Aday istasyon ozellikleri (butun sezonlar, betimsel; hicbir modele girmez):
     kis_kuru    : kis (Kasim-Mart) kuru gun asim orani
     yaz_kuru    : yaz (Nisan-Ekim) kuru gun asim orani
     erken_fazla : yagis sonrasi ERKEN_GUNLER gunlerinde ortalama (asim - istasyonun ayni mevsim kuru orani)
     gec_fazla   : ayni fark, GEC_GUNLER gunlerinde
     buyuk_yagis : ayni fark, >= MIKTAR_SINIRLARI[-1] mm olaylardan sonra BUYUK_YAGIS_GUNLER gunlerinde
   Fazla risk 4c'deki ana yontemle (istasyonun kendi kuru orani) hesaplanir.
2. Tekrarlanabilirlik: ozellikler tek ve cift su yillarinda ayri hesaplanir; iki yari arasindaki Spearman
   TEKRAR_ESIGI'nin altindaysa ozellik kumelemeye girmez.
3. Kuru oranlarin karekoku alinir, sonra butun ozellikler standartlastirilir. K-means ve Ward ile KUME_SAYILARI
   denenir (siluet skoru); karsilastirma icin karekoksuz siluet de verilir.
4. Kararlilik: kumeleme tek ve cift yarilarla ayri kurulur, iki yarida da ozelligi olan istasyonlarda Adjusted
   Rand Index (ARI).
5. Kumeler ile istasyon tipleri: capraz tablo, ki-kare testi, Cramer's V. Harita.
6. Kumeler ile 31'deki kirlilik seviyesi: capraz tablo. Ikisi ayni kis kuru oranini kullanir (ortak tanim), ama
   kume uc ozellige, kirlilik seviyesi yalniz kis oranina dayanir; bu yuzden tam uyusmalari beklenmez.
"""
import numpy as np
import pandas as pd
from scipy.stats import chi2_contingency, spearmanr
from sklearn.cluster import AgglomerativeClustering, KMeans
from sklearn.metrics import adjusted_rand_score, silhouette_score
from sklearn.preprocessing import StandardScaler

from ayarlar import (BUYUK_YAGIS_GUNLER, ERKEN_GUNLER, GEC_GUNLER, KMEANS_BASLANGIC, KUME_ADLARI, KUME_SAYILARI,
                     KUME_SAYISI, MIKTAR_SINIRLARI, MIN_OZELLIK_OLCUM, TEKRAR_ESIGI, TOHUM_KUME)
from grafik import RENK, YAZI2, plt
from ortak import GRUP_TIPLERI, istasyon_kuru_oranlari, kontrol_listesi_oku, metin_yaz, sorgu, tablo_md, yol

OZELLIKLER = ["kis_kuru", "yaz_kuru", "erken_fazla", "gec_fazla", "buyuk_yagis"]
ORAN_OZELLIKLERI = ["kis_kuru", "yaz_kuru"]  # 0-1 arasi oranlar; karekok alinir
YARILAR = {"tek": 1, "cift": 0}              # su_yili % 2
YONTEMLER = ["K-means", "Ward"]
VERI_YOK = "kumelenmedi (veri yetersiz)"
KUME_RENKLERI = [RENK[2], RENK[3], RENK[7]]  # temiz: yesil, yagmurla kirlenen: sari, surekli kirli: kirmizi
KUZEY_ENLEM = 36  # yalniz raporlama icin: kumelenmeyen istasyonlarin kuzey / guney dagilimi


# ---------------------------------------------------------------- ozellikler
def veriyi_oku():
    """Istasyon-gun satirlari: sezon, mevsim, yagis sonrasi gunu, olay yagisi, asim."""
    return sorgu(f"""SELECT istasyon, su_yili, mevsim, olay_sonrasi, gun, toplam_mm, asim
                     FROM '{yol('veri', 'model_veri.parquet')}' ORDER BY istasyon, tarih""")


def kuru_oranlari(satirlar):
    """Istasyon x mevsim kuru gun asim orani (ortak tanim); MIN_KURU'dan az kuru gunde bos."""
    return istasyon_kuru_oranlari(satirlar)["oran"]


def ortalama_fazla(yagisli, secim, ad):
    """Secilen yagis sonrasi satirlarda istasyon basina ortalama fazla risk; az olcumde bos."""
    ozet = yagisli[secim].groupby("istasyon")["fazla"].agg(["mean", "size"])
    ozet.loc[ozet["size"] < MIN_OZELLIK_OLCUM, "mean"] = np.nan
    return ozet["mean"].rename(ad)


def istasyon_ozellikleri(satirlar):
    """Bes aday ozellik, istasyon basina; yeterli veri yoksa bos."""
    kuru = kuru_oranlari(satirlar)
    yagisli = satirlar[satirlar["olay_sonrasi"] == 1].copy()
    # Fazla risk, olcumun kendi istasyonunun ayni mevsimdeki kuru oranina gore (4c ana yontemi).
    uzun_kuru = kuru.stack().rename("kuru_oran").reset_index()
    yagisli = yagisli.merge(uzun_kuru, on=["istasyon", "mevsim"], how="left", validate="many_to_one")
    yagisli = yagisli[yagisli["kuru_oran"].notna()]
    yagisli["fazla"] = yagisli["asim"] - yagisli["kuru_oran"]
    gun = yagisli["gun"]
    erken = gun.between(*ERKEN_GUNLER)
    gec = gun.between(*GEC_GUNLER)
    buyuk = (yagisli["toplam_mm"] >= MIKTAR_SINIRLARI[-1]) & gun.between(*BUYUK_YAGIS_GUNLER)
    ozellikler = pd.concat([kuru["kis"].rename("kis_kuru"), kuru["yaz"].rename("yaz_kuru"),
                            ortalama_fazla(yagisli, erken, "erken_fazla"),
                            ortalama_fazla(yagisli, gec, "gec_fazla"),
                            ortalama_fazla(yagisli, buyuk, "buyuk_yagis")], axis=1)
    return ozellikler[OZELLIKLER].sort_index()


def yari_ozellikleri(satirlar):
    """Tek ve cift su yillarindan ayri ayri hesaplanan ozellikler: {yari adi: tablo}."""
    return {ad: istasyon_ozellikleri(satirlar[satirlar["su_yili"] % 2 == kalan]) for ad, kalan in YARILAR.items()}


def tekrarlanabilirlik(yarilar):
    """Her ozellik icin iki yari arasindaki Spearman, istasyon sayisi ve kumelemeye girip girmedigi."""
    satirlar = []
    for ozellik in OZELLIKLER:
        iki_yari = pd.concat([yarilar["tek"][ozellik], yarilar["cift"][ozellik]], axis=1, keys=["tek", "cift"])
        iki_yari = iki_yari.dropna()
        rho = spearmanr(iki_yari["tek"], iki_yari["cift"]).statistic
        satirlar.append({"ozellik": ozellik, "istasyon": len(iki_yari), "spearman": rho,
                         "kumelemeye_girer": "evet" if rho >= TEKRAR_ESIGI else "hayir"})
    return pd.DataFrame(satirlar)


# ---------------------------------------------------------------- kumeleme
def standart_matris(ozellikler, karekok=True):
    """Kumeleme matrisi: oranlarin karekoku (istenirse), sonra her sutun ortalama 0, standart sapma 1."""
    degerler = ozellikler.copy()
    if karekok:
        # Kuru oranlar cok carpik (az sayida istasyon 0,5'in uzerinde); karekok, bir avuc asiri kirli
        # istasyonun kumelemeyi tek basina belirlemesini onler.
        for sutun in ORAN_OZELLIKLERI:
            if sutun in degerler:
                degerler[sutun] = np.sqrt(degerler[sutun])
    return StandardScaler().fit_transform(degerler.to_numpy())


def kume_kur(matris, kume_sayisi, yontem):
    """K-means ya da Ward ile kume etiketleri."""
    if yontem == "K-means":
        model = KMeans(n_clusters=kume_sayisi, n_init=KMEANS_BASLANGIC, random_state=TOHUM_KUME)
    else:
        model = AgglomerativeClustering(n_clusters=kume_sayisi, linkage="ward")
    return model.fit_predict(matris)


def siluet_tablosu(ozellikler, yarilar):
    """Her donusum, yontem ve kume sayisi icin siluet skoru, en kucuk kume ve iki yari uyumu (ARI)."""
    ortak = yarilar["tek"].index.intersection(yarilar["cift"].index)
    satirlar = []
    for karekok in [True, False]:
        tam = standart_matris(ozellikler, karekok)
        yari_matrisleri = {ad: standart_matris(tablo.loc[ortak], karekok) for ad, tablo in yarilar.items()}
        for yontem in YONTEMLER:
            for kume_sayisi in KUME_SAYILARI:
                etiket = kume_kur(tam, kume_sayisi, yontem)
                tek = kume_kur(yari_matrisleri["tek"], kume_sayisi, yontem)
                cift = kume_kur(yari_matrisleri["cift"], kume_sayisi, yontem)
                satirlar.append({"donusum": "karekok" if karekok else "yok", "yontem": yontem, "k": kume_sayisi,
                                 "siluet": silhouette_score(tam, etiket),
                                 "en_kucuk_kume": int(np.bincount(etiket).min()),
                                 "iki_yari_ari": adjusted_rand_score(tek, cift)})
    return pd.DataFrame(satirlar)


def temizden_kirliye(etiket, ozellikler):
    """Kume numaralarini kis kuru medyanina gore 0 (en temiz) ... k-1 (en kirli) olarak yeniden siralar."""
    medyan = pd.Series(ozellikler["kis_kuru"].to_numpy()).groupby(etiket).median()
    yeni_sira = {eski: yeni for yeni, eski in enumerate(medyan.sort_values().index)}
    return np.array([yeni_sira[deger] for deger in etiket])


def kume_ozeti(ozellikler, etiket):
    """Her kumenin istasyon sayisi ve ozelliklerin medyani (asil olcekte)."""
    ozet = ozellikler.assign(kume=etiket).groupby("kume").median()
    ozet.insert(0, "istasyon", np.bincount(etiket))
    ozet.insert(0, "ad", KUME_ADLARI)
    return ozet.reset_index()


def adlari_denetle(ozet):
    """Adlar kis kuru sirasina gore verilir; 'yagmurla kirlenen' kumenin erken fazla riski en yuksek olmali."""
    tepkili = KUME_ADLARI.index("yagmurla kirlenen")
    assert ozet["erken_fazla"].idxmax() == tepkili, "kume adlari kume merkezleriyle uyusmuyor; KUME_ADLARI'na bakin"


def kararlilik(yarilar, yontem):
    """Secilen ayarla iki yari ayri kumelenir; ortak istasyonlarda ARI ve yariya gore etiketler."""
    ortak = yarilar["tek"].index.intersection(yarilar["cift"].index)
    etiketler = {}
    for ad, tablo in yarilar.items():
        etiket = kume_kur(standart_matris(tablo.loc[ortak]), KUME_SAYISI, yontem)
        etiketler[ad] = pd.Series(temizden_kirliye(etiket, tablo.loc[ortak]), index=ortak)
    return adjusted_rand_score(etiketler["tek"], etiketler["cift"]), etiketler


# ---------------------------------------------------------------- tiplerle karsilastirma
def tip_capraz_tablosu(istasyonlar):
    """Kume x tip istasyon sayilari (belirsiz tip ve kumelenmeyenler disarida), ki-kare ve Cramer's V."""
    secili = istasyonlar[istasyonlar["tip"].isin(GRUP_TIPLERI) & (istasyonlar["kume_adi"] != VERI_YOK)]
    capraz = pd.crosstab(secili["kume_adi"], secili["tip"]).reindex(index=KUME_ADLARI, columns=GRUP_TIPLERI)
    ki_kare, p_degeri, serbestlik, _ = chi2_contingency(capraz)
    cramer_v = np.sqrt(ki_kare / (capraz.to_numpy().sum() * (min(capraz.shape) - 1)))
    test = {"istasyon": int(capraz.to_numpy().sum()), "ki_kare": ki_kare, "serbestlik": serbestlik,
            "p_degeri": p_degeri, "cramer_v": cramer_v}
    return capraz, test


def sutun_yuzdeleri(capraz):
    """Her tipin istasyonlarinin kumelere dagilimi, yuzde."""
    return (capraz.div(capraz.sum(axis=0), axis=1) * 100).round(1)


def kirlilik_capraz_tablosu(istasyonlar):
    """Kirlilik seviyesi (31) x kume, istasyon sayisi; uyusmayan iki uc durum ayrica sayilir."""
    kirlilik = pd.read_csv(yol("cikti", "asama4", "g4c_istasyon.csv"))[["istasyon", "kirlilik"]]
    birlesik = istasyonlar[["istasyon", "kume_adi"]].merge(kirlilik, on="istasyon", validate="one_to_one")
    seviyeler = ["dusuk", "orta", "yuksek", "veri yetersiz"]
    capraz = pd.crosstab(birlesik["kirlilik"], birlesik["kume_adi"]).reindex(
        index=seviyeler, columns=KUME_ADLARI + [VERI_YOK], fill_value=0)
    yuksek_temiz = int(capraz.loc["yuksek", KUME_ADLARI[0]])
    dusuk_kirli = int(capraz.loc["dusuk", KUME_ADLARI[1:]].sum())
    uyumsuz = pd.DataFrame({"durum": ["yuksek kirlilik, temiz kume",
                                      "dusuk kirlilik, yagmurla kirlenen ya da surekli kirli kume"],
                            "istasyon": [yuksek_temiz, dusuk_kirli]})
    # Uyusmazligin nedenini gormek icin: yuksek kirlilikli istasyonlarin ozellik medyanlari, kumeye gore.
    yuksek = istasyonlar.merge(kirlilik, on="istasyon")
    yuksek = yuksek[(yuksek["kirlilik"] == "yuksek") & yuksek["kume_adi"].isin(KUME_ADLARI)]
    medyanlar = yuksek.groupby("kume_adi")[["kis_kuru", "yaz_kuru", "erken_fazla"]].median()
    medyanlar = medyanlar.reindex(KUME_ADLARI).reset_index()
    return capraz, uyumsuz, medyanlar


# ---------------------------------------------------------------- tablolar ve sekiller
def istasyon_tablosu(ozellikler, kumelenen, etiket, ward_etiket, yari_etiketleri, tipler):
    """Butun istasyonlar: tip, konum, ozellikler, kume (kumelenemeyen 'veri yetersiz').

    kumelenen: etiketlerle ayni sirada kumelenen istasyonlarin numaralari."""
    liste = kontrol_listesi_oku().rename(columns={"istasyon_id": "istasyon", "ad": "kod"})
    tablo = liste[["istasyon", "kod", "aciklama", "ilce", "enlem", "boylam"]].merge(
        tipler, on="istasyon", how="inner", validate="one_to_one")
    tablo = tablo.merge(ozellikler.reset_index(), on="istasyon", how="left", validate="one_to_one")
    kumeler = pd.DataFrame({"istasyon": kumelenen})
    kumeler["kume"] = etiket
    kumeler["kume_ward"] = ward_etiket
    tablo = tablo.merge(kumeler, on="istasyon", how="left", validate="one_to_one")
    for ad, seri in yari_etiketleri.items():
        tablo[f"kume_{ad}_yari"] = tablo["istasyon"].map(seri)
    tablo["kume_adi"] = tablo["kume"].map(dict(enumerate(KUME_ADLARI))).fillna(VERI_YOK)
    return tablo.sort_values("istasyon").reset_index(drop=True)


def siluet_sekli(siluet):
    """Karekok donusumuyle iki yontemin siluet skoru ve iki yari ARI'si, k'ya gore."""
    secili = siluet[siluet["donusum"] == "karekok"]
    fig, eksenler = plt.subplots(1, 2, figsize=(9, 3.4), sharex=True)
    for sira, yontem in enumerate(YONTEMLER):
        yontem_satirlari = secili[secili["yontem"] == yontem]
        eksenler[0].plot(yontem_satirlari["k"], yontem_satirlari["siluet"], marker="o", color=RENK[sira],
                         label=yontem)
        eksenler[1].plot(yontem_satirlari["k"], yontem_satirlari["iki_yari_ari"], marker="o", color=RENK[sira],
                         label=yontem)
    eksenler[0].set_title("siluet skoru")
    eksenler[1].set_title("tek / cift sezon yarilari uyumu (ARI)")
    for eksen in eksenler:
        eksen.axvline(KUME_SAYISI, color=YAZI2, lw=1, ls=":")
        eksen.set_xlabel("kume sayisi")
        eksen.legend(fontsize=8)
    fig.savefig(yol("sekiller", "g25_kume_siluet.png"), bbox_inches="tight")
    plt.close(fig)


def ozellik_ozeti(ozellikler):
    """Her aday ozelligin hesaplanabildigi istasyon sayisi, medyani ve en buyuk degeri (tum veri)."""
    ozet = ozellikler.agg(["count", "median", "max"]).T
    ozet["count"] = ozet["count"].astype(int)
    return ozet.rename(columns={"count": "istasyon", "median": "medyan", "max": "en_buyuk"}).reset_index(
        names="ozellik")


def ilce_dagilimi(istasyonlar):
    """Kume x ilce istasyon sayilari (kumelenenler)."""
    kumelenen = istasyonlar[istasyonlar["kume_adi"] != VERI_YOK]
    capraz = pd.crosstab(kumelenen["ilce"], kumelenen["kume_adi"]).reindex(columns=KUME_ADLARI, fill_value=0)
    return capraz.sort_values(KUME_ADLARI[-1], ascending=False).reset_index()


def kumelenmeme_nedeni(istasyonlar, secilen):
    """Kumelenmeyen istasyonlarda hangi ozelligin eksik oldugu, enlem 36'nin kuzeyi ve guneyi ayri."""
    bolgeli = istasyonlar.assign(bolge=np.where(istasyonlar["enlem"] >= KUZEY_ENLEM, f"kuzey (enlem >= {KUZEY_ENLEM})",
                                                f"guney (enlem < {KUZEY_ENLEM})"))
    satirlar = []
    for bolge, bolgedeki in bolgeli.groupby("bolge"):
        grup = bolgedeki[bolgedeki["kume_adi"] == VERI_YOK]
        satir = {"bolge": bolge, "bolgedeki_istasyon": len(bolgedeki), "kumelenmeyen": len(grup)}
        for ozellik in secilen:
            satir[f"{ozellik} eksik"] = int(grup[ozellik].isna().sum())
        satirlar.append(satir)
    return pd.DataFrame(satirlar)


def harita_sekli(istasyonlar):
    """Kumelerin cografi dagilimi: butun Kaliforniya ve guney kiyisi."""
    bolgeler = [("Kaliforniya", None), ("Guney Kaliforniya (enlem < 34,6)", 34.6)]
    fig, eksenler = plt.subplots(1, 2, figsize=(12, 6.2), gridspec_kw={"width_ratios": [1, 1.5]})
    for eksen, (baslik, ust_enlem) in zip(eksenler, bolgeler):
        bolge = istasyonlar if ust_enlem is None else istasyonlar[istasyonlar["enlem"] < ust_enlem]
        yok = bolge[bolge["kume_adi"] == VERI_YOK]
        eksen.scatter(yok["boylam"], yok["enlem"], s=6, color="#bbbbbb", label=VERI_YOK)
        for sira, ad in enumerate(KUME_ADLARI):
            kume = bolge[bolge["kume_adi"] == ad]
            eksen.scatter(kume["boylam"], kume["enlem"], s=14, color=KUME_RENKLERI[sira], label=ad,
                          edgecolor="white", linewidth=0.3)
        # Enlem-boylam olcegi esit gorunsun diye eksen orani enlemin kosinusuyle duzeltilir.
        eksen.set_aspect(1 / np.cos(np.radians(bolge["enlem"].mean())))
        eksen.set_title(baslik, fontsize=10)
        eksen.set_xlabel("boylam")
    eksenler[0].set_ylabel("enlem")
    eksenler[1].legend(fontsize=8, loc="lower left")
    fig.suptitle("Istasyon kumeleri (altlik harita yok; noktalar istasyon koordinatlari)", fontsize=11)
    fig.savefig(yol("sekiller", "g26_kume_harita.png"), bbox_inches="tight")
    plt.close(fig)


def main():
    print("1/6 Veri okunuyor ve ozellikler hesaplaniyor...")
    satirlar = veriyi_oku()
    ozellikler = istasyon_ozellikleri(satirlar)

    print("2/6 Tek / cift sezon tekrarlanabilirligi...")
    yarilar = yari_ozellikleri(satirlar)
    tekrar = tekrarlanabilirlik(yarilar)
    print(tablo_md(tekrar))
    secilen = list(tekrar.loc[tekrar["kumelemeye_girer"] == "evet", "ozellik"])
    tam = ozellikler[secilen].dropna()
    yari_tablolari = {ad: tablo[secilen].dropna() for ad, tablo in yarilar.items()}
    print(f"   kumelemeye giren ozellikler: {secilen}; istasyon {len(tam)} / {len(ozellikler)}")

    print("3/6 Kume sayisi: siluet ve iki yari uyumu...")
    siluet = siluet_tablosu(tam, yari_tablolari)
    print(tablo_md(siluet))
    siluet_sekli(siluet)

    print(f"4/6 Secilen: K-means, k = {KUME_SAYISI}...")
    matris = standart_matris(tam)
    etiket = temizden_kirliye(kume_kur(matris, KUME_SAYISI, "K-means"), tam)
    ward_etiket = temizden_kirliye(kume_kur(matris, KUME_SAYISI, "Ward"), tam)
    ozet = kume_ozeti(tam, etiket)
    adlari_denetle(ozet)
    print(tablo_md(ozet))
    yontem_uyumu = adjusted_rand_score(etiket, ward_etiket)
    kararlilik_ari, yari_etiketleri = kararlilik(yari_tablolari, "K-means")
    ward_ari, _ = kararlilik(yari_tablolari, "Ward")
    yari_capraz = pd.crosstab(yari_etiketleri["tek"].map(dict(enumerate(KUME_ADLARI))).rename("tek yari"),
                              yari_etiketleri["cift"].map(dict(enumerate(KUME_ADLARI))).rename("cift yari"))
    yari_capraz = yari_capraz.reindex(index=KUME_ADLARI, columns=KUME_ADLARI, fill_value=0)
    print(f"   K-means-Ward uyumu {yontem_uyumu:.3f}, iki yari ARI: K-means {kararlilik_ari:.3f}, Ward {ward_ari:.3f}")

    print("5/6 Kumeler ve istasyon tipleri...")
    tipler = sorgu(f"SELECT DISTINCT istasyon, tip FROM '{yol('veri', 'model_veri.parquet')}' ORDER BY istasyon")
    istasyonlar = istasyon_tablosu(ozellikler, tam.index, etiket, ward_etiket, yari_etiketleri, tipler)
    capraz, test = tip_capraz_tablosu(istasyonlar)
    print(tablo_md(capraz.reset_index()))
    print(test)
    istasyonlar.to_csv(yol("cikti", "asama5", "k1_ozellikler.csv"), index=False)
    kirlilik_capraz, uyumsuz, yuksek_medyanlari = kirlilik_capraz_tablosu(istasyonlar)
    print(tablo_md(kirlilik_capraz.reset_index()))
    print(tablo_md(uyumsuz))
    print(tablo_md(yuksek_medyanlari))

    print("6/6 Harita ve rapor...")
    harita_sekli(istasyonlar)
    kararlilik_tablosu = pd.DataFrame({
        "olcu": ["iki yari uyumu (ARI), K-means", "iki yari uyumu (ARI), Ward", "K-means ile Ward uyumu (ARI)",
                 "iki yarida da ozelligi olan istasyon"],
        "deger": [kararlilik_ari, ward_ari, yontem_uyumu, float(len(yari_etiketleri["tek"]))]})
    metin = ("### Aday ozellikler, butun veri\n\n" + tablo_md(ozellik_ozeti(ozellikler)) +
             "\n### Aday ozelliklerin tekrarlanabilirligi (tek / cift su yili, Spearman)\n\n" + tablo_md(tekrar) +
             f"\nKumelemeye giren ozellikler: {', '.join(secilen)}. Kumelenen istasyon: {len(tam)} / "
             f"{len(ozellikler)} (bu ozelliklerin hepsi hesaplanabilen istasyonlar).\n" +
             "\n### Kume sayisi secimi\n\n" + tablo_md(siluet) +
             f"\n### Secilen kumeler (K-means, k = {KUME_SAYISI}): ozellik medyanlari\n\n" + tablo_md(ozet) +
             "\n### Kararlilik\n\n" + tablo_md(kararlilik_tablosu) +
             "\n### Tek yari ile cift yari kumeleri (istasyon sayisi)\n\n" + tablo_md(yari_capraz.reset_index()) +
             "\n### Kume x istasyon tipi (istasyon sayisi)\n\n" + tablo_md(capraz.reset_index()) +
             "\n### Kume x istasyon tipi: tipin kumelere dagilimi (sutun %)\n\n" +
             tablo_md(sutun_yuzdeleri(capraz).reset_index(), 1) +
             "\n### Ki-kare testi ve Cramer's V\n\n" + tablo_md(pd.DataFrame([test]), 4) +
             "\n### Kume x ilce (istasyon sayisi)\n\n" + tablo_md(ilce_dagilimi(istasyonlar)) +
             "\n### Kumelenmeyen istasyonlar: eksik ozellik\n\n" + tablo_md(kumelenmeme_nedeni(istasyonlar, secilen)) +
             "\n### Kirlilik seviyesi (31) x kume (istasyon sayisi)\n\n" + tablo_md(kirlilik_capraz.reset_index()) +
             "\n### Uyusmayan uc durumlar\n\n" + tablo_md(uyumsuz) +
             "\n### Yuksek kirlilikli istasyonlar: kumeye gore ozellik medyanlari\n\n" +
             tablo_md(yuksek_medyanlari, 3))
    metin_yaz(yol("cikti", "asama5", "k1_kumeleme.md"), metin)


if __name__ == "__main__":
    main()
