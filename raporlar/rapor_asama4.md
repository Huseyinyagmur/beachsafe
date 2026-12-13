# BeachSafe – Aşama 4: Modelleme

Sayılar `cikti/asama4/` altındaki betik çıktılarından geliyor.

## 0. Analiz veri seti

### Ne değişti?

| | Aşama 2 (eski) | Aşama 4 (yeni) |
|---|---|---|
| Yağış serisi | Ham tarihler | Yalnızca kaymış kaynakları düzeltilmiş seri |
| İstasyonlar | Yağışla eşleşen 708 istasyon | `plaj_disi` = 1 olan 12 istasyon çıkarıldı, 696 kaldı |
| İstasyon tipi | Otomatik dere/drenaj bayrağı | `ortak.istasyon_tipleri()` (son tip) |

İstasyon tipi kararları: çıkışı uydu görüntüsünde seçilmeyen üç "Zero Point" istasyonu (PIERZ, BLUBRDZ, HEISLRZ) `dere_drenaj` kaldı. CSBBR1Z, DSB1Z ve ELPORTALZ'nin kodu da Z ile bitiyor, ama açıklamalarında "Zero Point" geçmediği için tiplerine dokunulmadı.

### Ana bulgu değişti mi?

**Hayır. Tipik istasyon yine 3. günde kuru hava düzeyine dönüyor.** İstasyon medyanındaki fark 3. günde 0,000 iken 0,001 oldu; medyan iyileşme günü 3 kaldı.

| Gün | Eski: ortalama fark (%95 GA) | Yeni: ortalama fark (%95 GA) | Eski: istasyon medyanı | Yeni: istasyon medyanı |
|---|---|---|---|---|
| 0 | 0,267 (0,250–0,285) | 0,258 (0,241–0,274) | 0,233 | 0,221 |
| 1 | 0,191 (0,174–0,210) | 0,202 (0,183–0,221) | 0,113 | 0,133 |
| 2 | 0,077 (0,066–0,089) | 0,087 (0,075–0,099) | 0,039 | 0,046 |
| 3 | 0,033 (0,025–0,041) | 0,031 (0,024–0,040) | 0,000 | 0,001 |
| 4 | 0,022 (0,015–0,029) | 0,023 (0,015–0,030) | −0,003 | −0,003 |
| 5 | 0,026 (0,020–0,033) | 0,022 (0,016–0,030) | −0,002 | −0,002 |

Fark = aşım oranı − istasyonun aynı mevsimdeki kuru hava oranı. Ortalama fark 3. günde hâlâ sıfırın üzerinde: bir grup istasyon daha geç toparlanıyor.

![Eski ve yeni](../sekiller/g11_eski_yeni.png)

### Kuru hava referansı (Aşama 2, Görev 4)

| Mevsim | Eski: havuz oranı | Yeni: havuz oranı | Eski: istasyon medyanı | Yeni: istasyon medyanı |
|---|---|---|---|---|
| Tüm yıl | 0,064 | 0,060 | 0,029 | 0,028 |
| Nisan–Ekim | 0,056 | 0,052 | 0,022 | 0,022 |
| Kasım–Mart | 0,089 | 0,085 | 0,048 | 0,048 |

Havuz oranını düşüren, çıkarılan 12 istasyon: yalnız yağış serisi değişince oran aynı kalıyor.

### Son tiple yağış sonrası fark (Görev 5)

| Son tip | Kuru referans medyanı (tüm yıl) | 1. gün | 2. gün | 3. gün (%95 GA) | 4. gün (%95 GA) |
|---|---|---|---|---|---|
| acik_plaj | 0,016 | 0,137 | 0,049 | 0,016 (0,007–0,024) | 0,013 (0,006–0,020) |
| dere_drenaj | 0,038 | 0,245 | 0,107 | 0,047 (0,030–0,064) | 0,049 (0,034–0,062) |
| kapali_koy | 0,051 | 0,279 | 0,144 | 0,044 (0,030–0,058) | 0,004 (−0,011–0,020) |

