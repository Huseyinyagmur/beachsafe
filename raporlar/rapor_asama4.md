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

## 3. LightGBM ile karşılaştırma

Girdiler aynı; istasyon, ilçe ve tip kategorik. Ağaç sayısı, eğitim sezonlarının dörtte birinden oluşan iç doğrulamayla seçildi (151–328 ağaç). Diğer ayarlar `ayarlar.py`'de sabit; ayar araması yapılmadı.

| Yöntem | Satırlar | Brier | Brier skill | Log loss | PR-AUC | ROC-AUC | Duyarlılık |
|---|---|---|---|---|---|---|---|
| Lojistik | Bütün | 0,0561 | 0,204 | 0,204 | 0,4435 | 0,842 | 0,542 |
| LightGBM | Bütün | 0,0540 | 0,233 | 0,197 | 0,476 | 0,854 | 0,563 |
| Lojistik | Yağış sonrası | 0,0931 | 0,238 | 0,308 | 0,545 | 0,843 | 0,880 |
| LightGBM | Yağış sonrası | 0,0881 | 0,279 | 0,296 | 0,588 | 0,853 | 0,886 |

Duyarlılık, önceki bölümlerdeki gibi 72 saat kuralının özgüllüğünde (0,918 ve 0,592).

- **LightGBM biraz daha iyi, ama fark küçük.** 29 sezonun 28'inde Brier skoru daha düşük. Yüksek olasılıklarda sapması da daha az.
- **Kalibrasyon düzeltmesi gerekmedi.** İç doğrulamadaki kalibrasyon hatası en fazla 0,008; düzeltme sınırı 0,01 idi. Test tahminlerindeki hata LightGBM'de 0,001, lojistikte 0,003.
- **Laboratuvar gecikmesi 2 gün olunca** LightGBM'in skill'i 0,233'ten 0,227'ye iniyor.

![Kalibrasyon](../sekiller/g16_model_kalibrasyon.png)

![Sezonlar](../sekiller/g18_model_sezon.png)

### Hangi girdi ne kadar önemli?

![SHAP](../sekiller/g17_shap.png)

SHAP, bir girdinin tek bir tahmini log-odds cinsinden ne kadar yukarı veya aşağı ittiğini ölçer. Sıralama, 50.000 satırlık rastgele örnekte ortalama mutlak etkiye göre:

| Girdi | Bütün satırlar | Yağış sonrası |
|---|---|---|
| İstasyon | 0,793 | 0,792 |
| Önceki ölçüm aşım mı | 0,209 | 0,261 |
| Mevsim | 0,204 | 0,241 |
| Yıl | 0,199 | 0,178 |
| Gün | 0,191 | 0,539 |
| İstasyon tipi | 0,116 | 0,127 |
| Yağış miktarı | 0,097 | 0,224 |

İstasyonun kendisi en önemli girdi; yağış sonrasında ikinci sıraya gün geçiyor. `ilk_yagis` ve `olay_sonrasi` bayraklarının etkisi sıfıra yakın, çünkü aynı bilgi önceki kuru gün sayısında ve günün boş olup olmamasında zaten var.

Sağdaki grafik gün–yağış etkileşimini gösteriyor: 10 mm'nin altındaki yağışın etkisi 3. günde bitiyor, 25 mm ve üzerinin etkisi 10. günde bile tamamen sıfırlanmıyor. Lojistik modelin verdiği tablo da aynı yönde.

Görev 4'te lojistik modeli kullandık: farkı küçük, katsayıları okunabiliyor ve bootstrap'ı hızlı.

Tam tablolar: [g3_lightgbm.md](../cikti/asama4/g3_lightgbm.md).

## 4. İstasyon bazında toparlanma süresi

### Hesap

Her istasyon için 0–10. günlerin aşım olasılığı, dört senaryoda. Ortak koşullar: Kasım–Mart, 2025 yılı, önceki ölçüm 7 gün önce ve temiz, olaydan önce 9 kuru gün (ilk yağışta 161; ikisi de kış olaylarının medyanı).

- Fazla risk = P(aşım, gün k) − P(aşım, kuru gün)
- Toparlanma günü = fazla riskin ilk kez 0,02'nin (`DELTA`) altına düştüğü gün
- P(72 saat yeterli) = 200 bootstrap tekrarında toparlanma günü ≤3 çıkanların oranı. Tekrarlarda fırtınalar ve kuru haftalar ilçe bazında bütün olarak çekildi. Hesap 2,8 dakika sürdü.

### Sonuç

| Senaryo | 72 saatten önce | 72 saatte | 72 saatten sonra | Medyan gün | 10 günde dönmedi |
|---|---|---|---|---|---|
| 5 mm | 410 | 239 | 47 | 2 | 0 |
| 15 mm | 205 | 195 | 296 | 3 | 20 |
| 30 mm | 110 | 191 | 395 | 4 | 64 |
| 30 mm, sezonun ilk yağışı | 46 | 152 | 498 | 6 | 108 |

Bu sonuç ne kadar kesin? "Güçlü", tekrarların en az %90'ının aynı sonucu verdiği istasyonlar:

| Senaryo | Güçlü: 72 saat yeterli | Kararsız | Güçlü: 72 saat yetersiz |
|---|---|---|---|
| 5 mm | 578 | 118 | 0 |
| 15 mm | 340 | 142 | 214 |
| 30 mm | 230 | 139 | 327 |
| 30 mm, sezonun ilk yağışı | 113 | 220 | 363 |

![Toparlanma](../sekiller/g19_toparlanma.png)

Medyan toparlanma günü, tipe göre:

| Senaryo | acik_plaj (282) | dere_drenaj (238) | kapali_koy (172) |
|---|---|---|---|
| 5 mm | 2 | 2 | 3 |
| 15 mm | 2 | 4 | 4 |
| 30 mm | 3 | 6 | 4 |
| 30 mm, sezonun ilk yağışı | 3 | 7 | 6 |

