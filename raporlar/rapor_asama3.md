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
