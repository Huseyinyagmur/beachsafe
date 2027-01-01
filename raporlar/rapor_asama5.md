# BeachSafe – Aşama 5: Kümeleme ve harita

Sayılar `cikti/asama4/` ve `cikti/asama5/` altındaki betik çıktılarından geliyor. Görev 1 kümeleme, Görev 2 harita uygulaması.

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

## 2. Harita uygulaması

Dosyalar: `uygulama/harita.py` (arayüz), `uygulama/uygulama_veri.py` (veri katmanı), testleri `testler/test_uygulama.py`. Çalıştırma: proje kökünden `streamlit run uygulama/harita.py`.

**Bu bir karar destek prototipidir, resmi plaj uyarılarının yerine geçmez.** Bu not haritanın üstünde her seçimde görünüyor.

### Ne okuyor

Uygulama ham veriyi ve `veri/` klasörünü okumuyor. Yalnızca repodaki üç küçük tabloyu kullanıyor:

| Dosya | Üreten betik | İçerik |
|---|---|---|
| `cikti/asama4/g4c_ana_sonuc.csv` | 30 | Ana sonuç tablosu: tip × senaryo için toparlanma günü, %95 aralığı, sınıf, kaynak |
| `cikti/asama4/g4c_istasyon.csv` | 31 | İstasyon adı, tipi, kış kuru oranı, kirlilik seviyesi |
| `cikti/asama5/k1_ozellikler.csv` | 32 | Koordinat ve küme adı |

`g4c_ana_sonuc.csv`, 30'a eklenen yeni bir çıktı. 30'un md çıktısı bu değişiklikten sonra birebir aynı kaldı.

### Seçimler ve görünümler

