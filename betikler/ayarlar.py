"""BeachSafe sabitleri: butun betikler esik ve varsayilan degerleri buradan okur.
Kaynak etiketleri:
  [AB 411]     California Code of Regulations, Title 17, Sec. 7958 (AB 411 plaj standardi)
  [Ocean Plan] California Ocean Plan, 2018 bakteri hukumleri
  [proje]      proje karari; gerekcesi raporlar/rapor_asama2.md icinde veya yaninda yazili
"""

# ------------------------------------------------------------ Enterococcus siniri
ENT_SINIR = 104               # tek ornek standardi, 100 ml basina; asim = olcum > 104 [AB 411]
ENT_SINIR_DUYARLILIK = 110    # istatistiksel esik deger (STV), 100 ml basina; duyarlilik analizi icin,
                              # henuz hicbir betik kullanmiyor [Ocean Plan]

# ------------------------------------------------------------ Tarih araligi ve istasyon secimi
EN_ERKEN_TARIH = "1998-01-01" # bundan eski tarihler hatali kayit sayilir [proje]
YAGIS_SERI_BIT = "2026-03-31" # gunluk yagis serisinin son gunu [proje]
OLCUM_DONEM_BAS = "1998-01-05"  # temiz tablodaki ilk olcum gunu; A kapsam tanimi [veri]
OLCUM_DONEM_BIT = "2026-03-05"  # temiz tablodaki son olcum gunu; A kapsam tanimi [veri]
MIN_OLCUM = 100               # "yeterli olcum": istasyon basina en az olcum (03'te olcum gunu) [proje]
MIN_YIL = 3                   # ... ve en az bu kadar farkli yilda olcum [proje]

# ------------------------------------------------------------ Yagis eslesmesi (rapor, bolum 3)
YAGIS_SECIM = "C"             # birlesik seri: ana kaynagin bos gunleri yakin istasyonlardan dolar [proje]
MAX_KM = 20                   # plaj ile yagis istasyonu arasindaki en fazla mesafe, km [proje]
MIN_KAPSAM = 0.7              # yagis verisi olan gunlerin en dusuk payi [proje]
ADAY = 25                     # plaj basina denenen en yakin yagis istasyonu sayisi [proje]
KM_LIST = [20, 30, 40]        # karsilastirma izgarasindaki MAX_KM degerleri [proje]
KAPSAM_LIST = [0.7, 0.5]      # karsilastirma izgarasindaki MIN_KAPSAM degerleri [proje]
FIZ_ADAY = 3                  # fizibilitede denenen aday sayisi; eski sonuc uretilebilsin diye durur [proje]

# ------------------------------------------------------------ Yagis gunu hizalamasi (Asama 3, Gorev 1)
SABAH_SON_SAAT = 1200         # OBS-TIME 00:01-12:00 ise okuma "sabah" sayilir (HHMM) [proje]
HAVAALANI_MAX_KM = 40         # gecikme sinamasinda en yakin havaalani icin en fazla mesafe, km [proje]
MIN_ORTAK_GUN = 365           # gecikme sinamasi icin en az ortak gun [proje]
KAYAN_PAY = 0.5               # yagis gunlerinin en az bu payi kayan kaynaktan gelen istasyon "etkilenen" [proje]

# ------------------------------------------------------------ Kuru gun ve yagis olayi (rapor, bolum 4-5)
KURU_PENCERE = 7              # kuru gun: olcum gunu dahil son 7 gun ... [proje]
KURU_ESIK_MM = 1.0            # ... hepsinde yagis < 1 mm [proje]
DUYARLILIK_KURU_PENCERE = [3, 10]  # duyarlilik analizinde denenen kuru pencereler, gun [proje]
YAGIS_ESIK_MM = 2.5           # olay, gunluk >= 2,5 mm (yaklasik 0,1 inc) ile baslar [proje]
ONCEKI_KURU_GUN = 3           # bagimsiz olay: oncesinde en az 3 kuru gun [proje]
PENCERE_GUN = 10              # olay bitisinden sonra izlenen gun sayisi [proje]
ERKEN_GUN = 3                 # 0-3. gun = "ilk 72 saat", 4-10. gun = "72 saat sonrasi" [proje]
YAZ_AYLARI = (4, 10)          # yaz = Nisan-Ekim (uclar dahil), kis = Kasim-Mart [proje]
ONCEKI_OLCUM_GUN = 30         # yagis oncesi son olcum en fazla bu kadar gun geride aranir [proje]
ILK_YAGIS_KURU_GUN = 60       # sezonun ilk yagisi: oncesinde en az 60 kuru gun [proje]
MIKTAR_SINIRLARI = [2.5, 10, 25]  # yagis miktari siniflarinin alt sinirlari, mm [proje]

