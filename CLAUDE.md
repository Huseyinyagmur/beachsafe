# BeachSafe çalışma kuralları

Proje özeti, veri kaynakları ve çalıştırma sırası: README.md. Ana sonuçlar README'nin Sonuçlar bölümünde ve `cikti/` altında.

## Veri ve dosyalar
- `ham/` içindeki dosyaları değiştirme. Ara sonuçları `veri/` klasörüne yaz.
- Dosya silmeden önce kullanıcıya sor.
- `ham/`, `veri/`, `ghcn_cache/`, `rain_cache/` ve `raporlar/` repoya girmez.
- Repo herkese açık: kişisel bilgi, e-posta, şifre veya API anahtarı ekleme.

## Sayılar ve raporlar
- Sayı uydurma. Rapordaki her sayı bir betiğin çıktısından gelmeli. Doğrulanmayan bilgiyi "doğrulanmadı" diye belirt.
- Raporları Türkçe yaz ve `raporlar/` klasörüne koy. Bu klasör repoya girmez (`.gitignore`).
- Plaj için "güvenli" veya "güvensiz" kararı verme. Aşım olasılığını ve tahmini toparlanma süresini belirsizliğiyle ver.

## Sızıntı kuralları
- Kuru hava referansını yalnızca eğitim yıllarından hesapla. `veri/kuru_referans.parquet` bütün yılları kullanır; betimsel analiz içindir, modele girdi olamaz.
- Birden çok yılın verisinden hesaplanan özetler (kuru referans vb.) yalnızca eğitim verisinden; tek tek geçmiş ölçümler ise test döneminde de kullanılabilir, ama yalnızca laboratuvar gecikmesi (`LAB_GECIKME_GUN`) dolduktan sonra.
- Aynı günün veya sonraki günlerin ölçümünü kullanma. `takip_supheli` bayrağı da aynı gecikme kuralına uyar.
- Uyarı verisini (`beach-advisories.csv`) modele girdi olarak verme. Yalnızca sonuçları karşılaştırmak için kullan.

## Kod
- Eşikleri ve varsayılan ayarları `betikler/ayarlar.py` içinde tut, betiklere sabit sayı yazma.
- Aşım tanımı: Enterococcus > `ENT_SINIR` (104). `ENT_SINIR_DUYARLILIK` (110) yalnızca duyarlılık analizi içindir.
- Dosya yollarını proje köküne (`KOK`) göre kur.

## Tekrar üretilebilirlik
- Rastgelelik kullanan her hesapta tohumu `betikler/ayarlar.py` içinden oku.
- Ara tabloları kaydetmeden önce anahtar sütunlara göre (istasyon, tarih, olay_id) sırala. Satır sırası bootstrap sonucunu değiştirir.
- Birden çok betiğin kullandığı hesabı `betikler/ortak.py` içine koy, kopyalama.

## Kod yazım kuralları
Bu bir öğrenci projesi; kod derste anlatılabilmeli. Kısa veya zekice değil, anlaşılır ve sade yaz.
- Her betiğin başında kısa bir açıklama olsun: ne yapıyor, hangi dosyaları okuyor, hangilerini üretiyor, nasıl çalıştırılıyor.
- Kodu küçük fonksiyonlara böl. Her fonksiyon tek bir iş yapsın ve kısa bir docstring'i olsun.
- Değişken ve fonksiyon adları anlamlı, Türkçe ve mevcut betiklerle tutarlı olsun (ör. `kuru_referans`, `olay_sonrasi_gun`). Döngü sayaçları dışında tek harfli ad kullanma.
- Yorumlar kodun "ne" yaptığını değil, "neden" öyle yapıldığını açıklasın. Örnek: `# Sansürlü '<' değerleri asla aşım sayılmaz, çünkü gerçek değer sınırın altında.`
- İç içe geçmiş uzun tek satırlık ifade, gereksiz sınıf ve gereksiz soyutlama kullanma. Uzun pandas zincirlerini ara değişkenlerle adım adım yaz.
- Sabit sayıları koda gömme; `ayarlar.py`'den oku.
- Betik, hangi adımda olduğunu ve önemli sayıları ekrana yazdırsın.
- Kullanılmayan kod, eski deneme ve yorum satırına alınmış kod bırakma.
- Mevcut betikleri baştan yazma. Değiştirmen gereken betiği sadeleştirebilirsin; çıktılarının birebir aynı kaldığını göster.
