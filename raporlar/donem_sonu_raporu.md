# Kaliforniya plajlarında yağmur sonrası 72 saat kuralı: veriye dayalı bir değerlendirme

BeachSafe dönem sonu raporu

Bu rapordaki sayılar `cikti/` klasöründeki betik çıktılarından ve aşama raporlarından ([Aşama 2](rapor_asama2.md), [Aşama 3](rapor_asama3.md), [Aşama 4](rapor_asama4.md), [Aşama 5](rapor_asama5.md)) geliyor. Raporda yeni hesap yapılmadı. Sayıların çıktı dosyalarıyla karşılaştırılması Ek C'de.

## 1. Özet

**Problem.** Kaliforniya'da yerel sağlık kurumları yağmurdan sonra halka 72 saat boyunca denize girmemesini öneriyor. Bu süre plajın türüne ve yağmurun miktarına göre değişmiyor. Bu çalışma, tek tip 72 saat kuralının ölçümlerle uyuşup uyuşmadığını sınıyor.

**Veri.** BeachWatch programının 1998–2026 Enterococcus ölçümleri, NOAA GHCN günlük yağış verisi, OpenStreetMap kıyı ve su yolu verisi ve uydu görüntüleri. Temizlik ve eşleştirmeden sonra 696 istasyonda 597.981 istasyon-gün kaldı.

**Yöntem.**
- Aşım tanımı: Enterococcus > 104/100 ml.
- Kuru referans: her istasyonun yağış etkisi dışındaki kuru günlerdeki aşım oranı.
- İstasyon tipi: açık plaj, dere/drenaj ağzı veya kapalı koy. Tipler OpenStreetMap ve yapay zekâ destekli uydu incelemesiyle belirlendi.
- Modeller: 72 saat kuralı, iki basit kıyas yöntemi, cezalı lojistik regresyon ve LightGBM. Her yağış sezonu bir kez test edildi.
- Toparlanma günü: yağış sonrası aşım olasılığının kuru düzeye 0,02 yaklaştığı ilk gün. Tip × yağış gruplarında ham ölçümlerden, istasyon kümeli bootstrap ile hesaplandı.
- Kümeleme: yalnızca tekrarlanabilen istasyon özellikleriyle.

**Ana bulgular.**
1. Veriye dayalı modeller aşımı 72 saat kuralından daha iyi tahmin ediyor. 29 sezonun hepsinde hata daha düşük. Aynı yanlış alarm oranında, yağmurdan sonraki aşımların kural %67'sini, lojistik model %88'ini yakalıyor.
2. Açık plajlarda küçük ve orta yağmurdan (2,5–25 mm) sonra 72 saat yetiyor.
3. Büyük yağmurdan (≥25 mm, medyan olay ~47 mm) sonra üç tipte de 72 saat yetmiyor. Dere ve drenaj ağızlarında büyük yağmurdan sonra fazla risk 10 gün içinde kuru düzeye inmiyor.
4. Dere ağızlarında ve kapalı koylarda küçük ve orta yağmurdaki sonuç seçilen eşiğe bağlı; bu hücreler "belirsiz". Ana eşikteki tahmin bu hücrelerde 3 günden uzun (4–7 gün), ama kesin bir sonuç değil.
5. İstasyonlar yağmurdan hemen sonraki kirlenme düzeyinde tutarlı biçimde ayrışıyor (Spearman 0,80). Toparlanma hızında ayrışmıyor (0,21). Bu yüzden ana sonuç istasyon düzeyinde değil, tip × yağış düzeyinde veriliyor.

Sonuçlar yalnızca kış (Kasım–Mart) yağışları için geçerli. Sonuçlar bir aşım olasılığıdır; bir plaj için "güvenli" ya da "güvensiz" kararı değildir. "Toparlanma", yağmurun eklediği riskin istasyonun kendi kuru hava düzeyine inmesi demek. Kirliliği yüksek istasyonlarda su kuru havada da sık kirli; bu istasyonlarda toparlanma, suyun temiz olduğu anlamına gelmiyor.

## 2. Giriş

### 2.1 72 saat kuralı

Yağmur, kentsel yüzeylerdeki dışkı kaynaklı bakteriyi yağmur suyu kanalları ve derelerle denize taşır. Güney Kaliforniya'da yağmur suyu sistemi kanalizasyondan ayrıdır ve kentsel akış arıtılmadan denize ulaşır (Ackerman ve Weisberg, 2003). Bu yüzden ilçe sağlık kurumları belirli bir miktarın üzerindeki yağmurdan sonra genel bir "yağmur uyarısı" yayımlar ve halka 72 saat su temasından kaçınmasını önerir (UCLA IoES, 2013).

Kural basit ve laboratuvar sonucunu beklemeden uygulanabiliyor. Bakteri ölçümünün sonucu 18–96 saat sonra çıkar; sonuç geldiğinde maruziyet çoktan olmuş olabilir (Ackerman ve Weisberg, 2003). Önceden verilen bir uyarı bu gecikmeyi kapatır.

### 2.2 Neden sorgulanmalı?

Kural, plajın türüne ve yağmurun büyüklüğüne göre değişmiyor. İki yönde hata yapabilir:
- **Gereğinden kısa:** büyük yağmurlardan sonra ve dere ağızlarında su 72 saatten sonra da kirli kalabilir.
- **Gereğinden uzun:** küçük yağmurlardan sonra açık plajlar daha erken kuru hava düzeyine dönebilir. Gereksiz uyarı, uyarılara güveni azaltır.

Kuralın sınandığı çalışmalar sınırlı bölgelerde ve birkaç yıllık veriyle yapıldı (Bölüm 3). Bu çalışma eyalet genelindeki ölçümleri 29 yağış sezonu boyunca kullanıyor.

### 2.3 Araştırma soruları

1. **Toparlanma:** Yağmurdan sonra aşım olasılığı 3. günde kuru hava düzeyine dönüyor mu? Bu, plaj tipine ve yağış miktarına göre nasıl değişiyor?
2. **Tahmin:** Geçmiş ölçümleri, yağışı ve istasyon bilgisini kullanan bir model aşımı 72 saat kuralından daha iyi tahmin ediyor mu?
3. **İstasyon düzeyi:** Tek tek istasyonların toparlanma süresi veriden güvenilir biçimde ölçülebiliyor mu?
4. **Gruplar:** İstasyonlar veriye dayalı gruplara ayrılıyor mu? Bu gruplar elle tanımlanan plaj tipleriyle örtüşüyor mu?

## 3. Literatür

<!-- kontrol: dis kaynak -->

**Ackerman ve Weisberg (2003)** Santa Monica Körfezi'ndeki 20 istasyonda beş yıllık günlük fekal koliform ölçümlerini yağışla karşılaştırdı. Bulguları:
- 6 mm'den büyük fırtınaların hemen hepsinde ve 25 mm'den büyük her fırtınada ilçe genelinde bakteri arttı. 2,5 mm'nin altındaki fırtınalarda etki görülmedi.
- Bakteri düzeyi beş gün yüksek kaldı, ama genellikle üç gün içinde standartların altına indi.
- Fırtına öncesindeki kuru dönemin uzunluğu ilişkiyi az etkiledi.

**Noble ve ark. (2003)** Güney Kaliforniya kıyısında bir fırtınadan sonra bölgesel bir örnekleme yaptı. Dergi kaydındaki özete göre kuru havada kıyının %6'sı, fırtınadan sonra %60'ı standartları aşıyordu. Kentsel akış çıkışlarına yakın kıyılarda bu oran %90'ın üstündeydi. Kuru havadaki aşımlar çoğunlukla tek bir göstergede ve sınırın hemen üstündeydi.

**UCLA Çevre ve Sürdürülebilirlik Enstitüsü (2013)**, Heal the Bay için hazırlanan bir öğrenci projesi. Los Angeles ve Orange ilçelerindeki 32 plajda yedi yıllık Enterococcus ölçümlerini, yağış gününü ve sonraki 10 kuru günü inceledi.
- Plajlar açık, kapalı ve yağmur suyu drenajından etkilenen olarak üç tipe, yağış dört şiddet sınıfına ayrıldı.
- Sonuç: 3 gün kuralı kapalı plajlar ve drenaj etkili plajlar için uygun değil, bu tiplerde süre uzatılmalı.
- Açık plajlar ancak çok şiddetli yağışlarda standardı aştı.

**Arnold ve ark. (2017)** San Diego'da 654 sörfçüyü iki kış boyunca izledi (10.081 sörf seansı).
- Deniz suyuyla temas kuru havada da hastalık sıklığını artırdı; örneğin gastrointestinal hastalık için oran 1,30.
- Yağmurdan sonra (24 saatte ≥0,25 cm) bu artış daha büyüktü.
- Sudaki gösterge bakteriler hastalıkla yalnızca yağışlı havada güçlü biçimde ilişkiliydi.