![Fazla risk](../sekiller/g20_fazla_risk.png)

### Sonuç DELTA'ya duyarlı

72 saatten sonra toparlanan istasyon sayısı (696 içinde):

| Senaryo | DELTA = 0,01 | DELTA = 0,02 | DELTA = 0,05 |
|---|---|---|---|
| 5 mm | 143 | 47 | 0 |
| 15 mm | 430 | 296 | 93 |
| 30 mm | 550 | 395 | 193 |
| 30 mm, sezonun ilk yağışı | 614 | 498 | 291 |

Yukarıdaki "güçlü" sayıları örneklem belirsizliğini kapsıyor, DELTA seçimini kapsamıyor. Senaryoların sırası her DELTA'da aynı; istasyon sayısı ise DELTA'ya bağlı.

### Model ne söylüyor, ne söylemiyor?

**İstasyonun kendi toparlanma hızı ölçülmüyor.** Model, yağmurun odds üzerindeki etkisini aynı tipteki bütün istasyonlarda ortak sayıyor. İstasyonlar arası fark kuru hava seviyesinden geliyor: açık plajda 30 mm sonrası 3. günde odds yaklaşık 1,8 katına çıkıyor (1,47 × 1,24). Bu artış, kuru olasılığı 0,01 olan yerde yaklaşık 0,008, 0,10 olan yerde yaklaşık 0,07 fazla risk demek. 30 mm senaryosunda kuru olasılığın medyanı "güçlü yeterli" grupta 0,010, "güçlü yetersiz" grupta 0,065. Yani "72 saat yetersiz" listesi büyük ölçüde zaten kirli olan istasyonların listesi.

Gruplar ham ölçümlerde de ayrışıyor. Kışın ≥25 mm yağıştan sonraki oranla istasyonun kendi kuru oranı arasındaki fark:

| Gün | Güçlü: yeterli | Kararsız | Güçlü: yetersiz |
|---|---|---|---|
| 0–1 | 0,250 | 0,403 | 0,544 |
| 2–3 | 0,066 | 0,133 | 0,220 |
| 4–6 | 0,012 | 0,022 | 0,064 |
| 7–10 | 0,008 | 0,036 | 0,053 |

Bu, grupların ortalamasını doğruluyor, tek tek istasyonları değil. Gruplar aynı veriden kurulduğu için bağımsız bir sınama da değil.

Sezon dışarıda tahminler gün ve yağış miktarı bazında gerçekleşen orana yakın. ≥25 mm yağışta 3. gün: tahmin 0,177, gerçekleşen 0,174; 4. gün: 0,126 ve 0,135.

### Koordinatı şüpheli istasyonlar

`koordinat_supheli` = 1 olan 11 istasyonun yağış eşleşmesi de şüpheli; sonuçları daha az güvenilir. 30 mm senaryosunda dördü 72 saatten sonra toparlanıyor: CNBBG, S-1, SMB-1-16 ve SMB-2-1. Kalan yedisi 72 saat içinde. CSV'de ayrı sütunda işaretliler.

Bütün istasyonlar: [g4_toparlanma.csv](../cikti/asama4/g4_toparlanma.csv). İlçe ve tip kırılımları, en kesin 25 istasyon: [g4_toparlanma.md](../cikti/asama4/g4_toparlanma.md).

## Sonuç

### Model 72 saat kuralından daha iyi tahmin yapıyor mu?

**Evet.** Lojistik model ve LightGBM, 29 sezonun hepsinde kuraldan daha düşük Brier skoru verdi. Aynı sayıda yanlış alarmla, yağmurdan sonraki 11 günde kural aşımların %67'sini, lojistik model %88'ini yakalıyor. Yalnızca geçmiş yıllarla eğitilince de 22 sezonun 22'sinde kuraldan iyi.

LightGBM'in en çok yararlandığı iki girdi, kuralın hiç kullanmadığı bilgiler: istasyonun kendisi ve son ölçümün sonucu.

### Toparlanma süresini en çok hangi koşullar uzatıyor?

1. **Yağış miktarı.** Bütün istasyonların medyanı 5 mm'de 2, 15 mm'de 3, 30 mm'de 4 gün.
2. **İstasyonun tipi ve kuru hava seviyesi.** 30 mm sonrası medyan, açık plajda 3, kapalı koyda 4, dere/drenaj noktasında 6 gün.
3. **Sezonun ilk yağışı.** 30 mm'de medyan 4 günden 6 güne çıkıyor. İlk yağışlar az olduğu için bu etkinin aralığı geniş: 3. gündeki odds oranı 1,20 (0,85–1,69).

### Kaç istasyonda 72 saat yetersiz görünüyor, ne kadar kesin?

Yağışa bağlı: 696 istasyonun 5 mm'de 47'sinde, 15 mm'de 296'sında, 30 mm'de 395'inde. 30 mm'de 327 istasyon için sonuç bootstrap tekrarlarının en az %90'ında aynı; 139 istasyon kararsız.

Bu kesinlik iki seçime bağlı. DELTA 0,02 yerine 0,05 alınırsa 30 mm'deki sayı 395'ten 193'e iniyor. Model de yağmurun etkisini aynı tipteki istasyonlarda ortak sayıyor. Bu yüzden sayı, "72 saatte kuru düzeye tam dönmeyen, çoğu zaten kirli istasyonlar" diye okunmalı; tek bir istasyonun ölçülmüş toparlanma süresi diye değil. Aşama 2'deki "tipik istasyon 3. günde döner" bulgusuyla çelişmiyor: o bulgu bütün yağışların ortalaması, bu tablo belirli yağış miktarları için.

