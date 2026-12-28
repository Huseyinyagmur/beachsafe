# BeachSafe – Aşama 5: Kümeleme ve harita

Sayılar `cikti/asama5/` altındaki betik çıktılarından geliyor. Bu sürümde yalnızca Görev 1 (kümeleme) var; harita uygulaması (Görev 2) onaydan sonra eklenecek.

## 1. Kümeleme

Betik: `32_kumeleme.py`. Çıktılar: `cikti/asama5/k1_kumeleme.md`, `k1_ozellikler.csv`.

### Aday özellikler ve tekrarlanabilirlik

Her istasyon için beş aday özellik hesapladım. Hepsi bütün sezonların verisini kullanıyor; betimsel amaçlı, hiçbir modele girmiyor.

| Özellik | Tanım |
|---|---|
| Kış kuru oranı | Kasım–Mart kuru günlerinde aşım oranı |
| Yaz kuru oranı | Nisan–Ekim kuru günlerinde aşım oranı |
| Erken fazla risk | Yağıştan sonraki 0–2. günlerde ortalama (aşım − istasyonun aynı mevsimdeki kuru oranı) |
| Geç fazla risk | Aynı fark, 3–6. günlerde |
| Büyük yağışa tepki | Aynı fark, ≥25 mm yağıştan sonraki 0–2. günlerde |

Kuru oran için en az 30 kuru gün, yağış sonrası özellikleri için en az 20 ölçüm istedim. Fazla riski 4c'deki ana yöntemle, yani istasyonun kendi kuru oranıyla hesapladım.

Her özelliği tek ve çift su yıllarında ayrı ayrı hesapladım. İki yarı arasındaki Spearman korelasyonu 0,5'in altında kalan özellik kümelemeye girmedi.

| Özellik | İki yarıda da hesaplanabilen istasyon | Spearman | Kümelemeye girer mi? |
|---|---|---|---|
| Kış kuru oranı | 435 | 0,834 | evet |
| Yaz kuru oranı | 666 | 0,804 | evet |
| Erken fazla risk (0–2. gün) | 354 | 0,802 | evet |
| Geç fazla risk (3–6. gün) | 389 | 0,206 | **hayır** |
| Büyük yağışa tepki | 42 | 0,439 | **hayır** |

**Dışarıda kalan özellikler.**
- **Geç fazla risk:** bir istasyonun 3–6. günlerdeki fazlalığı, verinin bir yarısından öbürüne neredeyse tekrarlanmıyor. Bu, 4b'deki bulguyla (geç toparlanma etkisi, Spearman 0,30) aynı. Bu yüzden kümeler "hızlı / yavaş toparlanan" diye adlandırılamıyor.
- **Büyük yağışa tepki:** yalnızca 42 istasyonda iki yarıda da hesaplanabiliyor ve tekrarlanabilirliği eşiğin altında.

Üç özelliğin hepsi hesaplanabilen 500 istasyon kümelendi (696 istasyonun). Kalan 196 istasyon "kümelenmedi (veri yetersiz)".

### Yöntem ve küme sayısı

- **Karekök dönüşümü:** kuru oranlar çok çarpık; medyan kış kuru oranı 0,048, en büyüğü 0,992. Bu iki oranın karekökünü aldım, sonra üç özelliği de standartlaştırdım.
- **Denenen ayarlar:** K-means ve Ward, 2–6 küme.
- **Kararlılık:** her ayarla iki yarıyı ayrı ayrı kümeledim. İki yarıda da özelliği olan 345 istasyonda Adjusted Rand Index (ARI) hesapladım.

| Yöntem | k | Siluet | En küçük küme | İki yarı uyumu (ARI) |
|---|---|---|---|---|
| K-means | 2 | 0,454 | 154 | 0,671 |
| **K-means** | **3** | **0,426** | **22** | **0,581** |
| K-means | 4 | 0,412 | 20 | 0,427 |
| K-means | 5 | 0,365 | 19 | 0,423 |
| K-means | 6 | 0,360 | 18 | 0,304 |
| Ward | 2 | 0,453 | 129 | 0,238 |
| Ward | 3 | 0,425 | 63 | 0,229 |
| Ward | 4–6 | 0,304–0,314 | 8–63 | 0,330–0,390 |

