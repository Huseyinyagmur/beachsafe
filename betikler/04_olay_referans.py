"""Adim 4: Yagis olaylari, istasyon-gun yagis bayraklari ve kuru hava referansi.
Okur : veri/ent_gun.parquet, veri/yagis_gunluk.parquet (03 betigi, secim C 20 km 0.7)
Yazar:
  veri/gun_yagis.parquet     eslesen istasyonlarin her olcum gunu + son 7 gun yagis + kuru bayragi
  veri/olaylar.parquet       plaj istasyonu bazinda bagimsiz yagis olaylari
  veri/olay_olcum.parquet    olay x olcum (olay bitisinden 0..10 gun sonra; sonraki yagista kesilir)
  veri/kuru_referans.parquet istasyon x mevsim kuru hava asim orani + Wilson %95 GA
Kullanim: python betikler/04_olay_referans.py
Tanimlar (hesaplar ortak.py icinde, esikler ayarlar.py icinde):
  kuru gun: olcum gunu dahil son KURU_PENCERE gunun hicbirinde >= KURU_ESIK_MM yok ve hicbiri eksik degil
  mevsim  : yaz = Nisan-Ekim, kis = Kasim-Mart
  olay    : >= YAGIS_ESIK_MM ile baslar, ardisik >= KURU_ESIK_MM gunlerle uzar; oncesindeki 3 gun kuru
  gun k   : olcum tarihi - olay bitis tarihi. Yeni bir >= YAGIS_ESIK_MM gun gelirse pencere kapanir.
"""
from ayarlar import KURU_PENCERE
from ortak import (kuru_referans_hesapla, olay_olcum_tablosu, olay_ve_gun_tablolari, onceki_olcumu_bul,
                   parquet_yaz, sorgu, yol)


def girdileri_oku():
    """Gunluk yagis serisini ve yagisla eslesen istasyonlarin olcum gunlerini okur."""
    yagis_dosyasi = yol("veri", "yagis_gunluk.parquet")
    yagis_gunluk = sorgu(f"SELECT istasyon, tarih, yagis_mm FROM '{yagis_dosyasi}' ORDER BY istasyon, tarih")
    istasyon_gun = sorgu(f"""SELECT * FROM '{yol('veri', 'ent_gun.parquet')}'
                             WHERE istasyon IN (SELECT DISTINCT istasyon FROM '{yagis_dosyasi}')
                             ORDER BY istasyon, tarih""")
    return yagis_gunluk, istasyon_gun


def ozet_yazdir(olaylar, gun_yagis, olay_olcum):
    """Raporda kullanilan sayilari ekrana yazar."""
    bilinmiyor = gun_yagis["kuru_bilinmiyor"]
    yagisli = ~gun_yagis["kuru"] & ~bilinmiyor
    print(f"KURU_PENCERE={KURU_PENCERE} gun")
    print(f"eslesen istasyon: {gun_yagis['istasyon'].nunique()} | istasyon-gun: {len(gun_yagis):,}")
    print(f"  kuru: {gun_yagis['kuru'].sum():,} | yagisli (pencerede >=1 mm): {yagisli.sum():,} "
          f"| pencerede eksik yagis: {bilinmiyor.sum():,}")
    print(f"bagimsiz olay: {len(olaylar):,} | 0-10 gunde olcumu olan olay: {olay_olcum['olay_id'].nunique():,} "
          f"| olay-olcum satiri: {len(olay_olcum):,}")


def main():
    print("1/3 Yagis serisi ve olcumler okunuyor...")
    yagis_gunluk, istasyon_gun = girdileri_oku()
    print("2/3 Olaylar, kuru gunler ve referans hesaplaniyor...")
    olaylar, gun_yagis = olay_ve_gun_tablolari(yagis_gunluk, istasyon_gun)
    olay_olcum = olay_olcum_tablosu(olaylar, gun_yagis)
    kuru_referans = kuru_referans_hesapla(gun_yagis)
    olaylar = olaylar.merge(onceki_olcumu_bul(olaylar, gun_yagis), on="olay_id", how="left")
    print("3/3 Tablolar yaziliyor...")
    parquet_yaz(gun_yagis, "gun_yagis.parquet", "istasyon, tarih")
    parquet_yaz(olaylar, "olaylar.parquet", "olay_id")
    parquet_yaz(olay_olcum, "olay_olcum.parquet", "olay_id, tarih")
    parquet_yaz(kuru_referans, "kuru_referans.parquet", "istasyon, mevsim")
    ozet_yazdir(olaylar, gun_yagis, olay_olcum)


if __name__ == "__main__":
    main()