### Sınırlar

- Art arda yağışlı dönemler veri setinde yok; sonuçlar yalnızca bağımsız yağışlar için.
- İstasyon tipleri yapay zekâ destekli belirlendi, bağımsız doğrulanmadı.
- Sonuçlar aşım olasılığıdır; bir plaj için güvenli veya güvensiz kararı değildir ve resmî uyarıların yerine geçmez.

## 4b. İstasyona özel toparlanma ve eşik duyarlılığı

Betikler: `26_istasyon_egimi.py`, `27_toparlanma_olcusu.py`, `28_esik_duyarlilik.py`. Çıktılar: `cikti/asama4/g4b_egim.md`, `g4b_ceza.csv`, `g4b_olcu.md`, `g4b_esik.md`.

### 1. İstasyona özel yağış etkisi

**Model.** Aşama 4'teki lojistik modele her istasyon için iki etkileşim ekledim:
- `istasyon_yagis`: istasyon × yağış sonrası.
- `istasyon_gec`: istasyon × yağış sonrası × 4–10. gün.

İkisine de istasyon sabit etkisinden (ceza 1) daha güçlü, ayrı bir L2 cezası verdim. Az verili istasyonların etkisi böylece sıfıra, yani tipinin ortalamasına çekiliyor. Cezayı her dış katta 4 katlı iç çapraz doğrulamayla 300, 100, 30, 10, 3 ve 1,5 arasından seçtim.

**Ceza seçimi.** İç doğrulama 29 katın hepsinde 1,5'i seçti. Bu, ızgaranın alt sınırı; "istasyon cezasından güçlü" koşulu daha aşağı inmeye izin vermiyor. İç doğrulama log loss'u 300'de 0,203553, 3'te 0,201906, 1,5'te 0,201879. Eğri düzleşiyor, yani sınırın altında büyük bir kazanç beklemiyorum.

**Başarı.** Sezon dışarıda doğrulama, Aşama 4 ile aynı 29 sezon:

| Satırlar | Yöntem | Brier | Log loss | Kurala göre kazanç (Brier skill) |
|---|---|---|---|---|
| Bütün satırlar | Lojistik (Aşama 4) | 0,0561 | 0,2043 | 0,204 |
| Bütün satırlar | Lojistik + istasyon × yağış | 0,0553 | 0,2022 | 0,214 |
| Bütün satırlar | LightGBM (Aşama 4) | 0,0540 | 0,1970 | 0,233 |
| Yağış sonrası 0–10. gün | Lojistik (Aşama 4) | 0,0931 | 0,3082 | 0,238 |
| Yağış sonrası 0–10. gün | Lojistik + istasyon × yağış | 0,0899 | 0,3010 | 0,265 |
| Yağış sonrası 4–10. gün | Lojistik (Aşama 4) | 0,0652 | 0,2341 | 0,195 |
| Yağış sonrası 4–10. gün | Lojistik + istasyon × yağış | 0,0651 | 0,2349 | 0,196 |

- Yeni model 29 sezonun 29'unda hem Brier hem log loss'ta eski modelden iyi.
- Fark küçük: sezon başına Brier farkının medyanı −0,00065, aralığı −0,00169 ile −0,00015.
- Kazanç yağış sonrasının ilk günlerinden geliyor. 4–10. günlerde Brier aynı kalıyor, log loss biraz kötüleşiyor.

**Kalibrasyon** (yağış sonrası 0–10. gün):
- En yüksek olasılık kutusunda (0,5–1,0) tahmin ile gerçekleşen arasındaki fark −0,054'ten −0,029'a iniyor.
- En düşük iki kutuda yeni model riski biraz az tahmin ediyor: 0,011'e karşı 0,015, 0,033'e karşı 0,040.

**İstasyona özel etkilerin dağılımı** (seçilen ceza 1,5, log-odds):

| Etki | Std | %5 | Medyan | %95 | Odds'u 1,5 kattan fazla değişen istasyon |
|---|---|---|---|---|---|
| istasyon_yagis | 0,630 | −0,965 | −0,051 | 1,012 | 382 / 696 |
| istasyon_gec | 0,497 | −0,775 | −0,033 | 0,919 | 273 / 696 |

![İstasyona özel etkiler](../sekiller/g21_istasyon_egimi.png)

Ceza etkileri sıfıra çekmiyor. Ceza 300 olsaydı iki etkinin standart sapması 0,029 ve 0,010 olurdu. Çekme amaçlandığı gibi çalışıyor: `istasyon_gec` etkisinin standart sapması az verili istasyonlarda 0,400, çok verili istasyonlarda 0,547.

**Etkiler tekrarlanıyor mu?** Modeli tek ve çift sezonlarla ayrı ayrı kurdum, aynı istasyonun iki tahminini karşılaştırdım:

| Etki | Spearman (iki yarı arası) |
|---|---|
| İstasyon sabit etkisi (kirlilik seviyesi) | 0,862 |
| istasyon_yagis | 0,602 |
| istasyon_gec | 0,300 |

İstasyonun kirlilik seviyesi iki yarıda büyük ölçüde aynı çıkıyor. Yağmura tepkisi kısmen aynı çıkıyor. Toparlanmanın geç kısmı (4–10. gün) ise zayıf tekrarlanıyor. Etkiler sıfıra çekilmediği için "veri istasyon düzeyinde ayrım için yeterli değil" demiyorum. Ama istasyon düzeyinde **geç toparlanma** için veri zayıf.

### 2. Toparlanma ölçüsü kirlilik seviyesinden bağımsız mı?

**Aşama 4'teki sınıflar kirlilik seviyesini izliyor.** 30 mm senaryosunda istasyonları kış kuru hava aşım oranına göre beş eşit gruba ayırdım. Bu oran yalnızca betimsel amaçla kullanıldı:

