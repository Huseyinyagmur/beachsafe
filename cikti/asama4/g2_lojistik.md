### Butun satirlar

| yontem | brier | brier_skill | log_loss | pr_auc | roc_auc | duyarlilik | ozgulluk |
|---|---|---|---|---|---|---|---|
| 72 saat kurali | 0.0704 | 0.0000 | 0.2650 | 0.1252 | 0.5956 | 0.2735 | 0.9182 |
| Son olcum | 0.0672 | 0.0455 | 0.2528 | 0.1680 | 0.6299 | 0.3307 | 0.9182 |
| Kuru referans (onceki yillar) | 0.0644 | 0.0861 | 0.2440 | 0.2942 | 0.7557 | 0.3608 | 0.9182 |
| Kuru referans (tum egitim) | 0.0626 | 0.1108 | 0.2327 | 0.3269 | 0.7873 | 0.3999 | 0.9182 |
| Lojistik | 0.0561 | 0.2043 | 0.2043 | 0.4435 | 0.8421 | 0.5423 | 0.9182 |
| Lojistik (gecikme 2 gun) | 0.0565 | 0.1979 | 0.2058 | 0.4359 | 0.8395 | 0.5335 | 0.9182 |

### Yalniz yagis sonrasi satirlar

| yontem | brier | brier_skill | log_loss | pr_auc | roc_auc | duyarlilik | ozgulluk |
|---|---|---|---|---|---|---|---|
| 72 saat kurali | 0.1222 | 0.0000 | 0.4051 | 0.2095 | 0.6316 | 0.6720 | 0.5916 |
| Son olcum | 0.1219 | 0.0023 | 0.4171 | 0.2275 | 0.6111 | 0.5561 | 0.5916 |
| Kuru referans (onceki yillar) | 0.1188 | 0.0280 | 0.4343 | 0.3534 | 0.7161 | 0.7198 | 0.5916 |
| Kuru referans (tum egitim) | 0.1173 | 0.0404 | 0.4161 | 0.3794 | 0.7421 | 0.7521 | 0.5916 |
| Lojistik | 0.0931 | 0.2384 | 0.3082 | 0.5448 | 0.8432 | 0.8800 | 0.5916 |
| Lojistik (gecikme 2 gun) | 0.0937 | 0.2333 | 0.3101 | 0.5390 | 0.8408 | 0.8783 | 0.5916 |

### NowCast olcutu, butun satirlar

| yontem | duyarlilik | ozgulluk | kuraldan_fark | duyarlilik_yeterli | olcut |
|---|---|---|---|---|---|
| 72 saat kurali | 0.274 | 0.918 | 0.000 | hayir | (mevcut yontem) |
| Son olcum | 0.331 | 0.918 | 0.057 | evet | karsilamiyor |
| Kuru referans (onceki yillar) | 0.361 | 0.918 | 0.087 | evet | karsilamiyor |
| Kuru referans (tum egitim) | 0.400 | 0.918 | 0.126 | evet | karsiliyor |
| Lojistik | 0.542 | 0.918 | 0.269 | evet | karsiliyor |
| Lojistik (gecikme 2 gun) | 0.533 | 0.918 | 0.260 | evet | karsiliyor |

### NowCast olcutu, yalniz yagis sonrasi

| yontem | duyarlilik | ozgulluk | kuraldan_fark | duyarlilik_yeterli | olcut |
|---|---|---|---|---|---|
| 72 saat kurali | 0.672 | 0.592 | 0.000 | evet | (mevcut yontem) |
| Son olcum | 0.556 | 0.592 | -0.116 | evet | karsilamiyor |
| Kuru referans (onceki yillar) | 0.720 | 0.592 | 0.048 | evet | karsilamiyor |
| Kuru referans (tum egitim) | 0.752 | 0.592 | 0.080 | evet | karsilamiyor |
| Lojistik | 0.880 | 0.592 | 0.208 | evet | karsiliyor |
| Lojistik (gecikme 2 gun) | 0.878 | 0.592 | 0.206 | evet | karsiliyor |

### Sezonlar arasi dagilim

| yontem | brier_medyan | brier_en_dusuk | brier_en_yuksek | skill_medyan | roc_auc_medyan | pr_auc_medyan | duyarlilik_medyan | kuraldan_iyi_sezon | sezon |
|---|---|---|---|---|---|---|---|---|---|
| 72 saat kurali | 0.069 | 0.045 | 0.130 | 0.000 | 0.595 | 0.117 | 0.254 | 0 | 29 |
| Son olcum | 0.065 | 0.045 | 0.124 | 0.040 | 0.630 | 0.159 | 0.334 | 25 | 29 |
| Kuru referans (onceki yillar) | 0.064 | 0.046 | 0.126 | 0.059 | 0.747 | 0.272 | 0.332 | 22 | 29 |
| Kuru referans (tum egitim) | 0.062 | 0.043 | 0.126 | 0.070 | 0.780 | 0.283 | 0.415 | 28 | 29 |
| Lojistik | 0.056 | 0.040 | 0.103 | 0.180 | 0.849 | 0.448 | 0.544 | 29 | 29 |
| Lojistik (gecikme 2 gun) | 0.056 | 0.040 | 0.105 | 0.173 | 0.847 | 0.440 | 0.543 | 29 | 29 |

