### Aday ozellikler, butun veri

| ozellik | istasyon | medyan | en_buyuk |
|---|---|---|---|
| kis_kuru | 566 | 0.048 | 0.992 |
| yaz_kuru | 690 | 0.022 | 1.000 |
| erken_fazla | 538 | 0.142 | 0.652 |
| gec_fazla | 574 | 0.009 | 0.348 |
| buyuk_yagis | 196 | 0.252 | 0.811 |

### Aday ozelliklerin tekrarlanabilirligi (tek / cift su yili, Spearman)

| ozellik | istasyon | spearman | kumelemeye_girer |
|---|---|---|---|
| kis_kuru | 435 | 0.834 | evet |
| yaz_kuru | 666 | 0.804 | evet |
| erken_fazla | 354 | 0.802 | evet |
| gec_fazla | 389 | 0.206 | hayir |
| buyuk_yagis | 42 | 0.439 | hayir |

Kumelemeye giren ozellikler: kis_kuru, yaz_kuru, erken_fazla. Kumelenen istasyon: 500 / 696 (bu ozelliklerin hepsi hesaplanabilen istasyonlar).

### Kume sayisi secimi

| donusum | yontem | k | siluet | en_kucuk_kume | iki_yari_ari |
|---|---|---|---|---|---|
| karekok | K-means | 2 | 0.454 | 154 | 0.671 |
| karekok | K-means | 3 | 0.426 | 22 | 0.581 |
| karekok | K-means | 4 | 0.412 | 20 | 0.427 |
| karekok | K-means | 5 | 0.365 | 19 | 0.423 |
| karekok | K-means | 6 | 0.360 | 18 | 0.304 |
| karekok | Ward | 2 | 0.453 | 129 | 0.238 |
| karekok | Ward | 3 | 0.425 | 63 | 0.229 |
| karekok | Ward | 4 | 0.304 | 63 | 0.330 |
| karekok | Ward | 5 | 0.314 | 8 | 0.356 |
| karekok | Ward | 6 | 0.308 | 8 | 0.390 |
| yok | K-means | 2 | 0.759 | 18 | 0.725 |
| yok | K-means | 3 | 0.491 | 17 | 0.634 |
| yok | K-means | 4 | 0.501 | 13 | 0.535 |
| yok | K-means | 5 | 0.445 | 13 | 0.498 |
| yok | K-means | 6 | 0.449 | 8 | 0.554 |
| yok | Ward | 2 | 0.756 | 18 | 0.230 |
| yok | Ward | 3 | 0.487 | 18 | 0.236 |
| yok | Ward | 4 | 0.471 | 18 | 0.255 |
| yok | Ward | 5 | 0.397 | 18 | 0.311 |
| yok | Ward | 6 | 0.400 | 8 | 0.382 |

### Secilen kumeler (K-means, k = 3): ozellik medyanlari

| kume | ad | istasyon | kis_kuru | yaz_kuru | erken_fazla |
|---|---|---|---|---|---|
| 0 | temiz, yagmura az tepki veren | 301 | 0.022 | 0.012 | 0.090 |
| 1 | yagmurla kirlenen | 177 | 0.110 | 0.068 | 0.320 |
| 2 | surekli kirli | 22 | 0.559 | 0.591 | 0.189 |

### Kararlilik

| olcu | deger |
|---|---|
| iki yari uyumu (ARI), K-means | 0.581 |
| iki yari uyumu (ARI), Ward | 0.229 |
| K-means ile Ward uyumu (ARI) | 0.486 |
| iki yarida da ozelligi olan istasyon | 345.000 |

### Tek yari ile cift yari kumeleri (istasyon sayisi)

| tek yari | temiz, yagmura az tepki veren | yagmurla kirlenen | surekli kirli |
|---|---|---|---|
| temiz, yagmura az tepki veren | 166 | 23 | 3 |
| yagmurla kirlenen | 13 | 63 | 11 |
| surekli kirli | 3 | 5 | 58 |

### Kume x istasyon tipi (istasyon sayisi)

| kume_adi | acik_plaj | dere_drenaj | kapali_koy |
|---|---|---|---|
| temiz, yagmura az tepki veren | 176 | 89 | 34 |
| yagmurla kirlenen | 37 | 62 | 78 |
| surekli kirli | 1 | 17 | 4 |

### Kume x istasyon tipi: tipin kumelere dagilimi (sutun %)

| kume_adi | acik_plaj | dere_drenaj | kapali_koy |
|---|---|---|---|
| temiz, yagmura az tepki veren | 82.2 | 53.0 | 29.3 |
| yagmurla kirlenen | 17.3 | 36.9 | 67.2 |
| surekli kirli | 0.5 | 10.1 | 3.4 |

### Ki-kare testi ve Cramer's V

| istasyon | ki_kare | serbestlik | p_degeri | cramer_v |
|---|---|---|---|---|
| 498 | 110.3217 | 4 | 0.0000 | 0.3328 |

### Kume x ilce (istasyon sayisi)

| ilce | temiz, yagmura az tepki veren | yagmurla kirlenen | surekli kirli |
|---|---|---|---|
| Orange | 77 | 75 | 16 |
| Los Angeles | 47 | 28 | 2 |
| San Mateo | 17 | 9 | 2 |
| Santa Barbara | 12 | 6 | 1 |
| Ventura | 47 | 3 | 1 |
| Monterey | 5 | 1 | 0 |
| East Bay Parks District | 6 | 2 | 0 |
| Long Beach City | 0 | 19 | 0 |
| San Luis Obispo | 21 | 1 | 0 |
| San Francisco | 12 | 4 | 0 |
| San Diego | 44 | 19 | 0 |
| Santa Cruz | 13 | 10 | 0 |

### Kumelenmeyen istasyonlar: eksik ozellik

| bolge | bolgedeki_istasyon | kumelenmeyen | kis_kuru eksik | yaz_kuru eksik | erken_fazla eksik |
|---|---|---|---|---|---|
| guney (enlem < 36) | 548 | 129 | 65 | 3 | 125 |
| kuzey (enlem >= 36) | 148 | 67 | 65 | 3 | 33 |

### Kirlilik seviyesi (31) x kume (istasyon sayisi)

| kirlilik | temiz, yagmura az tepki veren | yagmurla kirlenen | surekli kirli | kumelenmedi (veri yetersiz) |
|---|---|---|---|---|
| dusuk | 143 | 6 | 0 | 16 |
| orta | 124 | 43 | 0 | 24 |
| yuksek | 34 | 128 | 22 | 26 |
| veri yetersiz | 0 | 0 | 0 | 130 |

### Uyusmayan uc durumlar

| durum | istasyon |
|---|---|
| yuksek kirlilik, temiz kume | 34 |
| dusuk kirlilik, yagmurla kirlenen ya da surekli kirli kume | 6 |

### Yuksek kirlilikli istasyonlar: kumeye gore ozellik medyanlari

| kume_adi | kis_kuru | yaz_kuru | erken_fazla |
|---|---|---|---|
| temiz, yagmura az tepki veren | 0.099 | 0.046 | 0.075 |
| yagmurla kirlenen | 0.135 | 0.082 | 0.306 |
| surekli kirli | 0.559 | 0.591 | 0.189 |
