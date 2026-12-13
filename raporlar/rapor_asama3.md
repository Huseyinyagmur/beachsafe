# BeachSafe – Aşama 3: Tekrar üretilebilirlik ve kritik sorunlar

Tarih: 2026-12-13. Bu aşamada tahmin modeli kurulmadı. Sayılar `betikler/` altındaki betiklerin çıktısıdır; tam tablolar [cikti/asama3/](../cikti/asama3/) klasöründe. Olay, kuru gün ve iyileşme tanımları [Aşama 2 raporundaki](rapor_asama2.md) gibidir.

## 0. Tekrar üretilebilirlik

02–06 arka arkaya iki kez çalıştırıldı. 32 çıktının (parquet, csv, g4–g7.md, şekiller) tamamı bayt düzeyinde aynı.

- **Sorun:** Tohum zaten sabitti, ama ara tabloların satır sırası çalıştırmadan çalıştırmaya değişiyordu. Bootstrap satırları sıra numarasıyla çektiği için aynı tohum farklı satırları seçiyordu.
- **Çözüm:** Tablolar yazılmadan önce `istasyon`, `tarih`, `olay_id` gibi anahtarlara göre sıralanıyor. Gün içi ortalamalar da sabit sırayla toplanıyor.
- **Değişen sayılar:** Yalnızca Görev 7'nin bootstrap aralığına dayanan sınıfları. Kış analizinde "önce" 123 → 122, "72 saatte" 2 → 1, "karar verilemez" 340 → 342. Aşama 2 raporu güncellendi.

Ortak hesaplar `ortak.py` dosyasına taşındı; 04, 05 ve 06 artık onu kullanıyor. Bu değişiklikten sonra g4–g7 tabloları ve bütün şekiller bayt düzeyinde aynı kaldı.

## 1. Yağış günü hizalaması

**Sorun.** Sabah 07:00'de okunan yağışın çoğu bir önceki güne aittir, ama GHCN bunu okuma gününe yazar. Olay bitişi bu yüzden bir gün geç görünebilir ve plaj gerçekte olduğundan hızlı toparlanmış sanılabilir.

### Okuma saatleri

Ana yağış serisinde kullanılan plaj-günlerinin kaynakları:

| Kaynak tipi | Sabah (00:01–12:00) | Öğleden sonra/akşam | Gece yarısı | Saat boş |
|---|---|---|---|---|
| USW (havaalanı) | – | 49.399 | 713.113 | 1.138.745 |
| USC (COOP) | 299.319 | 2.022.451 | 192.701 | 981 |
| US1 (CoCoRaHS) | 701.613 | 36.334 | 1.658 | – |

Serinin yaklaşık %19'u sabah okuması. CoCoRaHS adaylarında sabah okuması günlerin %96'sı, COOP adaylarında %33'ü.

### OBS-TIME tek başına yeterli değil

Sabah okunan her kaynağı en yakın havaalanıyla karşılaştırdım (≤40 km, ≥365 ortak gün). Kaynak gerçekten kaymışsa, yağışı havaalanının bir önceki günüyle daha uyumlu olmalı.

| Kaynak | Okuma | Sınanan | Önceki günle daha uyumlu |
|---|---|---|---|
| US1 | sabah | 374 | 343 |
| USC | sabah | 33 | **17** |
| USC | öğleden sonra/gece | 61 | 0 |

Sabah okunan COOP istasyonlarının yaklaşık yarısında tarih zaten yağış gününe göre yazılmış görünüyor. Örneğin USC00046663, 4,6 km uzağındaki havaalanının aynı günüyle 0,79, önceki günüyle 0,38 korelasyon veriyor. Bunları da kaydırmak yeni bir hata eklerdi. Bu nedenle üç seri karşılaştırıldı:

- **ham:** Aşama 2'deki seri
- **obs:** sabah okunan bütün ölçümler bir gün geri (istenen seri)
- **doğrulanmış:** yalnızca havaalanı sınamasında kaymış çıkan kaynaklar geri. Sınanamayan 174 US1 kaynağı kaydırıldı, sınanamayan 4 USC kaynağı olduğu gibi kaldı.

