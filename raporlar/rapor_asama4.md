# BeachSafe – Aşama 4: Modelleme

Bu sürümde yalnızca Görev 0 ve 1 var. Modeller (Görev 2–4) henüz kurulmadı. Sayılar `cikti/asama4/` altındaki betik çıktılarından geliyor.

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
