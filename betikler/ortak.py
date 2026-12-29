"""Birden cok betigin kullandigi hesaplar (tek basina calistirilmaz).

Neden ayri dosya: Ana analiz (04-06) ile duyarlilik senaryolari (08, 09, 12) ayni tanimlari
kullanmali. Hesap tek yerde durunca senaryolar arasindaki fark yalnizca girdiden gelir.

Icerik:
  dosya ve tablo yardimcilari : yol, sorgu, parquet_yaz, metin_yaz, tablo_md, uzaklik_km
  istasyon tipi               : kontrol_listesi_oku, kontrol_listesi_yaz, istasyon_tipleri
  yagis olaylari              : olaylari_bul, olay_ve_gun_tablolari, olay_olcum_tablosu, ilk_yagis_durumu
  kuru hava referansi         : wilson_araligi, kuru_referans_hesapla
  istasyon ici egri           : egri_verisi_hazirla, gun_egrisi
  iyilesme gunu               : karsilastirilabilir_istasyonlar, iyilesme_tablosu, siniflandir
  tum adimlar                 : senaryo_calistir
  model verisi ve dogrulama   : su_yili, firtina_numarasi, firtina_sezonu, onceki_olcum_ekle,
                                takip_supheli_mi, kuru_referans_oncesi,
                                kat_verisi, ayni_ozgullukte_duyarlilik, tahmin_metrikleri,
                                sezon_metrikleri, metrikleri_birlestir, nowcast_tablosu, sezon_ozeti,
                                kalibrasyon_tablosu
  lojistik regresyon          : tasarim_matrisi, ceza_vektoru, lojistik_olasilik, lojistik_kur,
                                istasyon_cezasi_sec
  toparlanma                  : toparlanma_gunu, oran_toparlanma_gunu, istasyon_bilgisi,
                                kuru_gun_medyanlari, senaryo_satirlari, fazla_riskler, esik_listesi,
                                miktar_sinifi, sinanabilir_gruplar
"""
import os

import duckdb
import numpy as np
import pandas as pd
from scipy.sparse import csr_matrix, hstack
from scipy.special import expit
from sklearn.metrics import average_precision_score, brier_score_loss, log_loss, roc_auc_score, roc_curve
from sklearn.preprocessing import SplineTransformer

from ayarlar import (BOOT_EGRI, BOOT_IYILESME, CEZA_IZGARASI, DELTA, DELTA_DUYARLILIK, ERKEN_GUN, GUN_DUGUMLERI,
                     IC_KAT, ILCE_REFERANS, ILK_YAGIS_KURU_GUN, KALIBRASYON_SINIRLARI, KURAL_GUN, KURU_ESIK_MM,
                     KURU_PENCERE, LAB_GECIKME_GUN, MIKTAR_SINIRLARI, MIN_IST_GUN, MIN_KATMAN_ISTASYON,
                     MIN_KURU, MIN_N, MIN_OLAY, NEWTON_EN_BUYUK_ADIM, NEWTON_EN_COK, NEWTON_HASSASIYET,
                     NOWCAST_DUYARLILIK, NOWCAST_FARK,
                     OLASILIK_KIRPMA, ONCEKI_KURU_GUN, ONCEKI_OLCUM_GUN, ORAN_ESIK, ORAN_ESIK_DUYARLILIK,
                     PENCERE_GUN, REFERANS_KURU_GUN, REFERANS_OLCUM_GUN, REFERANS_YAGIS_MM, REFERANS_YIL,
                     SABIT_CEZA, SENARYOLAR, SU_YILI_ILK_AY, TAHMIN_YILI, TAKIP_GUN, TIP_ONCELIGI, TIP_REFERANS,
                     TOHUM_EGRI, TOHUM_IYILESME, YAGIS_ESIK_MM, YAZ_AYLARI, Z_95)

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KONTROL_LISTESI = os.path.join(KOK, "cikti", "istasyon_tipi_kontrol.csv")
ISTASYON_TIPLERI = ["acik_plaj", "dere_drenaj", "kapali_koy", "belirsiz"]
GUN_SAYISI = PENCERE_GUN + 1        # 0. gun dahil
DONMEDI = GUN_SAYISI                # pencere icinde kuru duzeye donmeyen istasyonun kodu
GRUP_TIPLERI = ["acik_plaj", "dere_drenaj", "kapali_koy"]  # 4 istasyonluk "belirsiz" tip grup sonucu vermez
MIKTAR_ADLARI = ["2,5-10 mm", "10-25 mm", ">=25 mm"]       # MIKTAR_SINIRLARI siniflari (20 ile ayni adlar)
SINIF_SIRASI = ["72 saatten once", "72 saatte", "72 saatten sonra", "GA genis (karar verilemez)",
                "belirsiz (yetersiz ornek)"]


# ---------------------------------------------------------------- dosya ve tablo yardimcilari
def yol(*parcalar):
    """Proje kokune gore dosya yolu."""
    return os.path.join(KOK, *parcalar).replace("\\", "/")


def sorgu(sql):
    """SQL calistirir, sonucu DataFrame olarak dondurur."""
    return duckdb.sql(sql).df()


def parquet_yaz(tablo, dosya_adi, anahtar):
    """Tabloyu veri/ altina anahtar sutunlara gore sirali yazar.

    Satir sirasi sabit olmazsa bootstrap ayni tohumla bile farkli satirlari ceker."""
    duckdb.register("_tablo", tablo)
    duckdb.sql(f"COPY (SELECT * FROM _tablo ORDER BY {anahtar}) TO '{yol('veri', dosya_adi)}' (FORMAT PARQUET)")
    duckdb.unregister("_tablo")


def metin_yaz(dosya_yolu, metin):
    """Metni UTF-8 olarak yazar; klasor yoksa olusturur."""
    os.makedirs(os.path.dirname(dosya_yolu), exist_ok=True)
    with open(dosya_yolu, "w", encoding="utf-8") as dosya:
        dosya.write(metin)


def tablo_md(tablo, ondalik=3):
    """DataFrame'i Markdown tablosuna cevirir; bos degerler bos hucre olur."""
    metin_tablo = tablo.copy()
    for sutun in metin_tablo.columns:
        if metin_tablo[sutun].dtype.kind == "f":
            metin_tablo[sutun] = [("" if pd.isna(deger) else f"{deger:.{ondalik}f}") for deger in metin_tablo[sutun]]
    metin_tablo = metin_tablo.astype(str)
    satirlar = ["| " + " | ".join(map(str, metin_tablo.columns)) + " |",
                "|" + "---|" * len(metin_tablo.columns)]
    for satir in metin_tablo.values.tolist():
        satirlar.append("| " + " | ".join(satir) + " |")
    return "\n".join(satirlar) + "\n"


def uzaklik_km(enlem1, boylam1, enlem2, boylam2):
    """Iki nokta arasindaki kure yuzeyi uzakligi (haversine), km."""
    enlem1, boylam1, enlem2, boylam2 = map(np.radians, (enlem1, boylam1, enlem2, boylam2))
    ara = (np.sin((enlem2 - enlem1) / 2) ** 2
           + np.cos(enlem1) * np.cos(enlem2) * np.sin((boylam2 - boylam1) / 2) ** 2)
    return 6371 * 2 * np.arcsin(np.sqrt(ara))