### İstasyon içi eğri (Görev 5)

| Gün | ham: fark | obs: fark | doğrulanmış: fark | ham: medyan | obs: medyan | doğrulanmış: medyan |
|---|---|---|---|---|---|---|
| 0 | 0,267 | 0,256 | 0,259 | 0,233 | 0,219 | 0,223 |
| 1 | 0,191 | 0,209 | 0,204 | 0,113 | 0,144 | 0,137 |
| 2 | 0,077 | 0,090 | 0,088 | 0,039 | 0,049 | 0,048 |
| 3 | 0,033 | 0,033 | 0,032 | 0,000 | 0,003 | 0,002 |
| 4 | 0,022 | 0,024 | 0,024 | −0,003 | −0,003 | −0,003 |

![Hizalama](../sekiller/g8_hizalama.png)

Yağışının en az yarısı kayan kaynaktan gelen 164 istasyonda etki daha belirgin. Medyan fark 2. günde ham seride 0,000, düzeltilmiş seride 0,044. 3. günde ikisi de −0,001. Ham seri bu istasyonları bir gün erken toparlanmış gösteriyordu.

### İyileşme sınıfları (Görev 7, Kasım–Mart)

| Sınıf | ham: nokta / GA | obs: nokta / GA | doğrulanmış: nokta / GA |
|---|---|---|---|
| 72 saatten önce | 233 / 122 | 214 / 112 | 224 / 112 |
| 72 saatte | 107 / 1 | 116 / 3 | 111 / 4 |
| 72 saatten sonra | 134 / 9 | 139 / 10 | 139 / 9 |
| GA geniş | – / 342 | – / 344 | – / 349 |
| Belirsiz | 182 / 182 | 185 / 185 | 180 / 180 |

### "Tipik istasyon 3. günde dönüyor" sonucu geçerli mi?

**Evet.** Kaydırmadan sonra istasyon medyanı 3. günde 0,002–0,003. Bu, kuru düzeyin en fazla 0,3 puan üstü demek; 4. günde sıfırın altına iniyor. Etkilenen istasyonlarda da dönüş 3. günde. Düzeltme, 72 saatten önce dönen istasyon sayısını biraz azaltıyor.

**Sınırlar:** COOP ölçümlerinin çoğu akşamüstü okunuyor (çoğunlukla 16:00) ve bir okuma iki takvim gününe yayılıyor. Günlük veride bu düzeltilemez. Havaalanı sınaması en yakın istasyonla yapıldı; uzak çiftlerde korelasyonlar birbirine yakın ve karar daha az kesin.

## 2. Takip örneği yanlılığı

`takip_supheli` = aynı istasyonun önceki ölçümü en fazla 3 gün önce yapılmış ve aşım. Bayrak 721.723 istasyon-günün 34.643'ünde 1 (`veri/takip_bayragi.parquet`). Kuru günlerde şüpheli ölçümlerin aşım oranı 0,305, diğerlerinde 0,055.

| Gün | Tüm ölçümler: fark (%95 GA) | Şüpheliler hariç | Önceki ölçümü temiz olaylar |
|---|---|---|---|
| 0 | 0,267 (0,250–0,285) | 0,254 (0,239–0,271) | 0,249 (0,233–0,265) |
| 1 | 0,191 (0,174–0,210) | 0,175 (0,159–0,192) | 0,172 (0,155–0,189) |
| 2 | 0,077 (0,066–0,089) | 0,063 (0,055–0,072) | 0,063 (0,054–0,074) |
| 3 | 0,033 (0,025–0,041) | 0,023 (0,017–0,029) | 0,019 (0,013–0,026) |
| 4 | 0,022 (0,015–0,029) | 0,016 (0,010–0,022) | 0,009 (0,004–0,015) |
| 7 | 0,007 (0,001–0,012) | 0,007 (0,001–0,011) | 0,000 (−0,004–0,005) |
| 3. gün istasyon medyanı | 0,000 | −0,001 | −0,002 |

![Takip örneği](../sekiller/g9_takip.png)

