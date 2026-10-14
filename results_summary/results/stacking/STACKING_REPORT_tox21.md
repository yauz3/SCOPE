# Tamamlayicilik (istifleme) — tox21

Meta-ogrenici 9 meta-egitim gorevinde egitildi ve test gorevlerinde YENIDEN EGITILMEDI. Taban: ['RF-ECFP', 'ET-ECFP', 'LR-ECFP', 'SVM-Tanimoto']; eklenen: AGVE-MV.


## Ortalama ROC-AUC

|                                            |      4 |      6 |     10 |     20 |
|:-------------------------------------------|-------:|-------:|-------:|-------:|
| ('AGVE-MV', 'taban')                       | 0.5826 | 0.5969 | 0.636  | 0.6516 |
| ('Stack-LOMO(-SVM-Tanimoto)', 'istifleme') | 0.5795 | 0.5898 | 0.6245 | 0.6302 |
| ('Stack-LOMO(-LR-ECFP)', 'istifleme')      | 0.5766 | 0.5882 | 0.623  | 0.6296 |
| ('Stack-LOMO(-ET-ECFP)', 'istifleme')      | 0.5771 | 0.5871 | 0.622  | 0.6278 |
| ('Stack-KA', 'istifleme')                  | 0.5768 | 0.5875 | 0.6216 | 0.6263 |
| ('Stack-LOMO(-RF-ECFP)', 'istifleme')      | 0.577  | 0.5873 | 0.6216 | 0.6256 |
| ('SoftVote-KA', 'oylama')                  | 0.5685 | 0.5723 | 0.6056 | 0.6179 |
| ('SoftVote-K', 'oylama')                   | 0.5574 | 0.5601 | 0.594  | 0.6097 |
| ('RF-ECFP', 'taban')                       | 0.5552 | 0.5579 | 0.5916 | 0.609  |
| ('ET-ECFP', 'taban')                       | 0.5572 | 0.5582 | 0.5912 | 0.6074 |
| ('SVM-Tanimoto', 'taban')                  | 0.5551 | 0.5627 | 0.5982 | 0.6074 |
| ('LR-ECFP', 'taban')                       | 0.5588 | 0.5612 | 0.5942 | 0.6062 |
| ('Stack-LOMO(-AGVE-MV)', 'istifleme')      | 0.5564 | 0.5631 | 0.5969 | 0.6056 |
| ('Stack-K', 'istifleme')                   | 0.5564 | 0.5631 | 0.5969 | 0.6056 |

## Eslestirilmis testler (epizot duzeyi)

|                                           |    delta |   win |   loss |       p |       dz |   p_holm |
|:------------------------------------------|---------:|------:|-------:|--------:|---------:|---------:|
| ('Stack-KA', 'Stack-K')                   |  0.02255 |   194 |     46 | 0       |  0.7775  |  0       |
| ('Stack-KA', 'AGVE-MV')                   | -0.01376 |    67 |    173 | 0       | -0.58505 |  0       |
| ('SoftVote-KA', 'SoftVote-K')             |  0.01077 |   196 |     44 | 0       |  0.78117 |  0       |
| ('Stack-K', 'RF-ECFP')                    |  0.00206 |   134 |    106 | 0.23633 |  0.08236 |  0.23633 |
| ('Stack-KA', 'Stack-LOMO(-RF-ECFP)')      |  0.00016 |   138 |    102 | 0.04148 |  0.09361 |  0.08296 |
| ('Stack-KA', 'Stack-LOMO(-ET-ECFP)')      | -0.00046 |   107 |    133 | 0.022   | -0.14459 |  0.06599 |
| ('Stack-KA', 'Stack-LOMO(-LR-ECFP)')      | -0.0013  |    80 |    160 | 0       | -0.27836 |  0       |
| ('Stack-KA', 'Stack-LOMO(-SVM-Tanimoto)') | -0.00297 |    75 |    165 | 0       | -0.39856 |  0       |
| ('Stack-KA', 'Stack-LOMO(-AGVE-MV)')      |  0.02255 |   194 |     46 | 0       |  0.7775  |  0       |

## Cesitlilik: ortalama hata korelasyonu (dusuk = daha tamamlayici)

| a            |   AGVE-MV |   ET-ECFP |   LR-ECFP |   SVM-Tanimoto |
|:-------------|----------:|----------:|----------:|---------------:|
| ET-ECFP      |     0.304 |   nan     |     0.772 |          0.428 |
| LR-ECFP      |     0.362 |   nan     |   nan     |          0.51  |
| RF-ECFP      |     0.27  |     0.792 |     0.728 |          0.367 |
| SVM-Tanimoto |     0.476 |   nan     |   nan     |        nan     |


## Cesitlilik: cift-hata orani

| a            |   AGVE-MV |   ET-ECFP |   LR-ECFP |   SVM-Tanimoto |
|:-------------|----------:|----------:|----------:|---------------:|
| ET-ECFP      |     0.229 |   nan     |     0.331 |          0.26  |
| LR-ECFP      |     0.249 |   nan     |   nan     |          0.286 |
| RF-ECFP      |     0.219 |     0.331 |     0.32  |          0.242 |
| SVM-Tanimoto |     0.316 |   nan     |   nan     |        nan     |