| Kuru seviye dilimi | Kuru oran aralığı | Güçlü: 72 saat yeterli | Kararsız | Güçlü: 72 saat yetersiz |
|---|---|---|---|---|
| 1. (en temiz) | 0,000–0,012 | 94 | 19 | 4 |
| 2. | 0,012–0,033 | 68 | 35 | 13 |
| 3. | 0,033–0,065 | 25 | 35 | 56 |
| 4. | 0,065–0,128 | 4 | 14 | 98 |
| 5. (en kirli) | 0,128–0,993 | 0 | 0 | 117 |

Toparlanma günü ile kuru seviye arasındaki Spearman korelasyonu 0,802 (582 istasyon). Mutlak fark ölçüsü, kirli istasyonlarda aynı odds artışını daha büyük bir olasılık farkına çeviriyor. Aşama 4'te istasyona özel yağış etkisi de olmadığı için "yetersiz" sınıfı neredeyse kirlilik sıralamasının kendisi.

**İki ölçü**, 30 mm senaryosu (696 istasyon):
- (a) Mutlak: P(k) − P(kuru) < 0,02.
- (b) Göreli: P(k) / P(kuru) ≤ 1,25.

| Model | Ölçü | 72 saatten önce | 72 saatte | 72 saatten sonra | Medyan gün | Kuru seviyeyle Spearman |
|---|---|---|---|---|---|---|
| Aşama 4 | Mutlak | 110 | 191 | 395 | 4 | 0,802 |
| Aşama 4 | Göreli | 4 | 3 | 689 | 7 | −0,498 |
| İstasyon × yağış | Mutlak | 188 | 197 | 311 | 3 | 0,491 |
| İstasyon × yağış | Göreli | 51 | 162 | 483 | 4,5 | −0,079 |

![Ölçü ve kuru seviye](../sekiller/g22_olcu_kuru_seviye.png)

**Okuma.**
- Aşama 4 modelinde iki ölçünün de kirlilik seviyesine bağlı olduğu görülüyor, ama ters yönde. Bu model yağmurun etkisini aynı tipteki istasyonlarda ortak sayıyor. Göreli ölçü bu yüzden tipe göre neredeyse sabit kalıyor; kalan farkı yüksek olasılıkta oranın sıkışması yaratıyor. O modelle göreli ölçünün istasyon hakkında söylediği bir şey yok.
- Yeni modelde göreli ölçü kirlilik seviyesinden bağımsız (Spearman −0,079). Mutlak ölçü hâlâ kirlilikle ilişkili (0,491).
- İki ölçü aynı istasyonları seçmiyor. Yeni modelde mutlak ölçüyle "72 saatten önce" çıkan 188 istasyonun 74'ü göreli ölçüyle "72 saatten sonra" çıkıyor.
- Yeni modelde bootstrap çalıştırmadım. Bu yüzden bu sınıflar için "güçlü/kararsız" ayrımı yok.

### 3. Eşik duyarlılığı

Yeni modelle, tip ve yağış senaryosuna göre medyan toparlanma günü. 11, "10 günde dönmedi" demek.

| Tip | Senaryo | Fark < 0,01 | Fark < 0,02 | Fark < 0,05 | Oran ≤ 1,1 | Oran ≤ 1,25 | Oran ≤ 1,5 | 6 eşikten kaçında 72 saatten sonra |
|---|---|---|---|---|---|---|---|---|
| acik_plaj (282) | 5 mm | 2 | 2 | 0 | 3 | 2 | 2 | 0 |
| acik_plaj | 15 mm | 3 | 2 | 2 | 4 | 4 | 3 | 2 |
| acik_plaj | 30 mm | 3 | 3 | 2 | 11 | 5 | 4 | 3 |
| acik_plaj | 30 mm, ilk yağış | 4,5 | 3 | 2 | 11 | 9 | 7 | 4 |
| dere_drenaj (238) | 5 mm | 2 | 2 | 2 | 3 | 2 | 2 | 0 |
| dere_drenaj | 15 mm | 3 | 3 | 2 | 5 | 4 | 3 | 2 |
| dere_drenaj | 30 mm | 4 | 3 | 3 | 7 | 5 | 4 | 4 |
| dere_drenaj | 30 mm, ilk yağış | 7,5 | 6 | 3 | 11 | 8 | 6,5 | 5 |
| kapali_koy (172) | 5 mm | 3 | 3 | 2 | 3 | 3 | 3 | 0 |
| kapali_koy | 15 mm | 4 | 4 | 3 | 4 | 4 | 3,5 | 5 |
| kapali_koy | 30 mm | 4 | 4 | 3 | 5 | 4 | 4 | 5 |
| kapali_koy | 30 mm, ilk yağış | 6 | 5 | 4 | 11 | 6 | 5 | 6 |

![Eşik duyarlılığı](../sekiller/g23_esik_duyarlilik.png)

**Grup sonuçları eşiğe ne kadar dayanıklı?**
- **Dayanıklı:**
  - 5 mm'de üç tipte de medyan altı eşiğin hiçbirinde 3. günü geçmiyor; 72 saat bu grupta her ölçüye göre yetiyor.
  - Kapalı koylarda 15 ve 30 mm'de altı eşiğin beşi, sezonun ilk 30 mm yağışında altısı da 72 saati aşıyor.
  - Bütün eşiklerde senaryo sırası aynı yönde: daha çok yağış ve sezonun ilk yağışı süreyi uzatıyor.
- **Eşiğe bağlı:**
  - Açık plaj ve dere/drenaj için 15 ve 30 mm. Mutlak ölçüde medyan 2–4 gün, göreli ölçüde 3–11 gün.
  - Oran ≤ 1,1 çok katı: birçok grup 10 günde bu düzeye inmiyor.
