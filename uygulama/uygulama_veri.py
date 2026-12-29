"""Harita uygulamasinin veri katmani: kucuk ozet tablolari okur, birlestirir ve acilir kutu metinlerini kurar.
Okur : cikti/asama4/g4c_ana_sonuc.csv (30), cikti/asama4/g4c_istasyon.csv (31), cikti/asama5/k1_ozellikler.csv (32)
Yazar: hicbir sey; harita.py bu modulu kullanir.
Ham veriyi (ham/, veri/) okumaz; boylece uygulama yalniz repodaki dosyalarla calisir.
Kullanim: dogrudan calistirilmaz; testleri: python -m pytest testler/test_uygulama.py
"""
import os
import sys

import pandas as pd

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(KOK, "betikler"))
from ayarlar import KURAL_GUN, PENCERE_GUN  # noqa: E402

# Ana sonuc tablosunda 10 gunde donmeyen grup PENCERE_GUN + 1 ile yazilir (ortak.DONMEDI).
DONMEDI = PENCERE_GUN + 1

YAGIS_SINIFLARI = {"küçük (2,5–10 mm)": "2,5-10 mm",
                   "orta (10–25 mm)": "10-25 mm",
                   "büyük (≥25 mm)": ">=25 mm"}
BUYUK_YAGIS = ">=25 mm"  # ana sonuc tablosu sezonun ilk yagisini yalniz buyuk yagis icin veriyor

TIP_ADLARI = {"acik_plaj": "açık plaj", "dere_drenaj": "dere/drenaj", "kapali_koy": "kapalı koy",
              "belirsiz": "belirsiz"}
KIRLILIK_ADLARI = {"dusuk": "düşük", "orta": "orta", "yuksek": "yüksek", "veri yetersiz": "veri yetersiz"}
KUME_ADLARI = {"temiz, yagmura az tepki veren": "temiz, yağmura az tepki veren",
               "yagmurla kirlenen": "yağmurla kirlenen", "surekli kirli": "sürekli kirli",
               "kumelenmedi (veri yetersiz)": "kümelenmedi (veri yetersiz)"}
SINIF_ADLARI = {"yetiyor": "72 saat yetiyor", "yetmiyor": "72 saat yetmiyor", "belirsiz": "belirsiz"}

# Gri hem "belirsiz" hem "veri yetersiz" icin: ikisi de "bilgi yok" demek.
GRI = "#8c8c8c"
SINIF_RENKLERI = {"yetiyor": "#1a9850", "yetmiyor": "#d73027", "belirsiz": GRI}
# Kirlilik sirali bir olcu; yesil-kirmizi kullanilmaz ki bekleme gorunumuyle karismasin.
KIRLILIK_RENKLERI = {"dusuk": "#74add1", "orta": "#f4a442", "yuksek": "#8e0152", "veri yetersiz": GRI}

BELIRSIZ_METNI = "veri bu durum için kesin bir süre göstermiyor"
TIP_NOTU = ("Bekleme süresi bu istasyonun tipine ({tip}) ait grup sonucudur; tek tek istasyonların "
            "toparlanma süresi veride güvenilir biçimde ölçülemedi.")
UYARI = "Bu bir karar destek prototipidir, resmi plaj uyarılarının yerine geçmez."


def yol(*parcalar):
    """Proje kokune gore dosya yolu."""
    return os.path.join(KOK, *parcalar)


def tablolari_oku():
    """Uygulamanin kullandigi uc ozet tabloyu okur: grup sonucu, istasyon kirliligi, kume etiketleri."""
    gruplar = pd.read_csv(yol("cikti", "asama4", "g4c_ana_sonuc.csv"))
    kirlilik = pd.read_csv(yol("cikti", "asama4", "g4c_istasyon.csv"))
    kumeler = pd.read_csv(yol("cikti", "asama5", "k1_ozellikler.csv"))
    return gruplar, istasyon_tablosu(kirlilik, kumeler)