"Şüpheliler hariç" seçeneğinde bu ölçümler kuru referanstan da çıkarıldı. Yalnızca yağış sonrasından çıkarmak referansı şişkin bırakır ve farkı olduğundan küçük gösterir. Aşama 2'de öyle yapılmıştı; 3. gündeki 0,017 oradan geliyor, tutarlı hesapta 0,023.

| Sınıf (kış, nokta tahmini) | Tüm ölçümler | Şüpheliler hariç | Önceki ölçümü temiz |
|---|---|---|---|
| 72 saatten önce | 233 | 242 | 213 |
| 72 saatte | 107 | 111 | 107 |
| 72 saatten sonra | 134 | 113 | 112 |
| Belirsiz | 182 | 188 | 207 |

### Öneri: ana analizde tüm ölçümler

1. **Bayrak her zaman takip örneği demek değil.** Olay sonrasındaki 8.936 şüpheli ölçümün 4.070'i, zaten sık ölçülen 42 istasyondan geliyor (ölçüm aralığı medyanı ≤3 gün). Orada ölçüm büyük olasılıkla aşım olmasa da yapılacaktı.
2. **Çıkarmak ters yönde yanlılık yaratır.** Kirlilik birkaç gün sürdüğü için aşımın ertesindeki ölçümü silmek, yavaş toparlanan günleri siler.
3. **Sonuç değişmiyor.** Üç seçenekte de istasyon medyanı 3. günde sıfır civarında.

"Şüpheliler hariç" sonucu alt sınır olarak yanında verilmeli. "Önceki ölçümü temiz olaylar" farklı bir soruyu yanıtlıyor: yağıştan önce temiz olan plaj ne kadar sürede toparlanır?

## 3. Dere/drenaj listesi

[cikti/istasyon_tipi_kontrol.csv](../cikti/istasyon_tipi_kontrol.csv) elle kontrol için hazır: 708 istasyon.

1. İlk 134 satır: otomatik bayrağı 1 olanlar.
2. Sonraki 50 satır: bayrağı 0 olup tüm yıl kuru referansı en yüksek olanlar (≥30 kuru gün).
3. Kalan 524 istasyon.

Her grup kuru referansa göre azalan sırada. İkinci grupta gözden kaçan dere noktaları olduğu görülüyor: Buck Gully (0,842), Pelican Hill Waterfall (0,463), Arroyo Quemada (0,452). Playas Blanca (179) ise Meksika'da.

Dosya Türkçe Excel için noktalı virgülle ayrıldı ve ondalık virgül kullanıyor. `elle_tip` sütunu doldurulduktan sonra betik yeniden çalışırsa girilen değerler korunur.

### OpenStreetMap ile tip önerisi

`14_istasyon_tipi_oneri.py` listeye üç sütun ekler: `oneri_tip`, `kontrol_et` ve kararın kısa gerekçesi olan `oneri_gerekce`. `elle_tip` sütununa dokunmaz.

| Öneri | Kural (OpenStreetMap) | İsimde ikinci kanıt |
|---|---|---|
| `dere_drenaj` | 150 m içinde dere, nehir, kanal, drenaj hattı veya boru ağzı | creek, drain, outfall, channel, river |
| `kapali_koy` | Liman, marina ya da koy alanında veya denize bakışı kapalı | harbor, bay, cove, lagoon, marina |
| `acik_plaj` | Yukarıdakilerin dışında kalanlar | |
| `belirsiz` | Kıyı çizgisine 200 m'den uzak ve başka kanıt yok | |

Kaliforniya'da `natural=bay` etiketlerinin çoğu alan değil nokta. Nokta, koyun sınırını göstermiyor. Bu yüzden istasyonun önünden her yöne 20 km uzunluğunda ışın çizdik; kıyıya veya mendireğe çarpmayan ışınların payına "açıklık" diyoruz. Pay 0,15'in altındaysa istasyon kapalı sayılıyor. Mendirek koruması da bu ölçünün içinde.

| `oneri_tip` | `kontrol_et` = 0 | `kontrol_et` = 1 | Toplam |
|---|---|---|---|
| acik_plaj | 214 | 34 | 248 |
| dere_drenaj | 147 | 142 | 289 |
| kapali_koy | 135 | 27 | 162 |
| belirsiz | 0 | 9 | 9 |
| **Toplam** | **496** | **212** | **708** |