Son tip, eski bayrağın göstermediği bir ayrım veriyor. Kapalı koylarda ilk üç günün fazlalığı en yüksek, ama 4. günde kuru düzeye iniyor. Dere/drenaj noktalarında fazlalık 4. günde de sürüyor. `belirsiz` tipteki 4 istasyonun eğrisi, istasyon sayısı az olduğu için verilmedi.

Yağış miktarı katmanlarında 3. gün farkı: 2,5–10 mm'de 0,015 → 0,015, 10–25 mm'de 0,024 → 0,021, ≥25 mm'de 0,087 → 0,086 (eski → yeni). Sezonun ilk yağışında 0,056 → 0,042.

### İyileşme sınıfları (Görev 7, Kasım–Mart)

| Sınıf | Eski: nokta | Yeni: nokta | Eski: bootstrap aralığı | Yeni: bootstrap aralığı |
|---|---|---|---|---|
| 72 saatten önce | 233 | 223 | 122 | 109 |
| 72 saatte | 107 | 110 | 1 | 4 |
| 72 saatten sonra | 134 | 133 | 9 | 6 |
| Karar verilemez (aralık geniş) | – | – | 342 | 347 |
| Belirsiz (yetersiz örnek) | 182 | 176 | 182 | 176 |

Son tipe göre medyan iyileşme günü: açık plaj 2, dere/drenaj 3, kapalı koy 3. Tek tek istasyonlar için karar verilemediği sonucu da aynı.

İlçe, yağış miktarı ve ilk yağış tabloları: [g0_kuru_referans.md](../cikti/asama4/g0_kuru_referans.md), [g0_gun_egrisi.md](../cikti/asama4/g0_gun_egrisi.md), [g0_iyilesme.md](../cikti/asama4/g0_iyilesme.md). "Eski" sütunlar Aşama 2'nin sayılarıyla aynı.

### Model veri seti

`veri/model_veri.parquet`, satır = istasyon-gün.

| Satırlar | Satır | Aşım | Aşım oranı | İstasyon | Olay |
|---|---|---|---|---|---|
| Kuru gün | 468.472 | 27.953 | 0,060 | 696 | – |
| Yağış sonrası (0–10. gün) | 129.509 | 19.189 | 0,148 | 696 | 76.363 |
| **Toplam** | **597.981** | **47.142** | **0,079** | **696** | **76.363** |

Olay istasyon bazında sayılıyor: aynı yağmur 20 istasyonda 20 olaydır.

Dışarıda kalan satırlar: sonucu belirsiz 5.194, yağış penceresi eksik 6.718, son 7 günde yağış olduğu hâlde bağımsız olay penceresine girmeyen 89.658. Son grup art arda yağışlı dönemleri içeriyor; model bu dönemler için sınanmamış olacak.

Verilen kararlar:
- **Hedef:** aynı gün birden çok ölçüm varsa, ölçümlerin en az yarısı 104'ü aşınca gün aşım sayılır.
- **İki tanıma da uyan günler:** 7–10. günlerdeki 34.540 satır hem yağış sonrası hem kuru gün. Bir kez, yağış sonrası olarak yer alıyor. Kuru oran hesabına da giriyorlar, çünkü Aşama 2'deki kuru gün tanımı bu günleri içeriyor.
- **Kuru satırlarda yağış girdileri boş:** gün, yağış miktarı, önceki kuru gün sayısı ve ilk yağış bayrağı yalnızca yağış sonrası satırlarda tanımlı.
- **Sezon:** olay satırları fırtınanın ilk gününün sezonunu alır. Aynı ilçede üst üste binen veya ardışık günlere düşen olaylar tek fırtına sayılıyor. Yoksa San Diego'daki 30 Eylül–1 Ekim 2010 yağışı bazı istasyonlarda eğitime, komşularında teste girecekti.

Tip, mevsim, ilçe, sezon ve girdi dağılımları: [g0_model_verisi.md](../cikti/asama4/g0_model_verisi.md).

## 1. Kıyas yöntemleri ve doğrulama düzeni

### Düzen

Her su yılı (Ekim–Eylül, bittiği yılla adlandırılıyor) bir kez test oldu, kalan 28 sezon eğitim. 1998'den 2026'ya 29 sezon var; ilki ve sonuncusu eksik sezon.

