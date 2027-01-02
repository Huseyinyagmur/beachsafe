# Kaliforniya plajlarında yağmur sonrası 72 saat kuralı: veriye dayalı bir değerlendirme

**Hüseyin Mert Yağmur (231118009)**\
Veri Madenciliği ve Bilgi Keşfi Dönem Projesi\
Dr. Öğr. Üyesi Alper Talha Karadeniz\
Samsun Üniversitesi, Yazılım Mühendisliği\
02.02.2027

## 1. Özet

Kaliforniya'da sağlık kurumları yağmurdan sonra halka 72 saat denize girmemesini öneriyor. Bu süre plajın türüne ve yağmurun miktarına göre değişmiyor. Bu çalışma, tek tip kuralın ölçümlerle uyuşup uyuşmadığını sınıyor.

Veri olarak BeachWatch programının 1998–2026 Enterococcus ölçümlerini, NOAA günlük yağış verisini, OpenStreetMap kıyı verisini ve uydu görüntülerini kullandık. Temizlik ve eşleştirmeden sonra 696 istasyonda 597.981 istasyon-gün kaldı. Her yağış sonrası ölçümü, aynı istasyonun kendi kuru hava aşım oranıyla karşılaştırdık. İstasyonları açık plaj, dere/drenaj ağzı ve kapalı koy olarak üç tipe ayırdık. Cezalı lojistik regresyon ve LightGBM modellerini, her yağış sezonunu bir kez dışarıda bırakarak sınadık.

Ana bulgular:
- Modeller aşımı 72 saat kuralından daha iyi tahmin ediyor: 29 sezonun hepsinde hata daha düşük.
- Açık plajlarda küçük ve orta yağmurdan sonra 72 saat yetiyor.
- Büyük yağmurdan (≥25 mm) sonra üç tipte de yetmiyor.
- Dere ağızlarında ve kapalı koylarda küçük ve orta yağmurdaki sonuç belirsiz: eğilim 3 günden uzun, ama sınıf eşiğe göre değişiyor.
- İstasyonların kirlilik düzeyi veride tekrarlanıyor, toparlanma hızı tekrarlanmıyor. Bu yüzden sonucu plaj tipi ve yağış düzeyinde veriyoruz.

Toparlanma, plajın güvenli olduğu anlamına gelmiyor. Kirliliği yüksek plajlarda su kuru havada da sık sık sınırı aşıyor.

## 2. Giriş ve araştırma soruları

Yağmur, kentsel yüzeylerdeki dışkı kaynaklı bakteriyi yağmur suyu kanalları ve derelerle denize taşıyor. Güney Kaliforniya'da yağmur suyu sistemi kanalizasyondan ayrı; kentsel akış arıtılmadan denize ulaşıyor. İlçe sağlık kurumları bu yüzden belirli bir miktarın üstündeki yağmurdan sonra genel bir "yağmur uyarısı" yayımlıyor ve 72 saat su temasından kaçınmayı öneriyor.

Kuralın bir avantajı var: laboratuvar sonucunu beklemiyor. Bakteri ölçümünün sonucu 18–96 saat sonra çıkıyor, bu arada yüzücüler suya girmiş oluyor. Ama kural plajın türüne ve yağmurun büyüklüğüne göre değişmiyor ve iki yönde hata yapabilir:
- **Gereğinden kısa:** büyük yağmurdan sonra ve dere ağızlarında su 72 saatten sonra da kirli kalabilir.
- **Gereğinden uzun:** küçük yağmurdan sonra açık plajlar daha erken kuru hava düzeyine dönebilir. Gereksiz uyarı, uyarılara güveni azaltır.

Araştırma soruları:
1. **Toparlanma:** Yağmurdan sonra aşım olasılığı 3. günde kuru hava düzeyine dönüyor mu? Bu, plaj tipine ve yağış miktarına göre nasıl değişiyor?
2. **Tahmin:** Geçmiş ölçümleri, yağışı ve istasyon bilgisini kullanan bir model aşımı 72 saat kuralından daha iyi tahmin ediyor mu?
3. **İstasyon düzeyi:** Tek tek istasyonların toparlanma süresi veriden güvenilir biçimde ölçülebiliyor mu?
4. **Gruplar:** İstasyonlar veriye dayalı gruplara ayrılıyor mu, bu gruplar plaj tipleriyle örtüşüyor mu?