- **Sıralamalar:**
  - Mutlak eşikler arasında grup sıralaması büyük ölçüde korunuyor: ana eşikle Spearman 0,833–0,857.
  - Göreli eşiklerle ana eşik arasında 0,610–0,729.
- **Model seçimi grup sonucunu da etkiliyor.** 30 mm'de dere/drenaj medyanı Aşama 4 modelinde 6 gün, yeni modelde 3 gün. Aynı eşikte (fark < 0,02) yalnızca istasyona özel yağış etkisi eklendi.

### 4b sonucu

**İstasyona özel etki modeli iyileştiriyor mu?**
Biraz. Yağış sonrası Brier 0,0931'den 0,0899'a iniyor ve yeni model 29 sezonun hepsinde eski modelden iyi. LightGBM'e (0,0881) yetişmiyor. İyileşme yağmurdan hemen sonraki günlerde; 4–10. günlerde, yani 72 saat kuralının tartışıldığı dönemde, iyileşme yok. Etkiler sıfıra çekilmedi. Ama geç toparlanma etkisi farklı sezon yarılarında zayıf tekrarlanıyor (Spearman 0,30).

**Rapor ana sonucu grup düzeyinde mi, istasyon düzeyinde mi vermeli?**
Önerim: **ana sonuç grup düzeyinde (tip × yağış) verilsin.** Gerekçeler:
1. İstasyon düzeyinde "72 saat yetersiz" listesi seçilen ölçüye çok bağlı. Mutlak ölçü kirli istasyonları, göreli ölçü başka istasyonları seçiyor. Aynı ölçüde bile model değişince sayı 395'ten 311'e iniyor.
2. Tek bir istasyonun 4. günden sonraki toparlanması, verinin bir yarısından öbür yarısına zayıf tekrarlanıyor.
3. Grup düzeyinde net sonuçlar var: 5 mm'de 72 saat her ölçüye göre yetiyor, kapalı koylarda 15 mm ve üstünde neredeyse her ölçüye göre yetmiyor. Yağış ve sezonun ilk yağışı her eşikte süreyi uzatıyor.

İstasyon düzeyindeki sonuç ek tablo olarak kalabilir. Bu tablo istasyonun kirlilik seviyesini (kuru aşım olasılığı) ve yağıştan sonraki ilk günlerdeki fazla riski verir. "Bu istasyon X günde toparlanır" diye okunmamalı.

Açık ve kararsız kalan grupların (açık plaj ve dere/drenaj, 15–30 mm) sonucu, hangi toparlanma ölçüsünün seçildiğine bağlı. Bu, istatistiksel değil yorumsal bir seçim: mutlak ölçü "fazladan kaç aşım", göreli ölçü "kuru günlere göre kaç kat" sorusunu yanıtlıyor. Raporda ikisi birlikte verilmeli.

## 4c. Grup sonuçlarının ham veriyle doğrulanması ve son karar

Betikler: `29_ham_grup_dogrulama.py`, `30_ana_sonuc.py`, `31_istasyon_kirlilik.py`. Çıktılar: `cikti/asama4/g4c_dogrulama.md`, `g4c_ham_fark.csv`, `g4c_yakinlik.csv`, `g4c_ana_sonuc.md`, `g4c_istasyon.md`, `g4c_istasyon.csv`.

### 1. Ölçü kararı

**Ana ölçü mutlak fark: P(gün k) − P(kuru) < 0,02.** Gerekçe kullanıcı kararıdır ve `ayarlar.py`'de de yazılı:
- Halk sağlığı kararı mutlak riske dayanır. EPA 2012 ölçütleri, 1000 yüzücü başına hastalık sayısıyla tanımlanır.
- Göreli ölçü, temiz plajlarda pratikte önemsiz farkları "toparlanmamış" sayar.

Göreli ölçü (oran ≤ 1,25) yalnızca duyarlılık analizi olarak kalıyor. 4b'deki "ikisini birlikte ver" önerisinin yerini bu karar alıyor.

### 2. Ham veriyle grup doğrulaması

**Hesap.**
- Yalnızca Kasım–Mart satırları kullanıldı (185.334 satır, 80.757'si yağış sonrası); senaryolar da kış için kurulmuştu.
- Gruplar: tip × olay toplam yağışı (2,5–10 / 10–25 / ≥25 mm) × sezonun ilk yağışı mı.
- **Kuru seviye (ana yöntem):** her ölçümden kendi istasyonunun kış kuru hava aşım oranı çıkarıldı. Bu, Aşama 2'deki istasyon içi karşılaştırmayla tutarlı. Yağış sonrası ölçümler kirli istasyonlarda yoğunlaşırsa, tipin ortak kuru oranı fazla riski şişirir; istasyon içi fark bu yanlılığı önler (kullanıcı kararı, `ayarlar.py`'de `KURU_YONTEMI`).
- Kış kuru günü 30'dan az olan istasyon bu yönteme girmiyor. Açık plajda 279 istasyonun 236'sı, dere/drenajda 238'in 197'si, kapalı koyda 172'nin 130'u kullanılıyor.
- **Duyarlılık:** tipin bütün kış kuru günlerinden hesaplanan ortak oran.
- **Ham fazla risk:** gün k'daki aşım oranı eksi kuru seviye. Model kullanılmadı.
- **Model fazla riski:** aynı satırlarda sezon dışarıda tahminlerin ortalaması eksi aynı kuru seviye (tahminlerle hesaplanmış).
- Güven aralığı: tip içinde istasyonlar yeniden örneklendi (1000 tekrar). İki kuru yöntemi aynı tekrarları kullanıyor. Modellerin aralığı yalnızca istasyon örneklemini kapsıyor, modelin yeniden kurulmasını kapsamıyor.