| Yöntem | Tahmin |
|---|---|
| a) 72 saat kuralı | 0–3. günlerde eğitimdeki yağış sonrası aşım oranı, diğer günlerde kuru oran |
| b) Son ölçüm | Önceki ölçüm ≤7 gün önce ve aşımsa yüksek oran, değilse düşük oran |
| c) Kuru referans | İstasyonun kuru hava aşım oranı, yalnızca önceki yıllardan |

Sızıntı kuralı iki tür bilgiyi ayırıyor:
- **Çok yıllık özetler** (kuru referans, aşım oranları) yalnızca eğitim sezonlarından hesaplanıyor.
- **Tek tek geçmiş ölçümler** test sezonundan da gelebiliyor, ama ancak sonuç laboratuvardan çıktıktan sonra. `LAB_GECIKME_GUN` = 1: bir ölçüm en erken ertesi günkü tahminde kullanılıyor. `takip_supheli` bayrağı da aynı kurala uyuyor.

İki ek satır duyarlılık için:
- **b\*)** laboratuvar gecikmesi 2 gün.
- **c\*)** referans eğitimdeki bütün yıllardan gelir, test sezonundan sonraki yıllar dahil.

### Sonuçlar

Bütün satırlar (597.981):

| Yöntem | Brier | Brier skill | Log loss | PR-AUC | ROC-AUC | Duyarlılık (özgüllük 0,918) |
|---|---|---|---|---|---|---|
| a) 72 saat kuralı | 0,0704 | 0 | 0,265 | 0,125 | 0,596 | 0,274 |
| b) Son ölçüm | 0,0672 | 0,046 | 0,253 | 0,168 | 0,630 | 0,331 |
| c) Kuru referans | 0,0644 | 0,086 | 0,244 | 0,294 | 0,756 | 0,361 |
| b\*) Son ölçüm, gecikme 2 gün | 0,0680 | 0,035 | 0,256 | 0,1575 | 0,615 | 0,302 |
| c\*) Kuru referans, tüm eğitim | 0,0626 | 0,111 | 0,233 | 0,327 | 0,787 | 0,400 |

Yalnızca yağış sonrası satırlar (129.509):

| Yöntem | Brier | Brier skill | Log loss | PR-AUC | ROC-AUC | Duyarlılık (özgüllük 0,592) |
|---|---|---|---|---|---|---|
| a) 72 saat kuralı | 0,1222 | 0 | 0,405 | 0,2095 | 0,632 | 0,672 |
| b) Son ölçüm | 0,1219 | 0,002 | 0,417 | 0,2275 | 0,611 | 0,556 |
| c) Kuru referans | 0,1188 | 0,028 | 0,434 | 0,353 | 0,716 | 0,720 |
| b\*) Son ölçüm, gecikme 2 gün | 0,1239 | −0,014 | 0,424 | 0,214 | 0,593 | 0,531 |
| c\*) Kuru referans, tüm eğitim | 0,1173 | 0,040 | 0,416 | 0,379 | 0,742 | 0,752 |

Brier ve log loss'ta düşük, diğerlerinde yüksek değer iyi. PR-AUC'nin rastgele tahmindeki değeri yaklaşık aşım oranıdır: bütün satırlarda 0,079, yağış sonrasında 0,148.

- **72 saat kuralı bütün aşımların %27'sini yakalıyor**, çünkü aşımların çoğu kuru günlerde oluyor. Yalnızca yağış sonrasına bakınca %67'sini yakalıyor, ama temiz günlerin %41'inde de uyarı veriyor. Kuralın uyardığı günlerin %22'sinde aşım var.
- **En güçlü kıyas çizgisi istasyonun kendi geçmişi (c).** Yağmuru hiç bilmeden 72 saat kuralını geçiyor. Yağış sonrası günlerde Brier kazancı küçülüyor (0,028) ve log loss kuraldan kötü: yağmurdan sonra yükselen riski bilmiyor.
- **Son ölçüm (b) bütün satırlarda kuraldan iyi, yağış sonrasında kuralla aynı düzeyde** (skill 0,046 ve 0,002). Satırların %85'inde son 7 günden sonucu bilinen bir ölçüm var. Gecikme 2 gün olunca skill 0,035'e düşüyor.

