"""Harita uygulamasinin veri katmani: senaryo secimi, bekleme metni, renkler ve istasyon tablosu.
Kullanim: python -m pytest testler
"""
import os
import sys

import pandas as pd

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "uygulama"))
from uygulama_veri import (BASLIK_RENKLERI, BELIRSIZ_METNI, ayrinti_metni, DUSUK_KIRLILIK_NOTU, TIP_ADLARI,  # noqa: E402
                           TIP_NOTU, baslik_rengi, bekleme_metni, gecmis_notu, genel_oneri, grup_satiri,
                           istasyon_tablosu, kirli_plaj_uyarisi, kirlilik_metni, kirlilik_rengi, oneri_basligi,
                           ozet_hucresi, ozet_tablosu, sonuc_basligi, yuzde_eki, gun_rengi,
                           nokta_rengi, nokta_simgesi, GRI)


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


def test_gri_grup_yok_ve_veri_yetersiz_icin_ortak():
    assert kirlilik_rengi("veri yetersiz") == nokta_rengi(None) == GRI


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


def test_tip_adlari_okunur_yazilir():
    assert TIP_ADLARI["dere_drenaj"] == "Dere veya drenaj ağzı"
    assert TIP_ADLARI["acik_plaj"] == "Açık plaj"
    assert TIP_ADLARI["kapali_koy"] == "Kapalı koy"


def test_sonuc_basligi_uc_durumu_ayirir():
    gruplar = grup_tablosu()
    assert sonuc_basligi(grup_satiri(gruplar, "acik_plaj", "2,5-10 mm", "diger"), "orta") == "72 saat YETİYOR"
    assert sonuc_basligi(grup_satiri(gruplar, "acik_plaj", ">=25 mm", "ilk yagis"), "orta") == "72 saat YETMİYOR"
    assert sonuc_basligi(grup_satiri(gruplar, "dere_drenaj", "2,5-10 mm", "diger"), "orta") == "Kesin sonuç yok"
    assert sonuc_basligi(None, "orta") == "Kesin sonuç yok"


def test_genel_oneri_donmeyen_grupta_pencereden_uzun_der():
    gruplar = grup_tablosu()
    gruplar.loc[3, ["ilk", "sinif", "kaynak"]] = ["diger", "yetmiyor", "ham"]
    satir = grup_satiri(gruplar, "dere_drenaj", ">=25 mm", "diger")
    assert genel_oneri("dere_drenaj", satir) == ("Dere veya drenaj ağızlarında büyük yağmurdan sonra kirlilik "
                                                 "10 günden uzun sürebiliyor.")


def test_genel_oneri_yetiyor_ve_belirsiz():
    gruplar = grup_tablosu()
    yetiyor = genel_oneri("acik_plaj", grup_satiri(gruplar, "acik_plaj", "2,5-10 mm", "diger"))
    assert yetiyor == "Açık plajlarda küçük yağmurdan sonra kirlilik genellikle 3 gün içinde kuru hava düzeyine iniyor."
    belirsiz = genel_oneri("dere_drenaj", grup_satiri(gruplar, "dere_drenaj", "2,5-10 mm", "diger"))
    assert belirsiz == ("Bu tip plajlarda küçük yağmur sonrası ne kadar beklenmesi gerektiği veriden kesin olarak "
                        "çıkmıyor. Eğilim 3 günden uzun. Temkinli olmak için 72 saatten fazla bekleyin ve resmi "
                        "uyarıları takip edin.")


def test_genel_oneri_belirsizde_kisa_egilimde_ek_cumle_yok():
    gruplar = grup_tablosu()
    gruplar.loc[2, "ana_gun"] = 3
    belirsiz = genel_oneri("dere_drenaj", grup_satiri(gruplar, "dere_drenaj", "2,5-10 mm", "diger"))
    assert belirsiz == ("Bu tip plajlarda küçük yağmur sonrası ne kadar beklenmesi gerektiği veriden kesin olarak "
                        "çıkmıyor.")


def test_genel_oneri_gec_donen_grupta_gunu_verir():
    satir = grup_satiri(grup_tablosu(), "acik_plaj", ">=25 mm", "ilk yagis")
    assert genel_oneri("acik_plaj", satir) == ("Açık plajlarda sezonun ilk büyük yağmurundan sonra kirlilik kuru "
                                               "hava düzeyine ancak 6. günde iniyor.")


def test_dusuk_kirlilik_notu_yalniz_yetmiyorda():
    gruplar = grup_tablosu()
    yetmiyor = grup_satiri(gruplar, "acik_plaj", ">=25 mm", "ilk yagis")
    yetiyor = grup_satiri(gruplar, "acik_plaj", "2,5-10 mm", "diger")
    assert gecmis_notu(pd.Series({"kirlilik": "dusuk"}), yetmiyor) == DUSUK_KIRLILIK_NOTU
    assert gecmis_notu(pd.Series({"kirlilik": "yuksek"}), yetmiyor) is None
    assert gecmis_notu(pd.Series({"kirlilik": "dusuk"}), yetiyor) is None