# ---------------------------------------------------------------- istasyon tipi
def kontrol_listesi_oku():
    """Elle doldurulan istasyon listesini okur. Excel dosyayi Turkce Windows kodlamasiyla kaydetmis olabilir."""
    try:
        return pd.read_csv(KONTROL_LISTESI, sep=";", decimal=",", encoding="utf-8-sig")
    except UnicodeDecodeError:
        return pd.read_csv(KONTROL_LISTESI, sep=";", decimal=",", encoding="cp1254")


def kontrol_listesi_yaz(tablo):
    """Listeyi Turkce Excel'in dogru actigi bicimde yazar."""
    tablo.to_csv(KONTROL_LISTESI, index=False, sep=";", decimal=",", encoding="utf-8-sig")


def istasyon_tipleri():
    """Analizlerin kullanacagi istasyon tipi, tipin kaynagi ve plaj_disi isareti.

    Tip, TIP_ONCELIGI sirasindaki ilk dolu sutundan gelir."""
    liste = kontrol_listesi_oku()
    tip = pd.Series(pd.NA, index=liste.index, dtype="string")
    kaynak = pd.Series("", index=liste.index)
    for sutun in TIP_ONCELIGI:
        if sutun not in liste.columns:  # uydu_tip, 18 betigi calisana kadar yoktur
            continue
        degerler = liste[sutun].astype("string").str.strip().replace("", pd.NA)
        taninmayan = sorted(set(degerler.dropna()) - set(ISTASYON_TIPLERI))
        if taninmayan:
            raise ValueError(f"{sutun} icinde taninmayan deger: {taninmayan}. Gecerli: {ISTASYON_TIPLERI}")
        if sutun == "uydu_tip":
            # Goruntuden karar verilememesi, OSM onerisini gecersiz kilmaz.
            degerler = degerler.replace("belirsiz", pd.NA)
        yeni = tip.isna() & degerler.notna()
        tip[yeni] = degerler[yeni]
        kaynak[yeni] = sutun.removesuffix("_tip")
    plaj_disi = liste["plaj_disi"] if "plaj_disi" in liste.columns else 0
    return pd.DataFrame({"istasyon": liste["istasyon_id"], "tip": tip, "kaynak": kaynak, "plaj_disi": plaj_disi})


# ---------------------------------------------------------------- yagis olaylari
def ardisik_kuru_gun(yagis):
    """Her gun icin, o gunde biten kesintisiz kuru gun sayisi. Eksik gun diziyi keser."""
    sayilar = np.zeros(len(yagis), dtype=int)
    sayac = 0
    for i, miktar in enumerate(yagis):
        # NaN < esik her zaman False verir; yani yagisi bilinmeyen gun kuru sayilmaz.
        sayac = sayac + 1 if miktar < KURU_ESIK_MM else 0
        sayilar[i] = sayac
    return sayilar


def sonraki_yagis_sirasi(yagis):
    """Her gun icin, kendisinden sonraki ilk >= YAGIS_ESIK_MM gunun sirasi (yoksa dizi uzunlugu)."""
    siralar = np.full(len(yagis), len(yagis))
    sonraki = len(yagis)
    for i in range(len(yagis) - 1, -1, -1):
        siralar[i] = sonraki
        if yagis[i] >= YAGIS_ESIK_MM:
            sonraki = i
    return siralar


def olaylari_bul(gunler, yagis):
    """Tek bir plaj istasyonunun gunluk serisindeki bagimsiz yagis olaylarini bulur.

    Olay >= YAGIS_ESIK_MM bir gunle baslar, >= KURU_ESIK_MM ardisik gunlerle uzar."""
    kuru_gun = ardisik_kuru_gun(yagis)
    sonraki_yagis = sonraki_yagis_sirasi(yagis)
    gun_sayisi = len(yagis)
    olaylar = []
    i = 0
    while i < gun_sayisi:
        if not yagis[i] >= YAGIS_ESIK_MM:
            i += 1
            continue
        bas = i
        while i + 1 < gun_sayisi and yagis[i + 1] >= KURU_ESIK_MM:
            i += 1
        bit = i
        onceki_kuru = int(kuru_gun[bas - 1]) if bas > 0 else 0
        if onceki_kuru >= ONCEKI_KURU_GUN:
            sonraki = sonraki_yagis[bit]
            # Seri bittiyse sonraki yagis bilinmez; pencere serinin son gununun ertesinde kapanir.
            sonraki_tarih = gunler[sonraki] if sonraki < gun_sayisi else gunler[-1] + np.timedelta64(1, "D")
            olaylar.append(dict(toplam_mm=float(np.nansum(yagis[bas:bit + 1])), onceki_kuru_gun=onceki_kuru,
                                kuru_sayim_kesik=onceki_kuru == bas, olay_bas=gunler[bas], olay_bit=gunler[bit],
                                sonraki_yagis=sonraki_tarih))
        i += 1
    return pd.DataFrame(olaylar)


def pencere_ozeti(yagis, pencere):
    """Her gun icin son `pencere` gunun (o gun dahil) toplam yagisi, en yuksek yagisi ve eksik gun sayisi."""
    dolu = np.nan_to_num(yagis)
    eksik = np.isnan(yagis).astype(int)
    birikimli_yagis = np.concatenate([[0], np.cumsum(dolu)])
    birikimli_eksik = np.concatenate([[0], np.cumsum(eksik)])
    sira = np.arange(len(yagis))
    pencere_basi = np.maximum(sira - pencere + 1, 0)
    toplam = birikimli_yagis[sira + 1] - birikimli_yagis[pencere_basi]
    # Seri basindan onceki gunlerin yagisi bilinmez; onlar da eksik sayilir.
    seri_oncesi = pencere - (sira - pencere_basi + 1)
    eksik_sayisi = birikimli_eksik[sira + 1] - birikimli_eksik[pencere_basi] + seri_oncesi
    en_yuksek = pd.Series(dolu).rolling(pencere, min_periods=1).max().to_numpy()
    return toplam, en_yuksek, eksik_sayisi


def olcum_gunlerine_yagis_ekle(olcumler, gunler, yagis, kuru_pencere):
    """Bir istasyonun olcum gunlerine o gunun ve onceki pencerenin yagisini ekler."""
    toplam, en_yuksek, eksik = pencere_ozeti(yagis, kuru_pencere)
    olcum_gunleri = olcumler["tarih"].to_numpy("datetime64[D]")
    sira = np.minimum(np.searchsorted(gunler, olcum_gunleri), len(gunler) - 1)
    seride_var = gunler[sira] == olcum_gunleri
    return olcumler.assign(
        yag_w=np.where(seride_var, toplam[sira], np.nan),
        eksik_w=np.where(seride_var, eksik[sira], kuru_pencere),
        yag_gun=np.where(seride_var, yagis[sira], np.nan),
        kuru=seride_var & (eksik[sira] == 0) & (en_yuksek[sira] < KURU_ESIK_MM))


def yaz_mi(tarihler):
    """Nisan-Ekim icin True."""
    return pd.to_datetime(tarihler).dt.month.between(*YAZ_AYLARI)


