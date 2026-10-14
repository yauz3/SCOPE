# Tamamlayicilik (istifleme) — sider

Meta-ogrenici 21 meta-egitim gorevinde egitildi ve test gorevlerinde YENIDEN EGITILMEDI. Taban: ['RF-ECFP', 'ET-ECFP', 'LR-ECFP', 'SVM-Tanimoto']; eklenen: AGVE-MV.


## Ortalama ROC-AUC

|                                            |      4 |      6 |     10 |     20 |
|:-------------------------------------------|-------:|-------:|-------:|-------:|
| ('SoftVote-KA', 'oylama')                  | 0.532  | 0.544  | 0.5598 | 0.5709 |
| ('LR-ECFP', 'taban')                       | 0.5305 | 0.542  | 0.5552 | 0.5697 |
| ('RF-ECFP', 'taban')                       | 0.5321 | 0.5427 | 0.5584 | 0.5696 |
| ('AGVE-MV', 'taban')                       | 0.5285 | 0.5406 | 0.5556 | 0.5696 |
| ('SoftVote-K', 'oylama')                   | 0.5312 | 0.5429 | 0.5582 | 0.5694 |
| ('ET-ECFP', 'taban')                       | 0.5305 | 0.5433 | 0.559  | 0.5676 |
| ('SVM-Tanimoto', 'taban')                  | 0.5252 | 0.535  | 0.5451 | 0.5607 |
| ('Stack-LOMO(-SVM-Tanimoto)', 'istifleme') | 0.5283 | 0.5414 | 0.5542 | 0.559  |
| ('Stack-LOMO(-RF-ECFP)', 'istifleme')      | 0.5262 | 0.5366 | 0.5454 | 0.5585 |
| ('Stack-LOMO(-ET-ECFP)', 'istifleme')      | 0.5251 | 0.5354 | 0.5424 | 0.5559 |
| ('Stack-KA', 'istifleme')                  | 0.5258 | 0.5368 | 0.5442 | 0.5551 |
| ('Stack-LOMO(-LR-ECFP)', 'istifleme')      | 0.5257 | 0.5369 | 0.5438 | 0.5544 |
| ('Stack-LOMO(-AGVE-MV)', 'istifleme')      | 0.522  | 0.5319 | 0.5383 | 0.5507 |
| ('Stack-K', 'istifleme')                   | 0.522  | 0.5319 | 0.5383 | 0.5507 |

## Eslestirilmis testler (epizot duzeyi — YALNIZCA tanisal; bkz. asagisi)

|                                           |    delta |   win |   loss |       p |       dz |   p_holm |
|:------------------------------------------|---------:|------:|-------:|--------:|---------:|---------:|
| ('Stack-KA', 'Stack-K')                   |  0.00478 |   311 |    169 | 0       |  0.34984 |  0       |
| ('Stack-KA', 'AGVE-MV')                   | -0.00806 |   195 |    285 | 0       | -0.29283 |  0       |
| ('SoftVote-KA', 'SoftVote-K')             |  0.00124 |   288 |    192 | 2e-05   |  0.15514 |  7e-05   |
| ('Stack-K', 'RF-ECFP')                    | -0.01498 |   181 |    299 | 0       | -0.36062 |  0       |
| ('Stack-KA', 'Stack-LOMO(-RF-ECFP)')      | -0.00117 |   234 |    246 | 0.07862 | -0.13931 |  0.15724 |
| ('Stack-KA', 'Stack-LOMO(-ET-ECFP)')      |  0.00081 |   264 |    216 | 0.04072 |  0.08009 |  0.12216 |
| ('Stack-KA', 'Stack-LOMO(-LR-ECFP)')      |  0.00033 |   252 |    228 | 0.28062 |  0.08182 |  0.28062 |
| ('Stack-KA', 'Stack-LOMO(-SVM-Tanimoto)') | -0.00521 |   196 |    284 | 0       | -0.22754 |  0       |
| ('Stack-KA', 'Stack-LOMO(-AGVE-MV)')      |  0.00478 |   311 |    169 | 0       |  0.34984 |  0       |

## Eslestirilmis testler (GOREV duzeyi — on kayitli birim, H3 icin bu raporlanir)

|                                           |    delta |   tasks |   win |   loss |       p |       dz |   p_holm |
|:------------------------------------------|---------:|--------:|------:|-------:|--------:|---------:|---------:|
| ('Stack-KA', 'Stack-K')                   |  0.00478 |       6 |     5 |      1 | 0.0625  |  0.74725 |  0.4375  |
| ('Stack-KA', 'AGVE-MV')                   | -0.00806 |       6 |     2 |      4 | 0.15625 | -0.68765 |  0.46875 |
| ('SoftVote-KA', 'SoftVote-K')             |  0.00124 |       6 |     6 |      0 | 0.03125 |  1.34984 |  0.28125 |
| ('Stack-K', 'RF-ECFP')                    | -0.01498 |       6 |     0 |      6 | 0.03125 | -0.6469  |  0.28125 |
| ('Stack-KA', 'Stack-LOMO(-RF-ECFP)')      | -0.00117 |       6 |     1 |      5 | 0.21875 | -0.51939 |  0.46875 |
| ('Stack-KA', 'Stack-LOMO(-ET-ECFP)')      |  0.00081 |       6 |     5 |      1 | 0.0625  |  0.77935 |  0.4375  |
| ('Stack-KA', 'Stack-LOMO(-LR-ECFP)')      |  0.00033 |       6 |     3 |      3 | 0.84375 |  0.36452 |  0.84375 |
| ('Stack-KA', 'Stack-LOMO(-SVM-Tanimoto)') | -0.00521 |       6 |     1 |      5 | 0.09375 | -0.87945 |  0.4375  |
| ('Stack-KA', 'Stack-LOMO(-AGVE-MV)')      |  0.00478 |       6 |     5 |      1 | 0.0625  |  0.74725 |  0.4375  |


Gorev sayisi = 6. Tek veri setiyle bu sayi kucuktur; Wilcoxon'un ulasabilecegi en kucuk p 2/2^k ile sinirlidir. Iki veri setini birlestiren H3 testi results/statistics/ altinda uretilir.


## Cesitlilik: ortalama hata korelasyonu (dusuk = daha tamamlayici)

| a            |   AGVE-MV |   ET-ECFP |   LR-ECFP |   SVM-Tanimoto |
|:-------------|----------:|----------:|----------:|---------------:|
| ET-ECFP      |     0.171 |   nan     |     0.787 |          0.302 |
| LR-ECFP      |     0.258 |   nan     |   nan     |          0.406 |
| RF-ECFP      |     0.122 |     0.805 |     0.725 |          0.236 |
| SVM-Tanimoto |     0.479 |   nan     |   nan     |        nan     |


## Cesitlilik: cift-hata orani

| a            |   AGVE-MV |   ET-ECFP |   LR-ECFP |   SVM-Tanimoto |
|:-------------|----------:|----------:|----------:|---------------:|
| ET-ECFP      |     0.259 |   nan     |     0.453 |          0.3   |
| LR-ECFP      |     0.28  |   nan     |   nan     |          0.324 |
| RF-ECFP      |     0.249 |     0.465 |     0.441 |          0.285 |
| SVM-Tanimoto |     0.326 |   nan     |   nan     |        nan     |
