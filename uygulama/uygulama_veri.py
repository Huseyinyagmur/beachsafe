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
from ayarlar import DELTA, DELTA_DUYARLILIK, GUN_RENK_SINIRLARI, KURAL_GUN, PENCERE_GUN  # noqa: E402

# Ana sonuc tablosunda 10 gunde donmeyen grup PENCERE_GUN + 1 ile yazilir (ortak.DONMEDI).
DONMEDI = PENCERE_GUN + 1

# Secim adlari: once gundelik karsilik, parantez icinde sinif ve miktar.
YAGIS_SINIFLARI = {"Hafif yağmur (küçük, 2,5–10 mm)": "2,5-10 mm",
                   "Orta yağmur (10–25 mm)": "10-25 mm",
                   "Sağanak veya fırtına (büyük, ≥25 mm)": ">=25 mm"}
YAGIS_BASLIKLARI = {miktar: ad for ad, miktar in YAGIS_SINIFLARI.items()}
BUYUK_YAGIS = ">=25 mm"  # ana sonuc tablosu sezonun ilk yagisini yalniz buyuk yagis icin veriyor

TIP_ADLARI = {"acik_plaj": "Açık plaj", "dere_drenaj": "Dere veya drenaj ağzı", "kapali_koy": "Kapalı koy",
              "belirsiz": "Tipi belirlenemedi"}
TIP_COGUL = {"acik_plaj": "Açık plajlar", "dere_drenaj": "Dere veya drenaj ağızları", "kapali_koy": "Kapalı koylar"}
# Genel oneri cumlesinin ozne kismi: "Acik plajlarda kucuk yagmurdan sonra ..."
TIP_YERLERI = {"acik_plaj": "Açık plajlarda", "dere_drenaj": "Dere veya drenaj ağızlarında",
               "kapali_koy": "Kapalı koylarda"}
YAGIS_IFADELERI = {("2,5-10 mm", "diger"): "küçük yağmurdan", ("10-25 mm", "diger"): "orta yağmurdan",
                   (">=25 mm", "diger"): "büyük yağmurdan", (">=25 mm", "ilk yagis"): "sezonun ilk büyük yağmurundan"}
YAGIS_SONRASI = {("2,5-10 mm", "diger"): "küçük yağmur", ("10-25 mm", "diger"): "orta yağmur",
                 (">=25 mm", "diger"): "büyük yağmur", (">=25 mm", "ilk yagis"): "sezonun ilk büyük yağmuru"}
# Kenar cubugundaki ozet tablonun sutunlari: (baslik, miktar, ilk).
OZET_SUTUNLARI = [("Küçük", "2,5-10 mm", "diger"), ("Orta", "10-25 mm", "diger"),
                  ("Büyük", ">=25 mm", "diger"), ("Büyük, sezonun ilk yağışı", ">=25 mm", "ilk yagis")]
OZET_TIPLERI = ["acik_plaj", "dere_drenaj", "kapali_koy"]
KIRLILIK_ADLARI = {"dusuk": "düşük", "orta": "orta", "yuksek": "yüksek", "veri yetersiz": "veri yetersiz"}
KUME_ADLARI = {"temiz, yagmura az tepki veren": "temiz, yağmura az tepki veren",
               "yagmurla kirlenen": "yağmurla kirlenen", "surekli kirli": "sürekli kirli",
               "kumelenmedi (veri yetersiz)": "kümelenmedi (veri yetersiz)"}
SINIF_ADLARI = {"yetiyor": "72 saat yetiyor", "yetmiyor": "72 saat yetmiyor", "belirsiz": "belirsiz"}
SONUC_BASLIKLARI = {"yetiyor": "72 saat YETİYOR", "yetmiyor": "72 saat YETMİYOR", "belirsiz": "Kesin sonuç yok"}
# Kuru havada da sik kirli olan plajda "yetiyor" demek, plaj temiz izlenimi verirdi; baslik yagmurun etkisini anlatir.
YAGMUR_ETKISI_BASLIGI = f"Yağmurun etkisi {KURAL_GUN * 24} saatte geçiyor"
NASIL_OKUNUR = (f"\"{KURAL_GUN * 24} saat yetiyor\", yağmurun eklediği riskin {KURAL_GUN} günde geçtiği anlamına "
                "gelir; plajın güvenli olduğu anlamına gelmez. Bazı plajlar yağmur olmadan da sık sık kirlidir, bunu "
                "kirlilik seviyesi gösterir.\n\nBekleme süresi plaj tipine göre değişir, çünkü tek tek plajların "
                "toparlanma süresi veride güvenilir biçimde ölçülemedi. Bu yüzden bekleme görünümünde aynı tipteki "
                "plajlar aynı rengi alır. Plaja özel bilgi kirlilik seviyesidir.")
