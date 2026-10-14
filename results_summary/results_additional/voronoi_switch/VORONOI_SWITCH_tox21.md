# Voronoi anahtari — tox21

12 gorev, n = [2, 4, 6, 10, 20], 20 tekrar. Epizotlar ana deneyle ayni.

`voronoi=True` = agirliklar (0.575, 0.125, 0.300) = a5'teki **AGVE-tam**. `voronoi=False` = (0, 0, 1) = a5'teki **yalniz-stump**. Uzman konfigurasyonlari dondurulmus; yalnizca tanimlayici gorunumundeki Voronoi uzmanlari kapatiliyor (ECFP/MACCS gorunumlerindeki TanimotoVoronoi DEGISMEZ).


## Ortalama ROC-AUC

| model                    |      2 |      4 |      6 |     10 |     20 |
|:-------------------------|-------:|-------:|-------:|-------:|-------:|
| AGVE-MV(voronoi=False)   | 0.574  | 0.6065 | 0.6339 | 0.6548 | 0.6941 |
| AGVE-MV(voronoi=True)    | 0.5754 | 0.6089 | 0.6336 | 0.6525 | 0.6883 |
| AGVE-Desc(voronoi=True)  | 0.5791 | 0.604  | 0.6228 | 0.6446 | 0.6813 |
| AGVE-Desc(voronoi=False) | 0.5796 | 0.6011 | 0.6198 | 0.6413 | 0.6806 |
| LR-ECFP                  | 0.5548 | 0.5838 | 0.6061 | 0.6208 | 0.6521 |
| ET-ECFP                  | 0.5519 | 0.5806 | 0.6051 | 0.6194 | 0.6514 |
| SVM-Tanimoto             | 0.5509 | 0.5807 | 0.6047 | 0.6211 | 0.6513 |
| RF-ECFP                  | 0.5521 | 0.5819 | 0.6038 | 0.6207 | 0.6512 |


## Gorev duzeyi AULC testleri

|                                                         |   delta |   tasks |   win |   loss |       p |      dz |      rb |   p_holm |
|:--------------------------------------------------------|--------:|--------:|------:|-------:|--------:|--------:|--------:|---------:|
| ('AGVE-Desc(voronoi=True)', 'AGVE-Desc(voronoi=False)') | 0.0026  |      12 |     6 |      6 | 0.33936 | 0.33357 | 0.33333 |  0.67871 |
| ('AGVE-MV(voronoi=True)', 'AGVE-MV(voronoi=False)')     | 8e-05   |      12 |     6 |      6 | 0.67725 | 0.03247 | 0.15385 |  0.67871 |
| ('AGVE-Desc(voronoi=True)', 'RF-ECFP')                  | 0.02201 |      12 |     8 |      4 | 0.02686 | 0.67597 | 0.71795 |  0.26855 |
| ('AGVE-Desc(voronoi=True)', 'ET-ECFP')                  | 0.0222  |      12 |     8 |      4 | 0.02686 | 0.70018 | 0.71795 |  0.26855 |
| ('AGVE-Desc(voronoi=True)', 'LR-ECFP')                  | 0.02032 |      12 |     8 |      4 | 0.03418 | 0.59902 | 0.69231 |  0.27344 |
| ('AGVE-Desc(voronoi=True)', 'SVM-Tanimoto')             | 0.02204 |      12 |     8 |      4 | 0.04248 | 0.62854 | 0.66667 |  0.29736 |
| ('AGVE-Desc(voronoi=False)', 'RF-ECFP')                 | 0.0194  |      12 |     8 |      4 | 0.10986 | 0.50069 | 0.53846 |  0.54932 |
| ('AGVE-Desc(voronoi=False)', 'ET-ECFP')                 | 0.0196  |      12 |     8 |      4 | 0.06396 | 0.51709 | 0.61538 |  0.38379 |
| ('AGVE-Desc(voronoi=False)', 'LR-ECFP')                 | 0.01772 |      12 |     8 |      4 | 0.15137 | 0.44081 | 0.48718 |  0.54932 |
| ('AGVE-Desc(voronoi=False)', 'SVM-Tanimoto')            | 0.01944 |      12 |     8 |      4 | 0.12939 | 0.47191 | 0.51282 |  0.54932 |
| ('AGVE-MV(voronoi=True)', 'RF-ECFP')                    | 0.02878 |      12 |    12 |      0 | 0.00049 | 1.54288 | 1       |  0.00879 |
| ('AGVE-MV(voronoi=True)', 'ET-ECFP')                    | 0.02897 |      12 |    12 |      0 | 0.00049 | 1.62763 | 1       |  0.00879 |
| ('AGVE-MV(voronoi=True)', 'LR-ECFP')                    | 0.02709 |      12 |    11 |      1 | 0.00098 | 1.33034 | 0.97436 |  0.01367 |
| ('AGVE-MV(voronoi=True)', 'SVM-Tanimoto')               | 0.02881 |      12 |    11 |      1 | 0.00098 | 1.35693 | 0.97436 |  0.01367 |
| ('AGVE-MV(voronoi=False)', 'RF-ECFP')                   | 0.0287  |      12 |    12 |      0 | 0.00049 | 1.42463 | 1       |  0.00879 |
| ('AGVE-MV(voronoi=False)', 'ET-ECFP')                   | 0.02889 |      12 |    12 |      0 | 0.00049 | 1.49932 | 1       |  0.00879 |
| ('AGVE-MV(voronoi=False)', 'LR-ECFP')                   | 0.02701 |      12 |    11 |      1 | 0.00146 | 1.23747 | 0.94872 |  0.01611 |
| ('AGVE-MV(voronoi=False)', 'SVM-Tanimoto')              | 0.02873 |      12 |    11 |      1 | 0.00098 | 1.26411 | 0.97436 |  0.01367 |


## Nasil yazilmali

- Anahtarin etkisi **alana gore degisiyorsa** (a5'te Tox21 ile SIDER zit yondeydi), bu bir 'Voronoi gereksiz' bulgusu DEGILDIR; sabit karisimin alan belirsizligi altindaki tercih edilebilirligini destekler.
- Her iki ayarda da klasik referanslara karsi delta raporlanmali: okuyucu, anahtarin AGVE'yi klasiklerin altina dusurup dusurmedigini gormek ister.