### Yalniz gecmisle egitim (2005 ve sonraki sezonlar)

| yontem | brier | brier_skill | log_loss | pr_auc | roc_auc | duyarlilik | ozgulluk |
|---|---|---|---|---|---|---|---|
| 72 saat kurali | 0.0660 | 0.0000 | 0.2512 | 0.1204 | 0.6028 | 0.2918 | 0.9158 |
| Kuru referans (onceki yillar) | 0.0622 | 0.0577 | 0.2359 | 0.2541 | 0.7542 | 0.3441 | 0.9158 |
| Lojistik (sezon disarida) | 0.0545 | 0.1743 | 0.1993 | 0.4043 | 0.8366 | 0.5339 | 0.9158 |
| Lojistik (yalniz onceki sezonlarla egitim) | 0.0551 | 0.1642 | 0.2032 | 0.3928 | 0.8276 | 0.5211 | 0.9158 |

| yontem | brier_medyan | brier_en_dusuk | brier_en_yuksek | skill_medyan | roc_auc_medyan | pr_auc_medyan | duyarlilik_medyan | kuraldan_iyi_sezon | sezon |
|---|---|---|---|---|---|---|---|---|---|
| 72 saat kurali | 0.066 | 0.045 | 0.130 | 0.000 | 0.599 | 0.113 | 0.289 | 0 | 22 |
| Kuru referans (onceki yillar) | 0.063 | 0.046 | 0.126 | 0.032 | 0.745 | 0.240 | 0.327 | 16 | 22 |
| Lojistik (sezon disarida) | 0.055 | 0.040 | 0.103 | 0.168 | 0.835 | 0.393 | 0.522 | 22 | 22 |
| Lojistik (yalniz onceki sezonlarla egitim) | 0.055 | 0.040 | 0.103 | 0.158 | 0.830 | 0.377 | 0.519 | 22 | 22 |

### Kalibrasyon, butun satirlar

| olasilik_kutusu | n | ortalama_tahmin | gerceklesen | fark |
|---|---|---|---|---|
| (-0.001, 0.02] | 202116 | 0.011 | 0.011 | -0.000 |
| (0.02, 0.05] | 162306 | 0.033 | 0.032 | -0.000 |
| (0.05, 0.1] | 119183 | 0.071 | 0.074 | 0.003 |
| (0.1, 0.15] | 42251 | 0.121 | 0.115 | -0.005 |
| (0.15, 0.2] | 19797 | 0.172 | 0.178 | 0.006 |
| (0.2, 0.3] | 19415 | 0.244 | 0.262 | 0.018 |
| (0.3, 0.5] | 18229 | 0.388 | 0.403 | 0.015 |
| (0.5, 1.0] | 14684 | 0.717 | 0.686 | -0.031 |

### Kalibrasyon, yagis sonrasi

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

### Istasyon cezasi: secildigi test sezonu sayisi

| ceza | sezon |
|---|---|
| 1 | 29 |

### Istasyon cezasi: butun veride ic dogrulama log loss'u

| ceza | log_loss |
|---|---|
| 0.30000 | 0.20383 |
| 1.00000 | 0.20378 |
| 3.00000 | 0.20390 |
| 10.00000 | 0.20488 |
| 30.00000 | 0.20779 |

Istasyon katsayilarinin standart sapmasi (log-odds): 1.005; ceyrekler -0.655 / 0.528

### Odds oranlari (butun veriyle kurulan model)