def olay_ve_gun_tablolari(yagis_gunluk, istasyon_gun, kuru_pencere=KURU_PENCERE):
    """Butun istasyonlar icin bagimsiz olay tablosu ile yagis bilgili olcum gunu tablosunu kurar."""
    olcum_gruplari = dict(tuple(istasyon_gun.groupby("istasyon")))
    olay_parcalari, gun_parcalari = [], []
    for istasyon, seri in yagis_gunluk.groupby("istasyon"):
        gunler = seri["tarih"].to_numpy("datetime64[D]")
        yagis = seri["yagis_mm"].to_numpy(float)
        olay_parcalari.append(olaylari_bul(gunler, yagis).assign(istasyon=istasyon))
        if istasyon in olcum_gruplari:
            gun_parcalari.append(olcum_gunlerine_yagis_ekle(olcum_gruplari[istasyon], gunler, yagis, kuru_pencere))
    olaylar = pd.concat(olay_parcalari, ignore_index=True)
    olaylar["olay_id"] = np.arange(len(olaylar))
    gun_yagis = pd.concat(gun_parcalari, ignore_index=True)
    gun_yagis["kuru_bilinmiyor"] = gun_yagis["eksik_w"] > 0
    gun_yagis["ay"] = pd.to_datetime(gun_yagis["tarih"]).dt.month
    gun_yagis["mevsim"] = np.where(yaz_mi(gun_yagis["tarih"]), "yaz", "kis")
    return olaylar, gun_yagis


def onceki_olcumu_bul(olaylar, gun_yagis):
    """Her olay icin, olay baslamadan onceki en fazla ONCEKI_OLCUM_GUN gun icindeki son olcum."""
    # Tarih kosulu birlesimin icinde: once butun ciftleri kurmak yuz milyondan fazla satir uretiyor.
    duckdb.register("_olaylar", olaylar[["olay_id", "istasyon", "olay_bas"]])
    duckdb.register("_olcumler", gun_yagis[["istasyon", "tarih", "asim"]])
    return sorgu(f"""
        SELECT olay.olay_id, olcum.asim AS onceki_olcum_asim,
               date_diff('day', olcum.tarih::DATE, olay.olay_bas::DATE) AS onceki_olcum_gun_once
        FROM _olaylar AS olay
        JOIN _olcumler AS olcum ON olcum.istasyon = olay.istasyon
             AND olcum.tarih::DATE < olay.olay_bas::DATE
             AND olcum.tarih::DATE >= olay.olay_bas::DATE - {ONCEKI_OLCUM_GUN}
        QUALIFY ROW_NUMBER() OVER (PARTITION BY olay.olay_id ORDER BY olcum.tarih DESC) = 1
        ORDER BY olay.olay_id""")


def olay_olcum_tablosu(olaylar, gun_yagis):
    """Olay bitisinden sonraki 0..PENCERE_GUN gunluk olcumler. Yeni bir yagista pencere kapanir."""
    olay_sutunlari = ["olay_id", "istasyon", "olay_bas", "olay_bit", "sonraki_yagis", "toplam_mm",
                      "onceki_kuru_gun", "kuru_sayim_kesik"]
    olcum_sutunlari = ["istasyon", "tarih", "asim", "log10_ort", "n_olcum", "yorum_takip", "mevsim"]
    duckdb.register("_olaylar", olaylar[olay_sutunlari])
    duckdb.register("_olcumler", gun_yagis[olcum_sutunlari])
    tablo = sorgu(f"""
        SELECT olay.* EXCLUDE (sonraki_yagis), olcum.* EXCLUDE (istasyon),
               date_diff('day', olay.olay_bit::DATE, olcum.tarih::DATE) AS gun
        FROM _olaylar AS olay
        JOIN _olcumler AS olcum ON olcum.istasyon = olay.istasyon
             AND olcum.tarih::DATE >= olay.olay_bit::DATE
             AND olcum.tarih::DATE <= olay.olay_bit::DATE + {PENCERE_GUN}
             AND olcum.tarih::DATE < olay.sonraki_yagis::DATE
        ORDER BY olay.olay_id, olcum.tarih""")
    tablo["olay_mevsim"] = np.where(yaz_mi(tablo["olay_bit"]), "yaz", "kis")
    tablo = tablo.merge(onceki_olcumu_bul(olaylar, gun_yagis), on="olay_id", how="left")
    return tablo.sort_values(["olay_id", "tarih"]).reset_index(drop=True)


def ilk_yagis_durumu(onceki_kuru_gun, kuru_sayim_kesik):
    """Sezonun ilk yagisi mi? 1 evet, 0 hayir, bos: bilinmiyor.

    Yagis serisi olaydan kisa sure once basliyorsa gercek kuru gun sayisi daha uzun olabilir; 0 denemez."""
    durum = (onceki_kuru_gun >= ILK_YAGIS_KURU_GUN).astype(float)
    return durum.mask((durum == 0) & kuru_sayim_kesik)


# ---------------------------------------------------------------- kuru hava referansi
def wilson_araligi(oran, olcum_sayisi):
    """Bir oranin Wilson %95 guven araligi. Oran 0 veya 1 iken de anlamli aralik verir."""
    olcum_sayisi = np.asarray(olcum_sayisi, float)
    payda = 1 + Z_95 ** 2 / olcum_sayisi
    merkez = (oran + Z_95 ** 2 / (2 * olcum_sayisi)) / payda
    varyans = oran * (1 - oran) / olcum_sayisi + Z_95 ** 2 / (4 * olcum_sayisi ** 2)
    yari_genislik = Z_95 * np.sqrt(varyans) / payda
    return merkez - yari_genislik, merkez + yari_genislik


def kuru_referans_hesapla(gun_yagis):
    """Istasyon x mevsim (yaz, kis, tum) kuru hava asim orani ve Wilson araligi."""
    kuru_gunler = gun_yagis[gun_yagis["kuru"] & gun_yagis["asim"].notna()]
    butun_yil = kuru_gunler.assign(mevsim="tum")
    gruplar = pd.concat([kuru_gunler, butun_yil]).groupby(["istasyon", "mevsim"])["asim"]
    referans = gruplar.agg(n_kuru="size", asim_k="sum").reset_index()
    referans["p0"] = referans["asim_k"] / referans["n_kuru"]
    referans["ga_alt"], referans["ga_ust"] = wilson_araligi(referans["p0"], referans["n_kuru"])
    return referans


# ---------------------------------------------------------------- istasyon ici egri
def egri_verisi_hazirla(olay_olcum, kuru_referans):
    """Olay sonrasi olcumlere kendi istasyonunun ayni mevsimdeki kuru referansini ekler."""
    mevsimlik = kuru_referans.loc[kuru_referans["mevsim"] != "tum", ["istasyon", "mevsim", "p0", "n_kuru"]]
    belirli = olay_olcum[olay_olcum["asim"].notna()]
    tablo = belirli.merge(mevsimlik, on=["istasyon", "mevsim"], how="left")
    # Az sayida kuru gunden hesaplanan referans gurultulu olur; bu istasyon-mevsimler disarida.
    tablo = tablo[tablo["n_kuru"] >= MIN_KURU].copy()
    tablo["fark"] = tablo["asim"] - tablo["p0"]
    return tablo