def test_ozet_tablosu_tip_ve_yagis_sinifini_verir():
    ozet = ozet_tablosu(grup_tablosu())
    assert ozet.loc["Açık plaj", "Küçük"] == "yetiyor"
    assert ozet.loc["Açık plaj", "Büyük, sezonun ilk yağışı"] == "yetmiyor"
    assert ozet.loc["Dere veya drenaj ağzı", "Küçük"] == "belirsiz"


def test_yuksek_kirlilikte_yetiyor_basligi_notr():
    satir = grup_satiri(grup_tablosu(), "acik_plaj", "2,5-10 mm", "diger")
    assert sonuc_basligi(satir, "yuksek") == "Yağmurun etkisi 72 saatte geçiyor"
    assert baslik_rengi(satir, "yuksek") == BASLIK_RENKLERI["belirsiz"]
    assert baslik_rengi(satir, "orta") == BASLIK_RENKLERI["yetiyor"]


def test_yuksek_kirlilikte_yetmiyor_basligi_degismez():
    satir = grup_satiri(grup_tablosu(), "acik_plaj", ">=25 mm", "ilk yagis")
    assert sonuc_basligi(satir, "yuksek") == "72 saat YETMİYOR"


def test_kirli_plaj_uyarisi_yalniz_yuksek_kirlilikte():
    yuksek = pd.Series({"kirlilik": "yuksek", "kuru_oran": 0.232})
    assert kirli_plaj_uyarisi(yuksek) == ("⚠️ Bu plajda yağmur olmasa bile ölçümlerin %23,2'si sınırı aşıyor. "
                                          "72 saat sonra yağmurun etkisi geçse de su sık sık kirli olabilir.")
    assert kirli_plaj_uyarisi(pd.Series({"kirlilik": "orta", "kuru_oran": 0.05})) is None


def test_yuzde_eki_okunusa_gore():
    assert yuzde_eki("%8") == "%8'i"
    assert yuzde_eki("%23") == "%23'ü"
    assert yuzde_eki("%10") == "%10'u"
    assert yuzde_eki("%7,6") == "%7,6'sı"
    assert yuzde_eki("%40") == "%40'ı"


def test_bekleme_metni_araligin_uclari_aynıysa_tek_sayi():
    gruplar = grup_tablosu()
    gruplar.loc[0, "ana_alt"] = 3
    satir = grup_satiri(gruplar, "acik_plaj", "2,5-10 mm", "diger")
    assert bekleme_metni(satir) == "3 gün; 72 saat yetiyor"


def test_oneri_basligi_ic_ice_parantez_kullanmaz():
    assert oneri_basligi("acik_plaj", "10-25 mm", "diger") == "Açık plajlar · Orta yağmur (10–25 mm)"
    assert oneri_basligi("dere_drenaj", ">=25 mm", "ilk yagis") == ("Dere veya drenaj ağızları · Sağanak veya fırtına "
                                                                   "(büyük, ≥25 mm) · sezonun ilk yağışı")


def test_ayrinti_metni_sinif_adini_yazmaz():
    satir = grup_satiri(grup_tablosu(), "acik_plaj", "2,5-10 mm", "diger")
    metin = ayrinti_metni(satir)
    assert metin.startswith("Toparlanma günü: 3 gün (%95 aralık 2–3).")
    assert "yetiyor" not in metin


def test_gun_rengi_siralı_skala():
    assert gun_rengi(2) == gun_rengi(3)
    renkler = [gun_rengi(gun) for gun in [3, 4, 5, 6, 7, 9, 10, 11]]
    assert renkler[2] == renkler[3]            # 5 ve 6 gun ayni sinif
    assert renkler[4] == renkler[5]            # 7 ve 9 gun ayni sinif
    assert renkler[6] == renkler[7]            # 10+ ve donmedi ayni sinif
    assert len(set(renkler)) == 5


def test_nokta_rengi_grup_yoksa_gri_belirsizde_gun_rengi():
    gruplar = grup_tablosu()
    assert nokta_rengi(None) == GRI
    belirsiz = grup_satiri(gruplar, "dere_drenaj", "2,5-10 mm", "diger")
    assert nokta_rengi(belirsiz) == gun_rengi(7)


def test_nokta_simgesi_belirsiz_bos_halka_yuksek_kalin_kenar():
    dolu = nokta_simgesi("#009E73", belirsiz=False, yuksek=False)
    bos = nokta_simgesi("#009E73", belirsiz=True, yuksek=False)
    kalin = nokta_simgesi("#009E73", belirsiz=False, yuksek=True)
    assert 'data-renk="#009E73"' in dolu
    assert "background:#009E73" in dolu
    assert "background:#fff" in bos and "#009E73" in bos
    assert "border:1px" in dolu and "border:3px" in kalin


def test_ozet_hucresi_isaret_ve_gun():
    gruplar = grup_tablosu()
    assert ozet_hucresi(grup_satiri(gruplar, "acik_plaj", "2,5-10 mm", "diger")) == "✓ 3 g"
    assert ozet_hucresi(grup_satiri(gruplar, "acik_plaj", ">=25 mm", "ilk yagis")) == "✗ 6 g"
    assert ozet_hucresi(grup_satiri(gruplar, "dere_drenaj", "2,5-10 mm", "diger")) == "? 7 g"
    assert ozet_hucresi(grup_satiri(gruplar, "dere_drenaj", ">=25 mm", "ilk yagis")) == "? 10+ g"