`kontrol_et` = 1 şu durumlarda yazılıyor: isim ile harita çelişiyor, dere 50–150 m uzakta ve isimde ipucu yok, istasyon hem dereye hem kapalı suya uyuyor, açıklık sınıra yakın (0,05–0,22) veya veri yetersiz.

Sınırlar:
- Eşikler proje tercihi; doğruluğu elle etiketlenmiş bir örnekle ölçülmedi. `kontrol_et` = 0 satırlarında da hata olabilir.
- Haritada çizilmemiş küçük drenajlar, isimde de geçmiyorsa gözden kaçar.
- Haritadaki dere hattı yazın kuru olabilir veya yer altından geçebilir.
- Ölçülen kirlilik (kuru referans) öneride kullanılmadı. Tip daha sonra kirliliği açıklamak için kullanılacağından, kullanmak döngüsel olurdu.

Sayılar: [cikti/asama3/g3_tip_onerisi.md](../cikti/asama3/g3_tip_onerisi.md). Harita verisi © OpenStreetMap katkıcıları, [ODbL](https://www.openstreetmap.org/copyright).

### Uydu görüntüsüyle ikinci bakış

**Yöntem özeti:** İstasyon tipi OSM verisiyle otomatik önerildi; şüpheli satırlar uydu görüntüsü ve istasyon adlarıyla yapay zekâ destekli olarak kontrol edildi. Elle bağımsız doğrulama yapılmadı.

242 istasyonun uydu görüntüsüne (Esri World Imagery, 400 m × 400 m) yapay zekâ (Claude) tek tek baktı: `kontrol_et` = 1 olan 212 istasyonun tamamı ve `kontrol_et` = 0 satırlarından rastgele seçilen 30 istasyon. Karar verirken isim ve açıklama göründü, `oneri_tip` görünmedi.

| Grup | Uyuşuyor | Farklı | Uydu kararı belirsiz | Toplam |
|---|---|---|---|---|
| Rastgele örnek (`kontrol_et` = 0) | 25 | 3 | 2 | 30 |
| `kontrol_et` = 1, ilk 184 satır | 41 | 22 | 15 | 78 |
| `kontrol_et` = 1, sonraki satırlar | 48 | 63 | 23 | 134 |
| **Toplam** | **114** | **88** | **40** | **242** |

Rastgele örnekte iki otomatik yöntemin uyumu 25/30 (%83). Bu oran bağımsız doğruluk değildir: iki yöntem de istasyon ismini kanıt olarak kullanıyor ve ikisinin birlikte yanıldığı satırlar bu tabloda görünmez. Küçük borular görüntüde seçilmediği için bazı `dere_drenaj` kararları yalnızca isme dayanıyor; gerekçede yazıyor. Kararlar `uydu_tip` sütununda.

Farkların iki nedeni isimden geliyor: "3000' South Outfall" gibi adlar deşarjın yanını değil ona uzaklığı anlatıyor, liman içindeki "Channel" ise tekne kanalı.

400 metrelik görüntünün bir sınırı var: daha uzaktaki mendirek veya körfez ağzı kareye girmiyor. Long Beach'te dış kumsaldaki 7 istasyona (B-6, B-7, B-9, B-10, B-64, B-65, B-66) OSM `kapali_koy`, görüntü `acik_plaj` dedi. Kıyı, açıktaki büyük dalgakıranın arkasında kaldığı için bu yedisinin son tipi `elle_tip` ile `kapali_koy` yapıldı. Görüntüde yer altındaki drenaj hatları da seçilmiyor.

Farklı ve belirsiz satırların listesi: [cikti/asama3/g3_uydu_karsilastirma.md](../cikti/asama3/g3_uydu_karsilastirma.md).

### Son tip

İlk 108 istasyonluk turdaki farklı ve belirsiz 42 satırın tipi yapay zekâ destekli ikinci bir incelemede belirlendi ve `elle_tip` sütununa yazıldı. Sonradan 15 etiket daha eklendi: Long Beach'teki 7 istasyon, San Mateo'daki 2 lagün parkı ve isim kuralıyla 6 istasyon. Toplam 57 etiketin kaynağı `elle_kaynak` sütununda:

| `elle_kaynak` | İstasyon | Anlamı |
|---|---|---|
| `sohbet_inceleme` | 47 | Yapay zekâ destekli inceleme |
| `sohbet_dusuk_guven` | 4 | Aynı inceleme, kanıt zayıf (O240, MDCU, EH-360, 29500) |
| `isim_kurali` | 6 | Aşağıdaki "Zero Point" kuralı |

Sütunun adı "elle" olsa da bu etiketler bağımsız insan doğrulaması değil. Sonraki 134 istasyondaki 63 farklı satırdan 56'sı ikinci incelemeden geçmedi: son tipleri doğrudan uydu kararı. Belirsiz 23 satırın 22'sinde OSM önerisi geçerli.

**İsim kuralı:** Açıklamasında "Zero Point" geçen istasyonda ölçüm, drenajın veya derenin denize döküldüğü noktada yapılır; son tip `dere_drenaj` olur. Bu tanım proje kararıdır, veri sözlüğünden doğrulanmadı. Kurala 21 istasyon giriyor. 15'i zaten `dere_drenaj` idi; kalan 6'sı (PIERZ, BLUBRDZ, HEISLRZ, VICTRAZ, MARIPOZ, DUMONDZ) kuralla düzeltildi. Altısının uydu görüntüsüne de bakıldı: VICTRAZ, MARIPOZ ve DUMONDZ'de çıkış izi var; PIERZ, BLUBRDZ ve HEISLRZ'de çıkış seçilmiyor, ama bu ölçekte borular görünmediği için çıkış olmadığı da söylenemez.

**Lagün parkları:** Lakeshore Park Rec Center ve Aquatic Park, OSM'de su yolu görünen Seal Slough'un kıyısında. Seal Slough lagüne bağlanan bir su kolu sayıldığı için ikisi `kapali_koy` yapıldı.

Son tip şu sırayla belirleniyor: `elle_tip` doluysa o; boşsa belirsiz olmayan `uydu_tip`; o da yoksa `oneri_tip`. Sıra `ayarlar.TIP_ONCELIGI`, hesap `ortak.istasyon_tipleri()` içinde.

| Son tip | Toplam | Plaj dışı | Ana analiz |
|---|---|---|---|
| acik_plaj | 284 | 2 | 282 |
| dere_drenaj | 248 | 10 | 238 |
| kapali_koy | 172 | 0 | 172 |
| belirsiz | 4 | 0 | 4 |
| **Toplam** | **708** | **12** | **696** |

Son tip 481 istasyonda OSM önerisinden, 170 istasyonda uydu kararından, 57 istasyonda `elle_tip` sütunundan geliyor. `kontrol_et` = 1 olan bütün satırlara bakıldı. `kontrol_et` = 0 satırlarından yalnızca 30 satırlık rastgele örneğe bakıldı.

- **`plaj_disi` = 1 (12 istasyon):** deniz plajı suyu ölçmeyen dere içi ve kıyıdan uzak kanal istasyonları ile Meksika'daki üç istasyon. Modelleme aşamasında ana analizden çıkarılacak, duyarlılık analizinde geri eklenecek. Kural: bu işaret yalnızca dere içi tatlı su, kıyıdan uzak kanal/dere noktaları ve Meksika istasyonları içindir. Lagün ve liman gibi kapalı tuzlu su istasyonları, kıyıdan uzak olsalar da analizde kalır.
- **`koordinat_supheli` = 1 (11 istasyon):** haritadaki nokta istasyonun adı veya kıyıyla uyuşmuyor. Koordinatlar değiştirilmedi. Bu istasyonların yağış eşleşmesi de aynı koordinata dayanıyor.

Aşama 2 tabloları ve bu raporun diğer bölümleri son tipi değil, eski otomatik dere/drenaj bayrağını kullanıyor; yeniden hesaplanmadı. Sayılar ve kıyı çizgisine 300 m'den uzak istasyonlar: [cikti/asama3/g3_son_tip.md](../cikti/asama3/g3_son_tip.md).

## 4. Uyarı verisi

Uyarı dosyası 35.748 kayıt ve 98 sütun; plaj bilgisi dosyası 576 plaj ve 25 sütun içeriyor. Tam tablolar: [g4_uyari.md](../cikti/asama3/g4_uyari.md).

| AdvisoryType | Kayıt | İlk | Son | Medyan süre (gün) |
|---|---|---|---|---|
| Posting | 32.058 | 1985-01-03 | 2026-03-06 | 2 |
| Closure | 2.057 | 1999-01-01 | 2026-01-12 | 3 |
| Rain | 1.623 | 1999-01-21 | 2026-03-02 | 4 |
| (boş) | 10 | 2018-12-11 | 2019-02-16 | – |

Sözlük kapanış kodunu "Close" diye veriyor, dosyada "Closure" yazıyor. 1985 tarihli kayıt büyük olasılıkla giriş hatası.

### Yağmur uyarıları istasyon bazında mı, ilçe bazında mı?

Zamanla değişmiş. 1999–2003'te kayıtların çoğu tek tek istasyonlar için girilmiş (449 kaydın 13'ü ilçe geneli). 2006'dan sonra neredeyse hepsi ilçe geneli ("All_Orange_County" gibi). 2018, 2019, 2025 ve 2026'da istasyon kayıtları yeniden görülüyor. Aynı ilçede aynı gün başlayıp biten kayıtları tek sayınca 1.623 kayıttan **1.314 ayrı uyarı dönemi** kalıyor.

