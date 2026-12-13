"""Adim 18: Uydu goruntusuyle verilen tip kararlarini listeye ekler ve onerilerle karsilastirir.
Okur : cikti/istasyon_tipi_kontrol.csv, cikti/asama3/g3_uydu_kararlari.csv
Yazar: cikti/istasyon_tipi_kontrol.csv icinde uydu_tip ve uydu_gerekce; cikti/asama3/g3_uydu_karsilastirma.md
Kullanim: python betikler/18_uydu_karsilastir.py   (once 17)

Kararlari kim verdi: Goruntulere yapay zeka (Claude) tek tek bakti; istasyonun adini ve aciklamasini gordu,
oneri_tip'i gormedi. Kararlar kesin dogru degildir. Son tipte elle_tip'ten sonra, oneri_tip'ten once gelir.
Karar kurallari
  dere_drenaj : isaretin ~100 m icinde denize dokulen dere, kanal, drenaj cikisi ya da lagun agzi
  kapali_koy  : liman, marina, mendirekle korunan alan ya da kapali koy/lagun ici
  acik_plaj   : onu acik denize bakan kumsal
  belirsiz    : goruntu yetersiz, konum hatali ya da iki tipe birden uyuyor
Kapali koydaki drenaj dere_drenaj sayilir (14 betigindeki siranin aynisi).
Kucuk borular goruntude secilmez; isimde "drain" varsa karar isme dayanir ve gerekcede yazar.
"""
import numpy as np
import pandas as pd

from ayarlar import UYDU_ONCELIKLI_SATIR
from ortak import ISTASYON_TIPLERI, kontrol_listesi_oku, kontrol_listesi_yaz, metin_yaz, tablo_md, yol


def kararlari_ekle(liste):
    """uydu_tip ve uydu_gerekce sutunlarini karar dosyasindan yazar; bakilmayan satirlar bos kalir."""
    kararlar = pd.read_csv(yol("cikti", "asama3", "g3_uydu_kararlari.csv"), sep=";", encoding="utf-8-sig")
    taninmayan = set(kararlar["uydu_tip"]) - set(ISTASYON_TIPLERI)
    if taninmayan:
        raise ValueError(f"uydu_tip icinde taninmayan deger: {taninmayan}")
    eski_sutunlar = [sutun for sutun in ("uydu_tip", "uydu_gerekce") if sutun in liste.columns]
    return liste.drop(columns=eski_sutunlar).merge(kararlar, on="istasyon_id", how="left", validate="one_to_one")


def sonuc_belirle(satir):
    """Karar belirsizse uyusma aranmaz; iki taraf da belirsiz olsa bile insan bakmali."""
    if satir["uydu_tip"] == "belirsiz":
        return "uydu belirsiz"
    return "uyusuyor" if satir["uydu_tip"] == satir["oneri_tip"] else "farkli"


def sayim(bakilan, sutun):
    """Verilen sutunun her degeri icin uyusan, farkli ve belirsiz satir sayisi."""
    tablo = pd.crosstab(bakilan[sutun], bakilan["sonuc"], margins=True, margins_name="toplam")
    return tablo.reindex(columns=["uyusuyor", "farkli", "uydu belirsiz", "toplam"], fill_value=0).reset_index()


def main():
    print("1/3 Kararlar listeye ekleniyor...")
    liste = kararlari_ekle(kontrol_listesi_oku())
    kontrol_listesi_yaz(liste)
    print("2/3 Karsilastiriliyor...")
    bakilan = liste[liste["uydu_tip"].notna()].copy()
    bakilan["sonuc"] = bakilan.apply(sonuc_belirle, axis=1)
    # Rastgele ornek ayri durur: kontrol_et = 1 satirlari zaten suphelidir, genel uyumu temsil etmez.
    onceligi = np.where(bakilan.index < UYDU_ONCELIKLI_SATIR, f"kontrol_et = 1, ilk {UYDU_ONCELIKLI_SATIR} satir",
                        "kontrol_et = 1, sonraki satirlar")
    bakilan["grup"] = np.where(bakilan["dogrulama_ornegi"] == 1, "dogrulama ornegi", onceligi)
    print(f"  bakilan: {len(bakilan)} satir (kontrol_et = 1 olanlar ve dogrulama ornegi)")
    print("3/3 Yaziliyor...")
    sutunlar = ["istasyon_id", "ad", "aciklama", "oneri_tip", "uydu_tip", "uydu_gerekce"]
    ornek = bakilan[bakilan["dogrulama_ornegi"] == 1]
    metin = ("### Oneri ve uydu karari\n\n" + tablo_md(sayim(bakilan, "grup")) +
             "\n### Oneri tipine gore\n\n" + tablo_md(sayim(bakilan, "oneri_tip")) +
             "\n### Yalniz dogrulama ornegi, oneri tipine gore\n\n" + tablo_md(sayim(ornek, "oneri_tip")))
    for sonuc, baslik in [("farkli", "Farkli olanlar"), ("uydu belirsiz", "Uydu karari belirsiz olanlar")]:
        metin += f"\n### {baslik}\n\n" + tablo_md(bakilan.loc[bakilan["sonuc"] == sonuc, sutunlar])
    uyusan = int((ornek["sonuc"] == "uyusuyor").sum())
    metin += (f"\nRastgele ornekte iki otomatik yontemin uyumu: {uyusan} / {len(ornek)} (%{100 * uyusan / len(ornek):.0f}). "
              "Bu, bagimsiz dogruluk degildir.\n")
    metin += "Goruntu: Esri World Imagery. Kararlar yapay zekanin goruntu yorumudur, elle dogrulanmadi.\n"
    metin_yaz(yol("cikti", "asama3", "g3_uydu_karsilastirma.md"), metin)
    print(metin)


if __name__ == "__main__":
    main()
