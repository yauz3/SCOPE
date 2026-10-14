# Voronoi anahtari — sider

27 gorev, n = [2, 4, 6, 10, 20], 20 tekrar. Epizotlar ana deneyle ayni.

`voronoi=True` = agirliklar (0.575, 0.125, 0.300) = a5'teki **AGVE-tam**. `voronoi=False` = (0, 0, 1) = a5'teki **yalniz-stump**. Uzman konfigurasyonlari dondurulmus; yalnizca tanimlayici gorunumundeki Voronoi uzmanlari kapatiliyor (ECFP/MACCS gorunumlerindeki TanimotoVoronoi DEGISMEZ).


## Ortalama ROC-AUC

| model                    |      2 |      4 |      6 |     10 |     20 |
|:-------------------------|-------:|-------:|-------:|-------:|-------:|
| AGVE-MV(voronoi=True)    | 0.5249 | 0.526  | 0.5358 | 0.552  | 0.5631 |
| AGVE-MV(voronoi=False)   | 0.5251 | 0.5263 | 0.5356 | 0.5521 | 0.5627 |
| RF-ECFP                  | 0.5187 | 0.5244 | 0.5317 | 0.5469 | 0.559  |
| LR-ECFP                  | 0.5207 | 0.524  | 0.5317 | 0.5471 | 0.5586 |
| ET-ECFP                  | 0.5192 | 0.5251 | 0.5317 | 0.5462 | 0.5577 |
| AGVE-Desc(voronoi=True)  | 0.5192 | 0.5234 | 0.53   | 0.5439 | 0.5515 |
| SVM-Tanimoto             | 0.5171 | 0.5203 | 0.5275 | 0.5403 | 0.5513 |
| AGVE-Desc(voronoi=False) | 0.5197 | 0.523  | 0.5293 | 0.543  | 0.549  |


## Gorev duzeyi AULC testleri

|                                                         |    delta |   tasks |   win |   loss |       p |       dz |       rb |   p_holm |
|:--------------------------------------------------------|---------:|--------:|------:|-------:|--------:|---------:|---------:|---------:|
| ('AGVE-Desc(voronoi=True)', 'AGVE-Desc(voronoi=False)') |  0.00052 |      27 |    16 |     11 | 0.24834 |  0.18334 |  0.25926 |  1       |
| ('AGVE-MV(voronoi=True)', 'AGVE-MV(voronoi=False)')     | -9e-05   |      27 |    11 |     16 | 0.71398 | -0.06966 | -0.08466 |  1       |
| ('AGVE-Desc(voronoi=True)', 'RF-ECFP')                  | -0.00159 |      27 |    11 |     16 | 0.39974 | -0.1554  | -0.19048 |  1       |
| ('AGVE-Desc(voronoi=True)', 'ET-ECFP')                  | -0.00165 |      27 |    12 |     15 | 0.34833 | -0.16213 | -0.21164 |  1       |
| ('AGVE-Desc(voronoi=True)', 'LR-ECFP')                  | -0.00177 |      27 |    10 |     17 | 0.29008 | -0.18394 | -0.2381  |  1       |
| ('AGVE-Desc(voronoi=True)', 'SVM-Tanimoto')             |  0.0029  |      27 |    18 |      9 | 0.0552  |  0.34516 |  0.42328 |  0.55203 |
| ('AGVE-Desc(voronoi=False)', 'RF-ECFP')                 | -0.00212 |      27 |     9 |     18 | 0.25837 | -0.22393 | -0.25397 |  1       |
| ('AGVE-Desc(voronoi=False)', 'ET-ECFP')                 | -0.00218 |      27 |     9 |     18 | 0.22907 | -0.23128 | -0.26984 |  1       |
| ('AGVE-Desc(voronoi=False)', 'LR-ECFP')                 | -0.00229 |      27 |    10 |     17 | 0.1286  | -0.26028 | -0.33862 |  1       |
| ('AGVE-Desc(voronoi=False)', 'SVM-Tanimoto')            |  0.00238 |      27 |    16 |     11 | 0.17752 |  0.26245 |  0.30159 |  1       |
| ('AGVE-MV(voronoi=True)', 'RF-ECFP')                    |  0.00395 |      27 |    17 |     10 | 0.03621 |  0.44373 |  0.46032 |  0.39827 |
| ('AGVE-MV(voronoi=True)', 'ET-ECFP')                    |  0.00389 |      27 |    19 |      8 | 0.02623 |  0.46128 |  0.48677 |  0.32116 |
| ('AGVE-MV(voronoi=True)', 'LR-ECFP')                    |  0.00378 |      27 |    20 |      7 | 0.02294 |  0.46744 |  0.49735 |  0.32116 |
| ('AGVE-MV(voronoi=True)', 'SVM-Tanimoto')               |  0.00844 |      27 |    23 |      4 | 2e-05   |  1.04947 |  0.86243 |  0.00029 |
| ('AGVE-MV(voronoi=False)', 'RF-ECFP')                   |  0.00404 |      27 |    18 |      9 | 0.02454 |  0.47608 |  0.49206 |  0.32116 |
| ('AGVE-MV(voronoi=False)', 'ET-ECFP')                   |  0.00398 |      27 |    20 |      7 | 0.01619 |  0.49732 |  0.52381 |  0.25904 |
| ('AGVE-MV(voronoi=False)', 'LR-ECFP')                   |  0.00387 |      27 |    19 |      8 | 0.01739 |  0.50626 |  0.51852 |  0.26079 |
| ('AGVE-MV(voronoi=False)', 'SVM-Tanimoto')              |  0.00854 |      27 |    22 |      5 | 3e-05   |  1.0287  |  0.84127 |  0.00051 |


## Nasil yazilmali

- Anahtarin etkisi **alana gore degisiyorsa** (a5'te Tox21 ile SIDER zit yondeydi), bu bir 'Voronoi gereksiz' bulgusu DEGILDIR; sabit karisimin alan belirsizligi altindaki tercih edilebilirligini destekler.
- Her iki ayarda da klasik referanslara karsi delta raporlanmali: okuyucu, anahtarin AGVE'yi klasiklerin altina dusurup dusurmedigini gormek ister.

