"""Adim 33 (Asama 6 ve 7): Donem sonu ve teslim raporundaki sayilarin cikti dosyalariyla karsilastirilmasi.
Okur : raporlar/donem_sonu_raporu.md ya da raporlar/teslim_raporu.md, cikti/ altindaki butun .md ve .txt
       dosyalari, raporlar/rapor_asama*.md
Yazar: cikti/asama6/rapor_kontrol.md (donem sonu raporu) ya da cikti/asama6/teslim_kontrol.md (teslim raporu)
Kullanim: python betikler/33_rapor_kontrol.py          (donem sonu raporu)
          python betikler/33_rapor_kontrol.py teslim   (teslim raporu)

Rapordaki her sayi (Turkce yazim: 597.981, 0,0561, %88) once cikti dosyalarinda, bulunamazsa asama raporlarinda
aranir. Ondalikli sayi, kaynaktaki bir sayi rapordaki basamak sayisina yuvarlaninca ayni degeri veriyorsa
"bulundu" sayilir; tam sayi birebir aranir; yuzde, kaynakta oran (0,88) ya da yuzde (88) olarak aranir.
"<!-- kontrol: dis kaynak -->" ile "<!-- kontrol: son -->" arasindaki bolumler (literatur, kaynakca, olcutlerin
dis kaynaklari) denetlenmez, cunku o sayilar yayinlardan gelir. Teslim raporunda HTML yorumu olmadigi icin
ayni bolumler basliklarindan taninir; ilk bolum basligindan onceki baslik blogu (ad, numara, tarih) da atlanir.
Bulunamayan sayilar satir ve baglamiyla listelenir; her birinin elle aciklanmasi gerekir.
Sinir: bir sayinin bir dosyada gecmesi, rapordaki anlamiyla ayni yerden geldigini kanitlamaz.
"""
import glob
import re
import sys

import numpy as np
import pandas as pd

from ortak import metin_yaz, tablo_md, yol

ATLA_BASI = "<!-- kontrol: dis kaynak -->"
ATLA_SONU = "<!-- kontrol: son -->"
# Turkce sayi: binlik ayiraci nokta, ondalik ayiraci virgul; eksi isareti "-" ya da "−" olabilir.
TURKCE_SAYI = re.compile(r"(?<![\w.,])(%)?([−-])?(\d{1,3}(?:\.\d{3})+|\d+)(?:,(\d+))?(?![\w])")
# Cikti dosyalari Ingilizce yazim kullanir: binlik ayiraci virgul, ondalik ayiraci nokta.
INGILIZCE_SAYI = re.compile(r"(?<![\w.])-?(?:\d{1,3}(?:,\d{3})+|\d+)(?:\.\d+)?(?:e-?\d+)?")
TARIH = re.compile(r"\b\d{4}-\d{2}-\d{2}\b")

# Her rapor: (rapor dosyasi, sonuc dosyasi, dis kaynak bolumlerinin basliklari, baslik blogu atlansin mi).
RAPORLAR = {
    "donem": ("donem_sonu_raporu.md", "rapor_kontrol.md", [], False),
    "teslim": ("teslim_raporu.md", "teslim_kontrol.md",
               ["Literatür", "Hedef değişken ve 104 sınırı", "Yapay zekâ kullanımı", "Kaynakça"], True),
}


def dis_kaynak_basligi_mi(satir, dis_basliklar):
    """Satir, sayilari yayinlardan gelen bir bolumun basligi mi."""
    if not satir.startswith("#"):
        return False
    return any(baslik in satir for baslik in dis_basliklar)


def denetlenecek_satirlar(rapor_adi, dis_basliklar, baslik_blogu_atla):
    """Raporun denetlenecek satirlari: (satir no, temizlenmis metin). Dis kaynak bolumleri atlanir."""
    with open(yol("raporlar", rapor_adi), encoding="utf-8") as dosya:
        satirlar = dosya.read().splitlines()
    sonuc = []
    atla = False
    # Baslik blogundaki ogrenci numarasi ve tarih bir analiz sonucu degil.
    baslik_blogunda = baslik_blogu_atla
    for sira, satir in enumerate(satirlar, start=1):
        if satir.startswith("## "):
            baslik_blogunda = False
        if satir.startswith("#") and dis_basliklar:
            # Teslim raporunda bir bolum, bir sonraki basliga kadar surer.
            atla = dis_kaynak_basligi_mi(satir, dis_basliklar)
        if ATLA_BASI in satir:
            atla = True
        if not atla and not baslik_blogunda:
            sonuc.append((sira, satir_temizle(satir)))
        if ATLA_SONU in satir:
            atla = False
    return sonuc