**Sınanabilir gruplar.** 18 grubun 15'inde 0–10. günlerin her birinde en az 10 istasyonun ölçümü var. Üç grupta bu koşul tutmuyor; ham değer birkaç ölçüme dayandığı için modeller bu gruplarda ham veriyle sınanmadı:

| Grup | Eksik nokta |
|---|---|
| Dere/drenaj, ≥25 mm, ilk yağış | En az istasyonlu günde 4 istasyon |
| Kapalı koy, 10–25 mm, ilk yağış | 7. günde hiç ölçüm yok |
| Kapalı koy, ≥25 mm, ilk yağış | En az istasyonlu günde 2 istasyon |

**Olay büyüklüğü.** Üç tip birlikte:

| Sınıf | Medyan olay | 30 mm senaryosuyla ilişkisi |
|---|---|---|
| 2,5–10 mm | 5,1 mm | 5 mm senaryosuna yakın |
| 10–25 mm | 15,2 mm | 15 mm senaryosuna yakın |
| ≥25 mm | 46,7 mm | 30 mm senaryosundan büyük |
| ≥25 mm, sezonun ilk yağışı | 38,6 mm | 30 mm senaryosundan büyük |

**Hangi model ham veriye daha yakın?** Neredeyse aynı uzaklıktalar. Sınanabilir 15 grup üzerinden, ana kuru yöntemiyle:

| Model | Ham fazla riske ortalama uzaklık, 0–10. gün | 4–10. gün | Ham %95 aralığına düşen gün | Daha yakın olduğu grup |
|---|---|---|---|---|
| Aşama 4 | 0,0152 | 0,0142 | 131 / 165 | 8 |
| İstasyon × yağış (4b) | 0,0156 | 0,0146 | 127 / 165 | 7 |

Tipin ortak kuru oranıyla da sonuç aynı yönde: 0,0151'e karşı 0,0158. Aşama 4 modeli çok az farkla daha yakın; ham veri iki model arasında grup düzeyinde ayrım yapamıyor.

![Ham fazla risk ve modeller](../sekiller/g24_ham_model.png)

**Dere/drenaj, ≥25 mm: 6 gün mü, 3 gün mü?** Ham veri ikisini de desteklemiyor; grup ortalamasında fazla risk 10 gün içinde 0,02'nin altına inmiyor.

| Gün | Ham fazla risk [%95] | Aşama 4 | İstasyon × yağış |
|---|---|---|---|
| 3 | 0,121 [0,085–0,158] | 0,129 | 0,133 |
| 4 | 0,118 [0,085–0,155] | 0,086 | 0,091 |
| 7 | 0,062 [0,027–0,097] | 0,049 | 0,052 |
| 10 | 0,083 [0,039–0,132] | 0,071 | 0,076 |

Ham toparlanma günü "dönmedi" [8–dönmedi]. İki model de aynı satırlarda aynı sonucu veriyor.

4b'deki 6 ve 3 gün, istasyonlar üzerinden alınan medyandı (Aşama 4 modeli 6, 4b modeli 3). Grup ortalaması iki modelde aynı olduğuna göre, fark istasyonların dağılımından geliyor. Yorumum şu: 4b modeli istasyonları birbirinden ayırıyor; bu, ortalamayı değiştirmeden medyan istasyonu öne çekiyor. Bu açıklamayı ayrıca sınamadım. İstasyon dağılımı ham veriyle doğrulanamıyor (4b'de geç toparlanma için Spearman 0,30). Bu yüzden istasyon medyanı ana sonuç olamaz.

**Ham veri ile modeller nerede ayrılıyor?** Aynı satırlarda bazı gruplarda modeller toparlanmayı ham veriden geç buluyor:
- açık plaj 10–25 mm: ham veri 3 gün, iki model 4 gün;
- kapalı koy ≥25 mm: ham veri 4 gün, iki model 6 gün.

**Bu gruplarda ham veriyi esas aldım.**

### 3. Ana sonuç tablosu

Hücre: grup eğrisinin toparlanma günü [%95 istasyon bootstrap aralığı] ve 72 saat sınıfı. Kaynak ham veri; kuru seviye her ölçümün kendi istasyonunun kış kuru oranı. * işaretli hücrelerde grup ham veriyle sınanamadı; değer ham veriye en yakın modelin (Aşama 4) aynı satırlardaki tahmini. Ham veri bu değeri doğrulayamadığı için hücre "belirsiz" sayıldı.

| Tip | 2,5–10 mm (medyan ~5 mm) | 10–25 mm (medyan ~15 mm) | Büyük yağış (≥25 mm, medyan ~47 mm) | Büyük yağış, sezonun ilk yağışı (≥25 mm, medyan ~39 mm) |
|---|---|---|---|---|
| Açık plaj | 3 [2–3], **yetiyor** | 3 [3–3], **yetiyor** | 6 [4–dönmedi], **yetmiyor** | 4 [2–9], belirsiz |
| Dere/drenaj | 7 [3–7], belirsiz | 7 [3–8], belirsiz | dönmedi [8–dönmedi], **yetmiyor** | dönmedi [8–dönmedi]*, belirsiz |
| Kapalı koy | 4 [3–4], belirsiz | 4 [3–6], belirsiz | 4 [4–5], **yetmiyor** | dönmedi [6–dönmedi]*, belirsiz |

*Tablo yalnızca kış (Kasım–Mart) yağışlarını kapsıyor; yaz yağışları için sonuç yok.*

**Sınıf kuralı (ana kural).**
- **"Yetiyor":** fark < 0,01, < 0,02 ve < 0,05 eşiklerinin üçünde de toparlanma günü en çok 3. Ayrıca ana eşikte bootstrap tekrarlarının en az %90'ı da aynı sonucu veriyor.
- **"Yetmiyor":** aynı iki koşul, 3. günden sonra yönünde.
- **"Belirsiz":** diğer hücreler. Bu hücrelerde sonuç eşiğe ya da istasyon örneklemine göre değişiyor.

