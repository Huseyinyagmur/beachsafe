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

# ------------------------------------------------------------ Lojistik regresyon (Asama 4, 23 ve 25)
GUN_DUGUMLERI = [0, 2, 4, 10] # gun spline'inin dugumleri; hizli inis ilk gunlerde oldugu icin orada sik [proje]
REFERANS_YAGIS_MM = 15        # yagis bu degere gore ortalanir; ana katsayilar 15 mm icin okunur [proje]
REFERANS_KURU_GUN = 12        # onceki kuru gun sayisi bu degere gore ortalanir (model verisinde medyan 12) [veri]
REFERANS_OLCUM_GUN = 7        # onceki olcumun yasi bu degere gore ortalanir (medyan 7) [veri]
REFERANS_YIL = 2012           # yil egilimi bu yila gore, 10 yillik birimle [proje]
TIP_REFERANS = "acik_plaj"    # katsayilarin karsilastirildigi istasyon tipi [proje]
ILCE_REFERANS = "Orange"      # katsayilarin karsilastirildigi ilce (en cok satir) [proje]
CEZA_IZGARASI = [0.3, 1, 3, 10, 30]  # istasyon katsayilarinin L2 cezasi icin denenen degerler [proje]
SABIT_CEZA = 0.001            # diger katsayilara yalniz sayisal kararlilik icin verilen cok kucuk ceza [proje]
IC_KAT = 4                    # ceza secimi icin ic capraz dogrulama: egitim sezonlari 4 gruba bolunur [proje]
NEWTON_EN_COK = 50            # Newton yonteminin en fazla adim sayisi [proje]
NEWTON_HASSASIYET = 1e-6      # en buyuk katsayi degisimi bundan kucukse dur [proje]
NEWTON_EN_BUYUK_ADIM = 4      # bir adimda katsayi en fazla bu kadar degisir [proje]
ISLEM_SAYISI = 8              # ayni anda calisan islem sayisi; sonucu degistirmez, yalniz sureyi kisaltir [proje]
ILERI_ILK_SEZON = 2005        # yalniz gecmisle egitim denemesinde ilk test sezonu [proje]

# ------------------------------------------------------------ LightGBM (Asama 4, 24)
LGBM_AYARLARI = {"objective": "binary", "metric": "binary_logloss", "learning_rate": 0.05, "num_leaves": 31,
                 "min_data_in_leaf": 200, "feature_fraction": 0.8, "cat_smooth": 50, "cat_l2": 20,
                 "deterministic": True, "force_row_wise": True, "num_threads": 8, "verbosity": -1}
                              # kucuk agaclar ve buyuk yaprak: istasyon kimligini ezberlemesin diye [proje]
LGBM_EN_COK_AGAC = 2000       # en fazla agac; gercek sayiyi ic dogrulama secer [proje]
LGBM_SABIR = 50               # ic dogrulama bu kadar agac boyunca iyilesmezse egitim durur [proje]
KALIBRASYON_HATA_SINIRI = 0.01  # ic dogrulamada ortalama kalibrasyon hatasi bunu asarsa duzeltilir [proje]
SHAP_ORNEK = 50000            # SHAP hesaplanan satir sayisi [proje]
TOHUM_LGBM = 2026             # 24: rastgele sayi tohumu [proje]

# ------------------------------------------------------------ Istasyon bazinda toparlanma (Asama 4, 25)
SENARYOLAR = [("5 mm", 5, 0), ("15 mm", 15, 0), ("30 mm", 30, 0), ("30 mm, ilk yagis", 30, 1)]
                              # (ad, yagis mm, sezonun ilk yagisi mi) [kullanici karari]
# Ana toparlanma olcusu MUTLAK fark: P(gun k) - P(kuru) < DELTA. Halk sagligi karari mutlak riske dayanir
# (EPA 2012 olcutleri, 1000 yuzucu basina hastalik sayisiyla tanimlanir); goreli olcu temiz plajda pratikte
# onemsiz farklari "toparlanmamis" sayar. Goreli olcu (ORAN_ESIK) yalniz duyarlilik analizidir [kullanici karari]
DELTA = 0.02                  # fazla risk bunun altina inince istasyon toparlandi sayilir [kullanici karari]
DELTA_DUYARLILIK = [0.01, 0.05]  # duyarlilik analizinde denenen DELTA degerleri [proje]
TAHMIN_YILI = 2025            # senaryolarin yili: verideki son tam takvim yili [proje]
BOOT_TOPARLANMA = 200         # 25: kume bootstrap tekrari [kullanici karari]
TOHUM_TOPARLANMA = 2026       # 25: rastgele sayi tohumu [proje]
KESINLIK = 0.9                # tekrarlarin en az bu payi ayni sonucu verirse istasyon icin sonuc "guclu" [proje]

