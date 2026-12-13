"""Sizinti kurallarinin ve metriklerin kucuk, elle hesaplanabilir orneklerle sinanmasi.
Kullanim: python -m pytest testler
"""
import os
import sys

import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "betikler"))
from ortak import (ayni_ozgullukte_duyarlilik, firtina_sezonu, ilk_yagis_durumu, kat_verisi,  # noqa: E402
                   kuru_referans_oncesi, metrikleri_birlestir, onceki_olcum_ekle, sezon_metrikleri, su_yili,
                   takip_supheli_mi)


def tablo(satirlar, sutunlar):
    """Tarih sutunu cevrilmis kucuk DataFrame."""
    sonuc = pd.DataFrame(satirlar, columns=sutunlar)
    sonuc["tarih"] = pd.to_datetime(sonuc["tarih"]).astype("datetime64[us]")  # duckdb de bu turu verir
    return sonuc


def test_su_yili_ekimde_baslar():
    tarihler = pd.Series(pd.to_datetime(["2010-09-30", "2010-10-01", "2011-01-15"]))
    assert su_yili(tarihler).tolist() == [2010, 2011, 2011]


def test_ilk_yagis_kesik_seride_bilinmez():
    durum = ilk_yagis_durumu(pd.Series([60, 59, 59, 80]), pd.Series([False, False, True, True]))
    assert durum[[0, 1, 3]].tolist() == [1, 0, 1]
    assert np.isnan(durum[2])


def test_onceki_olcum_ayni_gunu_ve_baska_istasyonu_kullanmaz():
    gecmis = tablo([[1, "2010-01-01", 1], [1, "2010-01-05", 0], [2, "2010-01-04", 1]], ["istasyon", "tarih", "asim"])
    satirlar = tablo([[1, "2010-01-05"], [2, "2010-01-04"], [1, "2010-01-09"]], ["istasyon", "tarih"])
    sonuc = onceki_olcum_ekle(satirlar, gecmis)
    assert sonuc["tarih"].tolist() == satirlar["tarih"].tolist()  # satir sirasi korunur
    assert sonuc["onceki_asim"].tolist()[0::2] == [1, 0]
    assert sonuc["onceki_gun"].tolist()[0::2] == [4, 4]
    assert np.isnan(sonuc["onceki_asim"][1])


def test_kuru_referans_yalniz_onceki_gunleri_sayar():
    gunler = [[1, "2010-01-01", "kis", 1], [1, "2010-01-02", "kis", 0], [1, "2010-06-01", "yaz", 0],
              [1, "2010-12-01", "kis", 1]]
    kuru = tablo(gunler, ["istasyon", "tarih", "mevsim", "asim"])
    satirlar = tablo([[1, "2010-12-01", "kis"], [1, "2010-01-01", "kis"]], ["istasyon", "tarih", "mevsim"])
    ayni_mevsim = kuru_referans_oncesi(satirlar, kuru, ["istasyon", "mevsim"], en_az_gun=2)
    butun_yil = kuru_referans_oncesi(satirlar, kuru, ["istasyon"], en_az_gun=3)
    assert ayni_mevsim[0] == 0.5
    assert butun_yil[0] == pytest.approx(1 / 3)
    assert np.isnan(ayni_mevsim[1]) and np.isnan(butun_yil[1])


def test_ayni_ozgullukte_duyarlilik():
    gercek = np.array([0, 0, 0, 0, 1, 1])
    olasilik = np.array([0.1, 0.2, 0.3, 0.8, 0.5, 0.9])
    assert ayni_ozgullukte_duyarlilik(gercek, olasilik, 0.75) == 1.0
    assert ayni_ozgullukte_duyarlilik(gercek, olasilik, 1.0) == 0.5
    # Tek degerli tahmin hicbir sey ayirt etmez: duyarlilik = 1 - ozgulluk.
    assert ayni_ozgullukte_duyarlilik(gercek, np.full(6, 0.3), 0.6) == pytest.approx(0.4)


def test_ayni_firtina_tek_sezonda_kalir():
    olaylar = pd.DataFrame({
        "ilce": ["A", "A", "A", "B"],
        "olay_bas": pd.to_datetime(["2010-10-01", "2010-09-30", "2010-10-05", "2010-10-01"]),
        "olay_bit": pd.to_datetime(["2010-10-01", "2010-09-30", "2010-10-05", "2010-10-01"])})
    # A ilcesinde ilk iki olay ardisik gunlerde: ayni firtina. Besinci gundeki olay ve B ilcesi ayri.
    assert firtina_sezonu(olaylar).tolist() == [2010, 2010, 2011, 2011]


def test_laboratuvar_gecikmesi_dolmadan_olcum_kullanilmaz():
    gecmis = tablo([[1, "2010-01-01", 1], [1, "2010-01-05", 0], [1, "2010-01-06", 1]], ["istasyon", "tarih", "asim"])
    satirlar = tablo([[1, "2010-01-07"], [1, "2010-01-06"]], ["istasyon", "tarih"])
    bir_gun = onceki_olcum_ekle(satirlar, gecmis, gecikme=1)
    iki_gun = onceki_olcum_ekle(satirlar, gecmis, gecikme=2)
    assert bir_gun["onceki_gun"].tolist() == [1, 1] and bir_gun["onceki_asim"].tolist() == [1, 0]
    assert iki_gun["onceki_gun"].tolist() == [2, 5] and iki_gun["onceki_asim"].tolist() == [0, 1]


def test_takip_bayragi_ayni_gecikmeyi_kullanir():
    satirlar = pd.DataFrame({"onceki_gun": [1, 3, 4, np.nan], "onceki_asim": [1, 1, 1, np.nan]})
    assert takip_supheli_mi(satirlar).tolist() == [True, True, False, False]


def test_kat_verisi_olayi_bolmez():
    model = tablo([[1, "2009-12-01", 2010, 1], [1, "2010-12-01", 2011, 2], [1, "2011-12-01", 2012, 2]],
                  ["istasyon", "tarih", "su_yili", "olay_id"])
    egitim, test = kat_verisi(model, 2010)
    assert egitim["su_yili"].tolist() == [2011, 2012] and test["su_yili"].tolist() == [2010]
    with pytest.raises(ValueError):
        kat_verisi(model, 2011)


def test_siralama_metrikleri_sezon_icinde_hesaplanir():
    # Iki sezonda da uyari kusursuz, ama oranlar kattan kata degisiyor. Birlesik siralama bunu bozardi.
    tahminler = pd.DataFrame({"su_yili": [1, 1, 1, 2, 2, 2], "asim": [0, 0, 1, 0, 1, 1],
                              "kural_72": [0.1, 0.1, 0.3, 0.4, 0.6, 0.6]})
    tahminler["uyari_gunu"] = tahminler["asim"] == 1
    sezonlar = sezon_metrikleri(tahminler, {"kural_72": "kural"})
    sonuc = metrikleri_birlestir(sezonlar).iloc[0]
    assert (sonuc["roc_auc"], sonuc["duyarlilik"], sonuc["ozgulluk"], sonuc["brier_skill"]) == (1, 1, 1, 0)
    assert sonuc["brier"] == pytest.approx(((tahminler["asim"] - tahminler["kural_72"]) ** 2).mean())
