"""Harita uygulamasinin veri katmani: senaryo secimi, bekleme metni, renkler ve istasyon tablosu.
Kullanim: python -m pytest testler
"""
import os
import sys

import pandas as pd

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "uygulama"))
from uygulama_veri import (BELIRSIZ_METNI, TIP_NOTU, bekleme_metni, grup_satiri, istasyon_tablosu,  # noqa: E402
                           kirlilik_metni, kirlilik_rengi, sinif_rengi)


def grup_tablosu():
    """Iki tip, iki senaryodan olusan kucuk ana sonuc tablosu."""
    return pd.DataFrame({
        "tip": ["acik_plaj", "acik_plaj", "dere_drenaj", "dere_drenaj"],
        "miktar": ["2,5-10 mm", ">=25 mm", "2,5-10 mm", ">=25 mm"],
        "ilk": ["diger", "ilk yagis", "diger", "ilk yagis"],
        "kaynak": ["ham", "ham", "ham", "Asama 4"],
        "ana_gun": [3, 6, 7, 11], "ana_alt": [2, 4, 3, 8], "ana_ust": [3, 11, 7, 11],
        "sinif": ["yetiyor", "yetmiyor", "belirsiz", "belirsiz"]})


def test_grup_satiri_secilen_senaryoyu_bulur():
    satir = grup_satiri(grup_tablosu(), "acik_plaj", ">=25 mm", "ilk yagis")
    assert satir["ana_gun"] == 6


def test_grup_satiri_belirsiz_tipte_bos_doner():
    assert grup_satiri(grup_tablosu(), "belirsiz", "2,5-10 mm", "diger") is None


def test_bekleme_metni_yetiyor_gun_ve_araligi_verir():
    satir = grup_satiri(grup_tablosu(), "acik_plaj", "2,5-10 mm", "diger")
    assert bekleme_metni(satir) == "3 gün (%95 aralık 2–3); 72 saat yetiyor"


def test_bekleme_metni_donmeyen_ust_sinir_sayi_yazmaz():
    satir = grup_satiri(grup_tablosu(), "acik_plaj", ">=25 mm", "ilk yagis")
    assert bekleme_metni(satir) == "6 gün (%95 aralık 4–10 günde dönmedi); 72 saat yetmiyor"


def test_bekleme_metni_belirsizde_sayi_vermez():
    satir = grup_satiri(grup_tablosu(), "dere_drenaj", "2,5-10 mm", "diger")
    assert bekleme_metni(satir) == BELIRSIZ_METNI
    assert not any(karakter.isdigit() for karakter in bekleme_metni(satir))


def test_bekleme_metni_grup_yoksa_belirtir():
    assert "grup sonucu yok" in bekleme_metni(None)


def test_renkler_sinif_ve_kirlilige_gore():
    assert sinif_rengi("yetiyor") != sinif_rengi("yetmiyor")
    assert sinif_rengi(None) == sinif_rengi("belirsiz")
    assert kirlilik_rengi("veri yetersiz") == sinif_rengi("belirsiz")


def test_tip_notu_tipi_adiyla_yazar():
    assert TIP_NOTU.format(tip="açık plaj").startswith("Bekleme süresi bu istasyonun tipine (açık plaj) ait")


def test_istasyon_tablosu_birlesimi_satir_kaybetmez():
    kirlilik = pd.DataFrame({"istasyon": [1, 2], "kod": ["A", "B"], "aciklama": ["Plaj\\'s", "Dere"],
                             "ilce": ["Orange", "Ventura"], "tip": ["acik_plaj", "dere_drenaj"],
                             "koordinat_supheli": [0, 1], "kuru_oran": [0.01, None], "kuru_gun": [100, 5],
                             "kirlilik": ["dusuk", "veri yetersiz"]})
    kumeler = pd.DataFrame({"istasyon": [2, 1], "enlem": [34.0, 33.0], "boylam": [-119.0, -118.0],
                            "kume_adi": ["kumelenmedi (veri yetersiz)", "surekli kirli"]})
    tablo = istasyon_tablosu(kirlilik, kumeler)
    assert tablo["istasyon"].tolist() == [1, 2]
    assert tablo.loc[0, "ad"] == "Plaj's"
    assert tablo.loc[0, "kume_adi"] == "sürekli kirli"


def test_kirlilik_metni_turkce_ondalik_virgul_kullanir():
    istasyon = pd.Series({"kirlilik": "yuksek", "kuru_oran": 0.0723, "kuru_gun": 235})
    assert kirlilik_metni(istasyon) == "yüksek (kış kuru günlerinde aşım oranı %7,2)"