### Gerçekten 72 saat mi?

| Ölçü | Dönem | Medyan | Çeyrekler | <3 gün | Tam 3 gün | >3 gün |
|---|---|---|---|---|---|---|
| Uyarının toplam süresi | 1.303 | 4 | 3–7 | %15 | %30 | %56 |
| Son yağışlı günden kaldırılışa kadar | 1.041 | 3 | 3–4 | %25 | %37 | %38 |

**Toplam süre olarak hayır, yağışın bitişinden sayınca kabaca evet.** Toplam süre yağışlı günleri de içerdiği için uzuyor. Son yağışlı günden (ilçe medyanı ≥2,5 mm) sayınca medyan 3 gün, ama dönemlerin yalnızca %37'si tam 3 gün. Saat alanları çoğunlukla varsayılan değer taşıdığı için süre gün olarak ölçüldü.

İlçe ve yıl farkları:

| İlçe | Dönem (toplam süre) | Medyan toplam süre | Son yağıştan sonra medyan | Son yağıştan sonra >3 gün |
|---|---|---|---|---|
| Orange | 231 | 4 | 4 | %61 |
| San Diego | 193 | 4 | 3 | %32 |
| Los Angeles | 176 | 3 | 3 | %29 |
| Ventura | 143 | 5 | 3 | %45 |
| Monterey | 137 | 5 | 3 | %47 |
| Santa Barbara | 110 | 6 | 3 | %33 |
| San Francisco | 98 | 2 | 1 | %0 |
| San Luis Obispo | 96 | 4 | 3 | %25 |
| Long Beach City | 92 | 3 | 3 | %41 |