Bu bulgu, yağış sonrası Enterococcus aşımının sağlık riskini yansıttığını destekliyor.

**Searcy ve Boehm (2023)** iki Kaliforniya noktasının tarihsel verisiyle, plaj bakterisi aşımını üç gün önceden tahmin eden yaklaşık 400 istatistiksel ve makine öğrenmesi modeli kurdu. Modeller, bir önceki ölçümü tekrarlayan "kalıcılık" modeline göre benzer duyarlılık ve özgüllük, ama daha büyük ROC eğrisi altı alan verdi. Performansları anlık tahmin (nowcast) modellerine benzerdi.

### Bu projenin farkı

- **Kapsam:** 696 istasyon ve 29 yağış sezonu. Önceki çalışmalar bir körfezi, iki ilçeyi ya da iki noktayı inceliyordu.
- **İstasyon içi karşılaştırma:** her yağış sonrası ölçüm, aynı istasyonun kendi kuru hava aşım oranıyla karşılaştırıldı. Kirli istasyonların ortalamayı bozması böylece önleniyor.
- **Plaj tipi:** tipler isim listesinden değil, harita verisi ve uydu görüntüsüyle bütün istasyonlar için belirlendi.
- **Doğrulama:** modeller her yağış sezonu bir kez dışarıda bırakılarak sınandı. Bu düzen, sezon içindeki bağımlılık yüzünden başarının olduğundan iyi görünmesini önlüyor (Roberts ve ark., 2017; Bergmeir ve Benítez, 2012).
- **İstasyon düzeyinin sınanması:** tek tek istasyonların toparlanma süresi, verinin iki ayrı yarısında tekrarlanıp tekrarlanmadığına bakılarak sınandı. Önceki çalışmalar bu soruyu sormuyordu.

<!-- kontrol: son -->

## 4. Veri

### 4.1 Kaynaklar

| Kaynak | İçerik | Kullanım |
|---|---|---|
| BeachWatch (California Open Data) | Su kalitesi ölçümleri, istasyonlar, uyarılar, plaj bilgileri | Ölçümler ve istasyon koordinatları; uyarılar yalnızca karşılaştırma için |
| NOAA GHCN-Daily | Günlük yağış | Her istasyona birleşik yağış serisi |
| OpenStreetMap (Geofabrik Kaliforniya dosyası) | Dere, drenaj, liman, mendirek, kıyı çizgisi | İstasyon tipi önerisi |
| Esri World Imagery | 242 istasyonun 400 m × 400 m uydu görüntüsü | İstasyon tipinin ikinci kontrolü |

Uyarı verisi (35.748 kayıt) modele girdi olarak verilmedi; yalnızca sonuçları karşılaştırmak için kullanıldı.

### 4.2 Temizlik

Enterococcus satırları ham dosyadan değiştirilmeden çıkarıldı ve adım adım temizlendi (Aşama 2):

| Adım | Kalan satır |
|---|---|
| Enterococcus satırı | 752.337 |
| ddPCR ölçümleri (Copies/100ml) çıkarıldı | 737.166 |
| Boş, 1998 öncesi veya gelecek tarih çıkarıldı | 732.983 |
| Nicel olmayan kodlar (NA, NS, P, C, CG) çıkarıldı | 732.277 |
| Kayıp veri kodu olan negatif sonuçlar çıkarıldı | 732.222 |
| Tekrar ve kalite kontrol örnekleri çıkarıldı | 731.975 |
| Birebir aynı kayıtlar teke indirildi | 731.830 |
| İstasyon-gün tablosu | 721.723 |

Temiz tablo 1998-01-05 ile 2026-03-05 arasını ve 924 istasyonu kapsıyor.

- **Sansürlü değerler:** "<" işaretli değerler hiçbir zaman aşım sayılmadı, çünkü gerçek değer bildirilen sınırın altında (Helsel, 2012).
- **Belirsiz değerler:** ">=" işaretli ve sınırın altındaki değerler belirsiz kaldı. Bu 5.131 satırın 5.125'i Orange ilçesinden ve tek bir yöntemden geliyor. Bu satırları "=" sayan duyarlılık analizi sonucu değiştirmedi (Aşama 3).
- **ddPCR:** 15.171 ddPCR ölçümü 104 sınırıyla karşılaştırılamadığı için çıkarıldı.

### 4.3 Birleştirme

**Yağış.** Plaj istasyonları için en az 100 ölçüm günü ve 3 yıl veri istendi; koordinatı olan 725 istasyon kaldı. Her istasyona en yakın 25 NOAA istasyonundan birleşik bir seri kuruldu:
- Ana kaynak, istasyonun kendi ölçüm döneminde %70 kapsamı geçen en yakın NOAA istasyonu (en fazla 20 km).
- Boş günler mesafe sırasıyla diğer adaylardan dolduruldu.

725 istasyonun 708'i eşleşti; ortalama mesafe 7,9 km.

Sabah okunan ölçümlerin bir kısmı bir önceki günün yağışını gösteriyor. Yalnızca en yakın havaalanıyla karşılaştırmada kaymış çıkan kaynaklar bir gün geri alındı (Aşama 3).

