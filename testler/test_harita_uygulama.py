"""Harita uygulamasinin butunu: her senaryo degisiminde harita yeniden ciziliyor mu, renkler lejantla uyusuyor mu?
Streamlit'in AppTest araci uygulamayi tarayicisiz calistirir; haritanin HTML'i iframe ogesinin srcdoc alanindadir.
Kullanim: python -m pytest testler/test_harita_uygulama.py
"""
import os
import re
import sys

from streamlit.testing.v1 import AppTest

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(KOK, "uygulama"))
from uygulama_veri import GRI, GUN_RENKLERI, gun_etiketleri, tablolari_oku  # noqa: E402

UYGULAMA = os.path.join(KOK, "uygulama", "harita.py")
BEKLEME = "Önerilen bekleme"
# Hatanin goruldugu sira: orta yagmurdan sagana gecis, ilk yagis ac-kapa, sonra geri donus.
SENARYOLAR = [("Orta yağmur (10–25 mm)", False), ("Sağanak veya fırtına (büyük, ≥25 mm)", False),
              ("Sağanak veya fırtına (büyük, ≥25 mm)", True), ("Sağanak veya fırtına (büyük, ≥25 mm)", False),
              ("Hafif yağmur (küçük, 2,5–10 mm)", False)]


def harita_html(uygulama):
    """Haritanin HTML'i: sayfadaki tek iframe ogesinin srcdoc alani."""
    iframeler = [oge for oge in uygulama.main if type(oge.proto).__name__ == "IFrame"]
    assert len(iframeler) == 1
    return iframeler[0].proto.srcdoc


def nokta_renk_sayilari(html_metni):
    """Haritadaki noktalarin renklerine gore sayisi (kume simgesi bu degerleri okur)."""
    renkler = re.findall(r'data-renk=\\?"(#[0-9A-Fa-f]{6})', html_metni)
    return {renk: renkler.count(renk) for renk in set(renkler)}


def lejant_sayilari(uygulama):
    """Lejanttaki gun sinifi sayilari, renge gore."""
    lejant = next(oge.value for oge in uygulama.markdown if gun_etiketleri()[0] in oge.value)
    sayilar = {}
    for etiket, renk in zip(gun_etiketleri() + ["gün sayısı yok"], GUN_RENKLERI + [GRI]):
        eslesme = re.search(re.escape(etiket) + r" \((\d+)\)", lejant)
        if eslesme and int(eslesme.group(1)) > 0:
            sayilar[renk] = int(eslesme.group(1))
    return sayilar


def test_her_senaryoda_harita_yeniden_ciziliyor_ve_lejantla_uyusuyor():
    uygulama = AppTest.from_file(UYGULAMA, default_timeout=120).run()
    uygulama.sidebar.radio[0].set_value(BEKLEME).run()
    istasyon_sayisi = len(tablolari_oku()[1])
    onceki_html = None
    for yagis, ilk in SENARYOLAR:
        uygulama.sidebar.radio[1].set_value(yagis).run()
        if not uygulama.sidebar.checkbox[0].disabled:
            uygulama.sidebar.checkbox[0].set_value(ilk).run()
        assert not uygulama.exception
        html_metni = harita_html(uygulama)
        harita_renkleri = nokta_renk_sayilari(html_metni)
        # Bos okunan iki sozluk de esit cikardi; her istasyonun haritada bir noktasi oldugu ayrica denetlenir.
        assert sum(harita_renkleri.values()) == istasyon_sayisi
        assert harita_renkleri == lejant_sayilari(uygulama), (yagis, ilk)
        assert html_metni != onceki_html, (yagis, ilk)
        onceki_html = html_metni