San Francisco'nun kısa süreleri, oradaki uyarıların farklı işlediğini düşündürüyor (kayıtların bir kısmının kaynağı "Combined Sewer Discharge"); bunu ayrıca doğrulamadım. Yıllık medyan 2006'dan beri 3–5 gün; istisnalar 2019 (6 gün) ve yılın ilk aylarını kapsayan 2026 (7 gün). Monterey'in 10 günlük üst çeyreği, art arda gelen yağışlarda uyarının uzatıldığını gösteriyor olabilir.

### Posting kayıtları ve 104 sınırı

**`Enterococcus` sütunu ölçüm değeri değil.** Veri sözlüğüne göre "uyarının nedeni Enterococcus muydu?" bayrağı (1 evet, 0 hayır). Bu yüzden her Posting kaydını aynı istasyonun uyarıdan önceki en fazla 3 gün içindeki ölçümleriyle eşleştirdim.

| Neden (bayraklara göre) | Kayıt | Ölçümü bulunan | Pencerede >104 var | En yakın ölçüm >104 |
|---|---|---|---|---|
| Yalnız Enterococcus | 11.547 | 9.882 | %85 | %65 |
| Enterococcus ve başka bakteri | 4.907 | 4.418 | %92 | %75 |
| Yalnız başka bakteri (Enterococcus = 0) | 2.840 | 1.998 | %14 | %9 |
| Başka bakteri (Enterococcus boş) | 2.185 | 1.587 | %12 | %7 |
| Hiçbir bakteri bayrağı yok | 10.579 | 7.600 | %60 | %41 |