# ------------------------------------------------------------ Takip ornegi (Asama 3, Gorev 2)
TAKIP_GUN = 3                 # onceki olcum en fazla bu kadar gun once ve asimsa olcum takip supheli [proje]
GUN_ASIM_ESIGI = 0.5          # gunun asim orani (birden cok olcum varsa 0-1) en az buysa gun asim sayilir [proje]
SIK_OLCUM_GUN = 3             # olcum araligi medyani en fazla bu olan istasyon zaten sik olculuyor [proje]

# ------------------------------------------------------------ Istasyon kontrol listesi (Asama 3, Gorev 3)
KONTROL_ILK_N = 50            # bayragi 0 olup kuru referansi en yuksek kac istasyon one alinir [proje]

# ------------------------------------------------------------ Istasyon tipi onerisi, OpenStreetMap (13-14)
SU_YOLU_MAX_M = 150           # bu mesafede dere/kanal/desarj varsa istasyon dere_drenaj [kullanici karari]
SU_YOLU_KESIN_M = 50          # bundan uzaktaki dere, isimde destek yoksa elle kontrol ister [proje]
KORUNAKLI_ALAN_M = 50         # marina/liman/koy alanina en fazla bu kadar uzak istasyon icinde sayilir [proje]
KIYI_MAX_M = 200              # kiyi cizgisine daha uzak istasyonda aciklik olculmez [proje]
SU_ALANI_MAX_M = 100          # kiyidan uzak istasyonun bagli sayilacagi su alani icin en fazla mesafe [proje]
ACIKLIK_MENZIL_M = 20000      # denize bakis isininin uzunlugu; San Francisco Korfezi (~20 km) acik deniz
                              # sanilmasin diye uzun, aciktaki adalara degmesin diye sinirli [proje]
ACIKLIK_ISIN = 72             # isin sayisi (5 derecede bir) [proje]
ACIKLIK_BASLANGIC_M = 20      # isinlar kiyidan bu kadar denize itilmis noktadan cikar [proje]
ACIKLIK_KAPALI = 0.15         # acik isin payi bundan kucukse su korunakli; duz acik kiyida pay ~0,4-0,5 [proje]
ACIKLIK_BELIRSIZ = (0.05, 0.22)  # bu araliktaki paylar elle kontrol ister [proje]

# ------------------------------------------------------------ Tip onerisinin dogrulanmasi (15-16)
DOGRULAMA_N = 10              # her tipten elle bakilacak satir sayisi [kullanici karari]
DOGRULAMA_TIPLERI = ["acik_plaj", "dere_drenaj", "kapali_koy"]  # belirsiz satirlarin hepsi zaten elle kontrolde
TOHUM_DOGRULAMA = 2026        # 15: rastgele sayi tohumu, tekrar uretilebilirlik icin [proje]

# ------------------------------------------------------------ Son istasyon tipi (ortak, 19)
# plaj_disi kurali: yalniz dere ici tatli su, kiyidan uzak kanal/dere noktalari ve Meksika istasyonlari isaretlenir.
# Lagun ve liman gibi kapali tuzlu su istasyonlari kiyidan uzak olsa da analizde kalir [kullanici karari]
TIP_ONCELIGI = ["elle_tip", "uydu_tip", "oneri_tip"]  # ilk dolu olan gecerli; belirsiz uydu_tip atlanir [kullanici karari]
CIKIS_NOKTASI_IFADESI = "zero point"  # aciklamada gecerse istasyon drenajin/derenin denize dokuldugu noktadadir:
                              # son tip dere_drenaj olmali, degilse elle_tip ile duzeltilir [kullanici karari]
