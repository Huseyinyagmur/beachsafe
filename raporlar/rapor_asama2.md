# BeachSafe – Aşama 2: Veri temizleme ve "72 saat kuralı" ön analizi

Tarih: 2026-12-07. Bu aşamada model kurulmadı; yalnızca temizlik ve betimsel analiz yapıldı.
Rapordaki her sayı `betikler\` altındaki betiklerin çıktısıdır. Çalıştırma sırası:

| Betik | Ne yapar | Çıktı |
|---|---|---|
| [01_ent_ham_parquet.py](../betikler/01_ent_ham_parquet.py) | Ham CSV'den Enterococcus satırlarını metin olarak çıkarır (CSV değişmez) | `veri/ent_ham.parquet` |
| [02_temizle.py](../betikler/02_temizle.py) | Temizlik, sansür tipi, aşım, log10 | `veri/ent_temiz.parquet`, `veri/ent_gun.parquet`, `veri/temizlik_log.csv` |
| [03_yagis_eslestir.py](../betikler/03_yagis_eslestir.py) | NOAA GHCN eşleştirme ızgarası ve birleşik yağış serisi | `veri/yagis_*.parquet`, `veri/yagis_grid*.csv` |
| [04_olay_referans.py](../betikler/04_olay_referans.py) | Yağış olayları, 7 günlük kuruluk, kuru hava referansı | `veri/olaylar.parquet`, `veri/olay_olcum.parquet`, `veri/gun_yagis.parquet`, `veri/kuru_referans.parquet` |
| [05_betimsel.py](../betikler/05_betimsel.py) | Görev 3 haritası, Görev 4–6 tabloları ve şekilleri | `cikti/asama2/g4*.md, g5.md, g6.md`, `sekiller/g3–g6*.png` |
| [06_iyilesme.py](../betikler/06_iyilesme.py) | Görev 7: iyileşme günü ve bootstrap | `veri/iyilesme.parquet`, `cikti/asama2/g7.md`, `sekiller/g7_iyilesme_gunu.png` |

`python betikler\03_yagis_eslestir.py --aday 25 --grid_cikti yagis_grid_aday25.csv --secim C --km 20 --kapsam 0.7` komutu, rapordaki eşleşme ayarını üretir. `06_iyilesme.py 500` komutu 500 bootstrap tekrarı kullanır.

**Güncelleme (2026-12-13).** Ara tabloların satır sırası sabitlendi, çünkü sıra değişince bootstrap aynı tohumla farklı satırları çekiyordu. Artık 02–06 her çalıştırmada birebir aynı çıktıyı veriyor. Yalnızca Bölüm 7'deki "GA'ya göre" sınıflar değişti: önce 123 → 122, 72 saatte 2 → 1, karar verilemez 340 → 342, kesin sınıflı istasyon 134 → 132. Nokta tahminleri, Bölüm 1–6 ve şekiller aynı kaldı.

---

## 1. Veri sözlüğü

Kaynak: `kaynaklar/sozluk/beach-watch-data-dictionary.pdf` (3 sayfa). Sözlük kısa. Alanların çoğunda yalnızca tek satırlık bir tanım var. Sözlükte olmayan bilgiyi verinin kendi açıklama sütunlarından (`QualifierDescription`, `SampleType`) aldım ve bunu her seferinde belirttim.

### 1.1 Qualifier kodları

| Kod | Sözlükteki anlamı | Verideki `QualifierDescription` | Ent satırı | Bu çalışmadaki işlem |
|---|---|---|---|---|
| `=` | (listede var, açıklaması yok) | Equal to | 389.980 | ölçülen değer, sansür yok |
| `<` | (listede var) | Less than | 329.831 | alt sansürlü |
| `>` | (listede var) | Greater than | 4.970 | üst sansürlü |
| `>=` | (listede var) | Greater than or equal to | 5.475 | üst sansürlü |
| `E` | estimated | Estimated | 21.005 | ölçülen değer gibi alındı |
| `ND` | non detected | Not detected | 92 | alt sansürlü |
| `<=` | **sözlükte bulunamadı** | Less than or equal to | 278 | alt sansürlü |
| `NA` | **sözlükte bulunamadı** | Not analyzed | 400 | çıkarıldı |
| `NS` | **sözlükte bulunamadı** | Not Sampled | 245 | çıkarıldı |
| `P` | **sözlükte bulunamadı** | Present | 54 | çıkarıldı (nicel değil) |
| `C` | **sözlükte bulunamadı** | Colony | 6 | çıkarıldı |
| `CG` | **sözlükte bulunamadı** | Confluent Growth | 1 | çıkarıldı |

### 1.2 Takip (resample) örneğini ayıran alan

- **Sözlükte bulunamadı.** `SampleType` alanı yalnızca "Type of the sample" diye tanımlı ve geçerli değer listesi yok.
- Verideki `SampleType` değerleri (Ent): Results 752.065, Duplicate 241, Grab 22, QC Check 6, AB411 3. Bunların hiçbiri takip örneğini göstermiyor.
- Tek iz serbest metin alanı `Results Comments`. "resample / retake / re-test / follow up" kalıplarına uyan satır sayısı temiz tabloda 667. Bu, sistematik bir işaret olarak kullanılamayacak kadar az ve dağınık (bkz. Görev 6).

### 1.3 Analiz yöntemi ve birim alanları

- `AnalysisMethodId` / `AnalysisMethod`: sözlükte yalnızca "Analysis method" olarak tanımlı; yöntem listesi **bulunamadı**.
- `Unit`: sözlükteki geçerli değerler CFU/100ml ve MPN/100ml.
- `RL` (raporlama sınırı), `MDL` (yöntem tespit sınırı), `Dilution`: tanımlı, ama değer listeleri yok.
- **Veride sözlükte olmayan bir birim var:** `Copies/100ml` (15.171 satır, ddPCR yöntemleri). Ayrıntılar Görev 2'de.

### 1.4 Uyarı türleri

- `AdvisoryType`: **Close** = plaj kapalı, **Posting** = uyarı levhası asıldı, **Rain** = yağmur uyarısı yürürlükte.
- İlgili alanlar: `AdvisoryCause`, `Source` (ör. yağmur, kanalizasyon hattı), `DateofAdvisory`, `DateOpened` ve hesaplanan `DURATION CALCULATED` (uyarı süresi, gün).
- 72 saatlik yağmur uyarısının süresi veya kuralı: **sözlükte bulunamadı.**
- Uyarı tablosu bu aşamada indirilmedi (bkz. Sorunlar listesi).

---

## 2. Temiz Enterococcus tablosu

Adım adım kalan satır sayısı ([veri/temizlik_log.csv](../veri/temizlik_log.csv)):

| Adım | Kalan |
|---|---|
| Enterococcus satırı | 752.337 |
| ddPCR (Copies/100ml) çıkarıldı | 737.166 |
| Boş, 1998 öncesi veya gelecek tarih çıkarıldı | 732.983 |
| NA, NS, P, C, CG çıkarıldı | 732.277 |
| Negatif sonuç (−99, −999,99, −88, −13, −1 = kayıp veri kodu) çıkarıldı | 732.222 |
| `SampleType` = Duplicate / QC Check çıkarıldı | 731.975 |
| Birebir aynı kayıtlar teke indirildi | **731.830** (`ent_temiz.parquet`) |
| İstasyon-gün tablosu | **721.723** (`ent_gun.parquet`) |

Tarih düzeltmesi: Bu temizlikte ham `SampleDate` metni katı biçimde (`%m/%d/%Y`) okunuyor. Bu biçimde boş veya okunamayan tarih **10** satır (fizibilitede 1). Fark, fizibilitedeki pandas'ın daha esnek tarih okumasından kaynaklanıyor olabilir; bunu doğrulamadım.

Temiz tablonun kapsamı: 1998-01-05 ile 2026-03-05 arası, 924 istasyon, 335 plaj.

**Tekrarlanan kayıtlar.** Ölçümler istasyon, tarih ve saate göre gruplandı (ddPCR hariç):
- 2.906 grupta birden fazla sonuç vardı. Bunların 2.772'sinde değerler birbirinden farklı (ör. istasyon 716, 2004-04-05: Enterolert ile `=5` ve `<10`). 662 grupta yöntem de farklı.
- Saat bilgisi güvenilir değil: temiz tablodaki satırların 328.685'inde (%45) saat `00:00:00`. `StartTimeInd` her satırda 0.

Yaptıklarım:
1. Birebir aynı kayıtları (istasyon, tarih, saat, qualifier, sonuç, yöntem, birim) teke indirdim: 145 satır.
2. `Duplicate` ve `QC Check` örnek tiplerini çıkardım: 247 satır.
3. Değerleri farklı olan aynı gün sonuçlarını sildim ama ölçüm düzeyinde tuttum (`ayni_gun_n` sütunu). Analizler **istasyon-gün** düzeyinde yapıldı: o günün `asim` değeri, günün aşım oranı (0–1), `log10_ort` ise günün log ortalaması. Birden fazla sonucu olan istasyon-gün sayısı 8.282 (%1,1).

**Birimler.** Temiz tabloda yalnızca MPN/100ml (415.633) ve CFU/100ml (316.197) var.
- `Copies/100ml` (ddPCR, 15.171 satır) 104 sınırıyla karşılaştırılamaz. Bu yüzden çıkarıldı. **Fizibilite analizi bu satırları dahil etmişti.**
- Yöntem ile birim birbirini tutmuyor: Enterolert (bir MPN yöntemi) 28.392 satırda CFU olarak, EPA 1600 (bir CFU yöntemi) 28.912 satırda MPN olarak etiketlenmiş. Her iki birim de aynı 104 sınırına tabi olduğu için bu farkı analizde kullanmadım, ama kodlama hatası olduğu belli.

**Eklenen alanlar:**
- `sansur_tipi`: `<`, `<=`, `ND` → alt; `>`, `>=` → üst; `=`, `E` → yok.
- `asim`:
  - alt sansürlü → 0;
  - sansürsüz → sonuç > 104 ise 1;
  - `>` → sonuç ≥ 104 ise 1;
  - `>=` → sonuç > 104 ise 1;
  - diğer durumlar → NULL (belirsiz).
- `log10_sonuc` = log10(max(sonuç, 1)). Sansürlü satırlarda bu, sınır değerinin logudur.

| sansur_tipi | qualifier | n | asim = 1 | asim belirsiz |
|---|---|---|---|---|
| alt | `<` | 326.684 | 0 | 0 |
| alt | `<=` | 277 | 0 | 0 |
| alt | `ND` | 92 | 0 | 0 |
| üst | `>` | 4.940 | 4.745 | 195 |
| üst | `>=` | 5.475 | 344 | **5.131** |
| yok | `=` | 373.383 | 62.529 | 0 |
| yok | `E` | 20.979 | 2.665 | 0 |

**Dikkat:**
- Belirsiz `>=` satırlarının 5.125'i Orange County'den ve EPA 1600 yöntemiyle; değerleri çok düşük (`>=2`, `>=4`, `>=10`…). Bu bir laboratuvar kodlama alışkanlığı olabilir. Doğrulanmadı.
- Temizlikten önceki veride 72 satır `<` işaretli ama 104'ün üstünde bir değer taşıyor (ör. `<200`). Kural gereği bunlar aşım sayılmadı.
- 1 ölçüm 1.000.000'un üstünde. Çıkarılmadı.

---

## 3. Yağış eşleşmesinin iyileştirilmesi

Plaj istasyonları: ≥100 ölçüm günü ve ≥3 yıl verisi olan 727 istasyon. Bunların 2'sinin koordinatı yok, geriye **725** kalıyor.

Üç kapsam tanımı karşılaştırıldı:
- **A**: fizibilite tanımı. Tek yağış istasyonu; kapsam 1998–2026'nın tüm günlerine göre.
- **B**: tek yağış istasyonu; kapsam plajın kendi ölçüm dönemine göre.
- **C**: birleşik seri. Plajın kendi döneminde eşiği geçen en yakın istasyon ana kaynak olur; boş günler mesafe sırasıyla diğer adaylardan doldurulur.

Eşleşen plaj istasyonu sayısı ([veri/yagis_grid_aday25.csv](../veri/yagis_grid_aday25.csv)); her plaj için en yakın 25 aday denendi:

| MAX_KM | MIN_KAPSAM | A | B | C |
|---|---|---|---|---|
| 20 | 0,7 | 617 | 662 | **708** |
| 20 | 0,5 | 639 | 686 | 717 |
| 30 | 0,7 | 679 | 704 | 722 |
| 30 | 0,5 | 696 | 714 | 725 |
| 40 | 0,7 | 684 | 707 | 724 |
| 40 | 0,5 | 699 | 714 | 725 |

**Asıl sorun mesafe değil, aday sayısıydı.** Fizibilite her plaj için yalnızca en yakın 3 yağış istasyonuna bakıyordu. Aynı kod yalnızca 3 adayla çalıştırıldığında ([veri/yagis_grid_aday3.csv](../veri/yagis_grid_aday3.csv)) A/20 km/0,7 için 332 istasyon eşleşiyor. Bu, fizibilitedeki 310'a yakın; aradaki fark temizlik sonrası istasyon kümesinin değişmesinden geliyor.

**Önerilen ayar: C, 20 km, 0,7 → 725 istasyonun 708'i eşleşti.** Gerekçe:
1. Kıyı yağışı mekânsal olarak değişken. 20 km, 30–40 km'ye göre daha temsili.
2. Kapsamı plajın kendi döneminde ölçmek mantıklı. 2015'te başlayan bir istasyona 1998–2014 boşluğu yüzünden ceza vermenin anlamı yok.
3. Birleşik seri kayıp günleri dolduruyor; ama ana kaynak sabit tutuluyor. Her plajda ana kaynağın günlerdeki payı medyanda %96 (ortalama 0,91; en düşük 0,45). Ortalama kaynak sayısı 5,6, ortalama mesafe 7,9 km, farklı ana NOAA istasyonu sayısı 80.

Daha basit bir alternatif: tek istasyonlu B, 30 km/0,7 (704 istasyon). Bunu duyarlılık analizi için öneriyorum.

**Eşleşmeyenler nerede toplanıyor?** ([sekiller/g3_eslesme_harita.png](../sekiller/g3_eslesme_harita.png))

| İlçe | n | Eski ayarda eşleşmeyen (3 aday, A, 20 km, 0,7) | Yeni ayarda eşleşmeyen |
|---|---|---|---|
| Orange | 210 | 138 | 0 |
| Los Angeles | 89 | 55 | 4 |
| San Diego | 138 | 54 | 2 |
| Santa Cruz | 35 | 33 | 0 |
| San Mateo | 30 | 25 | 1 |
| Ventura | 59 | 22 | 1 |
| Marin | 30 | 21 | 4 |
| diğer 9 ilçe | 134 | 45 | 5 |

Neden: Eski ayarda eşleşmeyen plajlar için en yakın 3 adayın 1.084'ü CoCoRaHS gönüllü ölçeri (US1…). Bu ölçerlerin 1998–2026 kapsamı medyanda **%6**. Orange, Santa Cruz ve San Mateo gibi kentsel kıyılarda gönüllü ölçerler çok yoğun olduğu için uzun kayıtlı COOP/ASOS istasyonları (USC/USW) 4. sıranın gerisinde kalıyordu.

Yeni ayarda eşleşmeyen 17 istasyon seyrek ölçerli kıyılarda:
- Malibu batısı (4)
- Point Reyes / Batı Marin (4)
- Mendocino (2), Sonoma kıyısı (2)
- San Diego (2), San Mateo (1), Santa Barbara (1), Ventura (1)

Bunların 14'ü 30 km'de birleşik seriyle ≥0,7 kapsama ulaşıyor ([veri/yagis_istasyon_tani.parquet](../veri/yagis_istasyon_tani.parquet)).

---

## 4. Kuru hava referans seviyesi

Tanım: Ölçüm günü dahil son 7 günün hiçbirinde ≥1 mm yağış yoksa ve bu 7 günün yağış verisi eksiksizse o gün "kuru" sayıldı.
- Eşik değiştirilmedi. 1 mm, fizibilitedeki "kuru gün" tanımıyla aynı. 7 gün, yağış etkisinin 10 günlük pencerede büyük ölçüde sönmesiyle uyumlu (Görev 5).
- 3 ve 10 günlük alternatifler **denenmedi**; sorunlar listesine eklendi.
- 708 istasyonda 706.861 istasyon-gün var: kuru 511.763, yağışlı 188.025, yağış verisi eksik olduğu için sınıflanamayan 7.073.

Tam tablolar: [cikti/asama2/g4.md](../cikti/asama2/g4.md), [cikti/asama2/g4b.md](../cikti/asama2/g4b.md).

| Mevsim | İstasyon (≥30 kuru gün) | Kuru gün | Havuzlanmış oran | İstasyon medyanı (Ç1–Ç3) |
|---|---|---|---|---|
| Tüm yıl | 705 | 507.901 | 0,064 | 0,029 (0,012–0,072) |
| Nisan–Ekim | 702 | 382.763 | 0,056 | 0,022 (0,009–0,065) |
| Kasım–Mart | 592 | 125.138 | 0,089 | 0,048 (0,017–0,109) |

Bulgular:
- Aynı mevsimde yağışlı günlerin aşım oranı yaklaşık iki katı: kışın 0,217'ye karşı 0,089; yazın 0,123'e karşı 0,056.
- **Kış referansı yazdan yüksek.** Her iki mevsimde de ≥30 kuru günü olan 591 istasyonun 426'sında kış referansı daha yüksek (fark medyanı +0,016). Bu nedenle Görev 5 ve 7'de her ölçüm **kendi mevsiminin** referansıyla karşılaştırıldı ([sekiller/g4_kuru_referans_kis_yaz.png](../sekiller/g4_kuru_referans_kis_yaz.png)).
- **Referansı en yüksek istasyonlar plaj noktası değil, dere ağzı veya drenaj çıkışı.** Örnekler: Emerald Bay Drain 0,975; Pelican Point Creek 0,950; San Juan Creek Mouth 0,914; Salt Creek 0,898.
  - İstasyon açıklamasından bir "dere/drenaj" bayrağı türettim (creek, drain, channel, outfall, river, culvert, storm, lagoon, estuary, upstream, mouth). Bu bayrakla 134 istasyon ayrılıyor. Tüm yıl referans medyanı bu grupta 0,049, diğerlerinde 0,026.
  - Sözlükteki `pointZero` alanı (1 = Evet) bu ayrımı yapmıyor: eşleşen 708 istasyonun 642'sinde değer 1.

---

## 5. İstasyon içi yağış sonrası eğri

Yöntem:
- Olaylar her plajın birleşik serisinden çıkarıldı. Olay ≥2,5 mm'lik bir günle başlar, ≥1 mm'lik ardışık günlerle uzar. Bağımsız sayılması için öncesindeki 3 günün verisi eksiksiz ve her biri <1 mm olmalı.
- Gün 0 = olay bitiş günü. Pencere 0–10. gün; bir sonraki ≥2,5 mm'lik günde kesilir.
- Sonuç: 137.653 bağımsız istasyon-olay çifti. Bunların 78.348'inde pencere içinde ölçüm var. Olaylar istasyon bazında tanımlandığı için bu sayı, fizibilitedeki 11.381 ölçer bazlı olayla karşılaştırılamaz.
- Her ölçüm için fark = asim − (aynı istasyon ve aynı mevsimin kuru referansı). Oran = ham oran / referans.
- Güven aralıkları istasyon düzeyinde küme bootstrap (400 tekrar) ile hesaplandı.
- Analize giren ölçüm: 129.889 (703 istasyon, 76.619 istasyon-olay). Olay sonrası toplam 131.150 ölçümün aynı mevsimde ≥30 kuru gün referansı olanları alındı.

| Gün | n | Ham oran | Kuru ref. | Fark (%95 GA) | Oran | İstasyon medyanı farkı |
|---|---|---|---|---|---|---|
| 0 | 14.175 | 0,345 | 0,078 | 0,267 (0,250–0,285) | 4,40 | 0,233 |
| 1 | 16.031 | 0,269 | 0,078 | 0,191 (0,174–0,210) | 3,46 | 0,113 |
| 2 | 14.933 | 0,154 | 0,077 | 0,077 (0,066–0,089) | 2,00 | 0,039 |
| 3 | 13.349 | 0,112 | 0,079 | 0,033 (0,025–0,041) | 1,42 | 0,000 |
| 4 | 12.284 | 0,096 | 0,074 | 0,022 (0,015–0,029) | 1,30 | −0,003 |
| 5 | 10.698 | 0,104 | 0,077 | 0,026 (0,020–0,033) | 1,34 | −0,002 |
| 7 | 10.517 | 0,080 | 0,073 | 0,007 (0,001–0,012) | 1,10 | −0,005 |
| 10 | 8.376 | 0,087 | 0,080 | 0,007 (0,002–0,013) | 1,09 | −0,008 |

![Gün eğrisi](../sekiller/g5_gun_egrisi.png)

- Tipik istasyonda (medyan) fark 3. günde sıfıra iniyor.
- Ölçüm ağırlıklı ortalama fark 3–10. günlerde küçük ama pozitif kalıyor. Bu fark az sayıda "geç toparlanan" istasyondan geliyor.

**Yağış miktarı** ([sekiller/g5_yagis_miktari.png](../sekiller/g5_yagis_miktari.png)):

| Gün | 2,5–10 mm | 10–25 mm | >25 mm |
|---|---|---|---|
| 0 | 0,125 | 0,292 | 0,474 |
| 2 | 0,043 | 0,069 | 0,159 |
| 3 | 0,015 (0,009–0,022) | 0,024 (0,014–0,035) | 0,087 (0,067–0,106) |
| 4 | 0,004 (GA 0'ı kapsıyor) | 0,024 | 0,060 |
| 7 | −0,001 | 0,004 | 0,026 |
| 10 | 0,002 | 0,001 | 0,035 (0,016–0,055) |

>25 mm'lik olaylarda fark 10. güne kadar sıfıra dönmüyor.

**Sezonun ilk yağışı (≥60 kuru gün) ve diğerleri** ([sekiller/g5_ilk_yagis.png](../sekiller/g5_ilk_yagis.png)):
- İlk yağışta tepe 1. günde: fark 0,291; diğer yağışlarda 1. gün 0,181.
- 3. gün: ilk yağış 0,056, diğerleri 0,030. 4. gün: ilk yağış 0,037, diğerleri 0,020.
- Sezonun ilk yağışında yalnızca 1.300 civarında ölçüm var; aralıklar daha geniş.

**İstasyon tipi:**
- Dere/drenaj noktalarında 3. gün farkı 0,074, 6. gün farkı 0,043.
- Plaj noktalarında aynı günler için 0,023 ve 0,009.

**İlçe** (ölçüm ağırlıklı ortalama fark; tam tablo [g5.md](../cikti/asama2/g5.md)):

| İlçe | İstasyon | Gün 0–1 | Gün 2–3 | Gün 4–6 | Gün 7–10 |
|---|---|---|---|---|---|
| Orange | 208 | 0,264 | 0,063 | 0,019 | 0,013 |
| San Diego | 136 | 0,205 | 0,068 | 0,044 | 0,015 |
| Los Angeles | 85 | 0,307 | 0,070 | 0,028 | 0,012 |
| Long Beach City | 25 | 0,488 | 0,174 | 0,008 | 0,019 |
| Ventura | 58 | 0,136 | 0,025 | 0,018 | 0,007 |
| Santa Cruz | 35 | 0,149 | 0,008 | 0,003 | 0,001 |
| San Mateo | 29 | 0,127 | 0,027 | 0,010 | 0,006 |
| Marin | 26 | 0,045 | 0,016 | 0,007 | −0,005 |

Not: `County` alanı ilçeleri kurumlarla karıştırıyor. Örneğin "Long Beach City" ve "East Bay Parks District" ayrı ilçe gibi görünüyor. Bu değerleri değiştirmeden bıraktım.

---

## 6. Örnekleme yanlılığı kontrolü

Tam tablolar: [cikti/asama2/g6.md](../cikti/asama2/g6.md); şekil: [sekiller/g6_onceki_olcum.png](../sekiller/g6_onceki_olcum.png).

**Takip örneği izi var.** Kuru havada bir aşımdan sonraki ölçümün 1–3 gün içinde yapılma oranı **%56,3** (n = 32.892). Aşım olmadığında bu oran %23,8 (n = 474.695). Sonraki ölçüme kadar geçen sürenin medyanı aşımdan sonra 2 gün, aşım yokken 7 gün. Yağışlı dönemde aynı karşılaştırma %45,1'e karşı %22,1.

**Yağıştan önceki son ölçüme göre** (olay başlangıcından en fazla 30 gün önce):

| Gün | Önceki ölçüm aşım: fark | Önceki ölçüm aşım değil: fark | Önceki ölçüm yok: fark |
|---|---|---|---|
| 0 | 0,432 | 0,249 | 0,195 |
| 2 | 0,198 | 0,063 | 0,083 |
| 3 | 0,162 (0,133–0,192) | 0,019 (0,013–0,026) | 0,039 |
| 7 | 0,074 | 0,000 | 0,006 |
| 10 | 0,158 | −0,008 | −0,003 |

- Öncesinde aşım görülen olaylar, kuru referansı yüksek istasyonlarda toplanıyor (kuru referans yaklaşık 0,20–0,26). Bu olaylarda fark 10 gün boyunca sıfıra inmiyor.
- Öncesinde aşım olmayan olaylarda fark 3. günde 0,019'a, 7. günde 0'a düşüyor.
- Yani ortalama eğrideki "uzun kuyruk" büyük ölçüde zaten kirli olan istasyonlardan geliyor.

**Olay sonrası ölçümlerde takip şüphesi.** Önceki ölçüm ≤3 gün önce yapılmışsa ve aşımsa ölçüm "şüpheli" sayıldı. Bu ölçümlerin payı gün 0–3 için %6–11. Şüpheliler çıkarıldığında fark şöyle değişiyor: 2. gün 0,077 → 0,057; 3. gün 0,033 → 0,017; 4. gün 0,022 → 0,009. Yorum alanında takip ifadesi geçen ölçüm her günde yalnızca 2–26 tane; bu alan ayırt edici değil.

**Kışın ölçülen ve yalnızca yazın ölçülen istasyonlar.** Grup, istasyon-günlerin Kasım–Mart payına göre tanımlandı:

| Grup | İstasyon | AB411 payı | Yaz kuru referansı medyanı | Yaz aşım oranı medyanı |
|---|---|---|---|---|
| Yalnız yaz (<%5 kış) | 53 | 0,62 | 0,020 | 0,024 |
| Az kış (%5–20) | 73 | 0,36 | 0,022 | 0,029 |
| Kış ölçülen (≥%20) | 582 | 0,21 | 0,023 | 0,033 |

- Yaz kuru referansı, yalnız yaz ve kış ölçülen gruplar arasında anlamlı biçimde farklı değil (Mann-Whitney p = 0,15).
- Ama gruplar **coğrafi ve idari olarak farklı**:
  - Yalnız yaz grubu Marin (26), San Diego (16), Los Angeles (5) ve Mendocino'dan (4) oluşuyor.
  - Orange (210), Long Beach (25) ve San Francisco'nun (21) bütün istasyonları kış ölçülen grupta.
- Kış iyileşme süresi tahmini bu nedenle güneydeki ve kentsel istasyonları temsil ediyor. Marin'in 26 istasyonunun tamamı kış analizinde "belirsiz" çıkıyor.

---

## 7. İyileşme süresi (ön hesap)

**Karşılaştırılabilir istasyon.** Fizibilitedeki tanım korundu: en az 5 olayda hem 0–3. günde hem 4–10. günde ölçüm olmalı. Yeni eşleşme ve kesilen pencerelerle bu tanıma uyan istasyon sayısı **656**. Fizibilitedeki 296 istasyonun 287'si bu kümenin içinde. Sonuçlar hem 656 istasyon hem eski 296'nın alt kümesi için verildi.

**Ana analiz:**
- Kasım–Mart olayları, Kasım–Mart kuru referansıyla karşılaştırıldı.
- İyileşme günü: aşım oranı (r_k) ile referansın Wilson %95 GA üst sınırı karşılaştırılır. r_k ≤ üst sınır olan ilk "değerlendirilebilir" gün iyileşme günüdür. Bir günün değerlendirilebilir sayılması için o günde ≥5 ölçüm olmalı. 10. güne kadar böyle bir gün yoksa sonuç ">10".
- "Belirsiz": kuru gün <30 veya olay <5 veya 0–4. günlerden 3'ten azı değerlendirilebilir.
- Bootstrap: olaylar küme olarak ve kuru günler birlikte, 500 tekrarla yeniden örneklendi.
- Sınıflar: ≤2. gün "72 saatten önce", 3. gün "72 saatte", ≥4. gün "72 saatten sonra". Gün 3 bu çalışmada 72 saat anlamına geliyor; saat bilgisi güvenilir olmadığı için daha ince ayrım yapılamıyor.

Tam tablo: [cikti/asama2/g7.md](../cikti/asama2/g7.md).

| Sınıf | Kış: nokta tahmini | Kış: GA'ya göre | Kış: eski 296 alt kümesi | Tüm yıl: nokta | Kış: kalıcı dönüş (duyarlılık) |
|---|---|---|---|---|---|
| 72 saatten önce | 233 | 122 | 81 | 284 | 65 |
| 72 saatte | 107 | 1 | 52 | 120 | 22 |
| 72 saatten sonra | 134 | 9 | 63 | 203 | 387 |
| GA çok geniş, karar verilemez | – | 342 | – | – | – |
| Belirsiz (yetersiz örnek) | 182 | 182 | 91 | 49 | 182 |

![İyileşme günü](../sekiller/g7_iyilesme_gunu.png)

Yorum:
- **Nokta tahminine göre** belirsiz olmayan 474 istasyonun dağılımı: 0. gün 34, 1. gün 89, 2. gün 110, 3. gün 107, 4. gün 65, 5–10. gün 65, >10 gün 4.
- **Bootstrap GA'sı yalnızca 132 istasyonda** tek bir sınıfı kesin olarak gösteriyor: 122 önce, 1 tam 72 saatte, 9 sonra. Diğer 342 istasyonda aralık birden fazla sınıfı kapsıyor.
- **Tanıma duyarlılık çok yüksek.**
  - "İlk kez döndüğü gün" tanımı gürültüye açık ve erken yanlı. Örneğin Rincon (2) için 0. gündeki oran 0,10, referansın GA üst sınırı 0,113. İstasyon 0. günde "dönmüş" sayılıyor, ama 3. gündeki oran 0,18.
  - "Kalıcı dönüş" tanımında, değerlendirilebilen sonraki bütün günler de GA içinde kalmalı. Bu tanım çoklu test nedeniyle geç yanlı ve 387 istasyonu "72 saatten sonra" sınıfına koyuyor.
  - Gerçek değer bu iki uç arasında; ikisi alt ve üst sınır gibi okunmalı.
- **Tüm yıl referansıyla** belirsiz sayısı 49'a düşüyor, ama "sonra" sayısı 203'e çıkıyor.
- **Geç toparlananlar** bir arada toplanıyor:
  - Tijuana Halici bölgesi: Border Field, Tijuana Slough, Imperial Beach;
  - Long Beach: 15 istasyonun 11'i "sonra";
  - Orange'daki bazı plajlar: Doheny, Huntington State Beach, Newport;
  - dere/drenaj noktaları: 92 istasyonun 38'i "sonra"; plaj noktalarında 382 istasyonun 96'sı.

---

## "72 saat kuralı ilk bakışta tutuyor mu?"

Ortalama bir plaj için kabaca evet. Kendi kuru referansına göre tipik istasyonun aşım oranı 3. günde referans seviyesine dönüyor (istasyon medyanı farkı 0,000), ve 2. günde hâlâ belirgin bir fazlalık var (ortalama fark +0,077). Bu, kuralın süresinin bu istasyonlar için gereğinden uzun olmadığını düşündürüyor. Ancak tek tip süre, iki uçtaki durumu gizliyor:
- >25 mm'lik yağışlarda, sezonun ilk yağışında, dere/drenaj noktalarında ve Tijuana, Long Beach ve bazı Orange plajlarında fazlalık 72 saatten sonra da sürüyor.
- Küçük yağışlarda (2,5–10 mm) ve Santa Cruz, San Mateo gibi kuzey ilçelerinde oran çoğunlukla 2. gün civarında normale dönüyor.

İstasyon düzeyinde bu ön hesap henüz güvenilir değil. Bootstrap aralıkları 474 istasyonun yalnızca 132'sinde kesin bir sınıf veriyor, sonuç iyileşme tanımına çok duyarlı, ve takip örnekleri yağış sonrası oranı yukarı çekiyor. Bu nedenle bu bulgular plaj bazında bir "güvenli" veya "güvensiz" kararı için kullanılmamalı. Yalnızca modelleme aşamasında test edilecek hipotezler olarak okunmalı.

---

## Modelleme aşamasına geçmeden önce çözülmesi gereken sorunlar

1. **İyileşme tanımı.** "İlk dönüş" erken yanlı, "kalıcı dönüş" geç yanlı. İstasyon eğrilerini birbirinden güç alarak düzleştiren bir yaklaşım gerekiyor. Ön koşul olarak istasyon başına hangi minimum olay ve ölçüm sayısının yeterli olduğuna karar verilmeli.
2. **Takip örneği yanlılığı.** Kuru havada aşımdan sonra hızlı yeniden ölçüm %56'ya karşı %24. Bu ölçümleri bir değişkenle işaretlemek, ağırlıklandırmak veya yalnızca rutin takvimdeki örnekleri kullanmak gerekiyor. `Results Comments` bunun için yeterli değil (667 satır).
3. **Orange `>=` kodlaması.** 5.131 satırda aşım belirsiz (`>=2`, `>=4` …). Kurumla teyit edilmeli veya bu satırları `=` sayan bir duyarlılık analizi yapılmalı.
4. **İstasyon tipi.** Dere/drenaj bayrağı metin kalıbıyla üretildi (134 istasyon) ve elle doğrulanmadı. `pointZero` alanı kullanılamıyor (642/708 istasyonda değer 1).
5. **Yöntem ve birim kodlaması.** 28.392 Enterolert satırı CFU, 28.912 EPA 1600 satırı MPN olarak etiketlenmiş. Aynı gün içinde farklı yöntemlerle elde edilen sonuçlar var. Yöntemin bir değişken olarak eklenmesi değerlendirilmeli.
6. **ddPCR verisi** (15.171 satır) çıkarıldı. Kullanılacaksa ayrı bir eşikle (ör. California'nın ddPCR eşiği; değeri bu aşamada doğrulanmadı) ayrı analiz edilmeli.
7. **Yağış günü hizalaması.** COOP ve CoCoRaHS ölçümleri genellikle sabah okunuyor, yani "gün" sınırı ±1 gün kayabilir. Saat bilgisi de satırların %45'inde yok. Bu nedenle "72 saat" burada "3. gün" olarak yaklaşıklandı.
8. **Birleşik yağış serisi.** Kaynak değişimi heterojenlik yaratıyor (ortalama 5,6 kaynak). 17 istasyon eşleşmedi. GHCN kalite bayraklı günler atıldı. Sonuçlar B/30 km/0,7 ayarıyla tekrarlanarak duyarlılık kontrol edilmeli.
9. **Kuru gün tanımının duyarlılığı.** 7 gün/1 mm yerine 3 ve 10 günlük alternatifler denenmedi. Kuru günler bootstrap'ta bağımsız varsayıldı; zaman içindeki ardışık benzerlik (otokorelasyon) göz ardı edildi.
10. **Mekânsal bağımlılık.** Komşu plajlar aynı yağış olayını paylaşıyor. Havuzlanmış güven aralıkları istasyon bootstrap'ıyla hesaplandı, ama istasyonlar arası korelasyon hesaba katılmadı.
11. **Olay penceresi.** Pencere bir sonraki ≥2,5 mm'lik günde kesiliyor; ama aradaki 1–2,5 mm'lik yağışlara izin veriliyor. Sezonun ilk yağışı için ≥60 kuru gün eşiği keyfi.
12. **Mevsimsel kapsam.** Yalnızca yazın ölçülen 53 istasyon (Marin'in tamamı) için kış iyileşme süresi hesaplanamıyor. Yaz olaylarıyla ayrı bir analiz gerekiyor; ama yaz olayı az.
13. **İlçe alanı.** "Long Beach City" ve "East Bay Parks District" gerçek ilçelere eşlenmeli. 2 istasyonun koordinatı eksik.
14. **Uyarı ve kapanış verisi henüz kullanılmadı.** Uyarı tablosundaki `AdvisoryType` = Rain kayıtları indirilip gerçek uyarı süreleriyle karşılaştırılmalı. Sözlükte 72 saat kuralının kendisine dair bilgi yok.
15. **Aynı güne düşen farklı sonuçlar.** 8.282 istasyon-günde birden çok sonuç var ve gün içindeki aşım oranı olarak birleştirildi. Gerçek saha tekrarı mı yoksa farklı yöntemle yapılmış ölçüm mü olduğu ayrıştırılmadı.

## Şekiller

- [sekiller/g3_eslesme_harita.png](../sekiller/g3_eslesme_harita.png): eski ve yeni ayarlarda eşleşme durumu
- [sekiller/g4_kuru_referans_kis_yaz.png](../sekiller/g4_kuru_referans_kis_yaz.png): istasyon başına kış ve yaz kuru referansı
- [sekiller/g5_gun_egrisi.png](../sekiller/g5_gun_egrisi.png): ham oran, referans ve istasyon içi fark
- [sekiller/g5_yagis_miktari.png](../sekiller/g5_yagis_miktari.png): yağış miktarına göre fark
- [sekiller/g5_ilk_yagis.png](../sekiller/g5_ilk_yagis.png): sezonun ilk yağışı ve diğer yağışlar
- [sekiller/g6_onceki_olcum.png](../sekiller/g6_onceki_olcum.png): olay öncesi son ölçüme göre fark
- [sekiller/g7_iyilesme_gunu.png](../sekiller/g7_iyilesme_gunu.png): iyileşme günü dağılımı

Şekiller statik PNG dosyaları; değerlerin tablo hali [cikti/asama2/](../cikti/asama2/) klasöründe.