def satir_temizle(satir):
    """Sayi olmayan rakamlari siler: baglanti hedefleri, kod parcalari, baslik ve madde numaralari, sekil no."""
    satir = re.sub(r"\]\([^)]*\)", "]", satir)          # [metin](yol) icindeki yol
    satir = re.sub(r"`[^`]*`", " ", satir)              # dosya ve betik adlari
    satir = re.sub(r"^#+\s*[\d.]*", "", satir)          # "## 6.2" gibi bolum numaralari
    satir = re.sub(r"^\s*\d+\.\s", "", satir)           # numarali madde basi
    satir = re.sub(r"Şekil \d+", "", satir)
    satir = re.sub(r"Bölüm \d+(\.\d+)?", "", satir)
    satir = re.sub(r"Ek [A-C]", "", satir)
    return satir


def turkce_sayilari_bul(metin):
    """Turkce yazilmis sayilar: (yazildigi bicim, deger, ondalik basamak, yuzde mi)."""
    bulunanlar = []
    for eslesme in TURKCE_SAYI.finditer(TARIH.sub(" ", metin)):
        yuzde, eksi, tam, ondalik = eslesme.groups()
        deger = float(tam.replace(".", "") + ("." + ondalik if ondalik else ""))
        if eksi:
            deger = -deger
        basamak = len(ondalik) if ondalik else 0
        bulunanlar.append((eslesme.group(0), deger, basamak, bool(yuzde)))
    return bulunanlar


def dosya_oku(dosya_yolu):
    """Bir metin dosyasinin icerigi."""
    with open(dosya_yolu, encoding="utf-8", errors="replace") as dosya:
        return dosya.read()


def kaynak_degerleri():
    """Iki kaynak grubundaki butun sayilar (sirali dizi) ve metinler: cikti dosyalari ve asama raporlari."""
    cikti_dosyalari = sorted(glob.glob(yol("cikti", "**", "*.md"), recursive=True) +
                             glob.glob(yol("cikti", "**", "*.txt"), recursive=True))
    # Bu betigin kendi ciktisi kaynak sayilmaz; yoksa onceki calismadaki sayilar kendini dogrular.
    kendi_ciktilari = [sonuc_dosyasi for _, sonuc_dosyasi, _, _ in RAPORLAR.values()]
    cikti_dosyalari = [ad for ad in cikti_dosyalari if not ad.endswith(tuple(kendi_ciktilari))]
    rapor_dosyalari = sorted(glob.glob(yol("raporlar", "rapor_asama*.md")))
    cikti_metni = "\n".join(dosya_oku(ad) for ad in cikti_dosyalari)
    rapor_metni = "\n".join(dosya_oku(ad) for ad in rapor_dosyalari)
    cikti_sayilari = [float(sayi.replace(",", "")) for sayi in INGILIZCE_SAYI.findall(cikti_metni)]
    # Asama raporlari Turkce yaziliyor; cikti dosyalarindaki gibi Ingilizce yazilmis sayilar da iceriyor olabilir.
    rapor_sayilari = [deger for _, deger, _, _ in turkce_sayilari_bul(rapor_metni)]
    return {"cikti": (np.sort(np.array(cikti_sayilari)), cikti_metni),
            "asama raporu": (np.sort(np.array(rapor_sayilari)), rapor_metni)}


def degerde_var_mi(deger, basamak, degerler):
    """Siralanmis degerler arasinda, rapordaki basamak sayisina yuvarlaninca 'deger'i veren biri var mi?"""
    if basamak == 0:
        alt, ust = deger, deger
    else:
        # Yuvarlama payi: yarim basamak; kayan nokta hatasi icin kucuk bir ek.
        pay = 0.5 * 10 ** (-basamak) + 1e-9
        alt, ust = deger - pay, deger + pay
    sol = np.searchsorted(degerler, alt, side="left")
    sag = np.searchsorted(degerler, ust, side="right")
    return sag > sol