BAGIMSIZ_OLMAYAN_KAYNAKLAR = ["sohbet_inceleme", "sohbet_dusuk_guven", "isim_kurali"]  # bu elle_kaynak degerleri
                              # bagimsiz insan dogrulamasi sayilmaz (16)
KIYIDAN_UZAK_M = 300          # kiyi cizgisine bundan uzak istasyonlar plaj_disi adayi olarak listelenir [kullanici karari]

# ------------------------------------------------------------ Uydu goruntusu (17-18)
UYDU_ONCELIKLI_SATIR = 184    # listenin basindaki oncelikli satirlar: 134 bayrakli + KONTROL_ILK_N [kullanici karari]
UYDU_KENAR_M = 400            # goruntunun yerdeki kenar uzunlugu [kullanici karari]
UYDU_PIKSEL = 600             # goruntunun kenari, piksel [kullanici karari]
UYDU_BEKLEME_SN = 1.5         # iki istek arasi bekleme; sunucuyu yormamak icin en az 1 [kullanici karari]

# ------------------------------------------------------------ Uyari verisi (Asama 3, Gorev 4)
KURAL_GUN = 3                 # sinanan kural: yagmur uyarisi 72 saat = 3 gun [AB 411 uygulamasi, proje sorusu]
UYARI_TOLERANS_GUN = 1        # uyari ile yagis arasinda izin verilen gun farki (onceden veya gec ilan) [proje]
RASTLANTI_KAYDIRMA = 14       # rastlanti karsilastirmasi: uyari tarihi bu kadar gun oteye alinir [proje]
UYARI_OLCUM_GUN = 3           # Posting'i tetikleyen olcum en fazla bu kadar gun once aranir [proje]

# ------------------------------------------------------------ Orneklem esikleri ve bootstrap
MIN_KURU = 30                 # kuru referans icin istasyon-mevsim basina en az kuru gun [proje]
MIN_OLAY = 5                  # karsilastirilabilir istasyon icin en az uygun olay [proje]
MIN_IST_GUN = 5               # istasyon medyani icin gun basina en az olcum (05) [proje]
MIN_N = 5                     # iyilesme hesabinda degerlendirilebilir gun icin en az olcum (06) [proje]
Z_95 = 1.96                   # %95 Wilson guven araligi icin normal dagilim degeri [istatistik]
BOOT_EGRI = 400               # 05: istasyon bootstrap tekrari [proje]
BOOT_IYILESME = 500           # 06: olay bootstrap tekrari [proje]
TOHUM_EGRI = 42               # 05: rastgele sayi tohumu, tekrar uretilebilirlik icin [proje]
TOHUM_IYILESME = 2026         # 06: rastgele sayi tohumu, tekrar uretilebilirlik icin [proje]
MIN_KATMAN_ISTASYON = 10      # 20: bundan az istasyonu olan katmanda gun egrisi cizilmez [proje]

# ------------------------------------------------------------ Model verisi ve dogrulama (Asama 4, 21-22)
SU_YILI_ILK_AY = 10           # su yili (sezon) 1 Ekim'de baslar, 30 Eylul'de biter [kullanici karari]
LAB_GECIKME_GUN = 1           # olcumun sonucu, alindigi gunden en erken bu kadar gun sonra bilinir [kullanici karari]
LAB_GECIKME_DUYARLILIK = 2    # duyarlilik analizinde denenen gecikme, gun [kullanici karari]
SON_OLCUM_GUN = 7             # "son olcum" yontemi: onceki olcum en fazla bu kadar gun onceyse gecerli [kullanici karari]
OLASILIK_KIRPMA = 0.001       # log loss icin olasiliklar [0,001; 0,999] araligina kirpilir; 0 olasilik verilip
                              # asim cikarsa log loss sonsuz olurdu [proje]
KALIBRASYON_SINIRLARI = [0, 0.02, 0.05, 0.1, 0.15, 0.2, 0.3, 0.5, 1]  # tahmin olasiligi kutulari [proje]
NOWCAST_DUYARLILIK = 0.30     # NowCast olcutu: en az bu duyarlilik ... [kullanici karari, kaynagi dogrulanmadi]
NOWCAST_FARK = 0.10           # ... ve mevcut yontemden en az bu kadar yuksek [kullanici karari, kaynagi dogrulanmadi]
