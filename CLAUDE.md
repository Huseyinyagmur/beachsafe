# BeachSafe çalışma kuralları

Proje özeti, veri kaynakları ve çalıştırma sırası: README.md. Son bulgular ve açık sorunlar: raporlar/rapor_asama2.md.

## Veri ve dosyalar
- `ham/` içindeki dosyaları değiştirme. Ara sonuçları `veri/` klasörüne yaz.
- Dosya silmeden önce kullanıcıya sor.
- `ham/`, `veri/`, `ghcn_cache/` ve `rain_cache/` repoya girmez.
- Repo herkese açık: kişisel bilgi, e-posta, şifre veya API anahtarı ekleme.

## Sayılar ve raporlar
- Sayı uydurma. Rapordaki her sayı bir betiğin çıktısından gelmeli. Doğrulanmayan bilgiyi "doğrulanmadı" diye belirt.
- Raporları Türkçe yaz ve `raporlar/` klasörüne koy.
- Plaj için "güvenli" veya "güvensiz" kararı verme. Aşım olasılığını ve tahmini toparlanma süresini belirsizliğiyle ver.

## Sızıntı kuralları
- Kuru hava referansını yalnızca eğitim yıllarından hesapla. `veri/kuru_referans.parquet` bütün yılları kullanır; betimsel analiz içindir, modele girdi olamaz.
- "Önceki ölçüm" yalnızca tahmin edilen tarihten önceki ölçümdür. Aynı günün veya sonraki günlerin ölçümünü kullanma.
- Uyarı verisini (`beach-advisories.csv`) modele girdi olarak verme. Yalnızca sonuçları karşılaştırmak için kullan.

## Kod
- Eşikleri ve varsayılan ayarları `betikler/ayarlar.py` içinde tut, betiklere sabit sayı yazma.
- Aşım tanımı: Enterococcus > `ENT_SINIR` (104). `ENT_SINIR_DUYARLILIK` (110) yalnızca duyarlılık analizi içindir.
- Dosya yollarını proje köküne (`KOK`) göre kur.