## 3. Literatür

**Ackerman ve Weisberg (2003)** Santa Monica Körfezi'ndeki 20 istasyonda beş yıllık günlük fekal koliform ölçümlerini yağışla karşılaştırdı. 25 mm'den büyük her fırtınada bakteri arttı, 2,5 mm'nin altındaki fırtınalarda etki görülmedi. Bakteri düzeyi genellikle üç gün içinde standartların altına indi. Fırtına öncesindeki kuru dönemin uzunluğu ilişkiyi az etkiledi.

**Noble ve ark. (2003)** Güney Kaliforniya kıyısında bir fırtınadan sonra bölgesel örnekleme yaptı. Özete göre kuru havada kıyının %6'sı, fırtınadan sonra %60'ı standartları aşıyordu. Kentsel akış çıkışlarına yakın kıyılarda bu oran %90'ın üstündeydi.

**UCLA Çevre ve Sürdürülebilirlik Enstitüsü (2013)** Heal the Bay için hazırlanan bir öğrenci projesi. Los Angeles ve Orange ilçelerindeki 32 plajı açık, kapalı ve drenajdan etkilenen olarak üç tipe ayırdı. 3 gün kuralının kapalı ve drenaj etkili plajlar için yetersiz olduğunu, açık plajların ancak çok şiddetli yağışta standardı aştığını buldu.

**Arnold ve ark. (2017)** San Diego'da 654 sörfçüyü iki kış izledi. Deniz suyuyla temas kuru havada da hastalık sıklığını artırdı, yağmurdan sonra bu artış daha büyüktü. Sudaki gösterge bakteriler hastalıkla yalnızca yağışlı havada güçlü biçimde ilişkiliydi. Bu bulgu, yağış sonrası Enterococcus aşımını sonuç ölçüsü olarak kullanmayı destekliyor.

**Searcy ve Boehm (2023)** iki Kaliforniya noktasında aşımı üç gün önceden tahmin eden yaklaşık 400 model kurdu. Özete göre modeller, bir önceki ölçümü tekrarlayan "kalıcılık" modeline göre benzer duyarlılık ve özgüllük, ama daha yüksek ROC eğrisi altı alan verdi; performansları anlık tahmin (nowcast) modellerine benzerdi.

**Bu projenin farkı:**
- **Kapsam:** önceki çalışmalar bir körfezi, iki ilçeyi ya da iki noktayı inceliyor. Bu proje eyalet genelinde 696 istasyon ve 29 yağış sezonu kullanıyor.
- **İstasyon içi karşılaştırma:** her yağış sonrası ölçüm aynı istasyonun kendi kuru oranıyla karşılaştırılıyor. Kirli istasyonlar böylece ortalamayı bozmuyor.
- **Plaj tipi:** tipler bütün istasyonlar için harita verisi ve uydu görüntüsüyle belirlendi.
- **Doğrulama:** modeller yağış sezonuna göre dışarıda bırakılarak sınandı (Roberts ve ark., 2017; Bergmeir ve Benítez, 2012).
- **İstasyon düzeyinin sınanması:** istasyon özelliklerinin verinin iki ayrı yarısında tekrarlanıp tekrarlanmadığına bakıldı.

## 4. Veri ve yöntem

### 4.1 Kaynaklar ve temizlik

Dört kaynak kullandık:
- **BeachWatch (California Open Data):** su kalitesi ölçümleri, istasyon koordinatları ve resmî uyarılar. Uyarılar modele girdi olarak verilmedi, yalnızca sonuçları karşılaştırmak için kullanıldı.
- **NOAA GHCN-Daily:** günlük yağış.
- **OpenStreetMap:** dere, drenaj, liman, mendirek ve kıyı çizgisi; istasyon tipi önerisi için.
- **Esri World Imagery:** 242 istasyonun uydu görüntüsü; tipin ikinci kontrolü için.

Enterococcus satırlarını ham dosyadan değiştirmeden çıkarıp adım adım temizledik:

| Adım | Kalan satır |
|---|---|
| Enterococcus satırı | 752.337 |
| ddPCR ölçümleri çıkarıldı | 737.166 |
| Boş, 1998 öncesi veya gelecek tarih çıkarıldı | 732.983 |
| Nicel olmayan kodlar çıkarıldı | 732.277 |
| Kayıp veri kodu olan negatif sonuçlar çıkarıldı | 732.222 |
| Tekrar ve kalite kontrol örnekleri çıkarıldı | 731.975 |
| Birebir aynı kayıtlar teke indirildi | 731.830 |
| İstasyon-gün tablosu | 721.723 |

*Tablo 1. Temizlik adımları.*

"<" işaretli sansürlü değerleri hiçbir zaman aşım saymadık, çünkü gerçek değer bildirilen sınırın altında (Helsel, 2012). ddPCR ölçümleri 104 sınırıyla karşılaştırılamadığı için çıkarıldı.

### 4.2 Birleştirme

Her plaj istasyonuna en yakın NOAA istasyonlarından birleşik bir yağış serisi kurduk. Ana kaynak, istasyonun ölçüm döneminde %70 kapsamı geçen en yakın istasyon (en fazla 20 km); boş günler sırayla diğer adaylardan dolduruldu. 725 istasyonun 708'i eşleşti, ortalama mesafe 7,9 km. Deniz plajı suyunu ölçmeyen 12 istasyonu (dere içi tatlı su, kıyıdan uzak kanal, Meksika) ana analizden çıkardık; 696 istasyon kaldı.

Model veri setinde 597.981 istasyon-gün ve 47.142 aşım var. Bunların 468.472'si kuru gün (aşım oranı 0,060), 129.509'u yağış sonrası 0–10. gün (aşım oranı 0,148). Art arda yağışlı dönemlerdeki 89.658 satır bağımsız bir olay penceresine girmediği için dışarıda kaldı.

### 4.3 Hedef değişken ve 104 sınırı

Bir istasyon-gün, Enterococcus 100 ml'de 104'ü aşarsa "aşım" sayıldı. Kaliforniya'da 1997 tarihli AB 411 yasası kıyı plajlarının izlenmesini zorunlu kıldı; uygulama yönetmeliği (17 CCR §7958) Enterococcus için tek örnek standardını 104/100 ml koyar. EPA (1986) kriterleri de yoğun kullanılan yüzme alanlarında tek örnek üst sınırını 104/100 ml olarak verir. Bu değer, 1000 yüzücüde 19 gastroenterit vakası kabul edilebilir risk düzeyinden türetilmiştir.

### 4.4 Tanımlar ve toparlanma

- **Kuru gün:** ölçüm günü dahil son 7 günde ≥1 mm yağış yok.
- **Yağış olayı:** ≥2,5 mm'lik bir günle başlıyor; bağımsız sayılması için öncesindeki 3 gün kuru olmalı.
- **Gün:** 0. gün olay bitiş günü. Saat bilgisi satırların %45'inde olmadığı için "72 saat" burada "3. gün" demek.
- **Sezonun ilk yağışı:** olaydan önce en az 60 kuru gün.
- **Kuru seviye:** istasyonun kendi kış kuru günlerindeki aşım oranı.

**Fazla risk**, gün k'daki aşım oranı eksi istasyonun kuru seviyesi. **Toparlanma günü**, grubun fazla riskinin ilk kez 0,02'nin altına düştüğü gün. Ana sonuçta model kullanmadık, ham ölçümleri kullandık. Gruplar tip × olay yağışı (2,5–10 / 10–25 / ≥25 mm) × sezonun ilk yağışı mı. Belirsizliği tip içinde istasyonları yeniden örnekleyerek (1000 tekrar) ölçtük.

Bir hücre şu durumda **"72 saat yetiyor"** sınıfına girdi: 0,01, 0,02 ve 0,05 eşiklerinin hepsinde toparlanma günü en çok 3, ve ana eşikte bootstrap tekrarlarının en az %90'ı da öyle. "Yetmiyor" aynı koşulların ters yönü, diğerleri "belirsiz".

**Toparlanma güvenli demek değil.** Toparlanma, yağmurun eklediği riskin istasyonun kendi kuru hava düzeyine inmesi. Kirliliği yüksek istasyonlarda kış kuru günlerindeki aşım oranı %7'nin üstünde. Böyle bir istasyon 3. günde toparlanmış olabilir, ama suyu kuru havada da sık sık sınırı aşıyor. Toparlanma günü bu yüzden her zaman kirlilik seviyesiyle birlikte okunmalı.

