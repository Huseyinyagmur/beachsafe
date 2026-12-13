"""Adim 17: Elle kontrol edilecek istasyonlarin uydu goruntulerini indirir ve istasyonu isaretler.
Okur : cikti/istasyon_tipi_kontrol.csv (once 15)
Yazar: veri/uydu/<istasyon_id>.png
Kullanim: python betikler/17_uydu_indir.py
Hangi istasyonlar: oncelikli satirlarda (bayrakli + yuksek referansli) kontrol_et = 1 olanlar ve
dogrulama_ornegi = 1 olanlar.
Var olan goruntu yeniden indirilmez; istekler arasinda UYDU_BEKLEME_SN beklenir. Sunucu art arda hata
verirse betik durur, cunku israr etmek erisim engeline yol acabilir.
Goruntu: Esri World Imagery. Goruntuler repoya girmez.
"""
import io
import os
import time

import numpy as np
import requests
from PIL import Image, ImageDraw

from ayarlar import UYDU_BEKLEME_SN, UYDU_KENAR_M, UYDU_ONCELIKLI_SATIR, UYDU_PIKSEL
from ortak import kontrol_listesi_oku, yol

SERVIS = "https://services.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/export"
DUNYA_YARICAPI_M = 6378137     # Web Mercator (EPSG:3857) tanimindaki yaricap
EN_FAZLA_HATA = 3              # art arda bu kadar hatadan sonra durulur


def bakilacak_satirlar(liste):
    """Uydu goruntusuyle kontrol edilecek istasyonlar."""
    oncelikli = liste.index < UYDU_ONCELIKLI_SATIR
    return liste[(oncelikli & (liste["kontrol_et"] == 1)) | (liste["dogrulama_ornegi"] == 1)]


def goruntu_siniri(enlem, boylam):
    """Istasyon merkezli, kenari yerde UYDU_KENAR_M olan karenin Web Mercator sinirlari."""
    x_merkez = DUNYA_YARICAPI_M * np.radians(boylam)
    y_merkez = DUNYA_YARICAPI_M * np.log(np.tan(np.pi / 4 + np.radians(enlem) / 2))
    # Web Mercator uzunluklari ekvatordan uzaklastikca buyutur; duzeltilmezse kare yerde 400 m'den kucuk kalir.
    yarim_kenar = UYDU_KENAR_M / 2 / np.cos(np.radians(enlem))
    return f"{x_merkez - yarim_kenar},{y_merkez - yarim_kenar},{x_merkez + yarim_kenar},{y_merkez + yarim_kenar}"


def goruntu_indir(enlem, boylam):
    """Tek goruntuyu indirir."""
    ayarlar = dict(bbox=goruntu_siniri(enlem, boylam), bboxSR=3857, imageSR=3857,
                   size=f"{UYDU_PIKSEL},{UYDU_PIKSEL}", format="png", f="image")
    yanit = requests.get(SERVIS, params=ayarlar, timeout=60)
    yanit.raise_for_status()
    return Image.open(io.BytesIO(yanit.content)).convert("RGB")


def isaretle(goruntu):
    """Ortaya istasyonu gosteren halkayi cizer; halkanin ici bos kalir ki altindaki yer gorunsun."""
    merkez = UYDU_PIKSEL // 2
    cizim = ImageDraw.Draw(goruntu)
    for yaricap, renk in [(11, "black"), (9, "red")]:
        cizim.ellipse([merkez - yaricap, merkez - yaricap, merkez + yaricap, merkez + yaricap], outline=renk, width=3)
    return goruntu


def main():
    satirlar = bakilacak_satirlar(kontrol_listesi_oku())
    klasor = yol("veri", "uydu")
    os.makedirs(klasor, exist_ok=True)
    print(f"{len(satirlar)} istasyon icin goruntu gerekiyor...")
    inen, atlanan, art_arda_hata = 0, 0, 0
    for satir in satirlar.itertuples():
        dosya = f"{klasor}/{satir.istasyon_id}.png"
        if os.path.exists(dosya):
            atlanan += 1
            continue
        try:
            isaretle(goruntu_indir(satir.enlem, satir.boylam)).save(dosya)
            inen += 1
            art_arda_hata = 0
        except (requests.RequestException, OSError) as hata:
            print(f"  HATA {satir.istasyon_id}: {hata}")
            art_arda_hata += 1
            if art_arda_hata == EN_FAZLA_HATA:
                raise SystemExit("Sunucu art arda hata verdi; duruldu. Daha sonra yeniden deneyin.")
        time.sleep(UYDU_BEKLEME_SN)
    print(f"indirilen: {inen} | zaten var: {atlanan} | eksik: {len(satirlar) - inen - atlanan}")


if __name__ == "__main__":
    main()