- Enterococcus nedeniyle verilen uyarıların çoğunda 104 gerçekten aşılmış. Kalanların bir açıklaması geometrik ortalama sınırı veya daha eski bir ölçüm olabilir; doğrulanmadı.
- **5.025 uyarı (%16) Enterococcus dışında bir bakteri yüzünden verilmiş** (fekal koliform, toplam koliform, E. coli veya oran). Bizim 104 tanımımız bu uyarıları açıklamaz.
- 10.579 kayıtta (%33) neden belirtilmemiş.

### Yağış olaylarıyla eşleşme

Uyarılar ilçe medyan yağışıyla, ±1 gün toleransla eşleştirildi. Rastlantıyı görmek için aynı hesap tarihler 14 gün kaydırılarak tekrarlandı.

| Uyarı tarihi | Bağımsız olayla eşleşen | Herhangi bir ≥2,5 mm günle eşleşen |
|---|---|---|
| Gerçek | **%57** | **%76** |
| 14 gün önceye kaydırılmış | %15 | %22 |
| 14 gün sonraya kaydırılmış | %14 | %23 |

Bağımsız olay öncesinde 3 kuru gün ister; art arda gelen yağışlardaki uyarılar bu yüzden ilk sütunda düşük kalıyor. Eşleşmeyen %24'ün olası nedenleri yerel yağış, tahmine dayalı uyarı ve eski istasyon bazlı kayıtlardır.

Ters yönden bakınca, ilçenin uyarı kaydettiği yıllarda 2,5–10 mm olayların %40'ı, 10–25 mm olayların %45'i, >25 mm olayların %60'ı uyarı almış. Yani kayıtlar her yağışı kapsamıyor. Uyarı verisi sonuçları karşılaştırmak için uygun, "uyarı yoksa yağış yoktu" demek için uygun değil.

## 5. Duyarlılık özeti

Her satırda ana analizin tek bir öğesi değişiyor. Parantez içi %95 GA. Tam tablo: [g5_duyarlilik.csv](../cikti/asama3/g5_duyarlilik.csv).

| Senaryo | 2. gün farkı | 3. gün farkı | 4. gün farkı | 3. gün medyanı | Önce / 72 saatte / sonra / belirsiz (nokta) | Önce / 72 saatte / sonra (GA) |
|---|---|---|---|---|---|---|
| **Ana analiz (Aşama 2)** | 0,077 (0,066–0,089) | 0,033 (0,025–0,041) | 0,022 (0,015–0,029) | 0,000 | 233 / 107 / 134 / 182 | 122 / 1 / 9 |
| Sınır 110 | 0,075 (0,065–0,086) | 0,032 (0,025–0,040) | 0,021 (0,015–0,029) | 0,000 | 233 / 108 / 133 / 182 | 127 / 1 / 10 |
| Orange `>=` satırları `=` | 0,077 (0,066–0,089) | 0,032 (0,024–0,041) | 0,021 (0,014–0,028) | 0,000 | 233 / 106 / 138 / 180 | 124 / 1 / 9 |
| Yağış B / 30 km / 0,7 | 0,079 (0,067–0,090) | 0,032 (0,024–0,039) | 0,024 (0,017–0,032) | 0,000 | 213 / 99 / 133 / 195 | 122 / 1 / 8 |
| Kuru gün 3 gün | 0,072 (0,061–0,082) | 0,028 (0,021–0,035) | 0,017 (0,011–0,023) | 0,000 | 232 / 112 / 132 / 180 | 120 / 2 / 7 |
| Kuru gün 10 gün | 0,080 (0,068–0,092) | 0,035 (0,028–0,043) | 0,024 (0,018–0,032) | 0,003 | 234 / 99 / 135 / 188 | 125 / 3 / 15 |
| Doğrulanmış kaydırma (Görev 1) | 0,088 (0,078–0,100) | 0,032 (0,024–0,040) | 0,024 (0,017–0,032) | 0,002 | 224 / 111 / 139 / 180 | 112 / 4 / 9 |

