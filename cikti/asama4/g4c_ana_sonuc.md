Ana olcu: fazla risk < 0.02. Kuru seviye: her olcumun kendi istasyonunun kis kuru orani. Hucre: toparlanma gunu [%95 istasyon bootstrap araligi], sinif. * = grup ham veriyle sinanamadi, deger 'Asama 4' modelinin ayni satirlardaki tahmini; bu hucre belirsiz sayilir.

### Ana sonuc

| tip | 2,5-10 mm (medyan ~5 mm) | 10-25 mm (medyan ~15 mm) | buyuk yagis (>=25 mm, medyan ~47 mm) | buyuk yagis, sezonun ilk yagisi (>=25 mm, medyan ~39 mm) |
|---|---|---|---|---|
| acik_plaj | 3 [2-3], yetiyor | 3 [3-3], yetiyor | 6 [4-donmedi], yetmiyor | 4 [2-9], belirsiz |
| dere_drenaj | 7 [3-7], belirsiz | 7 [3-8], belirsiz | donmedi [8-donmedi], yetmiyor | donmedi [8-donmedi]*, belirsiz |
| kapali_koy | 4 [3-4], belirsiz | 4 [3-6], belirsiz | 4 [4-5], yetmiyor | donmedi [6-donmedi]*, belirsiz |

Yalniz kis (Kasim-Mart) satirlari; yaz yagislari bu tabloda yok.

### Siniflandirma kurali: ana kural / kati kural

| tip | 2,5-10 mm (medyan ~5 mm) | 10-25 mm (medyan ~15 mm) | buyuk yagis (>=25 mm, medyan ~47 mm) | buyuk yagis, sezonun ilk yagisi (>=25 mm, medyan ~39 mm) |
|---|---|---|---|---|
| acik_plaj | yetiyor / belirsiz | yetiyor / belirsiz | yetmiyor / belirsiz | belirsiz / belirsiz |
| dere_drenaj | belirsiz / belirsiz | belirsiz / belirsiz | yetmiyor / yetmiyor | belirsiz / belirsiz |
| kapali_koy | belirsiz / belirsiz | belirsiz / belirsiz | yetmiyor / yetmiyor | belirsiz / belirsiz |

### Duyarlilik: kuru seviye = tipin ortak kuru orani

| tip | 2,5-10 mm (medyan ~5 mm) | 10-25 mm (medyan ~15 mm) | buyuk yagis (>=25 mm, medyan ~47 mm) | buyuk yagis, sezonun ilk yagisi (>=25 mm, medyan ~39 mm) |
|---|---|---|---|---|
| acik_plaj | 2 [2-3], yetiyor | 3 [3-3], yetiyor | 6 [6-donmedi], yetmiyor | 4 [2-9], belirsiz |
| dere_drenaj | 4 [4-8], yetmiyor | 7 [3-8], belirsiz | donmedi [7-donmedi], yetmiyor | 7 [5-7]*, belirsiz |
| kapali_koy | 3 [3-4], belirsiz | 4 [3-6], belirsiz | 5 [4-5], yetmiyor | donmedi [4-donmedi]*, belirsiz |

### Kuru seviye yontemine gore degisen hucreler

| tip | senaryo | kuru seviye: istasyon (ana) | kuru seviye: tip | sinif degisti |
|---|---|---|---|---|
| acik_plaj | 2,5-10 mm (medyan ~5 mm) | 3 [2-3], yetiyor | 2 [2-3], yetiyor | hayir |
| acik_plaj | buyuk yagis (>=25 mm, medyan ~47 mm) | 6 [4-donmedi], yetmiyor | 6 [6-donmedi], yetmiyor | hayir |
| dere_drenaj | 2,5-10 mm (medyan ~5 mm) | 7 [3-7], belirsiz | 4 [4-8], yetmiyor | evet |
| dere_drenaj | buyuk yagis (>=25 mm, medyan ~47 mm) | donmedi [8-donmedi], yetmiyor | donmedi [7-donmedi], yetmiyor | hayir |
| dere_drenaj | buyuk yagis, sezonun ilk yagisi (>=25 mm, medyan ~39 mm) | donmedi [8-donmedi], belirsiz | 7 [5-7], belirsiz | hayir |
| kapali_koy | 2,5-10 mm (medyan ~5 mm) | 4 [3-4], belirsiz | 3 [3-4], belirsiz | hayir |
| kapali_koy | buyuk yagis (>=25 mm, medyan ~47 mm) | 4 [4-5], yetmiyor | 5 [4-5], yetmiyor | hayir |
| kapali_koy | buyuk yagis, sezonun ilk yagisi (>=25 mm, medyan ~39 mm) | donmedi [6-donmedi], belirsiz | donmedi [4-donmedi], belirsiz | hayir |

### Senaryo ile ham grup eslesmesi

| senaryo | ham miktar sinifi | ilk yagis | baslik |
|---|---|---|---|
| 5 mm | 2,5-10 mm | diger | 2,5-10 mm (medyan ~5 mm) |
| 15 mm | 10-25 mm | diger | 10-25 mm (medyan ~15 mm) |
| 30 mm | >=25 mm | diger | buyuk yagis (>=25 mm, medyan ~47 mm) |
| 30 mm, ilk yagis | >=25 mm | ilk yagis | buyuk yagis, sezonun ilk yagisi (>=25 mm, medyan ~39 mm) |

### Ayrinti, kuru seviye: istasyon. Esik esik toparlanma gunu ve 72 saati asan bootstrap tekrari payi