### 4.5 İstasyon tipleri

Üç tip tanımladık: açık plaj, dere/drenaj ağzı ve kapalı koy. Ölçülen kirliliği tip kararında kullanmadık, çünkü tip daha sonra kirliliği açıklamak için kullanılıyor.
1. **OpenStreetMap önerisi:** 150 m içinde dere, kanal ya da boru ağzı varsa dere/drenaj; liman ya da koy içindeyse veya denize bakışı kapalıysa kapalı koy; diğerleri açık plaj. Çelişkili ya da sınıra yakın 212 istasyon işaretlendi.
2. **Uydu görüntüsü:** işaretli istasyonlara ve rastgele 30 istasyona yapay zekâ (Claude) destekli uydu incelemesi yapıldı. Rastgele örnekte iki yöntem 30 istasyonun 25'inde uyuştu.
3. **İsim kuralı:** "Zero Point" geçen istasyonlar drenaj ya da derenin denize döküldüğü noktada ölçüyor ve dere/drenaj sayıldı.
4. **Plaj dışı kuralı:** deniz suyunu ölçmeyen 12 istasyon çıkarıldı.

Sonuçta 282 açık plaj, 238 dere/drenaj, 172 kapalı koy ve 4 belirsiz istasyon var.

### 4.6 Modeller ve doğrulama

Kıyas yöntemleri: 72 saat kuralı, son ölçüm (kalıcılık modelinin karşılığı) ve istasyonun kuru referansı.

**Lojistik regresyon** girdileri: yağış sonrası gün (kübik spline), olay yağışının logaritması, olay öncesi kuru gün sayısı, sezonun ilk yağışı, mevsim, tip, ilçe, yıl, önceki ölçümün sonucu ve yaşı, takip örneği şüphesi ve gün etkileşimleri. İstasyon katsayılarına L2 cezası verdik; cezayı eğitim sezonları içinde çapraz doğrulamayla seçtik. **LightGBM** aynı girdileri kullanıyor.

Sızıntıyı önlemek için kuru referans gibi çok yıllık özetleri yalnızca eğitim sezonlarından hesapladık. Tek tek geçmiş ölçümleri yalnızca 1 günlük laboratuvar gecikmesi dolduktan sonra kullandık. Uyarı verisi modele girmedi.

**Doğrulama:** her su yılı bir kez test edildi, kalan 28 sezonla eğitim yapıldı (29 sezon). Aynı fırtına eğitim ile test arasında bölünmedi. Ayrıca her sezonu yalnızca kendinden önceki sezonlarla eğitilen modelle tahmin eden ileriye doğru bir test yaptık. Metrikler Brier skoru, log loss, ROC-AUC ve kuralla aynı yanlış alarm oranındaki duyarlılık. Kurala göre kazanç = 1 − Brier(model) / Brier(kural).

**Kümeleme:** aday istasyon özelliklerini tek ve çift su yıllarında ayrı hesapladık. İki yarı arasındaki Spearman korelasyonu 0,5'in altındaki özellik kümelemeye girmedi. Kuru oranların karekökünü alıp standartlaştırdık, K-means ve Ward'ı 2–6 küme için denedik.

## 5. Sonuçlar

### 5.1 Gün eğrisi

![Gün eğrisi](../sekiller/g11_eski_yeni.png)

*Şekil 1. Yağış sonrası günlere göre aşım oranının istasyonun kuru oranından farkı.*

Tipik istasyon 3. günde kuru düzeye dönüyor: istasyon medyanı 0,001. Ortalama fark ise 3. günde hâlâ sıfırın üstünde (0,031; %95 GA 0,024–0,040). Bu fazlalık bir grup geç toparlanan istasyondan geliyor. Resmî yağmur uyarıları da son yağışlı günden medyanda 3 gün sonra kaldırılıyor, ama uyarı dönemlerinin %38'i daha uzun sürüyor.

### 5.2 Model performansı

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

*Tablo 2. Sezon dışarıda tahminler, 29 sezon. \* 72 saat kuralının özgüllüğünde (bütün satırlarda 0,918, yağış sonrasında 0,592).*

![Sezon sezon Brier](../sekiller/g18_model_sezon.png)

*Şekil 2. Sezon sezon Brier skoru: 72 saat kuralı, lojistik model ve LightGBM.*