def egri_guven_araligi(istasyon_gun, rastgele):
    """Istasyonlari yeniden ornekleyerek gun bazinda farkin %95 araligini bulur.

    Olcumler yerine istasyonlar cekilir, cunku ayni istasyonun olcumleri birbirine bagimlidir."""
    genis = istasyon_gun.pivot_table(index="istasyon", columns="gun", values=["s_asim", "s_p0", "n"],
                                     aggfunc="sum", fill_value=0)
    asim, referans, sayi = genis["s_asim"].values, genis["s_p0"].values, genis["n"].values
    farklar = []
    for _ in range(BOOT_EGRI):
        secilen = rastgele.integers(0, len(genis), len(genis))
        toplam_fark = asim[secilen].sum(0) - referans[secilen].sum(0)
        farklar.append(toplam_fark / np.maximum(sayi[secilen].sum(0), 1))
    alt, ust = np.percentile(np.array(farklar), [2.5, 97.5], axis=0)
    gunler = genis["n"].columns
    return pd.Series(alt, index=gunler), pd.Series(ust, index=gunler)


def gun_egrisi(egri_verisi, rastgele=None):
    """Gun bazinda ham oran, ortalama kuru referans, fark, oran ve istasyon medyani.

    rastgele verilirse farkin bootstrap araligi da eklenir."""
    istasyon_gun = egri_verisi.groupby(["istasyon", "gun"]).agg(
        s_asim=("asim", "sum"), s_p0=("p0", "sum"), n=("asim", "size")).reset_index()
    toplam = istasyon_gun.groupby("gun")[["s_asim", "s_p0", "n"]].sum()
    egri = pd.DataFrame({"n_olcum": toplam.n, "ham_oran": toplam.s_asim / toplam.n,
                         "kuru_ref": toplam.s_p0 / toplam.n})
    egri["fark"] = egri["ham_oran"] - egri["kuru_ref"]
    egri["oran"] = egri["ham_oran"] / egri["kuru_ref"]
    istasyon_gun["istasyon_farki"] = (istasyon_gun.s_asim - istasyon_gun.s_p0) / istasyon_gun.n
    yeterli = istasyon_gun[istasyon_gun["n"] >= MIN_IST_GUN]
    medyan = yeterli.groupby("gun")["istasyon_farki"].agg(["median", "size"])
    egri["ist_medyan_fark"], egri["n_ist"] = medyan["median"], medyan["size"]
    if rastgele is not None:
        egri["fark_ga_alt"], egri["fark_ga_ust"] = egri_guven_araligi(istasyon_gun, rastgele)
    return egri.reset_index()


# ---------------------------------------------------------------- iyilesme gunu
def karsilastirilabilir_istasyonlar(olay_olcum):
    """En az MIN_OLAY olayda hem ilk 72 saatte hem sonrasinda olcumu olan istasyonlar."""
    belirli = olay_olcum[olay_olcum["asim"].notna()]
    gunler = belirli.groupby(["istasyon", "olay_id"])["gun"].agg(["min", "max"])
    iki_donem_de_var = (gunler["min"] <= ERKEN_GUN) & (gunler["max"] > ERKEN_GUN)
    uygun_olay = iki_donem_de_var.groupby("istasyon").sum()
    return uygun_olay[uygun_olay >= MIN_OLAY].index


def ilk_donus_gunu(asim_toplami, olcum_sayisi, kuru_oran, kuru_sayi):
    """Asim oraninin kuru referansin Wilson ust sinirina indigi ilk gun; yoksa DONMEDI."""
    oran = asim_toplami / np.maximum(olcum_sayisi, 1)
    ust_sinir = wilson_araligi(kuru_oran, kuru_sayi)[1]
    dondu = (olcum_sayisi >= MIN_N) & (oran <= np.asarray(ust_sinir)[..., None])
    return np.where(dondu.any(-1), dondu.argmax(-1), DONMEDI)


def kalici_donus_gunu(oran, degerlendirilebilir, ust_sinir):
    """Sonraki butun degerlendirilebilir gunlerde de kuru duzeyde kalinan ilk gun."""
    yuksek_gunler = np.where(degerlendirilebilir & (oran > ust_sinir))[0]
    if len(yuksek_gunler):
        return int(yuksek_gunler.max() + 1)
    return int(np.argmax(degerlendirilebilir)) if degerlendirilebilir.any() else DONMEDI


def olay_gun_matrisi(olcumler):
    """Satiri olay, sutunu gun olan iki matris: asim toplami ve olcum sayisi."""
    olay_sirasi, olaylar = pd.factorize(olcumler["olay_id"])
    asim_toplami = np.zeros((len(olaylar), GUN_SAYISI))
    olcum_sayisi = np.zeros((len(olaylar), GUN_SAYISI))
    np.add.at(asim_toplami, (olay_sirasi, olcumler["gun"].values), olcumler["asim"].values)
    np.add.at(olcum_sayisi, (olay_sirasi, olcumler["gun"].values), 1)
    return asim_toplami, olcum_sayisi


def istasyon_iyilesmesi(olcumler, kuru_asim, tekrar, rastgele):
    """Tek istasyonun iyilesme gunu, kalici donus gunu ve bootstrap araligi."""
    asim_toplami, olcum_sayisi = olay_gun_matrisi(olcumler)
    gun_asim, gun_sayi = asim_toplami.sum(0), olcum_sayisi.sum(0)
    olay_sayisi, kuru_sayi = len(asim_toplami), len(kuru_asim)
    degerlendirilebilir = gun_sayi >= MIN_N
    ilk_gunler = int(degerlendirilebilir[:5].sum())
    sonuc = dict(n_olay=olay_sayisi, n_kuru=kuru_sayi, deg_gun_0_4=ilk_gunler, n_olcum=int(gun_sayi.sum()))
    for gun in range(GUN_SAYISI):
        sonuc[f"r{gun}"] = gun_asim[gun] / gun_sayi[gun] if gun_sayi[gun] else np.nan
        sonuc[f"n{gun}"] = int(gun_sayi[gun])
    # Ilk bes gunun en az ucu gorulmeden donus gunu soylenemez.
    sonuc["belirsiz"] = kuru_sayi < MIN_KURU or olay_sayisi < MIN_OLAY or ilk_gunler < 3
    if kuru_sayi == 0:
        return sonuc
    kuru_oran = kuru_asim.mean()
    ust_sinir = float(wilson_araligi(kuru_oran, kuru_sayi)[1])
    oran = gun_asim / np.maximum(gun_sayi, 1)
    sonuc.update(p0=kuru_oran, p0_ga_ust=ust_sinir,
                 gun=int(ilk_donus_gunu(gun_asim, gun_sayi, kuru_oran, kuru_sayi)),
                 kalici_gun=kalici_donus_gunu(oran, degerlendirilebilir, ust_sinir))
    # Olaylar butun olarak cekilir: bir olayin gunleri birbirine bagimlidir.
    secilen_olaylar = rastgele.integers(0, olay_sayisi, (tekrar, olay_sayisi))
    secilen_kuru = rastgele.integers(0, kuru_sayi, (tekrar, kuru_sayi))
    boot_gunler = ilk_donus_gunu(asim_toplami[secilen_olaylar].sum(1), olcum_sayisi[secilen_olaylar].sum(1),
                                 kuru_asim[secilen_kuru].mean(1), kuru_sayi)
    sonuc.update(ga_alt=float(np.percentile(boot_gunler, 2.5)), ga_ust=float(np.percentile(boot_gunler, 97.5)),
                 boot_ort=float(boot_gunler.mean()))
    return sonuc