### NowCast ölçütü

Ölçüt: duyarlılık ≥0,30 ve mevcut yöntemden ≥0,10 yüksek. Mevcut yöntem olarak 72 saat kuralını aldık. Ölçütün resmî kaynağı doğrulanmadı.

| Yöntem | Bütün satırlar: duyarlılık | Kuraldan fark | Ölçüt | Yağış sonrası: duyarlılık | Kuraldan fark | Ölçüt |
|---|---|---|---|---|---|---|
| b) Son ölçüm | 0,331 | 0,057 | hayır | 0,556 | −0,116 | hayır |
| c) Kuru referans | 0,361 | 0,087 | hayır | 0,720 | 0,048 | hayır |
| b\*) Son ölçüm, gecikme 2 gün | 0,302 | 0,028 | hayır | 0,531 | −0,141 | hayır |
| c\*) Kuru referans, tüm eğitim | 0,400 | 0,126 | evet | 0,752 | 0,080 | hayır |

Yalnızca geçmiş bilgiyle çalışan hiçbir kıyas yöntemi (b, b\*, c) ölçütü karşılamıyor. 72 saat kuralının kendisi bütün satırlarda 0,30 duyarlılığa ulaşmıyor (0,274).

### Sezon sezon

![Sezonlar](../sekiller/g13_kiyas_sezon.png)

| Yöntem | Skill medyanı | Kuraldan iyi olduğu sezon |
|---|---|---|
| b) Son ölçüm | 0,040 | 25 / 29 |
| c) Kuru referans | 0,059 | 22 / 29 |
| b\*) Son ölçüm, gecikme 2 gün | 0,028 | 25 / 29 |
| c\*) Kuru referans, tüm eğitim | 0,070 | 28 / 29 |

Kuru referansın üstünlüğü zamanla azalıyor. 2001–2009'da skill 0,073 ile 0,258 arasında, 2015–2023'te −0,065 ile 0,033 arasında. Olası bir neden, istasyonların kirlilik düzeyinin yıllar içinde değişmesi; bu aşamada sınanmadı. Modelde yıl eğilimini sınamak için bir gerekçe.

### Kalibrasyon

![Kalibrasyon](../sekiller/g12_kiyas_kalibrasyon.png)

72 saat kuralı iki olasılık veriyor ve ikisi de tutuyor (0,061 → 0,063; 0,223 → 0,223). Kuru referans yüksek olasılıklarda fazla tahmin ediyor: ortalama 0,746 dediği satırlarda gerçekleşen oran 0,661.

### Hesapla ilgili notlar

- **Sıralama metrikleri sezon içinde hesaplandı**, sonra aşım sayısıyla ağırlıklandırıldı. Yöntemlerin oranı sezondan sezona biraz değişiyor; sezonlar tek listede sıralanınca bu oynama 72 saat kuralının ROC-AUC'sini yapay olarak 0,544'e düşürüyordu.
- **Aynı özgüllükte duyarlılık** ROC eğrisinden okunuyor. Yalnızca iki değer veren yöntemlerde tam denk eşik olmadığı için iki nokta arası doğrusal dolduruluyor. Eşik test sonuçlarına bakarak seçildiği için bu değer karşılaştırma içindir, sahada beklenecek başarı değil.
- **Kuru referansın kaynağı:** satırların %88'inde istasyon ve mevsim, %5'inde istasyonun bütün yılı (en az 30 kuru gün). Kalan %7'de yeterli geçmiş yok ve eğitimdeki genel kuru oran kullanıldı. Bu genel oran ile a yönteminin oranları sonraki sezonları da içeriyor.
- **Log loss** için olasılıklar 0,001–0,999 arasına kırpıldı; kuru referansı 0 olan istasyonlar bu seçime duyarlı.

Sezon tabloları: [g1_kiyas.md](../cikti/asama4/g1_kiyas.md), [g1_sezon.csv](../cikti/asama4/g1_sezon.csv).

## 2. Lojistik regresyon (ana model)

