Ana olcu: fazla risk < 0.02. Hucre: toparlanma gunu [%95 istasyon bootstrap araligi], sinif. * = grup ham veriyle sinanamadi, deger 'Asama 4' modelinin ayni satirlardaki tahmini; bu hucre belirsiz sayilir.

### Ana sonuc

| tip | 5 mm | 15 mm | 30 mm | 30 mm, ilk yagis |
|---|---|---|---|---|
| acik_plaj | 2 [2-3], yetiyor | 3 [3-3], yetiyor | 6 [6-donmedi], yetmiyor | 4 [2-9], belirsiz |
| dere_drenaj | 4 [4-8], yetmiyor | 7 [3-8], belirsiz | donmedi [7-donmedi], yetmiyor | 7 [5-7]*, belirsiz |
| kapali_koy | 3 [3-4], belirsiz | 4 [3-6], belirsiz | 5 [4-5], yetmiyor | donmedi [4-donmedi]*, belirsiz |

### Senaryo ile ham grup eslesmesi

| senaryo | ham miktar sinifi | ilk yagis |
|---|---|---|
| 5 mm | 2,5-10 mm | diger |
| 15 mm | 10-25 mm | diger |
| 30 mm | >=25 mm | diger |
| 30 mm, ilk yagis | >=25 mm | ilk yagis |

### Ayrinti: esik esik toparlanma gunu ve 72 saati asan bootstrap tekrari payi

| tip | senaryo | ham_grup | kaynak | gun (fark < 0.01) | gun (fark < 0.02) | gun (fark < 0.05) | gun (oran <= 1.25) | 72 saat sonrasi payi (fark < 0.01) | 72 saat sonrasi payi (fark < 0.02) | 72 saat sonrasi payi (fark < 0.05) | sinif |
|---|---|---|---|---|---|---|---|---|---|---|---|
| acik_plaj | 5 mm | 2,5-10 mm, diger | ham | 3 | 2 | 2 | 3 | 0.284 | 0.013 | 0.000 | yetiyor |
| acik_plaj | 15 mm | 10-25 mm, diger | ham | 3 | 3 | 2 | 3 | 0.285 | 0.024 | 0.000 | yetiyor |
| acik_plaj | 30 mm | >=25 mm, diger | ham | donmedi | 6 | 4 | donmedi | 1.000 | 1.000 | 0.870 | yetmiyor |
| acik_plaj | 30 mm, ilk yagis | >=25 mm, ilk yagis | ham | 4 | 4 | 4 | 4 | 0.930 | 0.872 | 0.613 | belirsiz |
| dere_drenaj | 5 mm | 2,5-10 mm, diger | ham | 7 | 4 | 4 | 4 | 1.000 | 0.992 | 0.688 | yetmiyor |
| dere_drenaj | 15 mm | 10-25 mm, diger | ham | 7 | 7 | 3 | 5 | 0.991 | 0.956 | 0.330 | belirsiz |
| dere_drenaj | 30 mm | >=25 mm, diger | ham | donmedi | donmedi | 8 | donmedi | 1.000 | 1.000 | 1.000 | yetmiyor |
| dere_drenaj | 30 mm, ilk yagis | >=25 mm, ilk yagis | Asama 4 | 7 | 7 | 7 | 7 | 1.000 | 1.000 | 1.000 | belirsiz |
| kapali_koy | 5 mm | 2,5-10 mm, diger | ham | 4 | 3 | 3 | 3 | 0.577 | 0.266 | 0.003 | belirsiz |
| kapali_koy | 15 mm | 10-25 mm, diger | ham | 6 | 4 | 3 | 4 | 0.917 | 0.785 | 0.150 | belirsiz |
| kapali_koy | 30 mm | >=25 mm, diger | ham | 5 | 5 | 4 | 5 | 1.000 | 1.000 | 1.000 | yetmiyor |
| kapali_koy | 30 mm, ilk yagis | >=25 mm, ilk yagis | Asama 4 | donmedi | donmedi | donmedi | donmedi | 1.000 | 1.000 | 1.000 | belirsiz |
