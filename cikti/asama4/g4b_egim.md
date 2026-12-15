
### butun satirlar

| yontem | brier | brier_skill | log_loss | pr_auc | roc_auc | duyarlilik | ozgulluk |
|---|---|---|---|---|---|---|---|
| 72 saat kurali | 0.0704 | 0.0000 | 0.2650 | 0.1252 | 0.5956 | 0.2735 | 0.9182 |
| Lojistik (Asama 4) | 0.0561 | 0.2043 | 0.2043 | 0.4435 | 0.8421 | 0.5423 | 0.9182 |
| Lojistik + istasyon x yagis | 0.0553 | 0.2144 | 0.2022 | 0.4570 | 0.8444 | 0.5459 | 0.9182 |
| LightGBM (Asama 4) | 0.0540 | 0.2334 | 0.1970 | 0.4764 | 0.8539 | 0.5628 | 0.9182 |

### yagis sonrasi (0-10. gun)

| yontem | brier | brier_skill | log_loss | pr_auc | roc_auc | duyarlilik | ozgulluk |
|---|---|---|---|---|---|---|---|
| 72 saat kurali | 0.1222 | 0.0000 | 0.4051 | 0.2095 | 0.6316 | 0.6720 | 0.5916 |
| Lojistik (Asama 4) | 0.0931 | 0.2384 | 0.3082 | 0.5448 | 0.8432 | 0.8800 | 0.5916 |
| Lojistik + istasyon x yagis | 0.0899 | 0.2646 | 0.3010 | 0.5746 | 0.8482 | 0.8820 | 0.5916 |
| LightGBM (Asama 4) | 0.0881 | 0.2789 | 0.2956 | 0.5880 | 0.8533 | 0.8864 | 0.5916 |

### yagis sonrasi 4-10. gun

| yontem | brier | brier_skill | log_loss | pr_auc | roc_auc | duyarlilik | ozgulluk |
|---|---|---|---|---|---|---|---|
| 72 saat kurali | 0.0809 | 0.0000 | 0.3034 | 0.0939 | 0.5000 | 0.0000 | 1.0000 |
| Lojistik (Asama 4) | 0.0652 | 0.1950 | 0.2341 | 0.4015 | 0.8152 | 0.0350 | 1.0000 |
| Lojistik + istasyon x yagis | 0.0651 | 0.1963 | 0.2349 | 0.4052 | 0.8128 | 0.0348 | 1.0000 |
| LightGBM (Asama 4) | 0.0637 | 0.2131 | 0.2294 | 0.4257 | 0.8218 | 0.0357 | 1.0000 |

### Sezonlar arasi dagilim

| yontem | brier_medyan | brier_en_dusuk | brier_en_yuksek | skill_medyan | roc_auc_medyan | pr_auc_medyan | duyarlilik_medyan | kuraldan_iyi_sezon | sezon |
|---|---|---|---|---|---|---|---|---|---|
| 72 saat kurali | 0.069 | 0.045 | 0.130 | 0.000 | 0.595 | 0.117 | 0.254 | 0 | 29 |
| Lojistik (Asama 4) | 0.056 | 0.040 | 0.103 | 0.180 | 0.849 | 0.448 | 0.544 | 29 | 29 |
| Lojistik + istasyon x yagis | 0.055 | 0.039 | 0.101 | 0.199 | 0.852 | 0.453 | 0.552 | 29 | 29 |
| LightGBM (Asama 4) | 0.055 | 0.038 | 0.096 | 0.226 | 0.857 | 0.480 | 0.568 | 29 | 29 |

Yeni modelin Brier skorunun eski lojistikten dusuk oldugu sezon: 29 / 29; log loss'u dusuk oldugu sezon: 29 / 29
Sezon basina Brier farki (yeni - eski): medyan -0.000652, en dusuk -0.001685, en yuksek -0.000147

### Kalibrasyon, Lojistik (Asama 4), yagis sonrasi (0-10. gun)

| olasilik_kutusu | n | ortalama_tahmin | gerceklesen | fark |
|---|---|---|---|---|
| (-0.001, 0.02] | 25337 | 0.012 | 0.012 | 0.000 |
| (0.02, 0.05] | 29793 | 0.033 | 0.035 | 0.002 |
| (0.05, 0.1] | 24109 | 0.072 | 0.084 | 0.012 |
| (0.1, 0.15] | 12967 | 0.123 | 0.126 | 0.004 |
| (0.15, 0.2] | 8182 | 0.173 | 0.183 | 0.010 |
| (0.2, 0.3] | 9296 | 0.245 | 0.259 | 0.015 |
| (0.3, 0.5] | 10216 | 0.390 | 0.394 | 0.004 |
| (0.5, 1.0] | 9609 | 0.704 | 0.650 | -0.054 |

### Kalibrasyon, Lojistik (Asama 4), yagis sonrasi 4-10. gun

| olasilik_kutusu | n | ortalama_tahmin | gerceklesen | fark |
|---|---|---|---|---|
| (-0.001, 0.02] | 19174 | 0.012 | 0.012 | 0.000 |
| (0.02, 0.05] | 20288 | 0.033 | 0.035 | 0.002 |
| (0.05, 0.1] | 14313 | 0.072 | 0.083 | 0.011 |
| (0.1, 0.15] | 6805 | 0.122 | 0.113 | -0.009 |
| (0.15, 0.2] | 3575 | 0.173 | 0.163 | -0.010 |
| (0.2, 0.3] | 3140 | 0.243 | 0.231 | -0.012 |
| (0.3, 0.5] | 2828 | 0.388 | 0.397 | 0.009 |
| (0.5, 1.0] | 1431 | 0.691 | 0.682 | -0.009 |