def siniflandir(iyilesme):
    """Nokta tahmini, bootstrap araligi ve kalici donus icin 72 saat siniflarini ekler."""
    tablo = iyilesme.copy()
    once, saatinde, sonra, genis, belirsiz = SINIF_SIRASI
    for gun_sutunu, sinif_sutunu in [("gun", "sinif"), ("kalici_gun", "kalici_sinif")]:
        gun = tablo[gun_sutunu]
        sinif = np.select([gun < ERKEN_GUN, gun == ERKEN_GUN], [once, saatinde], sonra)
        tablo[sinif_sutunu] = np.where(tablo["belirsiz"], belirsiz, sinif)
    alt, ust = tablo["ga_alt"], tablo["ga_ust"]
    # Aralik birden fazla sinifi kapsiyorsa (kesirli uc degerler dahil) hicbir sinif secilmez.
    kosullar = [ust <= ERKEN_GUN - 1, alt >= ERKEN_GUN + 1, (alt == ERKEN_GUN) & (ust == ERKEN_GUN)]
    aralik_sinifi = np.select(kosullar, [once, sonra, saatinde], genis)
    tablo["ga_sinif"] = np.where(tablo["belirsiz"], belirsiz, aralik_sinifi)
    return tablo


def iyilesme_tablosu(olay_olcum, gun_yagis, mevsim, rastgele, tekrar=BOOT_IYILESME):
    """Karsilastirilabilir istasyonlarin iyilesme siniflari. mevsim: "kis" veya "tum_yil"."""
    istasyonlar = karsilastirilabilir_istasyonlar(olay_olcum)
    olcumler = olay_olcum[olay_olcum["asim"].notna()]
    kuru_gunler = gun_yagis[gun_yagis["kuru"] & gun_yagis["asim"].notna()]
    if mevsim != "tum_yil":
        olcumler = olcumler[olcumler["olay_mevsim"] == mevsim]
        kuru_gunler = kuru_gunler[kuru_gunler["mevsim"] == mevsim]
    olcum_gruplari = dict(tuple(olcumler.groupby("istasyon")))
    kuru_gruplari = dict(tuple(kuru_gunler.groupby("istasyon")["asim"]))
    satirlar = []
    for istasyon in istasyonlar:
        if istasyon not in olcum_gruplari:
            satirlar.append(dict(istasyon=istasyon, n_olay=0, belirsiz=True))
            continue
        kuru_asim = kuru_gruplari.get(istasyon, pd.Series(dtype=float)).to_numpy(float)
        sonuc = istasyon_iyilesmesi(olcum_gruplari[istasyon], kuru_asim, tekrar, rastgele)
        satirlar.append(dict(istasyon=istasyon, **sonuc))
    return siniflandir(pd.DataFrame(satirlar))


def sinif_sayilari(sinif_sutunu):
    """Sinif sutunundaki istasyon sayilari, sabit sirayla."""
    return sinif_sutunu.value_counts().reindex(SINIF_SIRASI).fillna(0).astype(int)


# ---------------------------------------------------------------- tum adimlar
def senaryo_calistir(yagis_gunluk, istasyon_gun, kuru_pencere=KURU_PENCERE):
    """Bir yagis serisi ve asim tanimiyla 04, 05 ve 06'nin ana hesaplarini bastan sona yapar.

    Her senaryo ayni tohumla baslar; boylece fark rastgelelikten degil girdiden gelir."""
    istasyonlar = yagis_gunluk["istasyon"].unique()
    olcumler = istasyon_gun[istasyon_gun["istasyon"].isin(istasyonlar)]
    olaylar, gun_yagis = olay_ve_gun_tablolari(yagis_gunluk, olcumler, kuru_pencere)
    olay_olcum = olay_olcum_tablosu(olaylar, gun_yagis)
    egri_verisi = egri_verisi_hazirla(olay_olcum, kuru_referans_hesapla(gun_yagis))
    egri = gun_egrisi(egri_verisi, np.random.default_rng(TOHUM_EGRI))
    iyilesme = iyilesme_tablosu(olay_olcum, gun_yagis, "kis", np.random.default_rng(TOHUM_IYILESME))
    return dict(olaylar=olaylar, gun_yagis=gun_yagis, olay_olcum=olay_olcum, egri_verisi=egri_verisi,
                egri=egri, iyilesme=iyilesme)


# ---------------------------------------------------------------- model verisi ve dogrulama
def su_yili(tarihler):
    """Ekim-Eylul sezonu, bittigi yilla adlandirilir: 2010-10-01 -> 2011."""
    return tarihler.dt.year + (tarihler.dt.month >= SU_YILI_ILK_AY).astype(int)


def firtina_numarasi(olaylar):
    """Ayni ilcede ust uste binen veya ardisik gunlere denk gelen olaylara ayni numarayi verir."""
    sirali = olaylar.sort_values(["ilce", "olay_bas", "olay_bit"])
    onceki_bitis = sirali.groupby("ilce")["olay_bit"].cummax().groupby(sirali["ilce"]).shift(1)
    # Ilcenin ilk olayinda onceki_bitis bostur; karsilastirma False verir ve olay yeni firtina sayilir.
    devam = sirali["olay_bas"] <= onceki_bitis + pd.Timedelta(days=1)
    return (~devam).cumsum().reindex(olaylar.index)


def firtina_sezonu(olaylar):
    """Her olayin sezonu: firtinanin ilk gununun su yili.

    Yoksa 30 Eylul-1 Ekim yagisi bazi istasyonlarda egitime, komsularinda teste girerdi."""
    firtina_basi = olaylar.groupby(firtina_numarasi(olaylar))["olay_bas"].transform("min")
    return su_yili(firtina_basi)


def onceki_olcum_ekle(satirlar, gecmis, gecikme=LAB_GECIKME_GUN):
    """Her satira, o gun sonucu bilinen son olcumu ekler (onceki_asim, onceki_gun).

    gecmis: istasyon, tarih, asim. gecikme: sonucun laboratuvardan cikmasi icin gecen gun; 1 oldugunda
    en erken bir onceki gunun olcumu kullanilir, ayni gunun olcumu hicbir zaman kullanilmaz."""
    sag = gecmis[["istasyon", "tarih", "asim"]].rename(columns={"asim": "onceki_asim", "tarih": "onceki_tarih"})
    sonuc_gunu = sag["onceki_tarih"] + pd.Timedelta(days=gecikme)
    sag["tarih"] = sonuc_gunu.astype(satirlar["tarih"].dtype)  # merge_asof iki tarafta ayni tarih turunu ister
    sol = satirlar.drop(columns=["onceki_asim", "onceki_gun"], errors="ignore")
    sol = sol.assign(satir_sirasi=np.arange(len(sol))).sort_values("tarih")
    sonuc = pd.merge_asof(sol, sag.sort_values("tarih"), on="tarih", by="istasyon")
    sonuc["onceki_gun"] = (sonuc["tarih"] - sonuc["onceki_tarih"]).dt.days
    sonuc = sonuc.sort_values("satir_sirasi").drop(columns=["satir_sirasi", "onceki_tarih"])
    sonuc.index = satirlar.index
    return sonuc


def takip_supheli_mi(satirlar):
    """Sonucu bilinen son olcum en fazla TAKIP_GUN gun once ve asim mi. Onceki olcum yoksa False."""
    return (satirlar["onceki_gun"] <= TAKIP_GUN) & (satirlar["onceki_asim"] == 1)


