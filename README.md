# BeachSafe

Veri Madenciliği dönem projesi.

**Proje sorusu:** Kaliforniya'da yağmur sonrası tek tip 72 saat uyarısı her plaj için veriyle örtüşüyor mu?

## Temel tanım

> 100 ml'de 104'ün üzerindeki Enterococcus ölçümü, Kaliforniya'nın yasal standardını (AB 411) aşan, hastalık riski yükselmiş su olarak tanımlanır. Proje kesin güvenli/güvensiz kararı vermez; sınırın aşılma olasılığını ve tahmini toparlanma süresini verir. Resmi uyarıların yerine geçmez.

## Durum

| Aşama | Durum | Çıktı |
|---|---|---|
| Fizibilite: yeterli ölçüm ve yağış olayı var mı? | ✓ | [cikti/ozet.txt](cikti/ozet.txt) |
| Aşama 2: temizlik, yağış eşleşmesi, 72 saat ön analizi | ✓ | [cikti/asama2/](cikti/asama2/) |
| Aşama 3: tekrar üretilebilirlik, yağış günü hizalaması, takip örnekleri, uyarı verisi, duyarlılık | ✓ | [cikti/asama3/g5_duyarlilik.md](cikti/asama3/g5_duyarlilik.md) |
| İstasyon tipleri: OpenStreetMap önerisi, yapay zekâ destekli uydu kontrolü (bağımsız elle doğrulama yok) | ✓ | [cikti/asama3/g3_son_tip.md](cikti/asama3/g3_son_tip.md) |
| Aşama 4: model veri seti, lojistik regresyon, LightGBM, istasyon bazında toparlanma süresi, istasyona özel yağış etkisi, eşik duyarlılığı, ham veriyle grup doğrulaması ve ana sonuç tablosu | ✓ | [cikti/asama4/g4c_ana_sonuc.md](cikti/asama4/g4c_ana_sonuc.md) |
| Aşama 5: kümeleme (tekrarlanabilir özelliklerle, K-means) | ✓ | [cikti/asama5/k1_kumeleme.md](cikti/asama5/k1_kumeleme.md) |
| Aşama 5: harita uygulaması (Streamlit + Folium, karar destek prototipi) | ✓ | [uygulama/harita.py](uygulama/harita.py) |
| Aşama 6: tek kuru oran tanımı (kirlilik seviyesi ve kümeleme aynı tanımla) | ✓ | [cikti/asama4/g4c_istasyon.md](cikti/asama4/g4c_istasyon.md) |
| Sonuçların resmi uyarı kayıtlarıyla karşılaştırılması | planlandı | |

## Sonuçlar

Veri: 696 istasyonda 597.981 istasyon-gün (1998–2026). Her yağış sonrası ölçüm, aynı istasyonun kendi kış kuru aşım oranıyla karşılaştırıldı.

- Tipik istasyonda aşım oranı yağıştan sonraki 3. günde kuru hava düzeyine iniyor, ama bu plaj tipine ve yağış miktarına göre değişiyor.
- Açık plajlarda küçük ve orta yağmurdan (2,5–25 mm) sonra 72 saat yetiyor. Büyük yağmurdan (≥25 mm) sonra üç tipte de yetmiyor.
- Dere ağızları ve kapalı koylarda küçük ve orta yağmurdaki sonuç belirsiz: eğilim 3 günden uzun, ama sınıf seçilen eşiğe göre değişiyor.
- Veriye dayalı modeller aşımı 72 saat kuralından daha iyi tahmin ediyor: 29 sezonun hepsinde hata daha düşük.
- İstasyonların kirlilik düzeyi veride tekrarlanıyor, toparlanma hızı tekrarlanmıyor. Bu yüzden bekleme süresi tip × yağış düzeyinde veriliyor; istasyon için yalnızca tip ve kirlilik seviyesi var.
- Toparlanma güvenli demek değil: kirliliği yüksek plajlarda su kuru havada da sık sık sınırı aşıyor. Sonuçlar yalnızca kış (Kasım–Mart) yağışları için.

**Ana sonuç tablosu:** toparlanma günü [%95 istasyon bootstrap aralığı] ve 72 saat sınıfı. Kaynak: [cikti/asama4/g4c_ana_sonuc.md](cikti/asama4/g4c_ana_sonuc.md).