### Model

Görev tanımındaki girdiler ve üç etkileşim (gün × log yağış, gün × istasyon tipi, gün × ilk yağış). Eklenen ayrıntılar:
- Gün, kübik spline ile giriyor (düğümler 0, 2, 4, 10). Yağış girdileri kuru satırlarda sıfır; model kuru seviyeyi ayrı öğreniyor.
- Önceki ölçümün sonucu ile yaşının çarpımı da var, çünkü eski bir aşım yeni bir aşım kadar bilgi vermez. `belirsiz` tipin (4 istasyon) ayrı gün eğrisi yok.
- L2 cezası yalnızca istasyon katsayılarında. scikit-learn bütün katsayılara aynı cezayı verdiği için model Newton yöntemiyle `ortak.lojistik_kur` içinde kuruldu; eşit ceza verildiğinde sonucu scikit-learn ile aynı (`testler/`).
- Ceza her test sezonu için yalnızca eğitim sezonlarında, 4 parçalı iç doğrulamayla seçildi. 29 sezonun hepsinde 1 çıktı.

### Başarı

Bütün satırlar:

| Yöntem | Brier | Brier skill | Log loss | PR-AUC | ROC-AUC | Duyarlılık (özgüllük 0,918) |
|---|---|---|---|---|---|---|
| 72 saat kuralı | 0,0704 | 0 | 0,265 | 0,125 | 0,596 | 0,274 |
| Kuru referans (önceki yıllar) | 0,0644 | 0,086 | 0,244 | 0,294 | 0,756 | 0,361 |
| Kuru referans (tüm eğitim) | 0,0626 | 0,111 | 0,233 | 0,327 | 0,787 | 0,400 |
| **Lojistik** | **0,0561** | **0,204** | **0,204** | **0,4435** | **0,842** | **0,542** |
| Lojistik, gecikme 2 gün | 0,0565 | 0,198 | 0,206 | 0,436 | 0,8395 | 0,5335 |

Yalnızca yağış sonrası satırlar:

| Yöntem | Brier | Brier skill | Log loss | PR-AUC | ROC-AUC | Duyarlılık (özgüllük 0,592) |
|---|---|---|---|---|---|---|
| 72 saat kuralı | 0,1222 | 0 | 0,405 | 0,2095 | 0,632 | 0,672 |
| Kuru referans (önceki yıllar) | 0,1188 | 0,028 | 0,434 | 0,353 | 0,716 | 0,720 |
| Kuru referans (tüm eğitim) | 0,1173 | 0,040 | 0,416 | 0,379 | 0,742 | 0,752 |
| **Lojistik** | **0,0931** | **0,238** | **0,308** | **0,545** | **0,843** | **0,880** |
| Lojistik, gecikme 2 gün | 0,0937 | 0,233 | 0,310 | 0,539 | 0,841 | 0,878 |

- **Model 29 sezonun hepsinde 72 saat kuralından iyi.** Skill medyanı 0,180.
- **NowCast ölçütünü karşılıyor:** bütün satırlarda duyarlılık kuraldan 0,269, yağış sonrasında 0,208 yüksek.
- **Laboratuvar gecikmesi az etkiliyor:** 2 gün gecikmede skill 0,204'ten 0,198'e iniyor.

**Yalnızca geçmişle eğitim.** Sezon dışarıda düzeninde model, test sezonundan sonraki yılları da görüyor. Gerçek kullanıma daha yakın bir deneme için 2005'ten sonraki her sezonu yalnızca kendinden önceki sezonlarla eğitilen modelle tahmin ettik. Skill 0,174'ten 0,164'e düştü; 22 sezonun 22'sinde yine kuraldan iyi.

### Kalibrasyon

![Kalibrasyon](../sekiller/g14_lojistik_kalibrasyon.png)

Tahminlerin çoğu gerçekleşen orana yakın. Sapma en yüksek kutuda: yağış sonrası ortalama 0,704 dediği satırlarda gerçekleşen oran 0,650. Model çok kirli günlerde riski biraz abartıyor.

### Odds oranları