# ------------------------------------------------------------ Istasyona ozel yagis etkisi (Asama 4b, 26-28)
EGIM_CEZA_IZGARASI = [300, 100, 30, 10, 3, 1.5]  # istasyon x yagis etkilerinin L2 cezasi; hepsi istasyon sabit etkisinin
                              # cezasindan (1) buyuk, az verili istasyon kendi tipinin egrisine cekilsin [kullanici karari]
ORAN_ESIK = 1.25              # goreli olcu (yalniz duyarlilik): P(gun k) / P(kuru) bunun altina inince toparlandi
                              # [kullanici karari]
ORAN_ESIK_DUYARLILIK = [1.1, 1.5]  # duyarlilik analizinde denenen oran esikleri [kullanici karari]
KURU_GRUPLARI = 5             # kuru seviyeye gore esit buyuklukte istasyon gruplari (besli dilim) [proje]

# ------------------------------------------------------------ Ham veriyle grup dogrulamasi (Asama 4c, 29-31)
BOOT_GRUP = 1000              # 29: istasyon kumeli bootstrap tekrari [proje]
TOHUM_GRUP = 2026             # 29: rastgele sayi tohumu [proje]
# Ham fazla riskte kuru seviye her olcumun KENDI istasyonunun kis kuru oranidir (Asama 2'deki istasyon ici
# karsilastirmayla tutarli). Yagis sonrasi olcumler kirli istasyonlarda yogunlasirsa tipin ortak kuru orani fazla
# riski sisirir; istasyon ici fark bu yanliligi onler. Tipin ortak kuru orani duyarlilik analizidir [kullanici karari]
KURU_YONTEMI = "istasyon"
KURU_YONTEMI_DUYARLILIK = "tip"
KIRLILIK_SINIRLARI = [0.02, 0.07]  # kis kuru referansi: < 0,02 dusuk, 0,02-0,07 orta, > 0,07 yuksek [kullanici karari]

# ------------------------------------------------------------ Kumeleme (Asama 5, 32)
TEKRAR_ESIGI = 0.5            # tek/cift sezon yarilari arasinda Spearman bundan kucukse ozellik kumelemeye girmez
                              # [kullanici karari]
MIN_OZELLIK_OLCUM = 20        # yagis sonrasi ozelligi icin istasyonun bir yarida en az bu kadar olcumu olmali [proje]
ERKEN_GUNLER = (0, 2)         # erken fazla risk: yagistan sonraki 0-2. gunler (uclar dahil) [kullanici karari]
GEC_GUNLER = (3, 6)           # gec fazla risk: 3-6. gunler [kullanici karari]
BUYUK_YAGIS_GUNLER = (0, 2)   # buyuk yagisa tepki: >= MIKTAR_SINIRLARI[-1] mm olaydan sonraki 0-2. gunler [proje]
KUME_SAYILARI = [2, 3, 4, 5, 6]  # denenen kume sayilari [kullanici karari]
KMEANS_BASLANGIC = 20         # K-means farkli baslangiclarla kurulur, en iyisi alinir [proje]
TOHUM_KUME = 2026             # 32: rastgele sayi tohumu [proje]
KUME_SAYISI = 3               # secilen kume sayisi: siluet k=2'ye yakin, iki yari uyumu orta, uc kume yorumlanabilir;
                              # k=2 surekli kirli istasyonlari yagmurla kirlenenlerle birlestiriyor [proje, 32 ciktisi]
KUME_ADLARI = ["temiz, yagmura az tepki veren", "yagmurla kirlenen", "surekli kirli"]
                              # kumeler kis kuru oraninin medyanina gore temizden kirliye siralanip adlandirilir [proje]

# ---------------------------------------------------------------- harita uygulamasi
GUN_RENK_SINIRLARI = [3, 4, 6, 9]  # bekleme gorunumunde renk siniflarinin ust sinirlari (gun): <=3, 4, 5-6, 7-9,
                              # 10+ / donmedi [kullanici karari]
