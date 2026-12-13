"""Adim 15: Tip onerilerinin dogrulugunu olcmek icin elle bakilacak rastgele ornegi secer.
Okur : cikti/istasyon_tipi_kontrol.csv (once 14)
Yazar: cikti/istasyon_tipi_kontrol.csv icinde dogrulama_ornegi (1: elle bakilacak, 0: digerleri)
Kullanim: python betikler/15_dogrulama_ornegi.py
Ornek yalniz kontrol_et = 0 satirlarindan gelir: kontrol_et = 1 olanlara zaten tek tek bakiliyor.
Ornek bir kez secilir; betik yeniden calisirsa var olan ornek degismez.
"""
import numpy as np

from ayarlar import DOGRULAMA_N, DOGRULAMA_TIPLERI, TOHUM_DOGRULAMA
from ortak import kontrol_listesi_oku, kontrol_listesi_yaz


def ornek_sec(liste):
    """Her tipten DOGRULAMA_N istasyonu rastgele secer, istasyon numaralarini dondurur."""
    rastgele = np.random.default_rng(TOHUM_DOGRULAMA)
    # Excel'de satirlar yeniden siralanmis olabilir; numaraya gore siralamak ayni tohumla ayni ornegi verir.
    adaylar = liste[liste["kontrol_et"] == 0].sort_values("istasyon_id")
    secilenler = []
    for tip in DOGRULAMA_TIPLERI:
        tip_adaylari = adaylar.loc[adaylar["oneri_tip"] == tip, "istasyon_id"].to_numpy()
        secilenler.extend(rastgele.choice(tip_adaylari, size=DOGRULAMA_N, replace=False))
        print(f"  {tip}: {len(tip_adaylari)} adaydan {DOGRULAMA_N} satir")
    return secilenler


def main():
    print("1/2 Liste okunuyor...")
    liste = kontrol_listesi_oku()
    if "dogrulama_ornegi" in liste.columns:
        # Elle kontrol basladiktan sonra ornek degisirse yapilan is bosa gider.
        print(f"Ornek zaten secilmis ({liste['dogrulama_ornegi'].sum()} satir); degistirilmedi.")
        return
    print("2/2 Ornek seciliyor...")
    liste["dogrulama_ornegi"] = liste["istasyon_id"].isin(ornek_sec(liste)).astype(int)
    kontrol_listesi_yaz(liste)
    print(f"dogrulama_ornegi = 1: {liste['dogrulama_ornegi'].sum()} / {len(liste)} satir")


if __name__ == "__main__":
    main()