**İstasyon seçimi.** Deniz plajı suyunu ölçmeyen 12 istasyon (dere içi tatlı su, kıyıdan uzak kanal ve Meksika'daki istasyonlar) ana analizden çıkarıldı; 696 istasyon kaldı.

**Model veri seti.** Satır, istasyon-gün:

| Satırlar | Satır | Aşım | Aşım oranı | Olay |
|---|---|---|---|---|
| Kuru gün | 468.472 | 27.953 | 0,060 | – |
| Yağış sonrası (0–10. gün) | 129.509 | 19.189 | 0,148 | 76.363 |
| Toplam | 597.981 | 47.142 | 0,079 | 76.363 |

Olay istasyon bazında sayılıyor: aynı yağmur 20 istasyonda 20 olaydır. Dışarıda kalan satırlar:
- 5.194 satırın sonucu belirsiz.
- 6.718 satırın yağış penceresi eksik.
- 89.658 satır son 7 günde yağış olduğu hâlde bağımsız bir olay penceresine girmiyor. Bunlar art arda yağışlı dönemler; model bu dönemler için sınanmadı.

## 5. Yöntem

### 5.1 Hedef değişken ve 104 sınırı

Bir istasyon-gün, Enterococcus 100 ml'de 104'ü aşarsa "aşım" sayıldı. Aynı gün birden çok ölçüm varsa, ölçümlerin en az yarısı aşınca gün aşım sayıldı.

<!-- kontrol: dis kaynak -->

Bu sınırın iki kaynağı var:
- **Kaliforniya (AB 411):** 1997 tarihli AB 411 yasası kıyı plajlarının izlenmesini zorunlu kıldı. Uygulama yönetmeliği (17 CCR §7958) Enterococcus için tek örnek standardını 104/100 ml, geometrik ortalama standardını 35/100 ml olarak koyar.
- **EPA (1986):** deniz suyunda Enterococcus için geometrik ortalama 35/100 ml önerir. Yoğun kullanılan yüzme alanlarında tek örnek üst sınırı 104/100 ml'dir. Bu değerler, 1000 yüzücüde 19 gastroenterit vakası kabul edilebilir risk düzeyinden türetilmiştir.

<!-- kontrol: son -->

110 sınırı (EPA, 2012) yalnızca duyarlılık analizinde denendi; sonucu pratikte değiştirmedi (Aşama 3).

### 5.2 Kuru referans, yağış olayı ve gün tanımları

- **Kuru gün:** ölçüm günü dahil son 7 günün hiçbirinde ≥1 mm yağış yok ve bu 7 günün yağış verisi eksiksiz.
- **Yağış olayı:** ≥2,5 mm'lik bir günle başlar, ≥1 mm'lik ardışık günlerle uzar. Bağımsız sayılması için öncesindeki 3 günün her biri <1 mm olmalı. Olay istasyon bazında tanımlandı.
- **Gün:** 0. gün olay bitiş günü. Pencere 0–10. gün; bir sonraki ≥2,5 mm'lik günde kesilir. Saat bilgisi satırların %45'inde olmadığı için "72 saat" burada "3. gün" olarak yaklaşıklandı.
- **Sezonun ilk yağışı:** olaydan önce en az 60 kuru gün.
- **Mevsim:** kış Kasım–Mart, yaz Nisan–Ekim. Kış kuru referansı yazdan yüksek, bu yüzden her ölçüm kendi mevsiminin referansıyla karşılaştırıldı.
- **Kuru referans:** istasyon × mevsim kuru gün aşım oranı. Modellerde yalnızca eğitim sezonlarından hesaplandı.
- **İstasyon düzeyindeki özetler için tek tanım:** model verisinin yağış penceresi dışındaki kuru günleri. Kirlilik seviyesi, kümeleme ve ana sonuç tablosu bu tanımı kullanıyor. Aşama 2'deki betimsel gün eğrileri olay sonrası 7–10. günlerdeki kuru günleri de içeren ilk tanımla hesaplandı (Aşama 6).

### 5.3 İstasyon tiplerinin belirlenmesi

Üç tip tanımlandı: açık plaj, dere/drenaj ağzı, kapalı koy. Ölçülen kirlilik tip kararında kullanılmadı, çünkü tip daha sonra kirliliği açıklamak için kullanılıyor.

1. **OpenStreetMap önerisi:**
   - 150 m içinde dere, nehir, kanal, drenaj hattı veya boru ağzı varsa dere/drenaj.
   - Liman, marina ya da koy içindeyse ya da denize bakışı kapalıysa kapalı koy. Açıklık şöyle ölçüldü: istasyondan her yöne 20 km'lik ışınlar çizildi; kıyıya veya mendireğe çarpmayan ışınların payı 0,15'in altındaysa istasyon kapalı sayıldı.
   - Diğerleri açık plaj.
   - Çelişkili ya da sınıra yakın 212 istasyon "kontrol et" diye işaretlendi.
2. **Uydu görüntüsü:** işaretli 212 istasyonun hepsinin ve rastgele seçilen 30 istasyonun uydu görüntüsüne yapay zekâ (Claude) baktı. Rastgele örnekte iki yöntem 30 istasyonun 25'inde uyuştu. Bu oran bağımsız doğruluk değil, çünkü iki yöntem de istasyon adını kanıt olarak kullanıyor.
3. **İsim kuralı:** açıklamasında "Zero Point" geçen istasyonlar (21 istasyon) drenaj ya da derenin denize döküldüğü noktada ölçüm yapıyor ve dere/drenaj sayıldı. Bu kural 6 istasyonun tipini düzeltti.
4. **Plaj dışı kuralı:** dere içi tatlı su, kıyıdan uzak kanal/dere noktaları ve Meksika istasyonları (12 istasyon) analizden çıkarıldı. Lagün ve liman gibi kapalı tuzlu su istasyonları analizde kaldı.

Son tip sırasıyla yapay zekâ destekli ikinci incelemeden (57 istasyon), uydu kararından (170) ya da OSM önerisinden (481) geliyor. Analizdeki 696 istasyonun dağılımı:

| Tip | İstasyon |
|---|---|
| Açık plaj | 282 |
| Dere/drenaj | 238 |
| Kapalı koy | 172 |
| Belirsiz | 4 |

Tipler bağımsız bir insan tarafından doğrulanmadı.

### 5.4 Modeller ve girdiler

**Kıyas yöntemleri:**
- **a) 72 saat kuralı:** 0–3. günlerde eğitimdeki yağış sonrası aşım oranı, diğer günlerde kuru oran.
- **b) Son ölçüm:** önceki ölçüm en fazla 7 gün önce yapılmış ve aşımsa yüksek oran, değilse düşük oran. Kalıcılık modelinin karşılığı.
- **c) Kuru referans:** istasyonun önceki yıllardaki kuru hava aşım oranı.

**Lojistik regresyon (ana model).** Girdiler:
- Yağış sonrası gün (kübik spline, düğümler 0, 2, 4, 10).
- Olay yağışının logaritması.
- Olay öncesi kuru gün sayısı ve sezonun ilk yağışı bayrağı.
- Mevsim, istasyon tipi, ilçe ve yıl.
- Önceki ölçümün sonucu, yaşı ve ikisinin çarpımı.
- Takip örneği şüphesi bayrağı.
- Gün × yağış, gün × tip ve gün × ilk yağış etkileşimleri.
- İstasyon etkisi: yalnızca istasyon katsayılarına L2 cezası verildi. Ceza, her test sezonu için yalnızca eğitim sezonlarında iç çapraz doğrulamayla seçildi.

**LightGBM.** Girdiler aynı; istasyon, ilçe ve tip kategorik. Ağaç sayısı iç doğrulamayla seçildi (151–328 ağaç). Diğer ayarlar sabit tutuldu.

**İstasyona özel yağış etkisi (Aşama 4b).** Lojistik modele istasyon × yağış sonrası ve istasyon × 4–10. gün etkileşimleri eklendi. Bu etkilere istasyon etkisinden daha güçlü, ayrı bir L2 cezası verildi; böylece az verili istasyonlar kendi tiplerinin ortalamasına çekiliyor.

**Sızıntı kuralları:**
- Birden çok yılın verisinden hesaplanan özetler (kuru referans, aşım oranları) yalnızca eğitim sezonlarından.
- Tek tek geçmiş ölçümler test sezonundan da kullanılabilir, ama yalnızca laboratuvar gecikmesi (1 gün) dolduktan sonra. Takip şüphesi bayrağı da aynı kurala uyuyor. Duyarlılık için gecikme 2 gün alındı.
- Aynı günün veya sonraki günlerin ölçümü kullanılmadı.
- Uyarı verisi modele girmedi.

### 5.5 Doğrulama ve metrikler

**Sezon dışarıda doğrulama.**
- Her su yılı (Ekim–Eylül) bir kez test edildi, kalan 28 sezonla eğitim yapıldı. 29 sezon var.
- Aynı ilçede üst üste binen olaylar tek fırtına sayıldı ve fırtınanın ilk gününün sezonuna yazıldı. Böylece aynı fırtına eğitim ile test arasında bölünmüyor.
- Rastgele bölme, aynı sezondaki bağımlı ölçümleri eğitim ve teste dağıtır ve başarıyı olduğundan iyi gösterir. Blok halinde doğrulama bu yüzden tercih edildi (Roberts ve ark., 2017).

**İleriye doğru test.** 2005'ten sonraki her sezon, yalnızca kendinden önceki sezonlarla eğitilen modelle tahmin edildi. Bu, modelin gerçek kullanımına daha yakın. Zaman serisinde bloklu çapraz doğrulama ile son dönem testi birbirini tamamlıyor (Bergmeir ve Benítez, 2012).

**Metrikler:**
- **Olasılık tahmini:** Brier skoru, log loss ve kalibrasyon.
- **Kurala göre kazanç:** Brier skill = 1 − Brier(model) / Brier(72 saat kuralı).
- **Sıralama:** PR-AUC ve ROC-AUC.
- **Aynı özgüllükte duyarlılık:** modelin, 72 saat kuralıyla aynı yanlış alarm oranında aşımların ne kadarını yakaladığı.

### 5.6 Toparlanma günü ve eşikler

**Fazla risk:** gün k'daki aşım oranı eksi kuru seviye. Ana sonuçta model kullanılmadı, ham ölçümler kullanıldı.
- Yalnızca kış satırları.
- Gruplar: tip × olay yağışı (2,5–10 / 10–25 / ≥25 mm) × sezonun ilk yağışı mı.
- Her ölçümden kendi istasyonunun kış kuru oranı çıkarıldı. Kış kuru günü 30'dan az olan istasyon bu hesaba girmedi.
- Tipin ortak kuru oranı duyarlılık analizi olarak denendi.

**Toparlanma günü:** fazla riskin ilk kez 0,02'nin altına düştüğü gün.
- 0,02 mutlak bir eşik. Halk sağlığı ölçütleri mutlak hastalık oranıyla tanımlandığı için ana ölçü mutlak fark seçildi (EPA, 2012). Göreli ölçü, temiz plajlarda pratikte önemsiz farkları "toparlanmamış" sayıyor.
- Duyarlılık için mutlak eşikler 0,01 ve 0,05, göreli eşikler (oran) 1,1, 1,25 ve 1,5 denendi.

**Toparlanma güvenli demek değil.** Toparlanma, yağmurun eklediği riskin istasyonun kendi kuru hava düzeyine inmesidir. Kuru düzey istasyondan istasyona çok farklı: kirliliği yüksek istasyonlarda kış kuru günlerindeki aşım oranı %7'nin üstünde; sürekli kirli kümenin medyanı 0,559. Böyle bir istasyon 3. günde "toparlanmış" olabilir, ama suyu kuru havada da sık sık sınırı aşıyor. Bu yüzden toparlanma günü her zaman kirlilik seviyesiyle birlikte okunmalı.