- **Yağış sınıfı:** küçük (2,5–10 mm), orta (10–25 mm), büyük (≥25 mm).
- **Sezonun ilk yağışı:** ana sonuç tablosu bu senaryoyu yalnızca büyük yağış için veriyor. Bu yüzden kutu küçük ve orta yağışta kapalı, yanında nedeni yazıyor.
- **İstasyon ara:** seçilen istasyon ortalanıyor ve açılır kutusu açık geliyor. Harita bir iframe içinde olduğu için haritada tıklanan nokta arama kutusuna geri yansımıyor; kutunun altındaki açıklama bunu söylüyor.
- **Ana sonuç özeti:** kenar çubuğunda tip × yağış tablosu. Her hücrede sınıf işareti ve toparlanma günü var (ör. "✓ 3 g", "✗ 6 g", "? 7 g"; dönmeyen grup "10+ g"). Hücre rengi haritadaki gün rengiyle aynı.
- **Üst üste binen noktalar:** MarkerCluster ile bir halkada toplanıyor ve yakınlaştırınca ayrılıyor. Halkanın renkleri içindeki istasyonların oranı. Renk her noktanın simgesindeki değerden okunuyor, böylece halka noktalarla aynı renkleri kullanıyor. Varsayılan yeşil-sarı-turuncu küme simgeleri gün renkleriyle karışacağı için kullanılmadı. Seçili istasyon kümeye girmiyor, yoksa açılır kutusu açılamıyor.
- **Önerilen bekleme görünümü (Aşama 6e):** renk, istasyonun tipine ait ana tablo hücresindeki toparlanma günü.
  - Sıralı bir skala kullanılıyor: ≤3 gün yeşil, 4 gün sarı, 5–6 gün turuncu, 7–9 gün kırmızı, 10+ gün ya da dönmedi koyu kırmızı. Sınırlar `ayarlar.GUN_RENK_SINIRLARI`'nda.
  - İlk dört renk renk körlüğüne uygun Okabe–Ito paletinden (#009E73, #F0E442, #E69F00, #D55E00). Son sınıf koyu kırmızı (#8B0000); koyuluğu sayesinde renk körlerince de ayırt ediliyor.
  - Kesin sonuç içi dolu nokta, belirsiz sonuç aynı gün renginde içi boş halka. Tipi belirlenemeyen 4 istasyonun gün sayısı yok; bunlar gri.
  - Kirliliği yüksek istasyonlar kalın koyu kenarla, diğerleri ince kenarla çiziliyor.
- **Kirlilik seviyesi görünümü (varsayılan):** renk kış kuru referansına göre kirlilik seviyesi. Düşük mavi, orta turuncu, yüksek mor, veri yetersiz gri. Kirlilik sıralı bir ölçü olduğu için yeşil-kırmızı kullanmadım; iki görünümün renkleri karışmasın diye.

Açılır kutunun düzeni (Aşama 6c ve 6d):
1. **Tek sonuç:** en üstte, kalın ve renkli: "72 saat YETİYOR", "72 saat YETMİYOR" ya da "Kesin sonuç yok".
   - **Kirli plaj uyarısı:** kirlilik seviyesi yüksekse sonucun hemen altında çıkıyor: "⚠️ Bu plajda yağmur olmasa bile ölçümlerin %X'i sınırı aşıyor. 72 saat sonra yağmurun etkisi geçse de su sık sık kirli olabilir." %X istasyonun kış kuru oranı.
   - **Nötr başlık:** kirlilik yüksek ve sonuç "yetiyor" ise başlık "Yağmurun etkisi 72 saatte geçiyor", yeşil değil nötr gri. Küçük yazıda da sınıf adı yazılmıyor, yalnızca toparlanma günü.
2. **Genel öneri:** başlık "Açık plajlar · Orta yağmur (10–25 mm)" biçiminde. Altında tip ve senaryo için sade bir cümle var, ör. "Dere veya drenaj ağızlarında büyük yağmurdan sonra kirlilik 10 günden uzun sürebiliyor." Cümledeki gün ana sonuç tablosundan geliyor.
   - Kesin sonuç yoksa şu yazıyor: "Bu tip plajlarda [senaryo] sonrası ne kadar beklenmesi gerektiği veriden kesin olarak çıkmıyor."
   - Ana eşikteki tahmin 3 günü aşıyorsa şu ekleniyor: "Eğilim 3 günden uzun. Temkinli olmak için 72 saatten fazla bekleyin ve resmi uyarıları takip edin." Ana tablodaki yedi belirsiz hücrenin hepsinde tahmin 3 günü aşıyor.
3. **Bu plajın geçmişi:** kirlilik seviyesi ve küme adı. Kirlilik düşük ama tip sonucu "yetmiyor" ise şu not ekleniyor: "Bu plaj kuru havada genelde temiz, ancak bu tip plajlarda büyük yağmurdan sonra kirlilik uzun sürebiliyor."
4. **Küçük yazı, en altta:** toparlanma günü ve %95 aralığı (iki ucu aynıysa tek sayı), eşikler ve aşağıdaki notlar.

**Kirlilik seviyesi görünümünde** açılır kutu kirlilik seviyesi ve uyarıyla başlıyor; seçili yağış için tipin bekleme sonucu altta geliyor. Aşama 6e'de bu görünüm varsayılan oldu. Açılır kutu seçili yağışa göre bilgi verdiği için yağış seçimi bu görünümde de açık. 6d'deki soluk gösterim bu yüzden kaldırıldı; yerine seçimin renkleri değiştirmediğini söyleyen bir not var.

**Harita güncelleme hatası (Aşama 6e).** Bildirilen hata şuydu: sağanak seçilince lejant "yetmiyor (692)" diyordu, ama harita orta yağmurun renklerinde kalıyordu. Bunu yeniden üretmeye çalıştım:
- **Sunucu tarafı:** Streamlit'in `AppTest` aracıyla orta → sağanak → ilk yağış → sağanak → kirlilik sırasını denedim. Her adımda haritanın HTML'indeki nokta renkleri lejantla birebir aynıydı.
- **Tarayıcı:** iframe her senaryoda yeniden yüklendi. Küme simgesi sağanakta kırmızıyı doğru eşledi.
- **Bulunan tek tutarsızlık:** lejant haritadan önce çiziliyordu. Harita 1,7 MB'lık HTML'i kurarken yaklaşık 0,6 saniye eski hâliyle ekranda kalıyordu. Yavaş bir makinede ya da başka bir tarayıcıda bu süre uzayabilir, ya da eski iframe yeniden kullanılabilir.

Kalıcı bir hatayı yeniden üretemedim. Yine de iki önlem aldım:
- Harita artık lejanttan önce kuruluyor; lejant ve harita aynı nokta listesinden, aynı anda çiziliyor.
- Her senaryo ayrı anahtarlı bir kabın içinde; anahtar değişince tarayıcı iframe'i baştan kuruyor.

`testler/test_harita_uygulama.py` her senaryo değişiminde haritanın yeniden çizildiğini ve renklerin lejantla uyuştuğunu denetliyor. Bu test sunucu tarafını sınıyor, tarayıcının iframe'i nasıl yenilediğini sınamıyor.

**Kenar çubuğu:**
- Yağış sınıflarının gündelik karşılıkları var: hafif yağmur (küçük), orta yağmur, sağanak veya fırtına (büyük).
- Özet tablodaki son satırın adı "Büyük, sezonun ilk yağışı".
- "Nasıl okunur?" bölümü: "72 saat yetiyor", yağmurun eklediği riskin 3 günde geçtiği anlamına gelir; plajın güvenli olduğu anlamına gelmez.

Tip adları okunur yazılıyor: "Açık plaj", "Dere veya drenaj ağzı", "Kapalı koy". Küçük yazıdaki notların ilki her istasyonda aynı:

> Bekleme süresi bu istasyonun tipine (X) ait grup sonucudur; tek tek istasyonların toparlanma süresi veride güvenilir biçimde ölçülemedi.

Duruma göre şu notlar da ekleniyor:
- Hücre ham veriyle sınanamadıysa değerin modelden geldiği yazıyor.
- Sınıf belirsizse, sonucun eşiğe ya da istasyon örneklemine göre değiştiği yazıyor.
- Koordinatı şüpheli 11 istasyonda haritadaki yerin yaklaşık olabileceği yazıyor.

### Bekleme metni

- **Yetiyor / yetmiyor:** "X gün (%95 aralık a–b)" ve sınıf. 10 günlük izlemede kuru düzeye dönmeyen grup için sayı yerine "10 günlük izlemede kuru düzeye dönmedi" yazıyor.
- **Belirsiz:** yalnızca "veri bu durum için kesin bir süre göstermiyor". Bu hücrelerde gün sayısı gösterilmiyor; test de metinde rakam olmadığını denetliyor.

Senaryolara göre istasyon sayıları:

| Senaryo | 72 saat yetiyor | 72 saat yetmiyor | Belirsiz | Tipi belirlenemedi |
|---|---|---|---|---|
| Küçük yağış | 282 | 0 | 410 | 4 |
| Orta yağış | 282 | 0 | 410 | 4 |
| Büyük yağış | 0 | 692 | 0 | 4 |
| Büyük yağış, sezonun ilk yağışı | 0 | 0 | 692 | 4 |

Sayılar doğrudan ana tablodan geliyor. 282 açık plaj, 238 dere/drenaj ve 172 kapalı koy istasyonu var.

### Ekran görüntüleri

Kirlilik seviyesi (varsayılan görünüm):

![Kirlilik seviyesi](../sekiller/g28_uygulama_kirlilik.png)

Önerilen bekleme, hafif yağmur:

![Önerilen bekleme, hafif yağmur](../sekiller/g27_uygulama_bekleme.png)

Önerilen bekleme, orta yağmur. Hafif yağmurla aynı, çünkü ana tabloda iki sınıfın toparlanma günleri her tipte aynı (açık plaj 3, dere/drenaj 7, kapalı koy 4):

![Önerilen bekleme, orta yağmur](../sekiller/g32_uygulama_orta_yagis.png)

Önerilen bekleme, sağanak veya fırtına:

![Büyük yağış](../sekiller/g29_uygulama_buyuk_yagis.png)

Açılır kutu: Santa Monica Pier (kirliliği yüksek bir açık plaj), hafif yağmur. Başlık nötr, altında kirli plaj uyarısı:

![Açılır kutu](../sekiller/g30_uygulama_acilir_kutu.png)

Kesin sonuç yok: Fletcher Cove outlet (dere ağzı), hafif yağmur:

![Kesin sonuç yok](../sekiller/g31_uygulama_kesin_sonuc_yok.png)

### Capitola istasyonlarının tipi (Aşama 6d kontrolü)

O240 (Capitola Beach west of Jetty) ve O235 (east of Jetty) Soquel Creek ağzına yakın göründüğü için uydu görüntüsüyle yeniden bakıldı. Kural şuydu: dere ağzına 100 m içindeyse tip dere/drenaj yapılacaktı.
- **O240:** OSM önerisindeki gerekçeye göre Soquel Creek'e 128 m uzakta (`cikti/istasyon_tipi_kontrol.csv`). Uydu görüntüsünde lagün ve derenin kumsala çıktığı yer daha da batıda.
- **O235:** mendireğin doğusundaki küçük koyda. OSM önerisinde 150 m içinde su yolu yok.

İkisi de 100 m içinde değil. Tipleri değişmedi (O240 ve O235 açık plaj), bu yüzden ana tablo, kümeleme ve rapor sayıları aynı kaldı. Mesafeler uydu görüntüsünde elle kontrol edildi; ayrı bir betik çıktısı yok.

### Kirlilik seviyesi ile küme her zaman uyuşmuyor

Açılır kutuda iki sınıflama yan yana görünüyor:

| Kirlilik ↓ / Küme → | Temiz | Yağmurla kirlenen | Sürekli kirli | Kümelenmedi |
|---|---|---|---|---|
| Düşük | 143 | 6 | 0 | 16 |
| Orta | 124 | 43 | 0 | 24 |
| Yüksek | 34 | 128 | 22 | 26 |
| Veri yetersiz | 0 | 0 | 0 | 130 |

Tablo `k1_kumeleme.md` dosyasında. Çoğunlukla uyuşuyorlar. Uyuşmayan iki uç durum var:
- 34 istasyon "yüksek" kirlilikte ama "temiz" kümede.
- 6 istasyon "düşük" kirlilikte ama yağmurla kirlenen kümede.

**Aşama 6 düzeltmesi.** İlk sürümde kirlilik seviyesi `04_olay_referans.py`'nin `kuru_referans` tablosundan geliyordu ve 38 istasyon yüksek kirlilik–temiz küme durumundaydı. Artık kirlilik seviyesi (31) ve kümenin kış kuru oranı (32) aynı fonksiyondan (`ortak.istasyon_kuru_oranlari`) geliyor; iki değer bütün istasyonlarda birebir aynı. Kümeleme zaten bu tanımı kullanıyordu: ortak fonksiyona geçince 32'nin kümeleri, siluet ve ARI değerleri ve Cramér's V değişmedi.

**Uyuşmazlık neden kalıyor.** Küme üç özelliğe dayanıyor (kış ve yaz kuru oranı, erken fazla risk), kirlilik seviyesi yalnızca kış oranına. Yüksek kirlilikli istasyonların özellik medyanları:

| Küme | Kış kuru oranı | Yaz kuru oranı | Erken fazla risk |
|---|---|---|---|
| Temiz, yağmura az tepki veren (34) | 0,099 | 0,046 | 0,075 |
| Yağmurla kirlenen (128) | 0,135 | 0,082 | 0,306 |
| Sürekli kirli (22) | 0,559 | 0,591 | 0,189 |

Temiz kümede kalan 34 istasyonun kış oranı %7 sınırının biraz üstünde. Yaz oranları ve yağış sonrası fazla riskleri ise düşük. Kümeleme bu iki özelliğe bakarak onları temiz istasyonların yanına koyuyor. Uyuşmazlık bir hata değil; iki sınıflama farklı soruları yanıtlıyor.

### Teknik notlar

- **streamlit-folium kullanılmadı.** İlk sürüm `streamlit_folium.st_folium` kullanıyordu, ama Streamlit 1.69 ile harita çerçevesi 0 piksel yükseklikte kaldı ve harita çizilmedi. Nedenini ayrıca araştırmadım. Uygulama haritadan geri veri almadığı için Folium'un ürettiği HTML'i Streamlit'in `components.html` bileşeniyle gösteriyorum.
- **Altlık:** OpenStreetMap karoları; atıf satırı ("© OpenStreetMap contributors") haritanın sağ altında görünüyor. Karolar internetten yükleniyor, bu yüzden uygulama çevrimdışı altlıksız açılır.
- **Ayar dosyası:** `.streamlit/config.toml` açık temayı ve sade araç çubuğunu seçiyor; proje kökünden çalıştırınca okunuyor.

### Sınırlılıklar

- **Bekleme süresi istasyona özel değil.** Her istasyon kendi tipinin grup sonucunu gösteriyor. Aynı tipteki temiz ve kirli istasyonlar aynı rengi alıyor.
- **Yalnızca kış yağışları.** Ana sonuç tablosu Kasım–Mart satırlarından kuruldu; yaz yağışları için uygulama sonuç vermiyor.
- **Yalnızca dört senaryo.** Ana tabloda küçük ve orta yağış için sezonun ilk yağışı ayrı verilmiyor.
- **Prototip.** Arayüzü bir kullanıcı grubuyla sınamadım.