def kuru_referans_oncesi(satirlar, kuru_gunler, gruplar, en_az_gun):
    """Her satir icin, o tarihten onceki kuru gunlerin asim orani; gun sayisi yetmezse bos.

    gruplar: referansin ayri hesaplandigi sutunlar, ornegin ["istasyon", "mevsim"]."""
    birikimli = kuru_gunler.sort_values("tarih")[gruplar + ["tarih", "asim"]].copy()
    birikimli["n_kuru"] = birikimli.groupby(gruplar).cumcount() + 1
    birikimli["asim_k"] = birikimli.groupby(gruplar)["asim"].cumsum()
    sol = satirlar[gruplar + ["tarih"]].assign(satir_sirasi=np.arange(len(satirlar))).sort_values("tarih")
    sonuc = pd.merge_asof(sol, birikimli.drop(columns="asim"), on="tarih", by=gruplar, allow_exact_matches=False)
    sonuc = sonuc.sort_values("satir_sirasi")
    oran = (sonuc["asim_k"] / sonuc["n_kuru"]).where(sonuc["n_kuru"] >= en_az_gun)
    return oran.set_axis(satirlar.index)


def kat_verisi(model, sezon):
    """Bir sezonu test, digerlerini egitim yapar; ayni olayin iki tarafa dusmedigini denetler."""
    egitim = model[model["su_yili"] != sezon]
    test = model[model["su_yili"] == sezon]
    ortak_olaylar = set(egitim["olay_id"].dropna()) & set(test["olay_id"].dropna())
    if ortak_olaylar:
        raise ValueError(f"{sezon}: {len(ortak_olaylar)} olay hem egitimde hem testte")
    return egitim, test


def ayni_ozgullukte_duyarlilik(gercek, olasilik, ozgulluk):
    """Verilen ozgullukte ROC egrisinden okunan duyarlilik.

    Az sayida farkli deger veren yontemde bu ozgulluge tam denk gelen esik olmayabilir. O zaman iki komsu
    esigin arasi dogrusal doldurulur; bu, iki esik arasinda rastgele secim yapmaya karsilik gelir."""
    yanlis_alarm, duyarlilik, _ = roc_curve(gercek, olasilik, drop_intermediate=False)
    # Ayni yanlis alarm oraninda en yuksek duyarlilik gecerlidir.
    en_iyi = pd.Series(duyarlilik).groupby(yanlis_alarm).max()
    return float(np.interp(1 - ozgulluk, en_iyi.index, en_iyi.values))


def tahmin_metrikleri(gercek, olasilik, referans_olasilik, ozgulluk):
    """Bir yontemin metrikleri. referans_olasilik: 72 saat kuralinin olasiliklari (skill score paydasi)."""
    brier = brier_score_loss(gercek, olasilik)
    return dict(brier=brier, brier_skill=1 - brier / brier_score_loss(gercek, referans_olasilik),
                log_loss=log_loss(gercek, np.clip(olasilik, OLASILIK_KIRPMA, 1 - OLASILIK_KIRPMA)),
                pr_auc=average_precision_score(gercek, olasilik), roc_auc=roc_auc_score(gercek, olasilik),
                duyarlilik=ayni_ozgullukte_duyarlilik(gercek, olasilik, ozgulluk))


def sezon_metrikleri(tahminler, yontemler):
    """Her sezon ve yontem icin metrikler. yontemler: {olasilik sutunu: gorunen ad}.

    tahminler'de su_yili, asim, kural_72 ve uyari_gunu (72 saat kuralinin uyardigi gunler) bulunmalidir."""
    satirlar = []
    for sezon, grup in tahminler.groupby("su_yili"):
        asim = grup["asim"] == 1
        ozgulluk = (~grup.loc[~asim, "uyari_gunu"]).mean()
        for sutun, ad in yontemler.items():
            metrikler = tahmin_metrikleri(grup["asim"], grup[sutun], grup["kural_72"], ozgulluk)
            satirlar.append(dict(su_yili=sezon, satir=len(grup), asim_sayisi=int(asim.sum()),
                                 asim_orani=asim.mean(), yontem=ad, **metrikler, ozgulluk=ozgulluk))
    return pd.DataFrame(satirlar)


def metrikleri_birlestir(sezonlar):
    """Sezon metriklerinin agirlikli ortalamasi; ilk yontem 72 saat kurali olmalidir.

    Brier ve log loss satir sayisiyla agirliklanir; sonuc butun satirlarin ortalamasina esittir. Siralama
    metrikleri (PR-AUC, ROC-AUC, duyarlilik) sezon icinde hesaplanir: yontemin orani kattan kata biraz
    degisir ve sezonlar karistirilinca bu oynama siralamayi yapay olarak bozar."""
    satirlar = []
    for ad, grup in sezonlar.groupby("yontem", sort=False):
        temiz_sayisi = grup["satir"] - grup["asim_sayisi"]
        agirliklar = {"brier": grup["satir"], "log_loss": grup["satir"], "pr_auc": grup["asim_sayisi"],
                      "roc_auc": grup["asim_sayisi"], "duyarlilik": grup["asim_sayisi"], "ozgulluk": temiz_sayisi}
        ortalamalar = {metrik: np.average(grup[metrik], weights=agirlik) for metrik, agirlik in agirliklar.items()}
        satirlar.append(dict(yontem=ad, **ortalamalar))
    sonuc = pd.DataFrame(satirlar)
    sonuc.insert(2, "brier_skill", 1 - sonuc["brier"] / sonuc["brier"].iloc[0])
    return sonuc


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


def sezon_ozeti(sezonlar):
    """Sezonlar arasindaki dagilim ve kuraldan iyi olunan sezon sayisi."""
    ozet = sezonlar.groupby("yontem", sort=False).agg(
        brier_medyan=("brier", "median"), brier_en_dusuk=("brier", "min"), brier_en_yuksek=("brier", "max"),
        skill_medyan=("brier_skill", "median"), roc_auc_medyan=("roc_auc", "median"),
        pr_auc_medyan=("pr_auc", "median"), duyarlilik_medyan=("duyarlilik", "median"),
        kuraldan_iyi_sezon=("brier_skill", lambda skill: int((skill > 0).sum())), sezon=("su_yili", "size"))
    return ozet.reset_index()


def kalibrasyon_tablosu(gercek, olasilik):
    """Tahmin olasiligi kutularinda ortalama tahmin ve gerceklesen asim orani."""
    kutu = pd.cut(olasilik, KALIBRASYON_SINIRLARI, include_lowest=True)
    veri = pd.DataFrame({"tahmin": olasilik, "gercek": gercek})
    ozet = veri.groupby(kutu, observed=True).agg(n=("gercek", "size"), ortalama_tahmin=("tahmin", "mean"),
                                                 gerceklesen=("gercek", "mean"))
    ozet["fark"] = ozet["gerceklesen"] - ozet["ortalama_tahmin"]
    return ozet.rename_axis("olasilik_kutusu").reset_index()