**Belirsizlik:** tip içinde istasyonlar yeniden örneklendi (1000 tekrar). Bir grup, 0–10. günlerin her birinde en az 10 istasyonun ölçümü varsa "sınanabilir" sayıldı.

**Sınıf kuralı:**
- **"72 saat yetiyor":** üç mutlak eşiğin hepsinde toparlanma günü en çok 3, ve ana eşikte bootstrap tekrarlarının en az %90'ı da öyle.
- **"Yetmiyor":** aynı iki koşul, ters yönde.
- **"Belirsiz":** diğerleri.

Daha katı bir kural (bootstrap koşulunu her eşikte aramak) karşılaştırma için hesaplandı. Bu kural yalnızca açık plajdaki üç hücreyi "belirsiz"e çeviriyor.

### 5.7 Kümeleme

1. **Aday özellikler:** her istasyon için beş özellik hesaplandı: kış ve yaz kuru aşım oranı, yağıştan sonraki 0–2. günlerin fazla riski, 3–6. günlerin fazla riski ve büyük yağışa tepki.
2. **Tekrarlanabilirlik:** her özellik tek ve çift su yıllarında ayrı hesaplandı. İki yarı arasındaki Spearman korelasyonu 0,5'in altında kalan özellik kümelemeye girmedi.
3. **Dönüşüm:** kuru oranların karekökü alındı, sonra özellikler standartlaştırıldı.
4. **Yöntem ve küme sayısı:** K-means ve Ward, 2–6 küme. Seçimde siluet skoru, yorumlanabilirlik ve iki yarı uyumu (Adjusted Rand Index, ARI) kullanıldı.
5. **Tiplerle ilişki:** kümeler ki-kare testi ve Cramér's V ile istasyon tipleriyle karşılaştırıldı.

## 6. Sonuçlar

### 6.1 Betimsel sonuçlar: gün eğrisi

Aşım oranı ile istasyonun aynı mevsimdeki kuru oranı arasındaki fark (696 istasyon). Bu betimsel eğri Aşama 2'nin kuru referans tablosunu kullanıyor (Bölüm 5.2):

| Gün | Ortalama fark (%95 GA) | İstasyon medyanı |
|---|---|---|
| 0 | 0,258 (0,241–0,274) | 0,221 |
| 1 | 0,202 (0,183–0,221) | 0,133 |
| 2 | 0,087 (0,075–0,099) | 0,046 |
| 3 | 0,031 (0,024–0,040) | 0,001 |
| 4 | 0,023 (0,015–0,030) | −0,003 |
| 5 | 0,022 (0,016–0,030) | −0,002 |

![Gün eğrisi: Aşama 2 ve son veri seti](../sekiller/g11_eski_yeni.png)

*Şekil 1. Yağış sonrası günlere göre aşım oranının istasyonun kuru oranından farkı.*

- **Tipik istasyon:** 3. günde kuru düzeye dönüyor; istasyon medyanı 0,001.
- **Ortalama:** 3. günde hâlâ sıfırın üstünde (0,031). Bu fazlalık bir grup geç toparlanan istasyondan geliyor.

Tipe göre 3. ve 4. gün farkları:

| Tip | 3. gün (%95 GA) | 4. gün (%95 GA) |
|---|---|---|
| Açık plaj | 0,016 (0,007–0,024) | 0,013 (0,006–0,020) |
| Dere/drenaj | 0,047 (0,030–0,064) | 0,049 (0,034–0,062) |
| Kapalı koy | 0,044 (0,030–0,058) | 0,004 (−0,011–0,020) |

Kapalı koylarda ilk günlerin fazlalığı en yüksek, ama 4. günde kuru düzeye iniyor. Dere/drenaj noktalarında fazlalık 4. günde de sürüyor.

**Dayanıklılık (Aşama 3).** Şu değişikliklerin hiçbiri tipik istasyonun 3. günde dönmesi sonucunu değiştirmedi:
- yağış gününün düzeltilmesi,
- takip örneklerinin çıkarılması,
- 110 sınırı,
- farklı yağış eşleştirme ayarı,
- 3 ve 10 günlük kuru gün tanımları.

3. gün farkı bütün senaryolarda 0,028–0,035 arasında kaldı.

**Resmî uyarılar.** Yağmur uyarıları son yağışlı günden medyanda 3 gün sonra kaldırılıyor. Ama 1.041 uyarı döneminin yalnızca %37'si tam 3 gün sürüyor, %38'i daha uzun.

### 6.2 Model performansı

Sezon dışarıda tahminler, 29 sezon:

| Yöntem | Brier | Kurala göre kazanç | Log loss | ROC-AUC | Duyarlılık* |
|---|---|---|---|---|---|
| **Bütün satırlar (597.981)** | | | | | |
| 72 saat kuralı | 0,0704 | 0 | 0,265 | 0,596 | 0,274 |
| Son ölçüm | 0,0672 | 0,046 | 0,253 | 0,630 | 0,331 |
| Kuru referans | 0,0644 | 0,086 | 0,244 | 0,756 | 0,361 |
| Lojistik | 0,0561 | 0,204 | 0,204 | 0,842 | 0,542 |
| LightGBM | 0,0540 | 0,233 | 0,197 | 0,854 | 0,563 |
| **Yağış sonrası (129.509)** | | | | | |
| 72 saat kuralı | 0,1222 | 0 | 0,405 | 0,632 | 0,672 |
| Son ölçüm | 0,1219 | 0,002 | 0,417 | 0,611 | 0,556 |
| Kuru referans | 0,1188 | 0,028 | 0,434 | 0,716 | 0,720 |
| Lojistik | 0,0931 | 0,238 | 0,308 | 0,843 | 0,880 |
| LightGBM | 0,0881 | 0,279 | 0,296 | 0,853 | 0,886 |

\* 72 saat kuralının özgüllüğünde (bütün satırlarda 0,918, yağış sonrasında 0,592).

![Sezon sezon Brier](../sekiller/g18_model_sezon.png)

*Şekil 2. Sezon sezon Brier skoru: 72 saat kuralı, lojistik model ve LightGBM.*

**72 saat kuralı.**
- Bütün aşımların yalnızca %27'sini yakalıyor, çünkü aşımların çoğu kuru günlerde oluyor.
- Yağış sonrasında aşımların %67'sini yakalıyor, ama temiz günlerin %41'inde de uyarı veriyor.

**Basit kıyas yöntemleri.**
- İstasyonun kendi geçmişi (kuru referans) yağmuru hiç bilmeden kuraldan iyi.
- Ama aynı yanlış alarm oranında kıyas yöntemlerinin duyarlılığı kuralınkinden ancak biraz yüksek (bütün satırlarda en çok 0,361).

**Modeller.**
- Lojistik model ve LightGBM 29 sezonun hepsinde kuraldan düşük Brier verdi.
- Lojistik modelin duyarlılığı, kuralla aynı yanlış alarm oranında, bütün satırlarda 0,269, yağış sonrasında 0,208 daha yüksek.
- LightGBM 29 sezonun 28'inde lojistikten iyi, ama fark küçük.
- Kalibrasyon iyi. Lojistik model yalnızca çok kirli günlerde riski biraz abartıyor: yağış sonrası 0,704 dediği satırlarda gerçekleşen oran 0,650.

**Duyarlılık.**
- **Laboratuvar gecikmesi:** 2 güne çıkınca kazanç az değişiyor (lojistik 0,204 → 0,198, LightGBM 0,233 → 0,227).
- **İleriye doğru test:** yalnızca önceki sezonlarla eğitilen model 22 sezonun 22'sinde kuraldan iyi. Kazanç 0,174'ten 0,164'e iniyor.
- **İstasyona özel yağış etkisi (4b):** yağış sonrası Brier 0,0931'den 0,0899'a iniyor. 4–10. günlerde, yani 72 saat kuralının tartışıldığı dönemde iyileşme yok (0,0652 ve 0,0651).

![Kalibrasyon](../sekiller/g16_model_kalibrasyon.png)

*Şekil 3. Lojistik model ve LightGBM'in kalibrasyonu.*

**Neyin önemli olduğu.**
- **LightGBM (SHAP):** en önemli girdi istasyonun kendisi. Yağış sonrasında ikinci sırada gün, ardından önceki ölçümün aşım olup olmadığı geliyor. Kuralın kullanmadığı iki bilgi, istasyon ve son ölçüm, başarının büyük kısmını sağlıyor.
- **Lojistik modelin odds oranları:** 15 mm yağıştan sonra 3. günde aşım odds'u aynı istasyonun kuru gününe göre hâlâ 1,5–1,8 kat. Önceki aşım, bir ay önce bile olsa, odds'u iki kattan fazla artırıyor.

