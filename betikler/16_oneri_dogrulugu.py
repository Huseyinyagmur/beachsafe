"""Adim 16: Elle kontrol edilen ornekte tip onerilerinin dogrulugunu tip bazinda hesaplar.
Okur : cikti/istasyon_tipi_kontrol.csv (once 15, sonra ornekteki satirlarin elle kontrolu)
Yazar: cikti/asama3/g3_oneri_dogrulugu.md
Kullanim: python betikler/16_oneri_dogrulugu.py
Kural: elle_tip bossa ya da oneriyle ayniysa oneri dogru, farkliysa yanlis sayilir.
Dikkat: Bos hucre "baktim, dogru" ile "henuz bakmadim"i ayirmaz. Betik ancak ornegin tamamina
bakildiktan sonra calistirilmali.
Yapay zeka destekli ve kurala dayali etiketler (ayarlar.BAGIMSIZ_OLMAYAN_KAYNAKLAR) bagimsiz dogrulama
sayilmaz; ornekte yalniz onlar varsa betik hesap yapmadan durur.
Sonuc yalniz kontrol_et = 0 satirlari icin gecerlidir, cunku ornek onlardan secildi.
"""
from ayarlar import BAGIMSIZ_OLMAYAN_KAYNAKLAR, DOGRULAMA_TIPLERI
from ortak import kontrol_listesi_oku, metin_yaz, tablo_md, wilson_araligi, yol


def ornegi_oku():
    """Ornekteki satirlar ve oneri dogru mu; insan etiketi yoksa durur."""
    liste = kontrol_listesi_oku()
    if "dogrulama_ornegi" not in liste.columns:
        raise SystemExit("dogrulama_ornegi sutunu yok; once 15_dogrulama_ornegi.py calistirilmali.")
    ornek = liste[liste["dogrulama_ornegi"] == 1]
    bagimsiz_degil = ornek["elle_kaynak"].isin(BAGIMSIZ_OLMAYAN_KAYNAKLAR)
    if not (ornek["elle_tip"].notna() & ~bagimsiz_degil).any():
        raise SystemExit("Ornekte bagimsiz elle etiket yok; dogruluk hesaplanamaz.")
    return ornek.assign(dogru=ornek["elle_tip"].isna() | (ornek["elle_tip"] == ornek["oneri_tip"]))


def dogruluk_tablosu(ornek):
    """Tip basina dogru sayisi, dogruluk ve Wilson %95 araligi."""
    tablo = ornek.groupby("oneri_tip")["dogru"].agg(ornek="size", dogru="sum").reindex(DOGRULAMA_TIPLERI)
    tablo["dogruluk"] = tablo["dogru"] / tablo["ornek"]
    tablo["ga_alt"], tablo["ga_ust"] = wilson_araligi(tablo["dogruluk"], tablo["ornek"])
    return tablo.reset_index()


def main():
    print("1/2 Ornek okunuyor...")
    ornek = ornegi_oku()
    bos_sayisi = int(ornek["elle_tip"].isna().sum())
    print(f"  {len(ornek)} satir; {bos_sayisi} tanesinde elle_tip bos, bunlar dogru sayiliyor.")
    print("2/2 Dogruluk hesaplaniyor...")
    yanlislar = ornek.loc[~ornek["dogru"], ["istasyon_id", "ad", "oneri_tip", "elle_tip", "oneri_gerekce"]]
    metin = ("### Tip onerisinin dogrulugu (kontrol_et = 0 satirlari)\n\n" + tablo_md(dogruluk_tablosu(ornek)) +
             f"\nelle_tip bos olan ve dogru sayilan satir: {bos_sayisi} / {len(ornek)}. Aralik: Wilson %95.\n")
    if len(yanlislar) > 0:
        metin += "\n### Yanlis oneriler\n\n" + tablo_md(yanlislar.sort_values("istasyon_id"))
    metin_yaz(yol("cikti", "asama3", "g3_oneri_dogrulugu.md"), metin)
    print(metin)


if __name__ == "__main__":
    main()
