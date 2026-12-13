### Butun satirlar

| yontem | brier | brier_skill | log_loss | pr_auc | roc_auc | duyarlilik | ozgulluk |
|---|---|---|---|---|---|---|---|
| 72 saat kurali | 0.0704 | 0.0000 | 0.2650 | 0.1252 | 0.5956 | 0.2735 | 0.9182 |
| Kuru referans (onceki yillar) | 0.0644 | 0.0861 | 0.2440 | 0.2942 | 0.7557 | 0.3608 | 0.9182 |
| Lojistik | 0.0561 | 0.2043 | 0.2043 | 0.4435 | 0.8421 | 0.5423 | 0.9182 |
| LightGBM | 0.0540 | 0.2334 | 0.1970 | 0.4764 | 0.8539 | 0.5628 | 0.9182 |
| Lojistik (gecikme 2 gun) | 0.0565 | 0.1979 | 0.2058 | 0.4359 | 0.8395 | 0.5335 | 0.9182 |
| LightGBM (gecikme 2 gun) | 0.0545 | 0.2266 | 0.1988 | 0.4687 | 0.8509 | 0.5562 | 0.9182 |

### Yalniz yagis sonrasi satirlar

| yontem | brier | brier_skill | log_loss | pr_auc | roc_auc | duyarlilik | ozgulluk |
|---|---|---|---|---|---|---|---|
| 72 saat kurali | 0.1222 | 0.0000 | 0.4051 | 0.2095 | 0.6316 | 0.6720 | 0.5916 |
| Kuru referans (onceki yillar) | 0.1188 | 0.0280 | 0.4343 | 0.3534 | 0.7161 | 0.7198 | 0.5916 |
| Lojistik | 0.0931 | 0.2384 | 0.3082 | 0.5448 | 0.8432 | 0.8800 | 0.5916 |
| LightGBM | 0.0881 | 0.2789 | 0.2956 | 0.5880 | 0.8533 | 0.8864 | 0.5916 |
| Lojistik (gecikme 2 gun) | 0.0937 | 0.2333 | 0.3101 | 0.5390 | 0.8408 | 0.8783 | 0.5916 |
| LightGBM (gecikme 2 gun) | 0.0889 | 0.2724 | 0.2978 | 0.5822 | 0.8507 | 0.8839 | 0.5916 |

### NowCast olcutu, butun satirlar

| yontem | duyarlilik | ozgulluk | kuraldan_fark | duyarlilik_yeterli | olcut |
|---|---|---|---|---|---|
| 72 saat kurali | 0.274 | 0.918 | 0.000 | hayir | (mevcut yontem) |
| Kuru referans (onceki yillar) | 0.361 | 0.918 | 0.087 | evet | karsilamiyor |
| Lojistik | 0.542 | 0.918 | 0.269 | evet | karsiliyor |
| LightGBM | 0.563 | 0.918 | 0.289 | evet | karsiliyor |
| Lojistik (gecikme 2 gun) | 0.533 | 0.918 | 0.260 | evet | karsiliyor |
| LightGBM (gecikme 2 gun) | 0.556 | 0.918 | 0.283 | evet | karsiliyor |

### NowCast olcutu, yalniz yagis sonrasi

| yontem | duyarlilik | ozgulluk | kuraldan_fark | duyarlilik_yeterli | olcut |
|---|---|---|---|---|---|
| 72 saat kurali | 0.672 | 0.592 | 0.000 | evet | (mevcut yontem) |
| Kuru referans (onceki yillar) | 0.720 | 0.592 | 0.048 | evet | karsilamiyor |
| Lojistik | 0.880 | 0.592 | 0.208 | evet | karsiliyor |
| LightGBM | 0.886 | 0.592 | 0.214 | evet | karsiliyor |
| Lojistik (gecikme 2 gun) | 0.878 | 0.592 | 0.206 | evet | karsiliyor |
| LightGBM (gecikme 2 gun) | 0.884 | 0.592 | 0.212 | evet | karsiliyor |

### Sezonlar arasi dagilim

| yontem | brier_medyan | brier_en_dusuk | brier_en_yuksek | skill_medyan | roc_auc_medyan | pr_auc_medyan | duyarlilik_medyan | kuraldan_iyi_sezon | sezon |
|---|---|---|---|---|---|---|---|---|---|
| 72 saat kurali | 0.069 | 0.045 | 0.130 | 0.000 | 0.595 | 0.117 | 0.254 | 0 | 29 |
| Kuru referans (onceki yillar) | 0.064 | 0.046 | 0.126 | 0.059 | 0.747 | 0.272 | 0.332 | 22 | 29 |
| Lojistik | 0.056 | 0.040 | 0.103 | 0.180 | 0.849 | 0.448 | 0.544 | 29 | 29 |
| LightGBM | 0.055 | 0.038 | 0.096 | 0.226 | 0.857 | 0.480 | 0.568 | 29 | 29 |
| Lojistik (gecikme 2 gun) | 0.056 | 0.040 | 0.105 | 0.173 | 0.847 | 0.440 | 0.543 | 29 | 29 |
| LightGBM (gecikme 2 gun) | 0.055 | 0.039 | 0.098 | 0.214 | 0.856 | 0.481 | 0.554 | 29 | 29 |