KIRLI_PLAJ_UYARISI = ("⚠️ Bu plajda yağmur olmasa bile ölçümlerin {yuzde} sınırı aşıyor. {saat} saat sonra yağmurun "
                      "etkisi geçse de su sık sık kirli olabilir.")
# Turkce iyelik eki sayinin okunusuna gore degisir: %8'i (sekiz), %23'u (uc), %10'u (on).
BIRLER_EKI = {"1": "i", "2": "si", "3": "ü", "4": "ü", "5": "i", "6": "sı", "7": "si", "8": "i", "9": "u"}
ONLAR_EKI = {"0": "ı", "1": "u", "2": "si", "3": "u", "4": "ı", "5": "si", "6": "ı", "7": "i", "8": "i", "9": "ı"}

# Gri, gun sayisi olmayan (tipi belirlenemeyen) ve "veri yetersiz" istasyonlar icin: ikisi de "bilgi yok" demek.
GRI = "#8c8c8c"
# Kirlilik sirali bir olcu; yesil-kirmizi kullanilmaz ki bekleme gorunumuyle karismasin.
KIRLILIK_RENKLERI = {"dusuk": "#74add1", "orta": "#f4a442", "yuksek": "#8e0152", "veri yetersiz": GRI}
# Bekleme gorunumunde renk gun sayisindan gelir: sirali bir skala. Ilk dort renk Okabe-Ito paletinden (renk korlugune
# uygun); son sinif icin koyu kirmizi, koyulugu sayesinde renk korlerince de ayirt edilir.
GUN_RENKLERI = ["#009E73", "#F0E442", "#E69F00", "#D55E00", "#8B0000"]
GUN_YAZI_RENKLERI = ["#fff", "#222", "#222", "#fff", "#fff"]  # ozet tablosunda okunur yazi rengi
OZET_ISARETLERI = {"yetiyor": "✓", "yetmiyor": "✗", "belirsiz": "?"}
YUKSEK_KENAR = "#1a1a1a"
# Nokta boyu: kalin kenar ve bos halka birlikteyken ortada beyaz bosluk kalacak kadar buyuk.
NOKTA_BOYU = 18

# Acilir kutudaki sonuc basligi icin daha koyu tonlar: nokta renkleri beyaz zeminde yazi olarak zor okunur.
BASLIK_RENKLERI = {"yetiyor": "#146c2e", "yetmiyor": "#b2182b", "belirsiz": "#4d4d4d"}

BELIRSIZ_METNI = "veri bu durum için kesin bir süre göstermiyor"
TIP_NOTU = ("Bekleme süresi bu istasyonun tipine ({tip}) ait grup sonucudur; tek tek istasyonların "
            "toparlanma süresi veride güvenilir biçimde ölçülemedi.")
UYARI = "Bu bir karar destek prototipidir, resmi plaj uyarılarının yerine geçmez."
DUSUK_KIRLILIK_NOTU = ("Bu plaj kuru havada genelde temiz, ancak bu tip plajlarda büyük yağmurdan sonra "
                       "kirlilik uzun sürebiliyor.")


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
    return f"{toparlanma_metni(satir)}; {SINIF_ADLARI[satir['sinif']]}"


def toparlanma_metni(satir):
    """Toparlanma gunu ve %95 araligi; sinif adi eklenmez."""
    if satir["ana_gun"] >= DONMEDI:
        nokta = f"{PENCERE_GUN} günlük izlemede kuru düzeye dönmedi"
    else:
        nokta = f"{int(satir['ana_gun'])} gün"
    # Araligin iki ucu aynıysa "3 gün (%95 aralık 3–3)" yerine yalniz "3 gün" yazilir.
    if satir["ana_alt"] != satir["ana_ust"]:
        nokta += f" (%95 aralık {gun_metni(satir['ana_alt'])}–{gun_metni(satir['ana_ust'])})"
    return nokta


def notr_baslik_mi(satir, kirlilik):
    """Yuksek kirlilikli plajda "yetiyor" sonucu notr bir baslikla verilir."""
    return satir is not None and satir["sinif"] == "yetiyor" and kirlilik == "yuksek"


def sonuc_basligi(satir, kirlilik):
    """Acilir kutunun en ustundeki tek sonuc; grup sonucu yoksa da kesin sonuc yoktur."""
    if satir is None:
        return SONUC_BASLIKLARI["belirsiz"]
    if notr_baslik_mi(satir, kirlilik):
        return YAGMUR_ETKISI_BASLIGI
    return SONUC_BASLIKLARI[satir["sinif"]]