### Kalibrasyon, Lojistik + istasyon x yagis, yagis sonrasi (0-10. gun)

| olasilik_kutusu | n | ortalama_tahmin | gerceklesen | fark |
|---|---|---|---|---|
| (-0.001, 0.02] | 28406 | 0.011 | 0.015 | 0.004 |
| (0.02, 0.05] | 28448 | 0.033 | 0.040 | 0.007 |
| (0.05, 0.1] | 23359 | 0.072 | 0.078 | 0.007 |
| (0.1, 0.15] | 12213 | 0.123 | 0.125 | 0.003 |
| (0.15, 0.2] | 7930 | 0.173 | 0.175 | 0.002 |
| (0.2, 0.3] | 9151 | 0.244 | 0.237 | -0.007 |
| (0.3, 0.5] | 9772 | 0.390 | 0.389 | -0.001 |
| (0.5, 1.0] | 10230 | 0.705 | 0.676 | -0.029 |

### Kalibrasyon, Lojistik + istasyon x yagis, yagis sonrasi 4-10. gun

| olasilik_kutusu | n | ortalama_tahmin | gerceklesen | fark |
|---|---|---|---|---|
| (-0.001, 0.02] | 21402 | 0.011 | 0.014 | 0.003 |
| (0.02, 0.05] | 18657 | 0.033 | 0.040 | 0.007 |
| (0.05, 0.1] | 13967 | 0.071 | 0.077 | 0.006 |
| (0.1, 0.15] | 6308 | 0.122 | 0.116 | -0.006 |
| (0.15, 0.2] | 3588 | 0.173 | 0.169 | -0.003 |
| (0.2, 0.3] | 3254 | 0.241 | 0.206 | -0.035 |
| (0.3, 0.5] | 2734 | 0.389 | 0.388 | -0.002 |
| (0.5, 1.0] | 1644 | 0.684 | 0.668 | -0.016 |

### Egim cezasi: secildigi test sezonu sayisi

| ceza | sezon |
|---|---|
| 1.500 | 29 |

### Egim cezasi: butun veride ic dogrulama log loss'u

| ceza | log_loss |
|---|---|
| 300.000000 | 0.203553 |
| 100.000000 | 0.203261 |
| 30.000000 | 0.202748 |
| 10.000000 | 0.202243 |
| 3.000000 | 0.201906 |
| 1.500000 | 0.201879 |

Butun veride secilen ceza: 1.5

### Istasyona ozel etkilerin dagilimi (log-odds), her ceza icin

| ceza | etki | std | yuzde5 | medyan | yuzde95 | odds_15_kat_ustu | istasyon |
|---|---|---|---|---|---|---|---|
| 1.500 | istasyon_gec | 0.497 | -0.775 | -0.033 | 0.919 | 273 | 696 |
| 1.500 | istasyon_yagis | 0.630 | -0.965 | -0.051 | 1.012 | 382 | 696 |
| 3.000 | istasyon_gec | 0.357 | -0.560 | -0.021 | 0.647 | 159 | 696 |
| 3.000 | istasyon_yagis | 0.505 | -0.799 | -0.039 | 0.807 | 290 | 696 |
| 10.000 | istasyon_gec | 0.170 | -0.255 | -0.014 | 0.309 | 22 | 696 |
| 10.000 | istasyon_yagis | 0.306 | -0.508 | -0.021 | 0.487 | 122 | 696 |
| 30.000 | istasyon_gec | 0.074 | -0.108 | -0.006 | 0.123 | 2 | 696 |
| 30.000 | istasyon_yagis | 0.166 | -0.278 | -0.008 | 0.257 | 27 | 696 |
| 100.000 | istasyon_gec | 0.027 | -0.036 | -0.002 | 0.040 | 0 | 696 |
| 100.000 | istasyon_yagis | 0.071 | -0.105 | -0.002 | 0.101 | 1 | 696 |
| 300.000 | istasyon_gec | 0.010 | -0.013 | -0.001 | 0.014 | 0 | 696 |
| 300.000 | istasyon_yagis | 0.029 | -0.038 | -0.001 | 0.038 | 0 | 696 |

### Secilen cezada, istasyonun yagis sonrasi veri miktarina gore yayilim

| yagis_satiri_grubu | istasyon | yagis_satiri_medyan | istasyon_yagis_std | istasyon_gec_std |
|---|---|---|---|---|
| az | 232 | 58.000 | 0.536 | 0.400 |
| orta | 233 | 144.000 | 0.623 | 0.531 |
| cok | 231 | 281.000 | 0.715 | 0.547 |

### Tek ve cift sezonlarla ayri kurulan modellerin uyumu (ceza 1.5)

| etki | istasyon | spearman | ilk_yari_std | ikinci_yari_std |
|---|---|---|---|---|
| istasyon | 696 | 0.862 | 0.960 | 0.979 |
| istasyon_yagis | 696 | 0.602 | 0.559 | 0.556 |
| istasyon_gec | 696 | 0.300 | 0.441 | 0.426 |