- **Kural:** bütün aşımların yalnızca %27'sini yakalıyor, çünkü aşımların çoğu kuru günlerde oluyor.
- **Modeller:** iki model de 29 sezonun hepsinde kuraldan düşük Brier verdi. Aynı yanlış alarm oranında yağış sonrası aşımların kural %67'sini, lojistik model %88'ini yakalıyor. LightGBM 29 sezonun 28'inde lojistikten iyi, ama fark küçük.
- **Dayanıklılık:** laboratuvar gecikmesi 2 güne çıkınca kazanç az değişiyor (lojistik 0,198). İleriye doğru testte model 22 sezonun 22'sinde kuraldan iyi.
- **İstasyona özel yağış etkisi:** modele istasyon × yağış etkileşimleri eklenince yağış sonrası Brier 0,0931'den 0,0899'a iniyor. 4–10. günlerde, yani 72 saat kuralının tartışıldığı dönemde iyileşme yok (0,0652 ve 0,0651).

LightGBM'de en önemli girdi istasyonun kendisi, ardından gün ve önceki ölçüm geliyor. Kuralın kullanmadığı iki bilgi, istasyon ve son ölçüm, başarının büyük kısmını sağlıyor.

### 5.3 Ana sonuç tablosu

| Tip | 2,5–10 mm (~5 mm) | 10–25 mm (~15 mm) | Büyük yağış (≥25 mm, ~47 mm) | Büyük yağış, sezonun ilk yağışı (~39 mm) |
|---|---|---|---|---|
| Açık plaj | 3 [2–3], **yetiyor** | 3 [3–3], **yetiyor** | 6 [4–dönmedi], **yetmiyor** | 4 [2–9], belirsiz |
| Dere/drenaj | 7 [3–7], belirsiz | 7 [3–8], belirsiz | dönmedi [8–dönmedi], **yetmiyor** | dönmedi\*, belirsiz |
| Kapalı koy | 4 [3–4], belirsiz | 4 [3–6], belirsiz | 4 [4–5], **yetmiyor** | dönmedi [6–dönmedi]\*, belirsiz |

*Tablo 3. Toparlanma günü [%95 istasyon bootstrap aralığı] ve 72 saat sınıfı. Kaynak ham ölçümler; yalnızca kış (Kasım–Mart) yağışları. Sütun başlığındaki değer olayların medyan yağışı. "dönmedi": 10 gün içinde kuru düzeye inmedi. \* Grup ham veriyle sınanamadı; değer Aşama 4 modelinin tahmini, hücre bu yüzden belirsiz.*

![Ham fazla risk ve modeller](../sekiller/g24_ham_model.png)

*Şekil 3. Tip × yağış gruplarında ham fazla risk (%95 aralık) ve iki modelin aynı satırlardaki tahmini.*

Tabloyu şöyle okuyoruz:
- **Açık plajlarda** küçük ve orta yağmurdan sonra 72 saat yetiyor.
- **Büyük yağmurdan sonra** üç tipte de yetmiyor. Dere ağızlarında fazla risk 10 gün içinde kuru düzeye inmiyor.
- **Dere ağızları ve kapalı koylarda küçük ve orta yağmurda** sonuç belirsiz. Ana eşikte toparlanma 4–7 gün, ama sınıf eşiğe göre değişiyor. Örneğin dere/drenaj 2,5–10 mm hücresi 0,01 ve 0,02 eşiklerinde 7, 0,05 eşiğinde 3 gün veriyor. Bu hücreler için "yetmiyor" diyemeyiz; eğilim 3 günden uzun, ama kesin değil.
- **Sezonun ilk büyük yağışı** için veri az; üç hücre de belirsiz.

Sınanabilir 15 grupta iki model ham fazla riske neredeyse aynı uzaklıkta (0,0152 ve 0,0156). Modellerin ham veriden ayrıldığı gruplarda ham veriyi esas aldık. Tipin ortak kuru oranını kullanan duyarlılık analizi 12 hücrenin yalnızca birinin sınıfını değiştiriyor.

### 5.4 İstasyon düzeyinde tekrarlanabilirlik