![Duyarlılık](../sekiller/g10_duyarlilik.png)

- 3. gün farkı bütün senaryolarda 0,028–0,035 arasında. Senaryolar arası oynama, tek bir senaryonun güven aralığından dar.
- En büyük etki 2. günde, yağış günü düzeltmesinden geliyor (0,077 → 0,088).
- Sınırın 104 veya 110 olması sonucu pratikte değiştirmiyor.
- Orange senaryosunda 5.473 satır `=` sayıldı. Bu satırların belirsiz olanları eğriye 1.036 ölçüm ekliyor, ama eğri aynı kalıyor.

## Sonuç

### Ana sonuç bu kontrollerden sonra da geçerli mi?

**Evet, tipik istasyon için.** Yağış gününü düzeltmek, takip örneklerini çıkarmak, sınırı 110 yapmak, yağış ayarını ve kuru gün tanımını değiştirmek sonucu bozmuyor: istasyon medyanı 3. günde kuru düzeye iniyor (fark −0,002 ile 0,003 arası).

İki çekince de aynen duruyor:
- **Ortalama fark 3. günde sıfır değil.** Bölüm 1, 2 ve 5 tablolarında 0,019–0,035 ve güven aralığı sıfırı içermiyor. Bir grup istasyon 72 saatten sonra da kuru düzeyin üstünde.
- **Tek tek istasyonlar için karar verilemiyor.** Bootstrap aralığı, senaryoya göre yalnızca 125–143 istasyonda kesin sınıf veriyor. Sınıf sayıları benzer kalsa da bu, istasyon düzeyindeki belirsizliği azaltmıyor.

Resmi uyarılar da son yağışlı günden ortanca 3 gün sonra kalkıyor, ama dönemlerin %38'inde daha uzun sürüyor.

### Modelleme aşamasında hangi veri seti ve tanımlar kullanılmalı?

| Konu | Öneri |
|---|---|
| Ölçüm | `veri/ent_gun.parquet` (istasyon-gün); tek ölçüm gerekiyorsa `ent_temiz.parquet` |
| Aşım | Enterococcus > 104; 110 yalnızca duyarlılık için |
| Yağış | `veri/yagis_gunluk_dogrulanmis.parquet`: birleşik seri C, 20 km, 0,7, doğrulanmış kaydırma |
| Kuru gün | 7 gün, < 1 mm |
| Kuru referans | Yalnızca eğitim yıllarından, istasyon × mevsim; `kuru_referans.parquet` bütün yılları kullandığı için modele giremez |
| Ölçüm seçimi | Tüm ölçümler. Önceki ölçümün sonucu ve üzerinden geçen gün modele girdi olabilir, çünkü ölçüm sıklığını bunlar etkiliyor. "Şüpheliler hariç" sonucu yanında verilmeli |
| Orange `>=` satırları | Kurum doğrulayana kadar belirsiz kalsın; sonuç buna duyarlı değil |
| İstasyon tipi | `ortak.istasyon_tipleri()`: `elle_tip`, yoksa belirsiz olmayan `uydu_tip`, yoksa `oneri_tip` |
| Plaj dışı istasyonlar | `plaj_disi` = 1 olan 12 istasyon ana analizde yok, duyarlılık analizinde var |
| Uyarı verisi | Girdi değil, yalnızca karşılaştırma |

Modelden önce açık kalan: uydu kararının OSM önerisinden farklı çıktığı ve ikinci incelemeden geçmeyen 56 istasyon.