Göreli ölçü sınıfı değiştirmiyor; ayrıntı tablosunda ayrı sütunda (`g4c_ana_sonuc.md`).

**Belirsiz hücrelerin nedeni.**

| Hücre | Neden |
|---|---|
| Dere/drenaj, 2,5–10 mm | 0,01 ve 0,02 eşiklerinde 7 gün; ana eşikte tekrarların %94,8'i 3. günü aşıyor. 0,05 eşiğinde ise 3 gün. 3. gün fazla risk 0,041 [0,016–0,068]. |
| Dere/drenaj, 10–25 mm | Eşiğe göre 7, 7 ve 3 gün. |
| Kapalı koy, 2,5–10 mm | Eşiğe göre 4, 4 ve 3 gün; ana eşikte tekrarların %59,8'i 3. günü aşıyor. |
| Kapalı koy, 10–25 mm | Eşiğe göre 6, 4 ve 3 gün. |
| Açık plaj, büyük yağış, ilk yağış | Üç eşikte de 4 gün, ama ana eşikte tekrarların yalnızca %69'u 3. günü aşıyor; aralık 2–9 gün. |
| * işaretli iki hücre | Ham veri yetersiz. |

**Kural neden değişti?** İlk denediğim kural daha katıydı: bootstrap tekrarlarının en az %90'ının aynı sonucu vermesini üç eşiğin her birinde istiyordu. Aşama 4'teki "güçlü" tanımı ise bootstrap kesinliğini yalnızca ana eşikte (DELTA = 0,02) arıyor; DELTA'ya duyarlılık orada nokta tahminleriyle ayrıca gösterilmişti. Katı kural aynı belirsizliği iki kez sayıyor. Örneğin açık plaj 2,5–10 mm'de üç eşikte de nokta tahmini 3 gün ya da daha az, ana eşikte hiçbir tekrar 3. günü aşmıyor; yine de 0,01 eşiğinde tekrarların %11'i aştığı için katı kural bu hücreye "belirsiz" diyor. Ana kural, Aşama 4 ile aynı biçimde çalışıyor: eşik belirsizliğini nokta tahminleriyle, örneklem belirsizliğini ana eşikteki bootstrap ile sınıyor.

İki kuralın sonucu (ana kural / katı kural):

| Tip | 2,5–10 mm | 10–25 mm | Büyük yağış | Büyük yağış, ilk yağış |
|---|---|---|---|---|
| Açık plaj | yetiyor / belirsiz | yetiyor / belirsiz | yetmiyor / belirsiz | belirsiz / belirsiz |
| Dere/drenaj | belirsiz / belirsiz | belirsiz / belirsiz | yetmiyor / yetmiyor | belirsiz / belirsiz |
| Kapalı koy | belirsiz / belirsiz | belirsiz / belirsiz | yetmiyor / yetmiyor | belirsiz / belirsiz |

Katı kural yalnızca açık plajdaki üç hücreyi değiştiriyor: üçü de "belirsiz"e geçiyor. "Yetmiyor" diyen iki hücre (dere/drenaj ve kapalı koy, büyük yağış) iki kuralda da aynı.

**Duyarlılık: tipin ortak kuru oranı.** Bu yöntemle 12 hücrenin 8'inde gün ya da aralık değişiyor, yalnızca birinin sınıfı değişiyor:

| Hücre | İstasyonun kendi kuru oranı (ana) | Tipin ortak kuru oranı |
|---|---|---|
| Açık plaj, 2,5–10 mm | 3 [2–3], yetiyor | 2 [2–3], yetiyor |
| Açık plaj, büyük yağış | 6 [4–dönmedi], yetmiyor | 6 [6–dönmedi], yetmiyor |
| **Dere/drenaj, 2,5–10 mm** | **7 [3–7], belirsiz** | **4 [4–8], yetmiyor** |
| Dere/drenaj, büyük yağış | dönmedi [8–dönmedi], yetmiyor | dönmedi [7–dönmedi], yetmiyor |
| Dere/drenaj, büyük yağış, ilk yağış* | dönmedi [8–dönmedi], belirsiz | 7 [5–7], belirsiz |
| Kapalı koy, 2,5–10 mm | 4 [3–4], belirsiz | 3 [3–4], belirsiz |
| Kapalı koy, büyük yağış | 4 [4–5], yetmiyor | 5 [4–5], yetmiyor |
| Kapalı koy, büyük yağış, ilk yağış* | dönmedi [6–dönmedi], belirsiz | dönmedi [4–dönmedi], belirsiz |

Sınıfı değişen hücre dere/drenaj 2,5–10 mm. Bu hücrede 3. gündeki fazla risk, tipin ortak oranıyla 0,076, istasyonun kendi oranıyla 0,041. Tipin ortak oranı küçük yağıştan sonraki fazlalığı büyütüyor: yağıştan sonra ölçülen dere noktaları ortalamadan daha kirli. İstasyonun kendi oranıyla fazla risk daha küçük ama daha uzun sürüyor (4–6. günlerde 0,021–0,023). Bu değerler 0,02'ye çok yakın, bu yüzden hücre eşiğe göre değişiyor.

**4. bölümle fark.** 4. bölümdeki senaryo tabloları model tabanlı ve istasyon medyanı üzerinden. Bu tablo ise ölçülmüş satırlarda grup ortalamasını veriyor. Ana sonuç olarak bu tablo kullanılmalı.

### 4. İstasyon düzeyi