Odds, aşım olasılığının aşmama olasılığına oranı. Odds oranı 2 ise koşul, odds'u iki katına çıkarıyor. Bu, olasılığın iki katına çıkması demek değil; düşük olasılıklarda ikisi yakındır.

![Odds oranları](../sekiller/g15_lojistik_odds.png)

15 mm yağıştan sonra, aynı istasyonun kuru gününe göre (%95 GA):

| Gün | acik_plaj | dere_drenaj | kapali_koy |
|---|---|---|---|
| 0 | 11,5 (9,8–13,6) | 10,1 (8,6–11,9) | 11,4 (8,6–15,0) |
| 1 | 5,7 (4,9–6,8) | 6,1 (5,2–7,1) | 7,4 (5,4–10,2) |
| 2 | 2,3 (1,9–2,7) | 2,4 (2,1–2,7) | 3,4 (2,7–4,4) |
| 3 | 1,5 (1,3–1,7) | 1,6 (1,5–1,8) | 1,8 (1,5–2,2) |
| 4 | 1,4 (1,2–1,6) | 1,6 (1,4–1,8) | 1,2 (1,0–1,3) |
| 5 | 1,3 (1,1–1,6) | 1,5 (1,3–1,7) | 0,9 (0,8–1,1) |
| 7 | 1,3 (1,1–1,5) | 1,2 (1,1–1,4) | 1,0 (0,8–1,1) |

| Koşul | Odds oranı (%95 GA) |
|---|---|
| Yağış 15 mm yerine 30 mm: 0. gün | 1,83 (1,71–1,97) |
| Yağış 15 mm yerine 30 mm: 3. gün | 1,24 (1,17–1,31) |
| Yağış 15 mm yerine 30 mm: 5. gün | 1,09 (1,04–1,16) |
| Sezonun ilk yağışı / diğer yağış: 1. gün | 2,37 (1,75–3,20) |
| Sezonun ilk yağışı / diğer yağış: 3. gün | 1,20 (0,85–1,69) |
| Sezonun ilk yağışı / diğer yağış: 5. gün | 1,50 (1,22–1,85) |
| Önceki ölçüm aşım / temiz: 1 gün önce | 4,33 (3,88–4,82) |
| Önceki ölçüm aşım / temiz: 7 gün önce | 2,79 (2,55–3,06) |
| Önceki ölçüm aşım / temiz: 30 gün önce | 2,31 (1,91–2,79) |
| dere_drenaj / acik_plaj, kuru gün | 2,31 (1,89–2,82) |
| kapali_koy / acik_plaj, kuru gün | 2,60 (2,06–3,27) |
| Kasım–Mart / Nisan–Ekim, kuru gün | 1,53 (1,44–1,63) |
| 10 yıl sonra / önce | 0,81 (0,76–0,88) |

Sade okuma:
- **Yağmurun etkisi ilk iki günde çok büyük, 3. günde küçük ama bitmiş değil.** 3. günde odds kuru güne göre hâlâ 1,5–1,8 kat.
- **Kapalı koylarda etki ilk günlerde daha güçlü, 5. günde bitiyor.** Dere/drenaj noktalarında 4–6. günlerde 1,35–1,57 düzeyinde sürüyor.
- **Daha çok yağmur daha yüksek risk** demek, ama fark günler geçtikçe kapanıyor.
- **Önceki aşım güçlü bir işaret.** Bir ay önceki aşım bile odds'u iki kattan fazla artırıyor; kirlilik aynı istasyonlarda ve dönemlerde kümeleniyor.
- **Aşım odds'u on yılda yaklaşık %19 düşüyor.** Ölçülen istasyonlar ve ölçüm sıklığı da yıllar içinde değiştiği için bu, suyun temizlendiğinin kanıtı değil.

Odds oranları ilişki gösterir, neden-sonuç göstermez. Güven aralıkları aynı ilçe ve sezondaki ölçümleri birbirine bağımlı sayıyor ve istasyon etkisinin belirsizliğini içeriyor. Bütün günler ve ilçeler: [g2_odds.csv](../cikti/asama4/g2_odds.csv); tam tablolar: [g2_lojistik.md](../cikti/asama4/g2_lojistik.md).
