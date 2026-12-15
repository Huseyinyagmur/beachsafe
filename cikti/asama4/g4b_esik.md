### Medyan toparlanma gunu, tip x senaryo x esik (istasyona ozel yagis etkili model)

| tip | senaryo | fark < 0.01 | fark < 0.02 | fark < 0.05 | oran <= 1.1 | oran <= 1.25 | oran <= 1.5 | istasyon | en_kucuk | en_buyuk | 72_saat_sinifi_ayni | 72_saatten_sonra_esik |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| acik_plaj | 5 mm | 2.0 | 2.0 | 0.0 | 3.0 | 2.0 | 2.0 | 282 | 0.0 | 3.0 | hayir | 0 |
| acik_plaj | 15 mm | 3.0 | 2.0 | 2.0 | 4.0 | 4.0 | 3.0 | 282 | 2.0 | 4.0 | hayir | 2 |
| acik_plaj | 30 mm | 3.0 | 3.0 | 2.0 | 11.0 | 5.0 | 4.0 | 282 | 2.0 | 11.0 | hayir | 3 |
| acik_plaj | 30 mm, ilk yagis | 4.5 | 3.0 | 2.0 | 11.0 | 9.0 | 7.0 | 282 | 2.0 | 11.0 | hayir | 4 |
| dere_drenaj | 5 mm | 2.0 | 2.0 | 2.0 | 3.0 | 2.0 | 2.0 | 238 | 2.0 | 3.0 | hayir | 0 |
| dere_drenaj | 15 mm | 3.0 | 3.0 | 2.0 | 5.0 | 4.0 | 3.0 | 238 | 2.0 | 5.0 | hayir | 2 |
| dere_drenaj | 30 mm | 4.0 | 3.0 | 3.0 | 7.0 | 5.0 | 4.0 | 238 | 3.0 | 7.0 | hayir | 4 |
| dere_drenaj | 30 mm, ilk yagis | 7.5 | 6.0 | 3.0 | 11.0 | 8.0 | 6.5 | 238 | 3.0 | 11.0 | hayir | 5 |
| kapali_koy | 5 mm | 3.0 | 3.0 | 2.0 | 3.0 | 3.0 | 3.0 | 172 | 2.0 | 3.0 | hayir | 0 |
| kapali_koy | 15 mm | 4.0 | 4.0 | 3.0 | 4.0 | 4.0 | 3.5 | 172 | 3.0 | 4.0 | hayir | 5 |
| kapali_koy | 30 mm | 4.0 | 4.0 | 3.0 | 5.0 | 4.0 | 4.0 | 172 | 3.0 | 5.0 | hayir | 5 |
| kapali_koy | 30 mm, ilk yagis | 6.0 | 5.0 | 4.0 | 11.0 | 6.0 | 5.0 | 172 | 4.0 | 11.0 | evet | 6 |

### Gruplarin siralamasi esikten esige korunuyor mu?

| esik | ana_esikle_spearman |
|---|---|
| fark < 0.01 | 0.857 |
| fark < 0.02 | 1.000 |
| fark < 0.05 | 0.833 |
| oran <= 1.1 | 0.610 |
| oran <= 1.25 | 0.610 |
| oran <= 1.5 | 0.729 |