![Siluet ve kararlılık](../sekiller/g25_kume_siluet.png)

**Seçim: K-means, 3 küme.**
- Siluet skoru k=2'ye yakın (0,426'ya karşı 0,454).
- k=2 sürekli kirli istasyonları yağmurla kirlenenlerle birleştiriyor; k=3 bu ikisini ayırıyor.
- k=4 ve üstünde hem siluet hem kararlılık düşüyor.
- Ward iki yarıda çok daha az kararlı (ARI 0,23), bu yüzden ana yöntem K-means. İki yöntemin tüm veride uyumu orta düzeyde (ARI 0,486).

**Karekök dönüşümü olmasaydı** k=2'de siluet 0,759 çıkıyordu. Ama bu kümelerden biri yalnızca 18 aşırı kirli istasyondan oluşuyordu. Yüksek skor aykırı değerlerden geliyor, işe yarar bir ayrımdan değil.

### Kümeler

| Küme | İstasyon | Kış kuru oranı (medyan) | Yaz kuru oranı (medyan) | Erken fazla risk (medyan) |
|---|---|---|---|---|
| Temiz, yağmura az tepki veren | 301 | 0,022 | 0,012 | 0,090 |
| Yağmurla kirlenen | 177 | 0,110 | 0,068 | 0,320 |
| Sürekli kirli | 22 | 0,559 | 0,591 | 0,189 |

- **Temiz, yağmura az tepki veren:** kuru havada nadiren aşım var; yağmurdan sonraki ilk üç günde fazlalık küçük.
- **Yağmurla kirlenen:** kuru havada orta düzeyde kirli; yağmurdan sonra aşım olasılığı belirgin biçimde artıyor. Erken fazla risk en yüksek bu kümede.
- **Sürekli kirli:** kuru havada bile ölçümlerin yarıdan fazlası aşım. Yağmurun eklediği fazlalık görece küçük, çünkü taban zaten yüksek.

Adları kümeleri kış kuru oranına göre temizden kirliye sıralayarak verdim. Betik, "yağmurla kirlenen" kümenin erken fazla riskinin en yüksek olduğunu ayrıca denetliyor.

### Kümeler kararlı mı?

**Kısmen.** İki yarı uyumu ARI 0,581. İki yarıda da kümelenen 345 istasyonun 287'si iki yarıda aynı kümeye düşüyor.

| Tek yarı ↓ / Çift yarı → | Temiz | Yağmurla kirlenen | Sürekli kirli |
|---|---|---|---|
| Temiz | 166 | 23 | 3 |
| Yağmurla kirlenen | 13 | 63 | 11 |
| Sürekli kirli | 3 | 5 | 58 |

- **Kararsızlık nerede:** karışmanın çoğu "yağmurla kirlenen" küme ile komşuları arasında.
- **Ayrı sınırların ayırdığı iki uç:** temiz ve sürekli kirli istasyonlar neredeyse hiç yer değiştirmiyor (3 + 3).
- **Yarı kümelerinde "sürekli kirli" daha geniş:** tek yarıda 66 istasyon, oysa tüm veride 22. Bu yüzden yarılarla tüm veri bire bir aynı kümeleri vermiyor. Sınırın nereye düştüğü verinin hangi kısmının kullanıldığına bağlı.

### Kümeler istasyon tiplerini ayırıyor mu?

Belirsiz tipteki 2 istasyon dışarıda bırakıldı; 498 istasyon:

| Küme | Açık plaj | Dere/drenaj | Kapalı koy |
|---|---|---|---|
| Temiz, yağmura az tepki veren | 176 (%82,2) | 89 (%53,0) | 34 (%29,3) |
| Yağmurla kirlenen | 37 (%17,3) | 62 (%36,9) | 78 (%67,2) |
| Sürekli kirli | 1 (%0,5) | 17 (%10,1) | 4 (%3,4) |

Yüzdeler, her tipin istasyonlarının kümelere dağılımı.

- **Ki-kare testi:** χ² = 110,3, serbestlik derecesi 4, p < 0,0001.
- **Cramér's V = 0,333:** orta düzey bir ilişki.