| Tip | 2,5–10 mm | 10–25 mm | Büyük yağış (≥25 mm, medyan ~47 mm) | Büyük yağış, sezonun ilk yağışı |
|---|---|---|---|---|
| Açık plaj | 3 [2–3], **yetiyor** | 3 [3–3], **yetiyor** | 6 [4–dönmedi], **yetmiyor** | 4 [2–9], belirsiz |
| Dere/drenaj | 7 [3–7], belirsiz | 7 [3–8], belirsiz | dönmedi [8–dönmedi], **yetmiyor** | dönmedi [8–dönmedi]\*, belirsiz |
| Kapalı koy | 4 [3–4], belirsiz | 4 [3–6], belirsiz | 4 [4–5], **yetmiyor** | dönmedi [6–dönmedi]\*, belirsiz |

"dönmedi": 10 gün içinde kuru düzeye inmedi. \* Grup ham veriyle sınanamadı; değer modelin tahmini, hücre bu yüzden belirsiz.

**Model karşılaştırması:** yağış sonrası 0–10. günler (129.509 satır), sezon dışarıda tahmin, 29 sezon. Kaynak: [cikti/asama4/g1_kiyas.md](cikti/asama4/g1_kiyas.md), [g2_lojistik.md](cikti/asama4/g2_lojistik.md), [g3_lightgbm.md](cikti/asama4/g3_lightgbm.md).

| Yöntem | Brier | Kurala göre kazanç | ROC-AUC | Duyarlılık* |
|---|---|---|---|---|
| 72 saat kuralı | 0,1222 | 0 | 0,632 | 0,672 |
| Son ölçüm | 0,1219 | 0,002 | 0,611 | 0,556 |
| Kuru referans | 0,1188 | 0,028 | 0,716 | 0,720 |
| Lojistik regresyon | 0,0931 | 0,238 | 0,843 | 0,880 |
| LightGBM | 0,0881 | 0,279 | 0,853 | 0,886 |

\* 72 saat kuralıyla aynı özgüllükte (0,592). Kurala göre kazanç = 1 − Brier(model) / Brier(kural).

## Veri

Ham ve ara veri bu repoda yok. Ölçüm dosyası tek başına yaklaşık 1,8 GB.