| Özellik | Tek / çift yarı Spearman |
|---|---|
| Kış kuru aşım oranı | 0,834 |
| Yaz kuru aşım oranı | 0,804 |
| Yağıştan sonraki 0–2. gün fazla riski | 0,802 |
| Yağıştan sonraki 3–6. gün fazla riski | 0,206 |
| Büyük yağışa tepki (42 istasyon) | 0,439 |
| Lojistik model: istasyon × 4–10. gün etkisi | 0,300 |

*Tablo 4. İstasyon özelliklerinin tek ve çift su yıllarında tekrarlanabilirliği.*

İstasyonlar yağmurdan hemen sonraki kirlenme düzeyinde tutarlı biçimde ayrışıyor (0,80), toparlanma hızında ayrışmıyor (0,21). Veri bir istasyonun ne kadar kirli olduğunu ve yağmura ne kadar tepki verdiğini söyleyebiliyor. Ne kadar sürede toparlandığını istasyon başına söyleyemiyor. Bu yüzden istasyon için yalnızca tip ve kirlilik seviyesi veriyoruz. Kış kuru oranına göre 165 istasyon düşük (< %2), 191 orta (%2–7), 210 yüksek (> %7) kirlilikte; 130 istasyonun verisi yetersiz.

### 5.5 Kümeleme

Üç tekrarlanabilir özelliği (kış ve yaz kuru oranı, erken fazla risk) hesaplanabilen 500 istasyonu kümeledik. K-means ile k = 3 seçildi: siluet skoru 0,426, iki yarı uyumu ARI 0,581. Ward iki yarıda çok daha az kararlıydı (ARI 0,229).

| Küme | İstasyon | Kış kuru oranı | Yaz kuru oranı | Erken fazla risk |
|---|---|---|---|---|
| Temiz, yağmura az tepki veren | 301 | 0,022 | 0,012 | 0,090 |
| Yağmurla kirlenen | 177 | 0,110 | 0,068 | 0,320 |
| Sürekli kirli | 22 | 0,559 | 0,591 | 0,189 |

*Tablo 5. Kümeler ve özelliklerinin medyanı.*

![Küme haritası](../sekiller/g26_kume_harita.png)

*Şekil 4. Kümelerin coğrafi dağılımı.*