| tip | senaryo | ham_grup | kaynak | gun (fark < 0.01) | gun (fark < 0.02) | gun (fark < 0.05) | gun (oran <= 1.25) | 72 saat sonrasi payi (fark < 0.01) | 72 saat sonrasi payi (fark < 0.02) | 72 saat sonrasi payi (fark < 0.05) | sinif | kati_sinif |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| acik_plaj | 5 mm | 2,5-10 mm, diger | ham | 3 | 3 | 2 | 3 | 0.112 | 0.000 | 0.000 | yetiyor | belirsiz |
| acik_plaj | 15 mm | 10-25 mm, diger | ham | 3 | 3 | 2 | 3 | 0.220 | 0.013 | 0.000 | yetiyor | belirsiz |
| acik_plaj | 30 mm | >=25 mm, diger | ham | 6 | 6 | 4 | 6 | 1.000 | 1.000 | 0.837 | yetmiyor | belirsiz |
| acik_plaj | 30 mm, ilk yagis | >=25 mm, ilk yagis | ham | 4 | 4 | 4 | 4 | 0.778 | 0.690 | 0.359 | belirsiz | belirsiz |
| dere_drenaj | 5 mm | 2,5-10 mm, diger | ham | 7 | 7 | 3 | 4 | 0.990 | 0.948 | 0.238 | belirsiz | belirsiz |
| dere_drenaj | 15 mm | 10-25 mm, diger | ham | 7 | 7 | 3 | 5 | 0.980 | 0.904 | 0.207 | belirsiz | belirsiz |
| dere_drenaj | 30 mm | >=25 mm, diger | ham | donmedi | donmedi | 8 | donmedi | 1.000 | 1.000 | 1.000 | yetmiyor | yetmiyor |
| dere_drenaj | 30 mm, ilk yagis | >=25 mm, ilk yagis | Asama 4 | donmedi | donmedi | 7 | 9 | 1.000 | 1.000 | 1.000 | belirsiz | belirsiz |
| kapali_koy | 5 mm | 2,5-10 mm, diger | ham | 4 | 4 | 3 | 3 | 0.872 | 0.598 | 0.012 | belirsiz | belirsiz |
| kapali_koy | 15 mm | 10-25 mm, diger | ham | 6 | 4 | 3 | 4 | 0.990 | 0.928 | 0.297 | belirsiz | belirsiz |
| kapali_koy | 30 mm | >=25 mm, diger | ham | 5 | 4 | 4 | 4 | 1.000 | 1.000 | 1.000 | yetmiyor | yetmiyor |
| kapali_koy | 30 mm, ilk yagis | >=25 mm, ilk yagis | Asama 4 | donmedi | donmedi | 8 | donmedi | 1.000 | 1.000 | 1.000 | belirsiz | belirsiz |

### Ayrinti, kuru seviye: tip. Esik esik toparlanma gunu ve 72 saati asan bootstrap tekrari payi

| tip | senaryo | ham_grup | kaynak | gun (fark < 0.01) | gun (fark < 0.02) | gun (fark < 0.05) | gun (oran <= 1.25) | 72 saat sonrasi payi (fark < 0.01) | 72 saat sonrasi payi (fark < 0.02) | 72 saat sonrasi payi (fark < 0.05) | sinif | kati_sinif |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| acik_plaj | 5 mm | 2,5-10 mm, diger | ham | 3 | 2 | 2 | 3 | 0.284 | 0.013 | 0.000 | yetiyor | belirsiz |
| acik_plaj | 15 mm | 10-25 mm, diger | ham | 3 | 3 | 2 | 3 | 0.285 | 0.024 | 0.000 | yetiyor | belirsiz |
| acik_plaj | 30 mm | >=25 mm, diger | ham | donmedi | 6 | 4 | donmedi | 1.000 | 1.000 | 0.870 | yetmiyor | belirsiz |
| acik_plaj | 30 mm, ilk yagis | >=25 mm, ilk yagis | ham | 4 | 4 | 4 | 4 | 0.930 | 0.872 | 0.613 | belirsiz | belirsiz |
| dere_drenaj | 5 mm | 2,5-10 mm, diger | ham | 7 | 4 | 4 | 4 | 1.000 | 0.992 | 0.688 | yetmiyor | belirsiz |
| dere_drenaj | 15 mm | 10-25 mm, diger | ham | 7 | 7 | 3 | 5 | 0.991 | 0.956 | 0.330 | belirsiz | belirsiz |
| dere_drenaj | 30 mm | >=25 mm, diger | ham | donmedi | donmedi | 8 | donmedi | 1.000 | 1.000 | 1.000 | yetmiyor | yetmiyor |
| dere_drenaj | 30 mm, ilk yagis | >=25 mm, ilk yagis | Asama 4 | 7 | 7 | 7 | 7 | 1.000 | 1.000 | 1.000 | belirsiz | belirsiz |
| kapali_koy | 5 mm | 2,5-10 mm, diger | ham | 4 | 3 | 3 | 3 | 0.577 | 0.266 | 0.003 | belirsiz | belirsiz |
| kapali_koy | 15 mm | 10-25 mm, diger | ham | 6 | 4 | 3 | 4 | 0.917 | 0.785 | 0.150 | belirsiz | belirsiz |
| kapali_koy | 30 mm | >=25 mm, diger | ham | 5 | 5 | 4 | 5 | 1.000 | 1.000 | 1.000 | yetmiyor | yetmiyor |
| kapali_koy | 30 mm, ilk yagis | >=25 mm, ilk yagis | Asama 4 | donmedi | donmedi | donmedi | donmedi | 1.000 | 1.000 | 1.000 | belirsiz | belirsiz |