def baslik_rengi(satir, kirlilik):
    """Sonuc basliginin yazi rengi; notr baslik yesil olmaz."""
    if satir is None or notr_baslik_mi(satir, kirlilik):
        return BASLIK_RENKLERI["belirsiz"]
    return BASLIK_RENKLERI[satir["sinif"]]


def yuzde_metni(oran):
    """Orani Turkce yuzde olarak yazar: 0.232 -> %23,2; 0.10 -> %10 (gereksiz ",0" yazilmaz)."""
    metin = f"{100 * oran:.1f}".replace(".", ",")
    if metin.endswith(",0"):
        metin = metin[:-2]
    return "%" + metin


def yuzde_eki(yuzde):
    """Yuzdeye okunusuna uygun iyelik ekini ekler: %8'i, %23'u, %10'u, %7,6'si."""
    son = yuzde[-1]
    if son != "0":
        return f"{yuzde}'{BIRLER_EKI[son]}"
    rakamlar = yuzde.lstrip("%")
    if rakamlar.endswith("00"):
        return f"{yuzde}'ü"  # yuz
    onlar = rakamlar[-2] if len(rakamlar) >= 2 else "0"
    return f"{yuzde}'{ONLAR_EKI[onlar]}"


def kirli_plaj_uyarisi(istasyon):
    """Yuksek kirlilikli istasyonda, yagmur olmadan da sinirin ne siklikla asildigini soyleyen uyari."""
    if istasyon["kirlilik"] != "yuksek":
        return None
    return KIRLI_PLAJ_UYARISI.format(yuzde=yuzde_eki(yuzde_metni(istasyon["kuru_oran"])), saat=KURAL_GUN * 24)


def oneri_basligi(tip, miktar, ilk):
    """Genel oneri basligi: "Acik plajlar · Orta yagmur (10–25 mm)"."""
    parcalar = [TIP_COGUL.get(tip, TIP_ADLARI[tip]), YAGIS_BASLIKLARI[miktar]]
    if ilk == "ilk yagis":
        parcalar.append("sezonun ilk yağışı")
    return " · ".join(parcalar)


def genel_oneri(tip, satir):
    """Tip ve senaryo icin sade bir cumle. Sayilar yalniz ana sonuc tablosundan gelir; belirsizde sayi yok."""
    if satir is None:
        return "Bu istasyonun tipi belirlenemediği için grup sonucu yok."
    senaryo = (satir["miktar"], satir["ilk"])
    if satir["sinif"] == "belirsiz":
        metin = (f"Bu tip plajlarda {YAGIS_SONRASI[senaryo]} sonrası ne kadar beklenmesi gerektiği veriden kesin "
                 "olarak çıkmıyor.")
        # Sinif kesin degil ama ana esikteki tahmin 3 gunu asiyorsa okur temkine yonlendirilir.
        if satir["ana_gun"] > KURAL_GUN:
            metin += (f" Eğilim {KURAL_GUN} günden uzun. Temkinli olmak için {KURAL_GUN * 24} saatten fazla "
                      "bekleyin ve resmi uyarıları takip edin.")
        return metin
    basi = f"{TIP_YERLERI[tip]} {YAGIS_IFADELERI[senaryo]} sonra"
    if satir["ana_gun"] >= DONMEDI:
        return f"{basi} kirlilik {PENCERE_GUN} günden uzun sürebiliyor."
    if satir["ana_gun"] <= KURAL_GUN:
        return f"{basi} kirlilik genellikle {int(satir['ana_gun'])} gün içinde kuru hava düzeyine iniyor."
    return f"{basi} kirlilik kuru hava düzeyine ancak {int(satir['ana_gun'])}. günde iniyor."


def gecmis_notu(istasyon, satir):
    """Kuru havada temiz bir plajin tipi 72 saatte toparlanmiyorsa okuru uyaran not; diger durumlarda None."""
    if satir is not None and satir["sinif"] == "yetmiyor" and istasyon["kirlilik"] == "dusuk":
        return DUSUK_KIRLILIK_NOTU
    return None


def ayrinti_metni(satir):
    """Acilir kutunun altindaki kucuk yazi: toparlanma gunu, guven araligi ve esikler."""
    duyarlilik = " ve ".join(ondalik(deger) for deger in DELTA_DUYARLILIK)
    esik_metni = (f"Eşik: fazla risk {ondalik(DELTA)} altına inince toparlanmış sayılır; sonuç {duyarlilik} "
                  "eşiklerinde de aynıysa kesindir. Yalnızca kış yağışları (Kasım–Mart).")
    if satir is None or satir["sinif"] == "belirsiz":
        return esik_metni
    # Sinif burada yazilmaz: yuksek kirlilikli plajda notr baslikla celisen bir "72 saat yetiyor" olurdu.
    return f"Toparlanma günü: {toparlanma_metni(satir)}. {esik_metni}"