| Kaynak | İçerik | Nasıl indirilir |
|---|---|---|
| [BeachWatch, California Open Data](https://data.ca.gov/dataset/b9c8ce91-40ff-4ad3-8164-bc17c46afb44) | Su kalitesi ölçümleri, istasyonlar, uyarılar, plaj bilgileri | `betikler/00_veri_indir.py`, `ham/` klasörüne |
| [NOAA GHCN-Daily](https://www.ncei.noaa.gov/products/land-based-station/global-historical-climatology-network-daily) | Günlük yağış | Fizibilite betiği ve `03_yagis_eslestir.py`, `ghcn_cache/` klasörüne |
| [OpenStreetMap, Geofabrik Kaliforniya dosyası](https://download.geofabrik.de/north-america/us/california.html) | Dere, drenaj, liman, mendirek ve kıyı çizgisi | `betikler/13_osm_hazirla.py`, `ham/osm/` klasörüne (yaklaşık 1,3 GB) |
| [Esri World Imagery](https://www.arcgis.com/home/item.html?id=10df2279f9684e4a9f6a7f08febac2a9) | 242 istasyonun 400 m × 400 m uydu görüntüsü | `betikler/17_uydu_indir.py`, `veri/uydu/` klasörüne (istekler arası 1,5 saniye) |

Veri sözlüğü: [kaynaklar/sozluk/beach-watch-data-dictionary.pdf](kaynaklar/sozluk/beach-watch-data-dictionary.pdf)

İstasyon tipi önerileri © OpenStreetMap katkıcılarının verisinden üretildi ([ODbL](https://www.openstreetmap.org/copyright)). Uydu görüntüleri Esri World Imagery'ye ait (kaynak: Esri ve veri sağlayıcıları); repoda yok, yalnızca istasyon tipini kontrol etmek için kullanıldı.

Kaynak veriler güncellenebilir. Bugün indirilen dosyalarla buradaki sayılar birebir çıkmayabilir.

## Kurulum

Python 3.13 ile kullanıldı.

```
pip install -r requirements.txt
```

## Harita uygulaması

Uygulama yalnızca repodaki küçük özet tabloları okur (`cikti/asama4/g4c_ana_sonuc.csv`, `cikti/asama4/g4c_istasyon.csv`, `cikti/asama5/k1_ozellikler.csv`). Ham veri gerekmez. Proje kökünden çalıştırın:

```
streamlit run uygulama/harita.py
```

Tarayıcıda `http://localhost:8501` açılır. Altlık OpenStreetMap karoları internetten yüklenir. Bu bir karar destek prototipidir, resmi plaj uyarılarının yerine geçmez. Ekran görüntüleri: `sekiller/g27`–`g30`.

## Çalıştırma sırası

Komutları proje kökünden, bu sırayla çalıştırın:

```
python betikler/00_veri_indir.py
python betikler/beachwatch_fizibilite.py
python betikler/01_ent_ham_parquet.py
python betikler/02_temizle.py
python betikler/03_yagis_eslestir.py --secim
python betikler/04_olay_referans.py
python betikler/05_betimsel.py
python betikler/06_iyilesme.py
```

Aşama 3 için devamında:

```
python betikler/07_okuma_saati.py
python betikler/03_yagis_eslestir.py --secim --hizalama obs
python betikler/03_yagis_eslestir.py --secim --hizalama dogrulanmis
python betikler/03_yagis_eslestir.py --secim B --km 30
python betikler/08_hizalama.py
python betikler/09_takip_ornegi.py
python betikler/10_istasyon_kontrol_listesi.py
python betikler/11_uyari_verisi.py
python betikler/12_duyarlilik.py
python betikler/13_osm_hazirla.py
python betikler/14_istasyon_tipi_oneri.py
python betikler/15_dogrulama_ornegi.py
python betikler/17_uydu_indir.py
python betikler/18_uydu_karsilastir.py
python betikler/19_son_tip.py
```

Aşama 4 için devamında:

```
python betikler/20_yeni_tip_tablolari.py
python betikler/21_model_verisi.py
python betikler/22_kiyas_yontemleri.py
python betikler/23_lojistik.py
python betikler/24_lightgbm.py
python betikler/25_toparlanma.py
python betikler/26_istasyon_egimi.py
python betikler/27_toparlanma_olcusu.py
python betikler/28_esik_duyarlilik.py
python betikler/29_ham_grup_dogrulama.py
python betikler/30_ana_sonuc.py
python betikler/31_istasyon_kirlilik.py
python betikler/32_kumeleme.py
```

Sızıntı kurallarının ve metriklerin testleri: `python -m pytest testler`

İsteğe bağlı: `dogrulama_ornegi` = 1 olan 30 satıra bir insan bağımsız olarak bakarsa (şu ana kadar yapılmadı):

```
python betikler/16_oneri_dogrulugu.py
```

| Betik | İşi |
|---|---|
| `00_veri_indir.py` | BeachWatch dosyalarını indirir, var olanı atlar |
| `beachwatch_fizibilite.py` | Fizibilite sayıları. NOAA istasyon listesini de indirir; `03` bu listeye, `06` ise `cikti/istasyon_ozet.csv` dosyasına ihtiyaç duyar |
| `01_ent_ham_parquet.py` | Enterococcus satırlarını ham CSV'den ayırır |
| `02_temizle.py` | Temiz ölçüm ve istasyon-gün tabloları |
| `03_yagis_eslestir.py` | Plajları yağış istasyonlarıyla eşleştirir. `--secim` olmadan yalnızca karşılaştırma ızgarasını hesaplar |
| `04_olay_referans.py` | Yağış olayları ve kuru hava referansı |
| `05_betimsel.py` | Tablolar ve şekiller |
| `06_iyilesme.py` | İstasyon bazında iyileşme günü |
| `07_okuma_saati.py` | Yağış okuma saatleri; hangi kaynağın tarihi kaymış |
| `08_hizalama.py` | Üç yağış serisiyle sonuçların karşılaştırması |
| `09_takip_ornegi.py` | Takip örneği bayrağı ve etkisi |
| `10_istasyon_kontrol_listesi.py` | Dere/drenaj noktaları için elle kontrol listesi |
| `11_uyari_verisi.py` | Resmi uyarıların süresi, nedeni ve yağışla eşleşmesi |
| `12_duyarlilik.py` | Bütün senaryolar tek tabloda |
| `13_osm_hazirla.py` | OpenStreetMap dosyasını indirir, istasyon çevresindeki öğeleri ayıklar |
| `14_istasyon_tipi_oneri.py` | Kontrol listesine istasyon tipi önerisi ve `kontrol_et` işareti yazar |
| `15_dogrulama_ornegi.py` | Önerilerin doğruluğunu ölçmek için her tipten 10 satırlık rastgele örnek seçer |
| `16_oneri_dogrulugu.py` | Elle kontrolden sonra önerilerin doğruluğunu tip bazında hesaplar |
| `17_uydu_indir.py` | Kontrol edilecek istasyonların uydu görüntüsünü indirir ve istasyonu işaretler |
| `18_uydu_karsilastir.py` | Görüntülere bakılarak verilen kararları listeye ekler, önerilerle karşılaştırır |
| `19_son_tip.py` | Son istasyon tiplerinin dağılımı ve kıyıdan uzak istasyonların listesi |
| `20_yeni_tip_tablolari.py` | Aşama 2 tablolarını son tip ve düzeltilmiş yağışla yeniden hesaplar, eskiyle yan yana koyar |
| `21_model_verisi.py` | Model veri seti: yağış sonrası ve kuru gün satırları, girdiler, hedef |
| `22_kiyas_yontemleri.py` | Sezon dışarıda çapraz doğrulama ve kıyas yöntemlerinin metrikleri |
| `23_lojistik.py` | Lojistik regresyon: sezon dışarıda başarı, odds oranları (yaklaşık 15 dakika) |
| `24_lightgbm.py` | LightGBM karşılaştırması ve SHAP (yaklaşık 6 dakika) |
| `25_toparlanma.py` | İstasyon bazında toparlanma günü ve 72 saatin yeterli olma olasılığı |
| `26_istasyon_egimi.py` | Lojistik modele istasyon × yağış etkileri, ayrı L2 cezası ve sezon dışarıda karşılaştırma (yaklaşık 13 dakika) |
| `27_toparlanma_olcusu.py` | Toparlanma gününün mutlak ve göreli ölçüsü, kirlilik seviyesiyle ilişkisi |
| `28_esik_duyarlilik.py` | Tip × yağış senaryosu medyan toparlanma gününün eşiğe duyarlılığı |
| `29_ham_grup_dogrulama.py` | Tip × yağış grubunda ham fazla risk, istasyon kümeli bootstrap ve iki modelle karşılaştırma |
| `30_ana_sonuc.py` | Ana sonuç tablosu: tip × senaryo toparlanma günü, aralığı ve 72 saat sınıfı |
| `31_istasyon_kirlilik.py` | İstasyon tablosu: tip ve kış kuru referansına göre kirlilik seviyesi |
| `32_kumeleme.py` | İstasyon özelliklerinin tekrarlanabilirliği, K-means / Ward kümeleme, kararlılık, tiplerle karşılaştırma, harita |
| `ortak.py` | 04–25'in paylaştığı hesaplar; tek başına çalıştırılmaz |
| `../uygulama/harita.py` | Harita uygulaması (Streamlit); veri katmanı `uygulama/uygulama_veri.py` |

Eşikler ve varsayılan ayarlar [betikler/ayarlar.py](betikler/ayarlar.py) dosyasında. Grafik stili `betikler/grafik.py` içinde.

## Klasörler

| Klasör | İçerik | Repoda |
|---|---|---|
| `betikler/` | Analiz betikleri | evet |
| `testler/` | Hesapların küçük örneklerle testleri | evet |
| `uygulama/` | Harita uygulaması | evet |
| `raporlar/` | Aşama raporları (yerel) | hayır |
| `sekiller/` | PNG şekiller | evet |
| `cikti/` | Özet tablolar (büyük `olay_istasyon.csv` hariç) | evet |
| `kaynaklar/` | Veri sözlüğü | evet |
| `ham/`, `veri/`, `ghcn_cache/` | Ham ve ara veri | hayır |
