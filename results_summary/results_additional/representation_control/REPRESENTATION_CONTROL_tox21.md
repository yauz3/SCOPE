# Tamamlayicilik: mimari mi, temsil mi? — tox21

12 gorev, n = [2, 4, 6, 10, 20], 20 tekrar.


## 1. Hata korelasyonu — desc tabanli modeller x ECFP tabanli klasikler

| desc_model   |   ET-ECFP |   LR-ECFP |   RF-ECFP |   SVM-Tanimoto |   ORTALAMA |
|:-------------|----------:|----------:|----------:|---------------:|-----------:|
| AGVE-Desc    |    0.2026 |    0.2332 |    0.1857 |         0.2331 |     0.2136 |
| LR-Desc      |    0.1987 |    0.2276 |    0.1766 |         0.2534 |     0.2141 |
| RF-Desc      |    0.2049 |    0.2311 |    0.1883 |         0.2345 |     0.2147 |
| ET-Desc      |    0.2179 |    0.2436 |    0.1957 |         0.2692 |     0.2316 |


AGVE-Desc ortalama: **0.2136** · RF-Desc ortalama: **0.2147** · fark: **-0.0011**


## 2. Temsil sabitken AGVE'nin model katkisi (gorev duzeyi AULC)

|                          |   delta |   tasks |   win |   loss |       p |      dz |   p_holm |
|:-------------------------|--------:|--------:|------:|-------:|--------:|--------:|---------:|
| ('AGVE-Desc', 'RF-Desc') | 0.00264 |      12 |     8 |      4 | 0.06396 | 0.59469 |  0.12793 |
| ('AGVE-Desc', 'ET-Desc') | 0.0004  |      12 |     6 |      6 | 0.90967 | 0.0669  |  0.90967 |
| ('AGVE-Desc', 'LR-Desc') | 0.01967 |      12 |    10 |      2 | 0.00244 | 1.26452 |  0.00732 |


## 3. Ortalama ROC-AUC

| model        |      2 |      4 |      6 |     10 |     20 |
|:-------------|-------:|-------:|-------:|-------:|-------:|
| AGVE-Desc    | 0.5791 | 0.604  | 0.6228 | 0.6446 | 0.6813 |
| RF-Desc      | 0.5769 | 0.6003 | 0.6192 | 0.6442 | 0.6772 |
| ET-Desc      | 0.579  | 0.6028 | 0.6219 | 0.6457 | 0.674  |
| LR-Desc      | 0.5492 | 0.5847 | 0.604  | 0.6284 | 0.6619 |
| LR-ECFP      | 0.5548 | 0.5838 | 0.6061 | 0.6208 | 0.6521 |
| ET-ECFP      | 0.5519 | 0.5806 | 0.6051 | 0.6194 | 0.6514 |
| SVM-Tanimoto | 0.5509 | 0.5807 | 0.6047 | 0.6211 | 0.6513 |
| RF-ECFP      | 0.5521 | 0.5819 | 0.6038 | 0.6207 | 0.6512 |


## KARAR KURALI

- `RF-Desc` de `AGVE-Desc` kadar dusuk korelasyon veriyorsa (fark ~0): dekorelasyon **temsil** etkisidir. H3 ampirik olarak gecerli kalir, ancak mekanizma cumlesi *'tanimlayici uzayinda calismak parmak izi modellerine tamamlayicidir'* olmalidir; AGVE mimarisine atfedilemez.
- `AGVE-Desc` belirgin sekilde daha dusukse: dekorelasyonun bir kismi **mimariye** aittir ve bu fark raporlanmalidir.
- Bolum 2 ayrica temsil sabitken AGVE'nin saf model katkisini verir — a2'deki LP kontrolunun tanimlayici uzayindaki karsiligi.