İstasyon tablosu ek olarak `cikti/asama4/g4c_istasyon.csv` dosyasında. Bu tablo istasyon için yalnızca tipini ve kirlilik seviyesini veriyor. Kirlilik seviyesi, kış kuru hava aşım oranına göre: düşük < %2, orta %2–7, yüksek > %7. Kış kuru günü 30'dan az olan istasyon "veri yetersiz" sayıldı.

Oran, 2. bölümdeki ana yöntemle aynı: istasyonun kendi kış kuru oranı, yani model verisinde yağış penceresi dışındaki kuru günlerin aşım oranı (`ortak.istasyon_kuru_oranlari`). Bütün yılları kullanıyor, betimsel; hiçbir modele girmiyor. Aşama 6'da tanımı bu yöntemle birleştirdim (aşağıda).

| Tip | Düşük | Orta | Yüksek | Veri yetersiz | Toplam | Kuru oran medyanı |
|---|---|---|---|---|---|---|
| Açık plaj | 108 | 84 | 44 | 46 | 282 | 0,023 |
| Dere/drenaj | 40 | 74 | 83 | 41 | 238 | 0,058 |
| Kapalı koy | 15 | 32 | 83 | 42 | 172 | 0,085 |
| Belirsiz | 2 | 1 | 0 | 1 | 4 | 0,000 |
| Toplam | 165 | 191 | 210 | 130 | 696 | |

**Aşama 6 düzeltmesi: tek kuru oran tanımı.** Bu tablonun ilk sürümü oranı `04_olay_referans.py`'nin `kuru_referans` tablosundan alıyordu. O tablo olay sonrası 7–10. günlerde kuru sayılan günleri de içeriyor; ana yöntem ise yalnızca yağış penceresi dışındaki kuru günleri kullanıyor. İki tanımın da oranı olan 566 istasyonda:
- 45 istasyonun seviyesi değişti.
- Oran farkının medyanı 0,0000; 257 istasyonda yeni oran daha düşük.
- Yeni tanımda kuru gün medyanı 141, eski tanımda 170. Bu yüzden "veri yetersiz" 114'ten 130'a çıktı.

Eski sayılar 170 düşük, 188 orta, 224 yüksek, 114 veri yetersizdi. Karşılaştırma tablosu `g4c_istasyon.md` dosyasında. `kuru_referans` tablosu Aşama 2'deki gün eğrilerinde (05), kontrol listesinin önceliğinde (10) ve 4b'deki ölçü karşılaştırmasında (27) kullanılmaya devam ediyor; bu betimsel sonuçları değiştirmedim.

Aşama 4'teki istasyon bazında toparlanma tablosu (`g4_toparlanma.csv`) ek olarak duruyor. Ondan "istasyon X günde toparlanır" diye sonuç çıkarılmamalı.

**Sınırlılık.** İstasyona özel geç toparlanma etkisi (4–10. gün), tek ve çift sezonlarla ayrı kurulan modellerde zayıf tekrarlanıyor (Spearman 0,30). İstasyonun kirlilik seviyesi ise iyi tekrarlanıyor (0,86). Veri, bir istasyonun ne kadar kirli olduğunu söyleyebiliyor; yağmurdan sonra ne kadar sürede toparlandığını istasyon başına güvenilir biçimde söyleyemiyor.

## Projenin ana bulguları

1. **Model, tek tip 72 saat kuralından daha iyi tahmin ediyor.** Lojistik model ve LightGBM 29 sezonun hepsinde kuraldan düşük hata verdi. Aynı yanlış alarm oranında, yağmurdan sonraki aşımların kural %67'sini, lojistik model %88'ini yakalıyor.
2. **Açık plajlarda küçük ve orta yağmurdan sonra 72 saat yetiyor.** 2,5–25 mm yağıştan sonra açık plajlarda aşım olasılığı 3. günde kuru hava düzeyine iniyor. Bu sonuç iki kuru seviye yönteminde ve üç eşikte de aynı.
3. **Büyük yağmurdan sonra üç tipte de 72 saat yetmiyor.** ≥25 mm yağıştan sonra (medyan olay ~47 mm), açık plajda fazla risk 6. günde, kapalı koyda 4. günde kuru düzeye iniyor. Dere ve drenaj ağızlarında 10 gün içinde inmiyor.
4. **Dere ve drenaj ağızları en yavaş toparlanan tip.** Küçük yağmurdan (2,5–10 mm) sonra bile, ana eşikte (0,02) fazla risk ancak 7. günde kuru düzeye iniyor; 3. günde fazlalık hâlâ 0,041 [0,016–0,068]. Eşik 0,05 alınırsa 3. günde iniyor; bu yüzden hücre "belirsiz". Kapalı koylarda küçük ve orta yağmurdaki sonuç da seçilen eşiğe bağlı.
5. **Sonuçlar grup düzeyinde güvenilir, istasyon düzeyinde değil.** Ham ölçümler ve iki model tip × yağış düzeyinde uyuşuyor. Bir istasyonun kendi toparlanma süresi ise veride zayıf tekrarlanıyor. Bu yüzden istasyon için yalnızca tipi ve kirlilik seviyesi veriliyor: 165 istasyon düşük, 191 orta, 210 yüksek kirlilikte; 130 istasyonun verisi yetersiz (Aşama 6 tanımıyla).
6. **Sınırlar.**
   - Sonuçlar yalnızca kış (Kasım–Mart) yağışları için.
   - Sezonun ilk yağışı için veri az; bu sütunun üç hücresi de belirsiz.
   - Art arda yağışlı dönemler incelenmedi.
   - İstasyon tipleri yapay zekâ desteğiyle belirlendi ve bağımsız olarak doğrulanmadı.
   - Sonuçlar aşım olasılığıdır; bir plaj için güvenli veya güvensiz kararı değildir ve resmî uyarıların yerine geçmez.
