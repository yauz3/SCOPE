# Tamamlayicilik: mimari mi, temsil mi? — sider

27 gorev, n = [2, 4, 6, 10, 20], 20 tekrar.


## 1. Hata korelasyonu — desc tabanli modeller x ECFP tabanli klasikler

| desc_model   |   ET-ECFP |   LR-ECFP |   RF-ECFP |   SVM-Tanimoto |   ORTALAMA |
|:-------------|----------:|----------:|----------:|---------------:|-----------:|
| LR-Desc      |    0.174  |    0.2163 |    0.155  |         0.2733 |     0.2046 |
| ET-Desc      |    0.1852 |    0.2238 |    0.1602 |         0.2931 |     0.2156 |
| AGVE-Desc    |    0.1903 |    0.2375 |    0.1685 |         0.2664 |     0.2157 |
| RF-Desc      |    0.1886 |    0.232  |    0.1698 |         0.2738 |     0.216  |


AGVE-Desc ortalama: **0.2157** · RF-Desc ortalama: **0.2160** · fark: **-0.0003**


## 2. Temsil sabitken AGVE'nin model katkisi (gorev duzeyi AULC)

|                          |   delta |   tasks |   win |   loss |       p |      dz |   p_holm |
|:-------------------------|--------:|--------:|------:|-------:|--------:|--------:|---------:|
| ('AGVE-Desc', 'RF-Desc') | 0.00068 |      27 |    16 |     11 | 0.1286  | 0.34551 |  0.2572  |
| ('AGVE-Desc', 'ET-Desc') | 0.00025 |      27 |    15 |     12 | 0.67895 | 0.08268 |  0.67895 |
| ('AGVE-Desc', 'LR-Desc') | 0.00745 |      27 |    25 |      2 | 0       | 1.17071 |  1e-05   |


## 3. Ortalama ROC-AUC

| model        |      2 |      4 |      6 |     10 |     20 |
|:-------------|-------:|-------:|-------:|-------:|-------:|
| RF-ECFP      | 0.5187 | 0.5244 | 0.5317 | 0.5469 | 0.559  |
| LR-ECFP      | 0.5207 | 0.524  | 0.5317 | 0.5471 | 0.5586 |
| ET-ECFP      | 0.5192 | 0.5251 | 0.5317 | 0.5462 | 0.5577 |
| AGVE-Desc    | 0.5192 | 0.5234 | 0.53   | 0.5439 | 0.5515 |
| SVM-Tanimoto | 0.5171 | 0.5203 | 0.5275 | 0.5403 | 0.5513 |
| RF-Desc      | 0.5193 | 0.5237 | 0.5286 | 0.5429 | 0.5506 |
| ET-Desc      | 0.5199 | 0.5232 | 0.5298 | 0.5431 | 0.5493 |
| LR-Desc      | 0.5094 | 0.517  | 0.5219 | 0.5376 | 0.5399 |


## KARAR KURALI

- `RF-Desc` de `AGVE-Desc` kadar dusuk korelasyon veriyorsa (fark ~0): dekorelasyon **temsil** etkisidir. H3 ampirik olarak gecerli kalir, ancak mekanizma cumlesi *'tanimlayici uzayinda calismak parmak izi modellerine tamamlayicidir'* olmalidir; AGVE mimarisine atfedilemez.
- `AGVE-Desc` belirgin sekilde daha dusukse: dekorelasyonun bir kismi **mimariye** aittir ve bu fark raporlanmalidir.
- Bolum 2 ayrica temsil sabitken AGVE'nin saf model katkisini verir — a2'deki LP kontrolunun tanimlayici uzayindaki karsiligi.