**Kümeler tipleri kısmen ayırıyor, ama birebir değil:**
- Açık plajların %82'si temiz kümede.
- Kapalı koyların %67'si yağmurla kirlenen kümede.
- Sürekli kirli istasyonların çoğu (22'nin 17'si) dere/drenaj noktası.
- Dere/drenaj noktaları iki kümeye bölünüyor: yarısı temiz (%53), üçte biri yağmurla kirlenen (%37).

Tip, kirlilik davranışını açıklayan önemli bir etken, ama tek başına yetmiyor. Aynı tipte hem temiz hem kirli istasyonlar var.

### İki ana bulgu

**1. İstasyonlar yağmurdan hemen sonraki kirlenme düzeyinde tutarlı biçimde ayrışıyor, toparlanma hızında ayrışmıyor.**
- Erken fazla riskin (0–2. gün) iki yarı arasındaki Spearman korelasyonu 0,80. Verinin bir yarısında yağmurdan sonra çok kirlenen istasyon, öbür yarısında da çok kirleniyor.
- Geç fazla riskte (3–6. gün) bu korelasyon 0,21. Bir istasyonun ne kadar sürede toparlandığını veri istasyon düzeyinde güvenilir biçimde ölçemiyor. 4b'deki istasyona özel geç toparlanma etkisi de zayıf tekrarlanıyordu (0,30).
- Bu yüzden harita uygulamasında bekleme süresi istasyonun kendisinden değil, tipinin grup sonucundan geliyor.

**2. Kümeler istasyon tiplerine bağımsız bir destek veriyor.**
- İstasyon tipleri OSM verisinden otomatik önerildi, şüpheli satırlar uydu görüntüsü ve yapay zekâ destekli inceleme ile düzeltildi. Bağımsız elle doğrulama yapılmadı (Aşama 3).
- Kümeler ise tip bilgisini, koordinatı ya da istasyon adını hiç kullanmadan, yalnızca ölçümlerden kuruldu.
- Buna rağmen kümeler tipleri kısmen kendiliğinden ayırıyor (Cramér's V = 0,33, p < 0,0001). Ölçümlerle konumdan bağımsız kurulan iki sınıflama aynı yönde örtüşüyor.
- Bu bir doğrulama değil, destek. Örtüşme orta düzeyde; tek tek istasyonların tipinin doğru olduğunu göstermiyor.

### Coğrafi dağılım

![Küme haritası](../sekiller/g26_kume_harita.png)

Şekilde altlık harita yok; noktalar istasyonların koordinatları.

**Bölgeler.** Kümelenen istasyonların ilçeye göre dağılımında:

| İlçe | Temiz | Yağmurla kirlenen | Sürekli kirli |
|---|---|---|---|
| Orange | 77 | 75 | 16 |
| Los Angeles | 47 | 28 | 2 |
| Long Beach City | 0 | 19 | 0 |
| San Diego | 44 | 19 | 0 |
| Ventura | 47 | 3 | 1 |
| San Luis Obispo | 21 | 1 | 0 |

Tablonun tamamı `k1_kumeleme.md` dosyasında.

- 22 sürekli kirli istasyonun 16'sı Orange ilçesinde.
- Long Beach City'nin 19 istasyonunun hepsi "yağmurla kirlenen" kümede.
- Ventura ve San Luis Obispo istasyonlarının neredeyse hepsi temiz kümede.

Bu dağılımları yalnızca betimledim; bölge etkisini ayrıca sınamadım.

**Kümelenmeyen istasyonlar:**

| Bölge | İstasyon | Kümelenmeyen | Ana neden |
|---|---|---|---|
| Kuzey (enlem ≥ 36) | 148 | 67 | 67 istasyonun 65'inde kış kuru oranı hesaplanamıyor |
| Güney (enlem < 36) | 548 | 129 | 129 istasyonun 125'inde erken fazla risk için yağış sonrası ölçüm yetersiz |

### Sınırlılıklar

- **Kümelenen istasyonlar:** 196 istasyon kümelenemedi. Kuzeyde neden kış kuru günlerinin azlığı, güneyde yağış sonrası ölçümlerin azlığı.
- **"Hızlı / yavaş toparlanan" adı verilemiyor:** kümeler toparlanma hızını içermiyor, çünkü geç fazla risk tekrarlanamıyor.
- **İki yarı uyumu orta düzeyde (ARI 0,58):** kümeler kesin sınırlı gruplar değil, istasyonların kabaca davranış biçimleri olarak okunmalı.