| konu | karsilastirma | odds_orani | ga_alt | ga_ust |
|---|---|---|---|---|
| yagis sonrasi gun (acik_plaj) | 0. gun, 15 mm / kuru gun | 11.53 | 9.81 | 13.55 |
| yagis sonrasi gun (acik_plaj) | 1. gun, 15 mm / kuru gun | 5.73 | 4.85 | 6.77 |
| yagis sonrasi gun (acik_plaj) | 2. gun, 15 mm / kuru gun | 2.27 | 1.89 | 2.72 |
| yagis sonrasi gun (acik_plaj) | 3. gun, 15 mm / kuru gun | 1.47 | 1.26 | 1.72 |
| yagis sonrasi gun (acik_plaj) | 4. gun, 15 mm / kuru gun | 1.36 | 1.17 | 1.59 |
| yagis sonrasi gun (acik_plaj) | 5. gun, 15 mm / kuru gun | 1.33 | 1.14 | 1.56 |
| yagis sonrasi gun (acik_plaj) | 6. gun, 15 mm / kuru gun | 1.30 | 1.15 | 1.48 |
| yagis sonrasi gun (acik_plaj) | 7. gun, 15 mm / kuru gun | 1.27 | 1.12 | 1.45 |
| yagis sonrasi gun (acik_plaj) | 8. gun, 15 mm / kuru gun | 1.24 | 1.06 | 1.45 |
| yagis sonrasi gun (acik_plaj) | 9. gun, 15 mm / kuru gun | 1.21 | 1.03 | 1.42 |
| yagis sonrasi gun (acik_plaj) | 10. gun, 15 mm / kuru gun | 1.18 | 0.96 | 1.45 |
| yagis sonrasi gun (dere_drenaj) | 0. gun, 15 mm / kuru gun | 10.07 | 8.55 | 11.87 |
| yagis sonrasi gun (dere_drenaj) | 1. gun, 15 mm / kuru gun | 6.07 | 5.22 | 7.07 |
| yagis sonrasi gun (dere_drenaj) | 2. gun, 15 mm / kuru gun | 2.39 | 2.12 | 2.70 |
| yagis sonrasi gun (dere_drenaj) | 3. gun, 15 mm / kuru gun | 1.62 | 1.46 | 1.80 |
| yagis sonrasi gun (dere_drenaj) | 4. gun, 15 mm / kuru gun | 1.57 | 1.41 | 1.75 |
| yagis sonrasi gun (dere_drenaj) | 5. gun, 15 mm / kuru gun | 1.50 | 1.33 | 1.68 |
| yagis sonrasi gun (dere_drenaj) | 6. gun, 15 mm / kuru gun | 1.35 | 1.22 | 1.50 |
| yagis sonrasi gun (dere_drenaj) | 7. gun, 15 mm / kuru gun | 1.22 | 1.09 | 1.36 |
| yagis sonrasi gun (dere_drenaj) | 8. gun, 15 mm / kuru gun | 1.15 | 1.01 | 1.31 |
| yagis sonrasi gun (dere_drenaj) | 9. gun, 15 mm / kuru gun | 1.19 | 1.05 | 1.36 |
| yagis sonrasi gun (dere_drenaj) | 10. gun, 15 mm / kuru gun | 1.44 | 1.21 | 1.71 |
| yagis sonrasi gun (kapali_koy) | 0. gun, 15 mm / kuru gun | 11.39 | 8.63 | 15.03 |
| yagis sonrasi gun (kapali_koy) | 1. gun, 15 mm / kuru gun | 7.40 | 5.35 | 10.23 |
| yagis sonrasi gun (kapali_koy) | 2. gun, 15 mm / kuru gun | 3.43 | 2.67 | 4.40 |
| yagis sonrasi gun (kapali_koy) | 3. gun, 15 mm / kuru gun | 1.79 | 1.48 | 2.16 |
| yagis sonrasi gun (kapali_koy) | 4. gun, 15 mm / kuru gun | 1.17 | 1.04 | 1.30 |
| yagis sonrasi gun (kapali_koy) | 5. gun, 15 mm / kuru gun | 0.94 | 0.83 | 1.07 |
| yagis sonrasi gun (kapali_koy) | 6. gun, 15 mm / kuru gun | 0.90 | 0.79 | 1.03 |
| yagis sonrasi gun (kapali_koy) | 7. gun, 15 mm / kuru gun | 0.95 | 0.81 | 1.12 |
| yagis sonrasi gun (kapali_koy) | 8. gun, 15 mm / kuru gun | 1.05 | 0.87 | 1.26 |
| yagis sonrasi gun (kapali_koy) | 9. gun, 15 mm / kuru gun | 1.13 | 0.96 | 1.32 |
| yagis sonrasi gun (kapali_koy) | 10. gun, 15 mm / kuru gun | 1.10 | 0.87 | 1.41 |
| yagis iki katina cikinca | 0. gun, 30 mm / 15 mm | 1.83 | 1.71 | 1.97 |
| yagis iki katina cikinca | 1. gun, 30 mm / 15 mm | 1.49 | 1.38 | 1.60 |
| yagis iki katina cikinca | 2. gun, 30 mm / 15 mm | 1.35 | 1.27 | 1.43 |
| yagis iki katina cikinca | 3. gun, 30 mm / 15 mm | 1.24 | 1.17 | 1.31 |
| yagis iki katina cikinca | 4. gun, 30 mm / 15 mm | 1.15 | 1.10 | 1.21 |
| yagis iki katina cikinca | 5. gun, 30 mm / 15 mm | 1.09 | 1.04 | 1.16 |
| yagis iki katina cikinca | 6. gun, 30 mm / 15 mm | 1.06 | 1.01 | 1.12 |
| yagis iki katina cikinca | 7. gun, 30 mm / 15 mm | 1.05 | 1.00 | 1.11 |
| yagis iki katina cikinca | 8. gun, 30 mm / 15 mm | 1.06 | 0.99 | 1.12 |
| yagis iki katina cikinca | 9. gun, 30 mm / 15 mm | 1.08 | 1.01 | 1.15 |
| yagis iki katina cikinca | 10. gun, 30 mm / 15 mm | 1.12 | 1.02 | 1.22 |
| sezonun ilk yagisi | 0. gun, ilk yagis (131 kuru gun) / diger (12 kuru gun) | 1.08 | 0.75 | 1.55 |
| sezonun ilk yagisi | 1. gun, ilk yagis (131 kuru gun) / diger (12 kuru gun) | 2.37 | 1.75 | 3.20 |
| sezonun ilk yagisi | 2. gun, ilk yagis (131 kuru gun) / diger (12 kuru gun) | 1.38 | 0.95 | 2.02 |
| sezonun ilk yagisi | 3. gun, ilk yagis (131 kuru gun) / diger (12 kuru gun) | 1.20 | 0.85 | 1.69 |
| sezonun ilk yagisi | 4. gun, ilk yagis (131 kuru gun) / diger (12 kuru gun) | 1.42 | 1.14 | 1.77 |
| sezonun ilk yagisi | 5. gun, ilk yagis (131 kuru gun) / diger (12 kuru gun) | 1.50 | 1.22 | 1.85 |
| sezonun ilk yagisi | 6. gun, ilk yagis (131 kuru gun) / diger (12 kuru gun) | 1.38 | 1.14 | 1.67 |
| sezonun ilk yagisi | 7. gun, ilk yagis (131 kuru gun) / diger (12 kuru gun) | 1.19 | 0.94 | 1.50 |
| sezonun ilk yagisi | 8. gun, ilk yagis (131 kuru gun) / diger (12 kuru gun) | 1.05 | 0.78 | 1.40 |
| sezonun ilk yagisi | 9. gun, ilk yagis (131 kuru gun) / diger (12 kuru gun) | 1.02 | 0.77 | 1.35 |
| sezonun ilk yagisi | 10. gun, ilk yagis (131 kuru gun) / diger (12 kuru gun) | 1.18 | 0.76 | 1.82 |
| istasyon tipi (kuru gun) | dere_drenaj / acik_plaj | 2.31 | 1.89 | 2.82 |
| istasyon tipi (kuru gun) | kapali_koy / acik_plaj | 2.60 | 2.06 | 3.27 |
| onceki olcum | 1 gun once asim / 1 gun once temiz | 4.33 | 3.88 | 4.82 |
| onceki olcum | 3 gun once asim / 3 gun once temiz | 3.75 | 3.32 | 4.23 |
| onceki olcum | 7 gun once asim / 7 gun once temiz | 2.79 | 2.55 | 3.06 |
| onceki olcum | 14 gun once asim / 14 gun once temiz | 2.55 | 2.25 | 2.89 |
| onceki olcum | 30 gun once asim / 30 gun once temiz | 2.31 | 1.91 | 2.79 |
| mevsim (kuru gun) | Kasim-Mart / Nisan-Ekim | 1.53 | 1.44 | 1.63 |
| yil | 10 yil sonra / once | 0.81 | 0.76 | 0.88 |
| onceki kuru gun | 24 / 12 gun (ilk yagis degil) | 1.07 | 1.03 | 1.10 |
| ilce | East Bay Parks District / Orange | 0.57 | 0.29 | 1.14 |
| ilce | Humboldt / Orange | 0.88 | 0.34 | 2.27 |
| ilce | Long Beach City / Orange | 1.19 | 0.74 | 1.90 |
| ilce | Los Angeles / Orange | 0.98 | 0.72 | 1.32 |
| ilce | Marin / Orange | 0.38 | 0.24 | 0.61 |
| ilce | Mendocino / Orange | 0.14 | 0.05 | 0.42 |
| ilce | Monterey / Orange | 0.69 | 0.36 | 1.30 |
| ilce | San Diego / Orange | 0.75 | 0.58 | 0.97 |
| ilce | San Francisco / Orange | 0.48 | 0.29 | 0.81 |
| ilce | San Luis Obispo / Orange | 0.51 | 0.32 | 0.83 |
| ilce | San Mateo / Orange | 0.86 | 0.55 | 1.36 |
| ilce | Santa Barbara / Orange | 0.76 | 0.46 | 1.26 |
| ilce | Santa Cruz / Orange | 0.90 | 0.59 | 1.37 |
| ilce | Sonoma / Orange | 0.33 | 0.13 | 0.87 |
| ilce | Ventura / Orange | 0.40 | 0.27 | 0.61 |