def sayi_bulundu_mu(deger, basamak, yuzde_mi, degerler):
    """Yuzde iki bicimde aranir: oran olarak (88 -> 0,88) ya da yuzde olarak (88)."""
    if degerde_var_mi(deger, basamak, degerler):
        return True
    if yuzde_mi:
        # Kaynakta oran, raporda yuzde olabilir: %88 -> 0,88 (iki basamak fazla).
        # Oran tek basamakla da yazilmis olabilir: %60 -> 0,6.
        oran = deger / 100
        return degerde_var_mi(oran, basamak + 2, degerler) or degerde_var_mi(oran, basamak + 1, degerler)
    return False


def tarihleri_denetle(satirlar, kaynaklar):
    """Rapordaki ISO tarihlerin kaynak metinlerde birebir gecip gecmedigi."""
    sonuc = []
    for sira, metin in satirlar:
        for tarih in TARIH.findall(metin):
            bulundugu = next((ad for ad, (_, kaynak_metni) in kaynaklar.items() if tarih in kaynak_metni), "")
            sonuc.append({"satir": sira, "sayi": tarih, "bulundugu": bulundugu or "bulunamadi",
                          "baglam": metin.strip()[:110]})
    return sonuc


def sayilari_denetle(satirlar, kaynaklar):
    """Her sayi icin once cikti dosyalari, sonra asama raporlari; bulundugu yer ya da 'bulunamadi'."""
    sonuc = []
    for sira, metin in satirlar:
        for yazilis, deger, basamak, yuzde_mi in turkce_sayilari_bul(metin):
            bulundugu = "bulunamadi"
            for ad, (degerler, _) in kaynaklar.items():
                if sayi_bulundu_mu(deger, basamak, yuzde_mi, degerler):
                    bulundugu = ad
                    break
            sonuc.append({"satir": sira, "sayi": yazilis, "bulundugu": bulundugu, "baglam": metin.strip()[:110]})
    return sonuc


def main():
    secim = sys.argv[1] if len(sys.argv) > 1 else "donem"
    rapor_adi, sonuc_dosyasi, dis_basliklar, baslik_blogu_atla = RAPORLAR[secim]
    print(f"1/3 Rapor ({rapor_adi}) ve kaynaklar okunuyor...")
    satirlar = denetlenecek_satirlar(rapor_adi, dis_basliklar, baslik_blogu_atla)
    kaynaklar = kaynak_degerleri()
    for ad, (degerler, _) in kaynaklar.items():
        print(f"   {ad}: {len(degerler)} sayi")

    print("2/3 Sayilar denetleniyor...")
    denetim = pd.DataFrame(sayilari_denetle(satirlar, kaynaklar) + tarihleri_denetle(satirlar, kaynaklar))
    denetim = denetim.sort_values(["satir", "sayi"], kind="stable").reset_index(drop=True)
    ozet = denetim["bulundugu"].value_counts().reindex(["cikti", "asama raporu", "bulunamadi"], fill_value=0)
    ozet = ozet.rename_axis("bulundugu").reset_index(name="sayi adedi")
    print(tablo_md(ozet))
    bulunamayan = denetim[denetim["bulundugu"] == "bulunamadi"]
    print(f"   bulunamayan: {len(bulunamayan)}")
    print(tablo_md(bulunamayan))

    print("3/3 Sonuc yaziliyor...")
    metin = (f"Rapor: raporlar/{rapor_adi}. Dis kaynak bolumleri (literatur, kaynakca, olcut kaynaklari) "
             "denetlenmedi.\n\n### Ozet\n\n" + tablo_md(ozet) +
             "\n### Bulunamayan sayilar\n\n" + tablo_md(bulunamayan) +
             "\n### Butun sayilar\n\n" + tablo_md(denetim))
    metin_yaz(yol("cikti", "asama6", sonuc_dosyasi), metin)


if __name__ == "__main__":
    main()