### 6.3 Ana sonuç tablosu

Hücre: grup eğrisinin toparlanma günü [%95 istasyon bootstrap aralığı] ve 72 saat sınıfı. Kaynak ham ölçümler; kuru seviye her ölçümün kendi istasyonunun kış kuru oranı.

| Tip | 2,5–10 mm (medyan ~5 mm) | 10–25 mm (medyan ~15 mm) | Büyük yağış (≥25 mm, medyan ~47 mm) | Büyük yağış, sezonun ilk yağışı (≥25 mm, medyan ~39 mm) |
|---|---|---|---|---|
| Açık plaj | 3 [2–3], **yetiyor** | 3 [3–3], **yetiyor** | 6 [4–dönmedi], **yetmiyor** | 4 [2–9], belirsiz |
| Dere/drenaj | 7 [3–7], belirsiz | 7 [3–8], belirsiz | dönmedi [8–dönmedi], **yetmiyor** | dönmedi [8–dönmedi]\*, belirsiz |
| Kapalı koy | 4 [3–4], belirsiz | 4 [3–6], belirsiz | 4 [4–5], **yetmiyor** | dönmedi [6–dönmedi]\*, belirsiz |

*Yalnızca kış (Kasım–Mart) yağışları. "dönmedi": 10 gün içinde kuru düzeye inmedi. \* Grup ham veriyle sınanamadı (bazı günlerde 10'dan az istasyon); değer Aşama 4 modelinin aynı satırlardaki tahmini, hücre bu yüzden belirsiz.*

![Ham fazla risk ve modeller](../sekiller/g24_ham_model.png)

*Şekil 4. Tip × yağış gruplarında ham fazla risk (%95 aralık) ve iki modelin aynı satırlardaki tahmini.*

**Belirsiz hücrelerin nedeni.**
- **Dere/drenaj, 2,5–10 mm:** 0,01 ve 0,02 eşiklerinde 7 gün, 0,05 eşiğinde 3 gün. 3. gün fazla risk 0,041 [0,016–0,068].
- **Kapalı koy, küçük ve orta yağış:** eşiğe göre 3–6 gün.
- **Açık plaj, sezonun ilk büyük yağışı:** üç eşikte de 4 gün, ama ana eşikte bootstrap tekrarlarının yalnızca %69'u 3. günü aşıyor.

**Ham veri ile modeller.** Sınanabilir 15 grupta iki model ham fazla riske neredeyse aynı uzaklıkta: ortalama uzaklık Aşama 4 modelinde 0,0152, 4b modelinde 0,0156. Ham veri iki model arasında grup düzeyinde ayrım yapamıyor. Bazı gruplarda modeller toparlanmayı ham veriden geç buluyor; bu gruplarda ham veri esas alındı.

**Duyarlılık.**
- **Tipin ortak kuru oranı:** 12 hücrenin yalnızca birinin sınıfını değiştiriyor. Dere/drenaj 2,5–10 mm "yetmiyor" oluyor.
- **Katı kural:** açık plajdaki üç hücreyi "belirsiz"e çeviriyor. İki "yetmiyor" hücresi (dere/drenaj ve kapalı koy, büyük yağış) iki kuralda da aynı.

![Eşik duyarlılığı](../sekiller/g23_esik_duyarlilik.png)

*Şekil 5. Tip ve yağış senaryosuna göre medyan toparlanma günü, altı eşikte (4b modeli).*

Şekil 5, ana tablodan farklı olarak 4b modelinin tahminine dayanıyor. 4b modeline göre şu sonuçlar altı eşiğin hepsinde aynı:
- Küçük yağmurda açık plajlarda 72 saat yetiyor. Bu, ana tabloyla uyumlu.
- Kapalı koylarda 15 mm ve üstünde 72 saat yetmiyor. Ana tabloda (ham veri) kapalı koyun 10–25 mm hücresi ise belirsiz; raporda ham veri esas alınıyor.
- Daha çok yağış ve sezonun ilk yağışı süreyi uzatıyor.

### 6.4 İstasyon düzeyinde tekrarlanabilirlik

Bir istasyon özelliği gerçekse, verinin tek ve çift su yıllarından ayrı ayrı hesaplandığında benzer çıkmalı.

| Özellik | Tek / çift yarı Spearman |
|---|---|
| Kış kuru aşım oranı | 0,834 |
| Yaz kuru aşım oranı | 0,804 |
| Yağıştan sonraki 0–2. gün fazla riski | 0,802 |
| Yağıştan sonraki 3–6. gün fazla riski | 0,206 |
| Büyük yağışa tepki (42 istasyon) | 0,439 |
| Lojistik model: istasyon sabit etkisi | 0,862 |
| Lojistik model: istasyon × yağış etkisi | 0,602 |
| Lojistik model: istasyon × 4–10. gün etkisi | 0,300 |

**Bulgu:** istasyonlar yağmurdan hemen sonraki kirlenme düzeyinde tutarlı biçimde ayrışıyor (0,80), toparlanma hızında ayrışmıyor (0,21).
- Veri, bir istasyonun ne kadar kirli olduğunu ve yağmura ne kadar tepki verdiğini söyleyebiliyor.
- Yağmurdan sonra ne kadar sürede toparlandığını istasyon başına güvenilir biçimde söyleyemiyor.

Bu yüzden ana sonuç tip × yağış düzeyinde veriliyor. İstasyon için yalnızca tip ve kirlilik seviyesi veriliyor. Kirlilik seviyesi kış kuru oranına göre:

| Kirlilik seviyesi | Ölçüt | İstasyon |
|---|---|---|
| Düşük | kış kuru oranı < %2 | 165 |
| Orta | %2–7 | 191 |
| Yüksek | > %7 | 210 |
| Veri yetersiz | kış kuru günü < 30 | 130 |

### 6.5 Kümeleme

Üç tekrarlanabilir özellik (kış ve yaz kuru oranı, erken fazla risk) hesaplanabilen 500 istasyon kümelendi. Seçilen yöntem K-means, k = 3: siluet skoru 0,426, iki yarı uyumu ARI 0,581. Ward iki yarıda çok daha az kararlıydı (ARI 0,229).

| Küme | İstasyon | Kış kuru oranı (medyan) | Yaz kuru oranı (medyan) | Erken fazla risk (medyan) |
|---|---|---|---|---|
| Temiz, yağmura az tepki veren | 301 | 0,022 | 0,012 | 0,090 |
| Yağmurla kirlenen | 177 | 0,110 | 0,068 | 0,320 |
| Sürekli kirli | 22 | 0,559 | 0,591 | 0,189 |

**Kararlılık.** İki yarıda da kümelenen 345 istasyonun 287'si iki yarıda aynı kümeye düşüyor. Karışmanın çoğu "yağmurla kirlenen" küme ile komşuları arasında.

**Tiplerle ilişki** (498 istasyon; yüzdeler her tipin kümelere dağılımı):

| Küme | Açık plaj | Dere/drenaj | Kapalı koy |
|---|---|---|---|
| Temiz, yağmura az tepki veren | 176 (%82,2) | 89 (%53,0) | 34 (%29,3) |
| Yağmurla kirlenen | 37 (%17,3) | 62 (%36,9) | 78 (%67,2) |
| Sürekli kirli | 1 (%0,5) | 17 (%10,1) | 4 (%3,4) |

Ki-kare = 110,3, serbestlik derecesi 4, p < 0,0001; Cramér's V = 0,333. Kümeler tip bilgisini, koordinatı ya da istasyon adını kullanmadan kuruldu, yine de tipleri kısmen kendiliğinden ayırıyor. Bu, bağımsız doğrulanmamış istasyon tipleri için bağımsız bir destek; ama bir doğrulama değil, çünkü örtüşme orta düzeyde.

![Küme haritası](../sekiller/g26_kume_harita.png)

*Şekil 6. Kümelerin coğrafi dağılımı.*

22 sürekli kirli istasyonun 16'sı Orange ilçesinde. Long Beach City'nin 19 istasyonunun hepsi "yağmurla kirlenen" kümede.

**Kirlilik seviyesi ile küme.** İki sınıflama aynı kış kuru oranını kullanıyor ve çoğunlukla uyuşuyor. 34 istasyon yüksek kirlilikte olup temiz kümede, 6 istasyon düşük kirlilikte olup yağmurla kirlenen kümede. Uyuşmazlık, kümenin üç özelliğe, kirlilik seviyesinin ise yalnızca kış oranına dayanmasından geliyor. Temiz kümedeki yüksek kirlilikli istasyonların kış oranı sınırın biraz üstünde (medyan 0,099), yaz oranı (0,046) ve erken fazla riski (0,075) ise düşük.

### 6.6 Harita uygulaması

Sonuçlar, Streamlit ve Folium ile yazılmış bir karar destek prototipinde haritaya döküldü.
- **Veri:** uygulama yalnızca repodaki üç küçük özet tabloyu okuyor.
- **Seçimler:** yağış sınıfı, sezonun ilk yağışı ve istasyon arama. Arama, haritayı seçilen istasyona götürüyor ve açılır kutusunu açıyor. Kenar çubuğunda ana sonuç tablosunun özeti var: her hücrede sınıf işareti ve toparlanma günü (ör. "✓ 3 g", "? 7 g").
- **Görünümler:**
  - Kirlilik seviyesi (varsayılan): renk kış kuru oranına göre seviye. Plaja özel bilgi bu; açılır kutuda seçili yağış için tipin bekleme sonucu da var.
  - Önerilen bekleme: renk, tipin ana tablodaki toparlanma günü. Renkler sıralı bir skala: ≤3 gün yeşil, 4 gün sarı, 5–6 gün turuncu, 7–9 gün kırmızı, 10+ gün ya da dönmedi koyu kırmızı. İlk dört renk renk körlüğüne uygun Okabe–Ito paletinden. Belirsiz hücreler aynı gün renginde ama içi boş halka olarak çiziliyor. Gün sayısı olmayan istasyon gri. Kirliliği yüksek istasyonlar kalın koyu kenarla ayrılıyor.
- **Üst üste binen noktalar:** bir halkada toplanıyor. Halkanın renkleri içindeki istasyonların oranını gösteriyor; yakınlaştırınca noktalar ayrılıyor.
- **Açılır kutu:**
  - En üstte tek sonuç var: "72 saat YETİYOR", "72 saat YETMİYOR" ya da "Kesin sonuç yok".
  - Kirlilik seviyesi yüksekse sonucun hemen altında bir uyarı çıkıyor: yağmur olmasa bile ölçümlerin ne kadarının sınırı aştığı. Bu plajlarda "yetiyor" sonucu "Yağmurun etkisi 72 saatte geçiyor" diye, yeşil olmayan nötr bir renkle yazılıyor. Böylece "yetiyor", plajın temiz olduğu biçiminde okunmuyor.
  - Altında önce tip için sade bir genel öneri, sonra plajın kendi geçmişi (kirlilik seviyesi ve küme) geliyor. Kuru havada temiz bir plajın tipi 72 saatte toparlanmıyorsa bu ayrıca not ediliyor.
  - Kesin sonuç yoksa şu yazıyor: "Bu tip plajlarda [senaryo] sonrası ne kadar beklenmesi gerektiği veriden kesin olarak çıkmıyor." Ana eşikteki tahmin 3 günü aşıyorsa okuyucu 72 saatten fazla beklemeye ve resmî uyarıları takip etmeye yönlendiriliyor. Bu hücrelerde gün sayısı verilmiyor.
  - Güven aralığı, eşikler ve "Bekleme süresi bu istasyonun tipine ait grup sonucudur; tek tek istasyonların toparlanma süresi veride güvenilir biçimde ölçülemedi" notu en altta küçük yazıyla duruyor.
- **"Nasıl okunur?":** kenar çubuğundaki kısa bölüm, "72 saat yetiyor"un yağmurun eklediği riskin 3 günde geçtiği anlamına geldiğini, plajın güvenli olduğu anlamına gelmediğini söylüyor. Aynı tipteki plajların bekleme görünümünde neden aynı rengi aldığını da açıklıyor: tek tek plajların toparlanma süresi veride güvenilir biçimde ölçülemedi.

![Önerilen bekleme, büyük yağış](../sekiller/g29_uygulama_buyuk_yagis.png)

*Şekil 7. Önerilen bekleme görünümü, büyük yağış senaryosu. Renk tipin toparlanma günü; kümelerin halkası içindeki istasyonların gün rengi oranını, kenar çubuğundaki tablo her hücrenin sınıfını ve gününü gösteriyor.*

![Açılır kutu](../sekiller/g30_uygulama_acilir_kutu.png)

*Şekil 8. Kirliliği yüksek bir açık plaj istasyonunun (Santa Monica Pier) hafif yağmur senaryosundaki açılır kutusu: başlık nötr, altında kirli plaj uyarısı. Haritada kirliliği yüksek istasyonlar kalın koyu kenarlı, belirsiz sonuçlar içi boş halka.*

## 7. Tartışma

### 7.1 Bulguların anlamı

72 saat kuralı ortalama bir plaj için kabaca doğru. Tipik istasyon 3. günde kuru düzeye dönüyor ve resmî uyarılar da son yağıştan medyanda 3 gün sonra kaldırılıyor. Ama tek tip süre iki farklı durumu gizliyor:
- **Küçük ve orta yağmurdan sonra açık plajlar:** 72 saat yetiyor; 2,5–10 mm'de toparlanma aralığı 2–3 gün.
- **Büyük yağmurdan sonra bütün tipler:** 72 saat yetmiyor. Dere ağızlarında büyük yağmurdan sonra fazla risk 10 gün içinde kuru düzeye inmiyor.
- **Küçük ve orta yağmurdan sonra dere ağızları ve kapalı koylar:** sonuç belirsiz. Ana eşikte toparlanma 4–7 gün sürüyor, ama sınıf eşiğe göre değişiyor. Bu yüzden "yetmiyor" denemez; "kesin değil, eğilim 3 günden uzun" denebilir.

Model sonuçları aynı yönde. Kuralın kullanmadığı üç bilgi tahmini belirgin biçimde iyileştiriyor:
- istasyonun kendi kirlilik geçmişi,
- son ölçümün sonucu,
- yağmurun miktarı.

Kuralın en büyük zayıflığı, kuru günlerdeki aşımların çoğunu hiç görmemesi. Bu aşımlar kirli istasyonlarda toplanıyor. Toparlanma ile güvenlik arasındaki fark da buradan geliyor: 72 saat kuralı yalnızca yağmurun eklediği riski ele alıyor. Kirliliği yüksek bir plajda yağmurun etkisi 3 günde geçse bile su kuru havada da sık sık kirli.

İstasyon düzeyindeki bulgu yöntemsel olarak önemli. Bir istasyonun kirlilik düzeyi ve yağmura ilk tepkisi tekrarlanıyor; geç toparlanması tekrarlanmıyor. İstasyon başına "X günde toparlanır" diye bir sonuç vermek bu yüzden veriyle desteklenmiyor. İstasyon bazında farklılaştırılmış bir bekleme süresi, eldeki ölçüm sıklığıyla güvenilir biçimde kurulamaz.

### 7.2 Literatürle karşılaştırma

<!-- kontrol: dis kaynak -->

- **UCLA IoES (2013):** sonuçlarımız bu çalışmayla en yakın uyumu gösteriyor. O çalışma da 3 gün kuralının kapalı plajlar ve drenaj etkili plajlar için yetersiz olduğunu, açık plajların ancak çok şiddetli yağışta standardı aştığını buldu. Bu proje aynı yönü eyalet ölçeğinde, 29 sezonla ve istasyon içi kuru referansla görüyor. Dere ağızları ve kapalı koylarda küçük ve orta yağmurdaki sonucu ise eşiğe bağlı buluyor; bu hücreler belirsiz.
- **Ackerman ve Weisberg (2003):** bu çalışmada da bakteri genellikle üç gün içinde standart altına inerken daha büyük fırtınalarda etki daha belirgindi. Yağış miktarının toparlanmayı uzatması bizim bulgumuzla uyumlu. Bir fark var: Ackerman ve Weisberg öncesindeki kuru dönemin etkisini küçük buldu. Bu projede sezonun ilk yağışı, özellikle büyük yağışta, toparlanmayı uzatıyor; ama bu veri az olduğu için bu hücreler belirsiz kaldı.
- **Noble ve ark. (2003):** kentsel akış çıkışlarına yakın kıyılarda fırtına sonrası aşımın çok daha yaygın olduğunu gösterdi. Dere/drenaj noktalarının büyük yağmurdan sonra 10 gün içinde toparlanmaması bununla tutarlı.
- **Arnold ve ark. (2017):** gösterge bakterilerin yağıştan sonra hastalıkla güçlü biçimde ilişkili olduğunu buldu. Bu, yağış sonrası aşım olasılığını sonuç ölçüsü olarak kullanmayı destekliyor. Aynı çalışma kuru havada da sağlık riskini gösterdi. Kuru günlerdeki aşımlar da önemsiz değil.
- **Searcy ve Boehm (2023):** veriye dayalı modellerin ROC eğrisi altı alanda kalıcılık modelini geçtiğini iki noktada gösterdi. Bu projede de modeller hem 72 saat kuralını hem son ölçüm yöntemini (kalıcılığın karşılığı) geçiyor, ve bunu 696 istasyonda yapıyor.

<!-- kontrol: son -->

### 7.3 Uygulamaya yönelik öneri

Bu öneriler aşım olasılığına dayanıyor; bir plajın güvenli ya da güvensiz olduğu anlamına gelmiyor.

1. **Tip ve yağış miktarına göre farklılaştırma:** açık plajlarda küçük ve orta yağmurdan sonra 72 saat yeterli görünüyor. Büyük yağmurdan sonra bütün tiplerde daha uzun bir süre ya da ölçüme dayalı bir kaldırma koşulu düşünülmeli.
2. **Geçmiş ölçümü kullanan bir tahmin:** istasyonun kirlilik geçmişini ve son ölçümünü kullanan bir model, kuru günlerdeki aşımları da kapsayan bir erken uyarı sağlayabilir. Model laboratuvar gecikmesine dayanıklı: 2 günlük gecikme kazancı az düşürüyor.
3. **İstasyona özel bekleme süresi vermeme:** istasyon düzeyinde yalnızca kirlilik seviyesi ve tip bilgisi verilmeli. Toparlanma süresi tipin grup sonucundan alınmalı ve belirsizliğiyle birlikte sunulmalı.
4. **Belirsiz hücrelerde ölçüm:** dere ağızları ve kapalı koylarda küçük ve orta yağmurdan sonra eğilim 3 günden uzun ama sonuç kesin değil. Bu durumlarda uyarının kaldırılması bir ölçüme bağlanabilir.
5. **Kirlilik seviyesini ayrıca bildirme:** toparlanma güvenli demek olmadığı için, kirliliği yüksek plajlarda yağmurdan bağımsız bir uyarı ya da bilgi notu düşünülmeli.

## 8. Sınırlılıklar

En önemlilerinden başlayarak:

1. **Toparlanma süresi istasyon düzeyinde ölçülemiyor.** Geç toparlanma özellikleri tekrarlanmıyor (Spearman 0,21 ve 0,30). Sonuçlar grup düzeyinde geçerli.
2. **Yalnızca kış yağışları.** Ana sonuç tablosu Kasım–Mart satırlarından kuruldu. Yaz yağışları ve yalnızca yazın ölçülen istasyonlar için sonuç yok.
3. **Art arda yağışlı dönemler incelenmedi.** 89.658 satır bağımsız olay penceresine girmediği için dışarıda. Sonuçlar yalnızca öncesinde kuru gün olan bağımsız yağışlar için.
4. **İstasyon tipleri bağımsız doğrulanmadı.** Tipler OpenStreetMap ve yapay zekâ destekli uydu incelemesiyle belirlendi. Uydu kararı OSM önerisinden farklı çıkan 56 istasyon ikinci incelemeden geçmedi. Kümelerin tiplerle orta düzeyde örtüşmesi bir destek, doğrulama değil.
5. **Sonuç eşiğe bağlı.** Dere ağızları ve kapalı koylarda küçük ve orta yağmurdaki sınıf, 0,02 eşiğinin seçimine bağlı. Göreli ölçü başka istasyonları ve daha uzun süreleri seçiyor. Ana ölçü olarak mutlak farkın seçilmesi yorumsal bir karar.
6. **Sezonun ilk yağışı için veri az.** Bu sütunun üç hücresi de belirsiz; ikisi ham veriyle sınanamadı.
7. **Takip örnekleri.** Aşımdan sonra ölçüm daha sık yapılıyor (kuru havada aşımdan sonra 1–3 gün içinde yeniden ölçüm oranı %56,3, aşım yokken %23,8). Bu, yağış sonrası oranı yukarı çekebilir. Şüpheli ölçümler çıkarıldığında 3. gün farkı 0,033'ten 0,023'e iniyor; tipik istasyon sonucu değişmiyor.
8. **Yağış verisi.**
   - Yağış en yakın NOAA istasyonlarından geliyor; plajdaki gerçek yağış farklı olabilir.
   - Sabah okumalarının gün kayması yalnızca sınanabilen kaynaklarda düzeltildi.
   - 17 istasyon yağışla eşleşmedi.
9. **Saat bilgisi yok.** "72 saat" "3. gün" olarak yaklaşıklandı. Satırların %45'inde saat bilgisi yok.
10. **Mekânsal bağımlılık.** Komşu plajlar aynı fırtınayı paylaşıyor. Bootstrap istasyonları ve fırtınaları yeniden örnekliyor, ama istasyonlar arası korelasyonu tam olarak modellemiyor.
11. **Zaman içinde değişim.** Kuru referansın kurala üstünlüğü yıllar içinde azalıyor. Aşım odds'u on yılda yaklaşık %19 düşüyor (odds oranı 0,81). Ölçülen istasyonlar ve ölçüm sıklığı da değiştiği için bu, suyun temizlendiğinin kanıtı değil.
12. **Veri kodlaması.**
    - Yöntem ve birim alanları birbirini tutmuyor.
    - Orange'daki 5.131 satır belirsiz kaldı.
    - ddPCR ölçümleri kullanılmadı.
13. **Uyarı verisi eksik.** Uyarı kayıtları her yağışı kapsamıyor ve %33'ünde neden belirtilmemiş. Sonuçlarla karşılaştırma için uygun, "uyarı yoksa yağış yoktu" demek için değil.
14. **Bu bir prototip.** Harita uygulaması kullanıcılarla sınanmadı ve resmî plaj uyarılarının yerine geçmez.

## 9. Sonuç ve gelecek çalışmalar

### 9.1 Sonuç

1. **Toparlanma:** tipik istasyon 3. günde kuru düzeye dönüyor, ama bu tip ve yağışa göre değişiyor. Açık plajlarda küçük ve orta yağmurdan sonra 72 saat yetiyor. Büyük yağmurdan sonra üç tipte de yetmiyor. Dere ağızlarında ve kapalı koylarda küçük ve orta yağmurdaki sonuç eşiğe bağlı (belirsiz). Toparlanma, yağmurun eklediği riskin kuru düzeye inmesi demek; kirliliği yüksek plajlarda bu, suyun temiz olduğu anlamına gelmiyor.
2. **Tahmin:** veriye dayalı modeller 72 saat kuralından 29 sezonun hepsinde daha iyi. Aynı yanlış alarm oranında yağış sonrası aşımların %88–89'unu yakalıyorlar; kural %67'sini yakalıyor.
3. **İstasyon düzeyi:** istasyonun kirlilik düzeyi ve yağmura ilk tepkisi tekrarlanıyor, toparlanma hızı tekrarlanmıyor. Toparlanma süresi grup düzeyinde verilmeli.
4. **Gruplar:** veriden üç küme çıkıyor: temiz, yağmurla kirlenen ve sürekli kirli. Bu kümeler istasyon tiplerini kısmen kendiliğinden ayırıyor (Cramér's V = 0,333).

### 9.2 Gelecek çalışmalar

- **Bağımsız tip doğrulaması:** istasyon tiplerinin bir uzmanca ya da sahada doğrulanması.
- **Diğer yağışlar:** yaz yağışlarının ve art arda yağışlı dönemlerin ayrı modellenmesi.
- **Ölçüm sıklığı:** istasyon düzeyinde toparlanmayı ölçebilmek için yağmurdan sonraki 3–7. günlerde daha sık ölçüm.
- **Gerçek zamanlı tahmin:** modelin günlük çalışan bir sisteme dönüştürülmesi ve sonuçlarının resmî uyarılarla ileriye doğru karşılaştırılması.
- **Daha zengin girdiler:** dere debisi, dalga ve gelgit verisinin eklenmesi.
- **ddPCR:** ddPCR ölçümlerinin kendi eşiğiyle ayrı analizi.

## 10. Kaynakça

<!-- kontrol: dis kaynak -->

Ackerman, D. ve Weisberg, S. B. (2003). Relationship between rainfall and beach bacterial concentrations on Santa Monica Bay beaches. *Journal of Water and Health*, 1(2), 85–89. https://doi.org/10.2166/wh.2003.0010

Arnold, B. F., Schiff, K. C., Ercumen, A., Benjamin-Chung, J., Steele, J. A., Griffith, J. F., Steinberg, S. J., Smith, P., McGee, C. D., Wilson, R., Nelsen, C., Weisberg, S. B. ve Colford, J. M. (2017). Acute illness among surfers after exposure to seawater in dry- and wet-weather conditions. *American Journal of Epidemiology*, 186(7), 866–875. https://doi.org/10.1093/aje/kwx019

Bergmeir, C. ve Benítez, J. M. (2012). On the use of cross-validation for time series predictor evaluation. *Information Sciences*, 191, 192–213. https://doi.org/10.1016/j.ins.2011.12.028

California Code of Regulations, Title 17, §7958. Bacteriological standards. https://www.law.cornell.edu/regulations/california/17-CCR-7958

California Assembly Bill 411 (Wayne), Chapter 765, Statutes of 1997. https://www.waterboards.ca.gov/water_issues/programs/beaches/beach_water_quality/docs/ab-411-bill-19971008-chaptered.pdf

Helsel, D. R. (2012). *Statistics for censored environmental data using Minitab and R* (2. baskı). Wiley.

Noble, R. T., Weisberg, S. B., Leecaster, M. K., McGee, C. D., Dorsey, J. H., Vainik, P. ve Orozco-Borbón, V. (2003). Storm effects on regional beach water quality along the southern California shoreline. *Journal of Water and Health*, 1(1), 23–31. https://doi.org/10.2166/wh.2003.0004

Roberts, D. R., Bahn, V., Ciuti, S., Boyce, M. S., Elith, J. ve ark. (2017). Cross-validation strategies for data with temporal, spatial, hierarchical, or phylogenetic structure. *Ecography*, 40(8), 913–929. https://doi.org/10.1111/ecog.02881

Searcy, R. T. ve Boehm, A. B. (2023). Know before you go: Data-driven beach water quality forecasting. *Environmental Science & Technology*, 57(46), 17930–17939. https://doi.org/10.1021/acs.est.2c05972

UCLA Institute of the Environment and Sustainability (2013). *Los Angeles County and Orange County beach water quality: A re-evaluation of the 3-day rule.* Heal the Bay için hazırlanan lisans uygulama projesi (öğrenciler: M. Alvarado, K. Alvarez, M. Anderson, A. Arnold, S. Lomonico, J. Slater, L. Tsukayama; danışman: M. Gold). https://www.ioes.ucla.edu/project/los-angeles-county-and-orange-county-beach-water-quality-a-re-evaluation-of-the-3-day-rule

U.S. Environmental Protection Agency (1986). *Ambient water quality criteria for bacteria – 1986* (EPA 440/5-84-002). Washington, DC.

U.S. Environmental Protection Agency (2012). *Recreational water quality criteria* (EPA 820-F-12-058). Washington, DC.

**Veri kaynakları:** BeachWatch (California Open Data Portal); NOAA GHCN-Daily; OpenStreetMap katkıcıları (ODbL), Geofabrik Kaliforniya dosyası; Esri World Imagery.

<!-- kontrol: son -->

## Ek A. Kodun ve verinin tekrar üretilmesi

Kurulum, veri indirme ve betiklerin çalıştırma sırası [README.md](../README.md) dosyasında.
- **Betikler:** `betikler/00`–`32`.
- **Testler:** `python -m pytest testler`.
- **Harita uygulaması:** proje kökünden `streamlit run uygulama/harita.py`.
- **Tekrar üretilebilirlik:** eşikler ve tohumlar `betikler/ayarlar.py` içinde. Ara tablolar anahtar sütunlara göre sıralanarak kaydediliyor; böylece bootstrap aynı tohumla aynı sonucu veriyor.
- **Veri:** ham ve ara veri repoda yok. Kaynak veriler güncellenebildiği için bugün indirilen dosyalarla sayılar birebir çıkmayabilir.

## Ek B. Diğer şekiller

Metinde kullanılmayan şekiller `sekiller/` klasöründe:
- **Yağış eşleştirme:** [g3](../sekiller/g3_eslesme_harita.png) eşleşme haritası.
- **Kuru referans ve gün eğrisi:**
  - [g4](../sekiller/g4_kuru_referans_kis_yaz.png) kış ve yaz kuru referansı,
  - [g5](../sekiller/g5_gun_egrisi.png) Aşama 2 gün eğrisi,
  - [g5b](../sekiller/g5_yagis_miktari.png) yağış miktarına göre,
  - [g5c](../sekiller/g5_ilk_yagis.png) sezonun ilk yağışı,
  - [g6](../sekiller/g6_onceki_olcum.png) olay öncesi ölçüm,
  - [g7](../sekiller/g7_iyilesme_gunu.png) iyileşme günü.
- **Aşama 3 kontrolleri:** [g8](../sekiller/g8_hizalama.png) yağış günü hizalaması, [g9](../sekiller/g9_takip.png) takip örneği, [g10](../sekiller/g10_duyarlilik.png) duyarlılık.
- **Modeller:**
  - [g12](../sekiller/g12_kiyas_kalibrasyon.png) ve [g13](../sekiller/g13_kiyas_sezon.png) kıyas yöntemleri,
  - [g14](../sekiller/g14_lojistik_kalibrasyon.png) ve [g15](../sekiller/g15_lojistik_odds.png) lojistik model,
  - [g17](../sekiller/g17_shap.png) SHAP.
- **Toparlanma:**
  - [g19](../sekiller/g19_toparlanma.png) ve [g20](../sekiller/g20_fazla_risk.png) istasyon bazında toparlanma,
  - [g21](../sekiller/g21_istasyon_egimi.png) istasyona özel etkiler,
  - [g22](../sekiller/g22_olcu_kuru_seviye.png) ölçü ve kuru seviye.
- **Kümeleme:** [g25](../sekiller/g25_kume_siluet.png) siluet ve kararlılık.
- **Uygulama:** [g27](../sekiller/g27_uygulama_bekleme.png) ve [g28](../sekiller/g28_uygulama_kirlilik.png) uygulamanın diğer görünümleri, [g32](../sekiller/g32_uygulama_orta_yagis.png) orta yağmur senaryosu, [g31](../sekiller/g31_uygulama_kesin_sonuc_yok.png) "kesin sonuç yok" açılır kutusu.

## Ek C. Sayı kontrol listesi

<!-- kontrol: dis kaynak -->

Rapordaki sayılar `betikler/33_rapor_kontrol.py` ile otomatik olarak karşılaştırıldı. Sonuç [cikti/asama6/rapor_kontrol.md](../cikti/asama6/rapor_kontrol.md) dosyasında; her sayı satır numarası ve bağlamıyla listeleniyor. Kısa teslim raporu ([teslim_raporu.md](teslim_raporu.md)) aynı betikle denetlendi (`python betikler/33_rapor_kontrol.py teslim`); sonucu [cikti/asama6/teslim_kontrol.md](../cikti/asama6/teslim_kontrol.md).

**Yöntem:**
- Rapordaki her sayı önce `cikti/` altındaki bütün çıktı dosyalarında, bulunamazsa aşama raporlarında arandı.
- Ondalıklı sayılarda kaynaktaki değerin, rapordaki basamak sayısına yuvarlanınca aynı sonucu vermesi istendi.
- Yüzdeler, kaynakta oran (0,88) ya da yüzde (88) olarak arandı.
- Literatür, kaynakça ve dış ölçütlerin (AB 411, EPA) sayıları denetlenmedi, çünkü yayınlardan geliyorlar.

| Kontrol | Sonuç |
|---|---|
| Çıktı dosyalarında bulunan sayı | 561 |
| Yalnızca aşama raporlarında bulunan sayı | 15 |
| Bulunamayan sayı | 0 |
| Uydurma sayı denemesi, 11 değer | 4–5 basamaklı ondalıklar ve büyük tam sayılardan oluşan 7 değer bulunamadı; 131.150, %71, 17 ve 0,47 rastlantıyla eşleşti |
| Tam sayı ve yüzdelerin anlamı, elle | Kontrol edilen değerlerin hepsi aşama raporlarında aynı anlamda geçiyor |
| Yöntem değerleri (pencereler, eşikler, tekrar sayıları), elle | `betikler/ayarlar.py` ile aynı |

**Sınır:** otomatik denetim, bir sayının kaynakta geçtiğini gösteriyor; aynı anlamda geçtiğini göstermiyor. Ondalıklı sayılarda rastlantı olasılığı düşük. Küçük tam sayılar ve yüzdeler ise neredeyse her zaman bir yerde eşleşiyor. Uydurma sayı denemesi bunu gösteriyor. Bu yüzden tam sayılar ve yüzdeler ayrıca elle kontrol edildi: tip sayıları, uyarı dönemleri, takip örneği oranları, küme sayıları ve kalibrasyon değerleri.

<!-- kontrol: son -->