# ---------------------------------------------------------------- lojistik regresyon
def gun_egrisi_sutunlari(gunler):
    """Gun icin kubik spline sutunlari; hepsi 0. gunde sifirdir, yani 0. gun referanstir."""
    donusturucu = SplineTransformer(knots=np.reshape(GUN_DUGUMLERI, (-1, 1)), degree=3, include_bias=True)
    sutunlar = donusturucu.fit(np.reshape(GUN_DUGUMLERI, (-1, 1))).transform(np.reshape(gunler, (-1, 1)))
    # Sutunlarin toplami her gun 1'dir; biri atilmazsa "yagis" sutunuyla ayni bilgiyi tasir.
    sifir_gunu = donusturucu.transform([[0]])
    return (sutunlar - sifir_gunu)[:, 1:]


def tasarim_matrisi(satirlar, ilceler, istasyonlar, istasyon_egimi=False):
    """Lojistik modelin girdi matrisi (seyrek) ve sutun adlari. Istasyon sutunlari en sondadir.

    istasyon_egimi: her istasyona kendi yagis etkisi (istasyon x yagis) ve 4-10. gunlerdeki farki
    (istasyon x gec) da eklenir (Asama 4b).

    "yagis" ile baslayan sutunlar kuru satirlarda 0'dir; model kuru seviyeyi geri kalanlardan ogrenir."""
    yagis = satirlar["olay_sonrasi"].to_numpy(float)
    log_yagis = satirlar["log_yagis"].fillna(0).to_numpy() - np.log(REFERANS_YAGIS_MM)
    log_kuru = np.log(satirlar["onceki_kuru_gun"].fillna(REFERANS_KURU_GUN).to_numpy(float) / REFERANS_KURU_GUN)
    ilk_yagis = satirlar["ilk_yagis"].fillna(0).to_numpy(float)
    onceki_asim = satirlar["onceki_asim"].fillna(0).to_numpy(float)
    log_onceki = np.log(satirlar["onceki_gun"].fillna(REFERANS_OLCUM_GUN).to_numpy(float) / REFERANS_OLCUM_GUN)
    sutunlar = {
        "sabit": np.ones(len(satirlar)),
        "kis": (satirlar["mevsim"] == "kis").to_numpy(float),
        "yil_10": (satirlar["yil"].to_numpy(float) - REFERANS_YIL) / 10,
        "onceki_asim": onceki_asim,
        "onceki_gun_log": log_onceki,
        "onceki_asim x gun_log": onceki_asim * log_onceki,
        "onceki_yok": satirlar["onceki_asim"].isna().to_numpy(float),
        "takip_supheli": satirlar["takip_supheli"].to_numpy(float),
        "yagis": yagis,
        "yagis: log_mm": yagis * log_yagis,
        "yagis: log_kuru_gun": yagis * log_kuru,
        "yagis: ilk_yagis": yagis * ilk_yagis}
    for tip in ISTASYON_TIPLERI:
        if tip != TIP_REFERANS:
            sutunlar[f"tip {tip}"] = (satirlar["tip"] == tip).to_numpy(float)
    for ilce in ilceler:
        if ilce != ILCE_REFERANS:
            sutunlar[f"ilce {ilce}"] = (satirlar["ilce"] == ilce).to_numpy(float)
    # 4 istasyonluk "belirsiz" tipin ayri bir gun egrisini ogrenecek kadar verisi yok.
    egrili_tipler = [tip for tip in ISTASYON_TIPLERI if tip not in (TIP_REFERANS, "belirsiz")]
    for tip in egrili_tipler:
        sutunlar[f"yagis: {tip}"] = yagis * sutunlar[f"tip {tip}"]
    egri = gun_egrisi_sutunlari(satirlar["gun"].fillna(0).to_numpy(float))
    carpanlar = {"": yagis, " x log_mm": sutunlar["yagis: log_mm"], " x ilk_yagis": sutunlar["yagis: ilk_yagis"]}
    carpanlar.update({f" x {tip}": sutunlar[f"yagis: {tip}"] for tip in egrili_tipler})
    for ek, carpan in carpanlar.items():
        for sira in range(egri.shape[1]):
            sutunlar[f"yagis: gun_{sira + 1}{ek}"] = carpan * egri[:, sira]
    istasyon_sirasi = pd.Categorical(satirlar["istasyon"], categories=istasyonlar).codes
    if (istasyon_sirasi < 0).any():
        raise ValueError("istasyon listesinde olmayan istasyon var")
    istasyon_matrisi = csr_matrix((np.ones(len(satirlar)), (np.arange(len(satirlar)), istasyon_sirasi)),
                                  shape=(len(satirlar), len(istasyonlar)))
    bloklar = [csr_matrix(np.column_stack(list(sutunlar.values()))), istasyon_matrisi]
    adlar = list(sutunlar) + [f"istasyon {istasyon}" for istasyon in istasyonlar]
    if istasyon_egimi:
        gec = yagis * (satirlar["gun"].fillna(0).to_numpy() > KURAL_GUN)
        for ad, carpan in [("istasyon_yagis", yagis), ("istasyon_gec", gec)]:
            # Istasyon matrisinin satirlari carpanla olceklenir; kuru satirlarda bu sutunlar 0 olur.
            bloklar.append(istasyon_matrisi.multiply(carpan[:, None]).tocsr())
            adlar += [f"{ad} {istasyon}" for istasyon in istasyonlar]
    return hstack(bloklar, format="csr"), adlar


def ceza_vektoru(adlar, istasyon_cezasi, egim_cezasi=None):
    """Yalniz istasyon katsayilari cezalandirilir: az verili istasyon kendi tipinin ortalamasina cekilir.

    egim_cezasi: istasyona ozel yagis etkilerinin (istasyon_yagis, istasyon_gec) cezasi."""
    ceza = []
    for ad in adlar:
        if ad.startswith("istasyon "):
            ceza.append(istasyon_cezasi)
        elif ad.startswith(("istasyon_yagis ", "istasyon_gec ")):
            ceza.append(egim_cezasi)
        else:
            ceza.append(SABIT_CEZA)
    return np.array(ceza, dtype=float)


def lojistik_olasilik(matris, katsayi):
    """Modelin asim olasiliklari."""
    return expit(matris @ katsayi)


def lojistik_kur(matris, asim, ceza, agirlik=None, baslangic=None):
    """L2 cezali lojistik regresyonu Newton yontemiyle kurar; katsayilari ve ikinci turev matrisini dondurur.

    Cezali log-olabilirlik: toplam(agirlik * log-olabilirlik) - 0.5 * toplam(ceza * katsayi^2).
    scikit-learn butun katsayilara ayni cezayi verir; burada her katsayinin cezasi ayri."""
    asim = np.asarray(asim, float)
    agirlik = np.ones(len(asim)) if agirlik is None else np.asarray(agirlik, float)
    katsayi = np.zeros(matris.shape[1]) if baslangic is None else baslangic.copy()
    for _ in range(NEWTON_EN_COK):
        olasilik = lojistik_olasilik(matris, katsayi)
        egim = matris.T @ (agirlik * (asim - olasilik)) - ceza * katsayi
        satir_agirligi = agirlik * olasilik * (1 - olasilik)
        ikinci_turev = (matris.T @ matris.multiply(satir_agirligi[:, None]).tocsr()).toarray()
        ikinci_turev[np.diag_indices_from(ikinci_turev)] += ceza
        adim = np.linalg.solve(ikinci_turev, egim)
        # Cok buyuk adim olasiliklari 0 veya 1'e yapistirir ve yontem iraksar.
        katsayi = katsayi + adim * min(1, NEWTON_EN_BUYUK_ADIM / np.abs(adim).max())
        if np.abs(adim).max() < NEWTON_HASSASIYET:
            return katsayi, ikinci_turev
    raise RuntimeError("lojistik regresyon yakinsamadi")