Kümeler tip bilgisini kullanmadan kuruldu, yine de tipleri kısmen ayırıyor (ki-kare = 110,3, p < 0,0001; Cramér's V = 0,333). Açık plajların %82'si temiz kümede, kapalı koyların %67'si yağmurla kirlenen kümede. 22 sürekli kirli istasyonun 17'si dere/drenaj ağzı. Bu örtüşme, bağımsız doğrulanmamış istasyon tipleri için bir destek; ama orta düzeyde olduğu için bir doğrulama değil.

### 5.6 Harita uygulaması

Sonuçları Streamlit ve Folium ile yazılmış bir karar destek prototipinde haritaya döktük. Uygulama yalnızca repodaki küçük özet tabloları okuyor. Kullanıcı yağış sınıfını ve sezonun ilk yağışını seçiyor. İki görünüm var:
- **Kirlilik seviyesi** (varsayılan): renk istasyonun kirlilik seviyesi.
- **Önerilen bekleme:** renk, tipin ana tablodaki toparlanma günü; belirsiz sonuçlar içi boş halka.

Açılır kutuda en üstte tek bir sonuç yazıyor: "72 saat YETİYOR", "72 saat YETMİYOR" ya da "Kesin sonuç yok". Kirliliği yüksek plajlarda "yetiyor" yerine nötr renkte "Yağmurun etkisi 72 saatte geçiyor" yazıyor ve kuru havadaki aşım oranını gösteren bir uyarı çıkıyor. Haritanın üstünde her zaman "Bu bir karar destek prototipidir, resmi plaj uyarılarının yerine geçmez." notu duruyor.

![Önerilen bekleme, büyük yağış](../sekiller/g29_uygulama_buyuk_yagis.png)

*Şekil 5. Önerilen bekleme görünümü, büyük yağış senaryosu.*

## 6. Tartışma ve sınırlılıklar

### 6.1 Tartışma

72 saat kuralı ortalama bir plaj için kabaca doğru: tipik istasyon 3. günde kuru düzeye dönüyor. Ama tek tip süre farklı durumları gizliyor. Açık plajlarda küçük ve orta yağmurdan sonra 72 saat yetiyor. Büyük yağmurdan sonra üç tipte de yetmiyor. Dere ağızları ve kapalı koylarda küçük ve orta yağmurdan sonra eğilim 3 günden uzun, ama veri kesin bir süre göstermiyor.

Bu sonuçlar UCLA (2013) çalışmasıyla aynı yönde: o çalışma da kuralı kapalı ve drenaj etkili plajlar için yetersiz buldu. Bu proje aynı yönü eyalet ölçeğinde görüyor, ama dere ağızları ve kapalı koylarda küçük ve orta yağmurdaki sonucu eşiğe bağlı buluyor. Ackerman ve Weisberg (2003) de bakterinin genellikle üç günde standart altına indiğini, büyük fırtınalarda etkinin daha belirgin olduğunu gördü. Noble ve ark. (2003) kentsel akış çıkışlarında aşımın çok daha yaygın olduğunu gösterdi; dere ağızlarının büyük yağmurdan sonra 10 gün içinde toparlanmaması bununla tutarlı. Searcy ve Boehm (2023) gibi biz de veriye dayalı modellerin kalıcılık yöntemini geçtiğini bulduk, ve bunu 696 istasyonda gösterdik.

Kuralın en büyük zayıflığı, kuru günlerdeki aşımları görmemesi. Bu aşımlar kirli istasyonlarda toplanıyor. Toparlanma ile güvenlik arasındaki fark da buradan geliyor: kural yalnızca yağmurun eklediği riski ele alıyor. Arnold ve ark. (2017) kuru havada da deniz suyuyla temasın hastalık riskini artırdığını gösterdi.

Uygulamaya yönelik önerilerimiz aşım olasılığına dayanıyor, bir plaj için "güvenli" ya da "güvensiz" kararı değil:
1. Açık plajlarda küçük ve orta yağmurdan sonra 72 saat yeterli görünüyor. Büyük yağmurdan sonra bütün tiplerde daha uzun bir süre ya da ölçüme dayalı bir kaldırma koşulu düşünülmeli.
2. Dere ağızları ve kapalı koylarda küçük ve orta yağmurdan sonra uyarının kaldırılması bir ölçüme bağlanabilir.
3. İstasyonun kirlilik geçmişini ve son ölçümünü kullanan bir model, kuru günlerdeki aşımları da kapsayan bir erken uyarı sağlayabilir.
4. İstasyon başına bekleme süresi verilmemeli; istasyon için kirlilik seviyesi ayrıca bildirilmeli.

### 6.2 Sınırlılıklar

1. **Toparlanma süresi istasyon düzeyinde ölçülemiyor.** Geç toparlanma özellikleri tekrarlanmıyor (Spearman 0,21 ve 0,30); sonuçlar grup düzeyinde geçerli.
2. **Yalnızca kış yağışları.** Ana tablo Kasım–Mart satırlarından kuruldu; yaz yağışları için sonuç yok.
3. **Art arda yağışlı dönemler incelenmedi.** 89.658 satır bağımsız olay penceresine girmediği için dışarıda kaldı.
4. **İstasyon tipleri bağımsız doğrulanmadı.** Tipler OpenStreetMap ve yapay zekâ destekli uydu incelemesiyle belirlendi; bir uzman ya da saha çalışması tipleri doğrulamadı.
5. **Sonuç eşiğe bağlı.** Dere ağızları ve kapalı koylarda küçük ve orta yağmurdaki sınıf, 0,02 eşiğinin seçimine bağlı. Ana ölçü olarak mutlak farkın seçilmesi yorumsal bir karar.
6. **Takip örnekleri.** Aşımdan sonra ölçüm daha sık yapılıyor; bu, yağış sonrası oranı yukarı çekebilir. Şüpheli ölçümler çıkarıldığında tipik istasyon sonucu değişmedi.
7. **Yağış ve saat bilgisi.** Yağış en yakın NOAA istasyonundan geliyor, plajdaki gerçek yağış farklı olabilir. Saat bilgisi olmadığı için "72 saat" "3. gün" olarak yaklaşıklandı.

## 7. Sonuç

1. **Toparlanma:** tipik istasyon 3. günde kuru düzeye dönüyor, ama bu tip ve yağışa göre değişiyor. Açık plajlarda küçük ve orta yağmurdan sonra 72 saat yetiyor, büyük yağmurdan sonra hiçbir tipte yetmiyor. Dere ağızları ve kapalı koylarda küçük ve orta yağmurdaki sonuç belirsiz.
2. **Tahmin:** veriye dayalı modeller 72 saat kuralından 29 sezonun hepsinde daha iyi. Aynı yanlış alarm oranında yağış sonrası aşımların %88'ini yakalıyorlar; kural %67'sini yakalıyor.
3. **İstasyon düzeyi:** istasyonun kirlilik düzeyi ve yağmura ilk tepkisi tekrarlanıyor, toparlanma hızı tekrarlanmıyor. Toparlanma süresi grup düzeyinde verilmeli.
4. **Gruplar:** veriden üç küme çıkıyor: temiz, yağmurla kirlenen ve sürekli kirli. Kümeler istasyon tiplerini kısmen ayırıyor (Cramér's V = 0,333).

Toparlanma, yağmurun eklediği riskin kuru düzeye inmesi demek; kirliliği yüksek plajlarda bu, suyun temiz olduğu anlamına gelmiyor. Gelecek çalışmalarda tiplerin sahada doğrulanması, yaz yağışlarının ve art arda yağışlı dönemlerin ayrı modellenmesi, ve yağmurdan sonraki 3–7. günlerde daha sık ölçüm yapılması gerekiyor.

Uzun rapor, aşama raporları ve kodun tekrar üretilmesi için: [donem_sonu_raporu.md](donem_sonu_raporu.md) ve [README.md](../README.md).

## 8. Yapay zekâ kullanımı

[kendi cümleniz]

## 9. Kaynakça

Ackerman, D. ve Weisberg, S. B. (2003). Relationship between rainfall and beach bacterial concentrations on Santa Monica Bay beaches. *Journal of Water and Health*, 1(2), 85–89. https://doi.org/10.2166/wh.2003.0010

Arnold, B. F., Schiff, K. C., Ercumen, A., Benjamin-Chung, J., Steele, J. A., Griffith, J. F., Steinberg, S. J., Smith, P., McGee, C. D., Wilson, R., Nelsen, C., Weisberg, S. B. ve Colford, J. M. (2017). Acute illness among surfers after exposure to seawater in dry- and wet-weather conditions. *American Journal of Epidemiology*, 186(7), 866–875. https://doi.org/10.1093/aje/kwx019

Bergmeir, C. ve Benítez, J. M. (2012). On the use of cross-validation for time series predictor evaluation. *Information Sciences*, 191, 192–213. https://doi.org/10.1016/j.ins.2011.12.028

California Code of Regulations, Title 17, §7958. Bacteriological standards.

California Assembly Bill 411 (Wayne), Chapter 765, Statutes of 1997.

Helsel, D. R. (2012). *Statistics for censored environmental data using Minitab and R* (2. baskı). Wiley.

Noble, R. T., Weisberg, S. B., Leecaster, M. K., McGee, C. D., Dorsey, J. H., Vainik, P. ve Orozco-Borbón, V. (2003). Storm effects on regional beach water quality along the southern California shoreline. *Journal of Water and Health*, 1(1), 23–31. https://doi.org/10.2166/wh.2003.0004

Roberts, D. R., Bahn, V., Ciuti, S., Boyce, M. S., Elith, J. ve ark. (2017). Cross-validation strategies for data with temporal, spatial, hierarchical, or phylogenetic structure. *Ecography*, 40(8), 913–929. https://doi.org/10.1111/ecog.02881

Searcy, R. T. ve Boehm, A. B. (2023). Know before you go: Data-driven beach water quality forecasting. *Environmental Science & Technology*, 57(46), 17930–17939. https://doi.org/10.1021/acs.est.2c05972

UCLA Institute of the Environment and Sustainability (2013). *Los Angeles County and Orange County beach water quality: A re-evaluation of the 3-day rule.* Heal the Bay için hazırlanan lisans uygulama projesi (danışman: M. Gold).

U.S. Environmental Protection Agency (1986). *Ambient water quality criteria for bacteria – 1986* (EPA 440/5-84-002). Washington, DC.

**Veri kaynakları:** BeachWatch (California Open Data Portal); NOAA GHCN-Daily; OpenStreetMap katkıcıları (ODbL); Esri World Imagery.