def ondalik(deger):
    """Esik degerini Turkce ondalik virgulle yazar (0.02 -> 0,02)."""
    return f"{deger:.2f}".replace(".", ",")


def satir_sinifi(satir):
    """Ana tablo satirinin sinifi; grup sonucu yoksa belirsiz."""
    return "belirsiz" if satir is None else satir["sinif"]


def ozet_hucre_bicimi(satir):
    """Ozet tablosu hucresinin CSS'i: arka plan gun rengi, yazi okunur renkte."""
    if satir is None:
        return f"background-color:{GRI};color:#fff;text-align:center"
    sinif = gun_sinifi(satir["ana_gun"])
    return f"background-color:{GUN_RENKLERI[sinif]};color:{GUN_YAZI_RENKLERI[sinif]};text-align:center"


def ozet_tablosu(gruplar, hucre=satir_sinifi):
    """Kenar cubugu icin tip x yagis tablosu; her hucre 'hucre' fonksiyonunun ana tablo satirindan urettigi deger."""
    hucreler = {}
    for baslik, miktar, ilk in OZET_SUTUNLARI:
        sutun = {}
        for tip in OZET_TIPLERI:
            sutun[TIP_ADLARI[tip]] = hucre(grup_satiri(gruplar, tip, miktar, ilk))
        hucreler[baslik] = sutun
    return pd.DataFrame(hucreler)


def gun_etiketleri():
    """Renk siniflarinin adlari: "≤3 gün", "4 gün", "5–6 gün", "7–9 gün", "10+ gün / dönmedi"."""
    etiketler = [f"≤{GUN_RENK_SINIRLARI[0]} gün"]
    for onceki, ust in zip(GUN_RENK_SINIRLARI, GUN_RENK_SINIRLARI[1:]):
        alt = onceki + 1
        etiketler.append(f"{ust} gün" if alt == ust else f"{alt}–{ust} gün")
    etiketler.append(f"{GUN_RENK_SINIRLARI[-1] + 1}+ gün / dönmedi")
    return etiketler


def gun_sinifi(gun):
    """Gun sayisinin renk sinifi (0 = en kisa). "Donmedi" (PENCERE_GUN + 1) son sinifa duser."""
    sinif = 0
    for ust in GUN_RENK_SINIRLARI:
        if gun > ust:
            sinif += 1
    return sinif


def gun_rengi(gun):
    """Gun sayisinin rengi."""
    return GUN_RENKLERI[gun_sinifi(gun)]


def nokta_rengi(satir):
    """Bekleme gorunumunde nokta rengi: tipin ana tablodaki gun sayisi; grup sonucu yoksa gri."""
    if satir is None:
        return GRI
    return gun_rengi(satir["ana_gun"])


def nokta_simgesi(renk, belirsiz, yuksek):
    """Haritadaki noktanin HTML'i. Kesin sonucta ici dolu, belirsizde ici bos halka; yuksek kirlilikte kalin koyu kenar.
    data-renk, kume simgesinin noktanin rengini okuyabilmesi icindir."""
    kenar = f"border:3px solid {YUKSEK_KENAR}" if yuksek else "border:1px solid #333"
    if belirsiz:
        # Halka gun renginde, ici beyaz: renk yine gun sinifini, bosluk sonucun kesin olmadigini gosterir.
        dolgu = f"background:#fff;box-shadow:inset 0 0 0 3px {renk}"
    else:
        dolgu = f"background:{renk}"
    return (f'<span data-renk="{renk}" style="display:inline-block;box-sizing:border-box;width:{NOKTA_BOYU}px;'
            f'height:{NOKTA_BOYU}px;border-radius:50%;{kenar};{dolgu}"></span>')


def ozet_hucresi(satir):
    """Kenar cubugu tablosunun hucresi: sinif isareti ve gun ("✓ 3 g", "? 10+ g")."""
    if satir is None:
        return "–"
    if satir["ana_gun"] >= DONMEDI:
        gun = f"{PENCERE_GUN}+"
    else:
        gun = str(int(satir["ana_gun"]))
    return f"{OZET_ISARETLERI[satir['sinif']]} {gun} g"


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
    return f"{seviye} (kış kuru günlerinde aşım oranı {yuzde_metni(istasyon['kuru_oran'])})"