LightGBM'in Brier skorunun lojistikten dusuk oldugu sezon: 28 / 29

### Kalibrasyon hatasi (test tahminleri)

| yontem | butun_satirlar | yagis_sonrasi |
|---|---|---|
| 72 saat kurali | 0.0018 | 0.0147 |
| Lojistik | 0.0032 | 0.0090 |
| LightGBM | 0.0011 | 0.0038 |

### Kalibrasyon, LightGBM, butun satirlar

| olasilik_kutusu | n | ortalama_tahmin | gerceklesen | fark |
|---|---|---|---|---|
| (-0.001, 0.02] | 227027 | 0.011 | 0.011 | -0.000 |
| (0.02, 0.05] | 148875 | 0.033 | 0.032 | -0.000 |
| (0.05, 0.1] | 104075 | 0.072 | 0.070 | -0.002 |
| (0.1, 0.15] | 40846 | 0.122 | 0.121 | -0.001 |
| (0.15, 0.2] | 20978 | 0.173 | 0.165 | -0.008 |
| (0.2, 0.3] | 20042 | 0.244 | 0.237 | -0.007 |
| (0.3, 0.5] | 18725 | 0.388 | 0.389 | 0.001 |
| (0.5, 1.0] | 17413 | 0.697 | 0.699 | 0.002 |

### Egitim ozeti (ic dogrulama)

| su_yili | agac | ic_kalibrasyon_hatasi | kalibre |
|---|---|---|---|
| 1998 | 326 | 0.0024 | 0 |
| 1999 | 263 | 0.0028 | 0 |
| 2000 | 152 | 0.0024 | 0 |
| 2001 | 151 | 0.0016 | 0 |
| 2002 | 328 | 0.0022 | 0 |
| 2003 | 169 | 0.0018 | 0 |
| 2004 | 207 | 0.0032 | 0 |
| 2005 | 207 | 0.0057 | 0 |
| 2006 | 213 | 0.0067 | 0 |
| 2007 | 167 | 0.0067 | 0 |
| 2008 | 207 | 0.0070 | 0 |
| 2009 | 207 | 0.0062 | 0 |
| 2010 | 273 | 0.0057 | 0 |
| 2011 | 270 | 0.0058 | 0 |
| 2012 | 204 | 0.0064 | 0 |
| 2013 | 204 | 0.0059 | 0 |
| 2014 | 187 | 0.0074 | 0 |
| 2015 | 220 | 0.0068 | 0 |
| 2016 | 204 | 0.0082 | 0 |
| 2017 | 204 | 0.0078 | 0 |
| 2018 | 212 | 0.0073 | 0 |
| 2019 | 228 | 0.0069 | 0 |
| 2020 | 252 | 0.0072 | 0 |
| 2021 | 244 | 0.0061 | 0 |
| 2022 | 276 | 0.0062 | 0 |
| 2023 | 174 | 0.0059 | 0 |
| 2024 | 174 | 0.0057 | 0 |
| 2025 | 252 | 0.0045 | 0 |
| 2026 | 268 | 0.0045 | 0 |

### SHAP onemi (ortalama |SHAP|, log-odds; 50,000 satir)

| girdi | butun_satirlar | yagis_sonrasi |
|---|---|---|
| istasyon | 0.793 | 0.792 |
| onceki_asim | 0.209 | 0.261 |
| mevsim | 0.204 | 0.241 |
| yil | 0.199 | 0.178 |
| gun | 0.191 | 0.539 |
| tip | 0.116 | 0.127 |
| log_yagis | 0.097 | 0.224 |
| ilce | 0.059 | 0.084 |
| onceki_gun | 0.052 | 0.039 |
| onceki_kuru_gun | 0.024 | 0.062 |
| takip_supheli | 0.011 | 0.012 |
| ilk_yagis | 0.001 | 0.001 |
| olay_sonrasi | 0.000 | 0.000 |

### Gun x yagis: olay_sonrasi + gun + log_yagis SHAP toplami

| gun | 2,5-10 mm | 10-25 mm | >=25 mm |
|---|---|---|---|
| 0 | 1.309 | 2.252 | 3.143 |
| 1 | 1.176 | 1.725 | 2.431 |
| 2 | 0.497 | 0.751 | 1.443 |
| 3 | -0.019 | 0.135 | 0.602 |
| 4 | -0.070 | 0.089 | 0.418 |
| 5 | -0.086 | 0.058 | 0.358 |
| 6 | -0.148 | -0.012 | 0.229 |
| 7 | -0.133 | 0.000 | 0.229 |
| 8 | -0.153 | -0.019 | 0.224 |
| 9 | -0.130 | 0.023 | 0.265 |
| 10 | -0.144 | 0.012 | 0.307 |
