# BeachSafe

Veri Madenciliği dönem projesi.

**Proje sorusu:** Kaliforniya'da yağmur sonrası tek tip 72 saat uyarısı her plaj için veriyle örtüşüyor mu?

## Temel tanım

> 100 ml'de 104'ün üzerindeki Enterococcus ölçümü, Kaliforniya'nın yasal standardını (AB 411) aşan, hastalık riski yükselmiş su olarak tanımlanır. Proje kesin güvenli/güvensiz kararı vermez; sınırın aşılma olasılığını ve tahmini toparlanma süresini verir. Resmi uyarıların yerine geçmez.

## Durum

| Aşama | Durum | Çıktı |
|---|---|---|
| Fizibilite: yeterli ölçüm ve yağış olayı var mı? | ✓ | [cikti/ozet.txt](cikti/ozet.txt) |
| Aşama 2: temizlik, yağış eşleşmesi, 72 saat ön analizi | ✓ | [raporlar/rapor_asama2.md](raporlar/rapor_asama2.md) |
| Aşama 3: tekrar üretilebilirlik, yağış günü hizalaması, takip örnekleri, uyarı verisi, duyarlılık | ✓ | [raporlar/rapor_asama3.md](raporlar/rapor_asama3.md) |
| İstasyon tipleri: OpenStreetMap önerisi, yapay zekâ destekli uydu kontrolü (bağımsız elle doğrulama yok) | ✓ | [cikti/asama3/g3_son_tip.md](cikti/asama3/g3_son_tip.md) |
| Aşama 4: model veri seti, lojistik regresyon, LightGBM, istasyon bazında toparlanma süresi, istasyona özel yağış etkisi, eşik duyarlılığı, ham veriyle grup doğrulaması ve ana sonuç tablosu | ✓ | [raporlar/rapor_asama4.md](raporlar/rapor_asama4.md) |
| Aşama 5: kümeleme (tekrarlanabilir özelliklerle, K-means) | ✓ | [raporlar/rapor_asama5.md](raporlar/rapor_asama5.md) |
| Aşama 5: harita uygulaması (Streamlit + Folium, karar destek prototipi) | ✓ | [uygulama/harita.py](uygulama/harita.py) |
| Aşama 6: tek kuru oran tanımı ve dönem sonu raporu | ✓ | [raporlar/donem_sonu_raporu.md](raporlar/donem_sonu_raporu.md) |
| Sonuçların resmi uyarı kayıtlarıyla karşılaştırılması | planlandı | |

Bulgu: tipik istasyonda aşım oranı, yağıştan sonraki 3. günde kuru hava düzeyine iniyor. 25 mm'nin üzerindeki yağışlarda, dere/drenaj noktalarında ve bazı bölgelerde (Tijuana çevresi, Long Beach) fazlalık daha uzun sürüyor. Aşama 3'teki yağış günü, sınır, kuru gün ve takip örneği kontrolleri bu sonucu değiştirmedi. Aşama 4'teki modeller aşımı 72 saat kuralından daha iyi tahmin ediyor: 29 sezonun hepsinde hata daha düşük. Ana sonuç tip × yağış düzeyinde ve ham ölçümlerle doğrulanmış olarak veriliyor (raporun 4c bölümü). Kuru seviye olarak her istasyonun kendi kış kuru oranı kullanılıyor. 2,5–25 mm yağıştan sonra açık plajlarda 72 saat yetiyor. ≥25 mm yağıştan sonra (medyan olay ~47 mm) üç tipte de yetmiyor. Dere ve drenaj ağızlarında küçük yağıştan sonra fazla risk ana eşikte ancak 7. günde kuru düzeye iniyor, ama sonuç eşiğe bağlı (belirsiz). Sonuçlar yalnızca kış yağışları için. İstasyon için yalnızca tip ve kirlilik seviyesi veriliyor, çünkü istasyona özel toparlanma süresi veride zayıf tekrarlanıyor.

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

Kaynak veriler güncellenebilir. Bugün indirilen dosyalarla rapordaki sayılar birebir çıkmayabilir.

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
python betikler/33_rapor_kontrol.py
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
| `33_rapor_kontrol.py` | Dönem sonu raporundaki sayıların çıktı dosyalarıyla karşılaştırılması |
| `ortak.py` | 04–25'in paylaştığı hesaplar; tek başına çalıştırılmaz |
| `../uygulama/harita.py` | Harita uygulaması (Streamlit); veri katmanı `uygulama/uygulama_veri.py` |

Eşikler ve varsayılan ayarlar [betikler/ayarlar.py](betikler/ayarlar.py) dosyasında. Grafik stili `betikler/grafik.py` içinde.

## Klasörler

| Klasör | İçerik | Repoda |
|---|---|---|
| `betikler/` | Analiz betikleri | evet |
| `testler/` | Hesapların küçük örneklerle testleri | evet |
| `uygulama/` | Harita uygulaması | evet |
| `raporlar/` | Aşama raporları | evet |
| `sekiller/` | PNG şekiller | evet |
| `cikti/` | Özet tablolar (büyük `olay_istasyon.csv` hariç) | evet |
| `kaynaklar/` | Veri sözlüğü | evet |
| `ham/`, `veri/`, `ghcn_cache/` | Ham ve ara veri | hayır |