def istasyon_cezasi_sec(matris, satirlar, adlar):
    """Istasyon cezasini sezon gruplariyla ic capraz dogrulamada, log loss'a gore secer."""
    sezonlar = np.sort(satirlar["su_yili"].unique())
    grup = satirlar["su_yili"].map({sezon: sira % IC_KAT for sira, sezon in enumerate(sezonlar)}).to_numpy()
    asim = satirlar["asim"].to_numpy()
    kayiplar = np.zeros(len(CEZA_IZGARASI))
    for kat in range(IC_KAT):
        egitim, sinama = np.where(grup != kat)[0], np.where(grup == kat)[0]
        katsayi = None
        for sira, deger in enumerate(CEZA_IZGARASI):
            katsayi, _ = lojistik_kur(matris[egitim], asim[egitim], ceza_vektoru(adlar, deger), baslangic=katsayi)
            kayiplar[sira] += log_loss(asim[sinama], lojistik_olasilik(matris[sinama], katsayi), normalize=False)
    return CEZA_IZGARASI[int(np.argmin(kayiplar))], kayiplar / len(satirlar)


def oran_toparlanma_gunu(olasilik, kuru, oran_esik):
    """Gunluk olasiligin kuru olasiliga oraninin ilk kez oran_esik'e indigi gun; inmezse DONMEDI.

    olasilik: (..., istasyon, gun), kuru: (istasyon,). Goreli olcu kirli istasyonu yalniz kuru seviyesi
    yuksek oldugu icin cezalandirmaz."""
    dustu = olasilik / kuru[:, None] <= oran_esik
    return np.where(dustu.any(axis=-1), dustu.argmax(axis=-1), DONMEDI)


def toparlanma_gunu(fazla_risk, delta):
    """Son eksendeki gunlerde fazla riskin delta'nin altina indigi ilk gun; hic inmezse DONMEDI."""
    dustu = fazla_risk < delta
    return np.where(dustu.any(axis=-1), dustu.argmax(axis=-1), DONMEDI)


# ---------------------------------------------------------------- istasyon kuru orani (29, 31, 32)
def istasyon_kuru_oranlari(satirlar, en_az_gun=MIN_KURU):
    """Projenin tek istasyon kuru orani tanimi (4c ana yontemi): model verisinin olay_sonrasi = 0 satirlarinda
    istasyon x mevsim asim orani ve kuru gun sayisi. Sutunlar ("oran" | "gun", mevsim)."""
    # olay_sonrasi = 0 satirlari yagis penceresi disindaki kuru gunlerdir; 04'un kuru_referans tablosu ise
    # pencerenin 7-10. gunlerindeki kuru gunleri de sayar, bu yuzden ondan farkli cikar.
    kuru = satirlar[satirlar["olay_sonrasi"] == 0]
    ozet = kuru.groupby(["istasyon", "mevsim"])["asim"].agg(oran="mean", gun="size")
    # Az kuru gunden hesaplanan oran gurultulu olur; bos birakilir.
    ozet.loc[ozet["gun"] < en_az_gun, "oran"] = np.nan
    return ozet.unstack("mevsim")


# ---------------------------------------------------------------- toparlanma senaryolari (25, 27, 28)
def istasyon_bilgisi(model):
    """Her istasyonun tipi, ilcesi, veri miktari ve koordinat isareti."""
    bilgi = model.groupby("istasyon").agg(tip=("tip", "first"), ilce=("ilce", "first"), satir=("asim", "size"),
                                          yagis_satiri=("olay_sonrasi", "sum")).reset_index()
    liste = kontrol_listesi_oku().rename(columns={"istasyon_id": "istasyon"})
    return bilgi.merge(liste[["istasyon", "ad", "koordinat_supheli"]], on="istasyon", how="left", validate="one_to_one")


def kuru_gun_medyanlari(model):
    """Kis olaylarinda, ilk yagis ve diger yagislar icin onceki kuru gun sayisinin medyani."""
    olaylar = model[(model["olay_sonrasi"] == 1) & (model["mevsim"] == "kis")].drop_duplicates("olay_id")
    return olaylar.groupby("ilk_yagis")["onceki_kuru_gun"].median().to_dict()


def senaryo_satirlari(bilgi, kuru_medyanlari):
    """Satir sirasi: once butun istasyonlarin kuru gunu, sonra senaryo x istasyon x gun."""
    ortak_kosul = bilgi[["istasyon", "tip", "ilce"]].assign(mevsim="kis", onceki_asim=0, onceki_gun=REFERANS_OLCUM_GUN,
                                                            takip_supheli=False, yil=TAHMIN_YILI)
    parcalar = [ortak_kosul.assign(olay_sonrasi=0, gun=np.nan, log_yagis=np.nan, onceki_kuru_gun=np.nan,
                                   ilk_yagis=np.nan)]
    gunler = pd.DataFrame({"gun": range(GUN_SAYISI)})
    for _, yagis_mm, ilk_yagis in SENARYOLAR:
        parcalar.append(ortak_kosul.merge(gunler, how="cross").assign(
            olay_sonrasi=1, log_yagis=np.log(yagis_mm), ilk_yagis=ilk_yagis,
            onceki_kuru_gun=kuru_medyanlari[ilk_yagis]))
    return pd.concat(parcalar, ignore_index=True)


def fazla_riskler(matris, katsayi, istasyon_sayisi):
    """Kuru olasilik (istasyon) ve fazla risk dizisi (senaryo x istasyon x gun)."""
    olasilik = lojistik_olasilik(matris, katsayi)
    kuru = olasilik[:istasyon_sayisi]
    yagisli = olasilik[istasyon_sayisi:].reshape(len(SENARYOLAR), istasyon_sayisi, GUN_SAYISI)
    return kuru, yagisli - kuru[None, :, None]


def esik_listesi():
    """(sutun adi, olcu, esik) uclusu; ana ayar ortada. Ana olcu mutlak farktir, goreli olcu duyarlilik icindir."""
    esikler = [(f"fark < {delta:g}", "mutlak", delta) for delta in sorted(DELTA_DUYARLILIK + [DELTA])]
    esikler += [(f"oran <= {oran:g}", "goreli", oran) for oran in sorted(ORAN_ESIK_DUYARLILIK + [ORAN_ESIK])]
    return esikler


def miktar_sinifi(toplam_mm):
    """Olayin toplam yagisina gore sinifi; MIKTAR_SINIRLARI alt sinirdir (2,5 <= mm < 10 ...)."""
    return pd.cut(toplam_mm, MIKTAR_SINIRLARI + [np.inf], right=False, labels=MIKTAR_ADLARI)


def sinanabilir_gruplar(egriler):
    """Tip x miktar x ilk yagis gruplarindan, her gunde en az MIN_KATMAN_ISTASYON istasyonu olanlar (True).

    egriler: 29'un gun bazinda grup tablosu (kaynak, tip, miktar, ilk, gun, istasyon sutunlari)."""
    ham = egriler[egriler["kaynak"] == "ham"]
    en_az_istasyon = ham.groupby(["tip", "miktar", "ilk"])["istasyon"].min()
    return en_az_istasyon >= MIN_KATMAN_ISTASYON