def istasyon_tablosu(kirlilik, kumeler):
    """Istasyon basina tek satir: ad, tip, kirlilik, koordinat ve okunur kume adi."""
    konumlar = kumeler[["istasyon", "enlem", "boylam", "kume_adi"]]
    tablo = kirlilik.merge(konumlar, on="istasyon", how="left", validate="one_to_one")
    # Kaynak dosyadaki aciklamalarda tirnaklar ters bolu ile kacirilmis (ornek: 50\' N).
    tablo["ad"] = tablo["aciklama"].astype(str).str.replace("\\'", "'", regex=False)
    tablo["kume_adi"] = tablo["kume_adi"].map(KUME_ADLARI)
    return tablo.sort_values("istasyon").reset_index(drop=True)


def grup_satiri(gruplar, tip, miktar, ilk):
    """Secilen tip ve senaryonun ana sonuc satiri; tipi belirsiz istasyon icin None."""
    secili = gruplar[(gruplar["tip"] == tip) & (gruplar["miktar"] == miktar) & (gruplar["ilk"] == ilk)]
    if secili.empty:
        return None
    return secili.iloc[0]


def gun_metni(gun):
    """Gun sayisi metni; 10 gunluk izlemede donmeyen grup icin sayi yazilmaz."""
    if gun >= DONMEDI:
        return f"{PENCERE_GUN} günde dönmedi"
    return str(int(gun))


def bekleme_metni(satir):
    """Onerilen bekleme metni. Belirsiz hucrede sayi verilmez, cunku sonuc esige ya da ornekleme gore degisiyor."""
    if satir is None:
        return "istasyon tipi belirlenemedi; bu istasyon için grup sonucu yok"
    if satir["sinif"] == "belirsiz":
        return BELIRSIZ_METNI
    aralik = f"%95 aralık {gun_metni(satir['ana_alt'])}–{gun_metni(satir['ana_ust'])}"
    if satir["ana_gun"] >= DONMEDI:
        nokta = f"{PENCERE_GUN} günlük izlemede kuru düzeye dönmedi"
    else:
        nokta = f"{int(satir['ana_gun'])} gün"
    return f"{nokta} ({aralik}); {SINIF_ADLARI[satir['sinif']]}"


def sinif_rengi(sinif):
    """Bekleme gorunumunde nokta rengi; grup sonucu yoksa gri."""
    return SINIF_RENKLERI.get(sinif, GRI)


def kirlilik_rengi(kirlilik):
    """Kirlilik gorunumunde nokta rengi."""
    return KIRLILIK_RENKLERI.get(kirlilik, GRI)


def belirsizlik_notlari(istasyon, satir):
    """Acilir kutudaki notlar. Tip notu her zaman ilk sirada."""
    notlar = [TIP_NOTU.format(tip=TIP_ADLARI[istasyon["tip"]])]
    if satir is not None and satir["kaynak"] != "ham":
        model_adi = str(satir["kaynak"]).replace("Asama", "Aşama")
        notlar.append(f"Bu senaryo ham veriyle sınanamadı; ana tablodaki değer {model_adi} modelinin tahmini.")
    if satir is not None and satir["sinif"] == "belirsiz":
        notlar.append(f"Sınıf eşiğe ya da istasyon örneklemine göre değişiyor; {KURAL_GUN * 24} saat için "
                      "kesin bir sonuç yok.")
    if istasyon["koordinat_supheli"] == 1:
        notlar.append("Bu istasyonun koordinatı şüpheli; haritadaki yeri yaklaşık olabilir.")
    return notlar


def kirlilik_metni(istasyon):
    """Kirlilik seviyesi ve dayandigi kis kuru orani."""
    seviye = KIRLILIK_ADLARI[istasyon["kirlilik"]]
    if pd.isna(istasyon["kuru_oran"]) or istasyon["kirlilik"] == "veri yetersiz":
        return f"{seviye} (kış kuru günü {int(istasyon['kuru_gun'])})"
    yuzde = f"{100 * istasyon['kuru_oran']:.1f}".replace(".", ",")  # Turkce ondalik ayiraci virgul
    return f"{seviye} (kış kuru günlerinde aşım oranı %{yuzde})"
