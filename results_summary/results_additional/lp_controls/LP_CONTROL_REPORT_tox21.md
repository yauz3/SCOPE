# Etiket profili kontrolleri — tox21

Tum modeller **ayni LP gorunumu** uzerinde, **ayni epizotlarda** calisti.


## Ortalama ROC-AUC

| model   |      2 |      3 |      4 |      5 |      6 |      7 |      8 |      9 |     10 |     15 |     20 |     25 |     30 |
|:--------|-------:|-------:|-------:|-------:|-------:|-------:|-------:|-------:|-------:|-------:|-------:|-------:|-------:|
| AGVE-LP | 0.7429 | 0.7487 | 0.7927 | 0.8157 | 0.8304 | 0.8317 | 0.8378 | 0.8384 | 0.8361 | 0.8589 | 0.8639 | 0.8648 | 0.8644 |
| ET-LP   | 0.746  | 0.7497 | 0.7861 | 0.8014 | 0.8035 | 0.8137 | 0.8039 | 0.8064 | 0.8084 | 0.8146 | 0.8229 | 0.8228 | 0.8272 |
| LR-LP   | 0.7375 | 0.746  | 0.7829 | 0.8043 | 0.8106 | 0.8142 | 0.8156 | 0.8169 | 0.8194 | 0.8264 | 0.8362 | 0.8377 | 0.8406 |
| RF-LP   | 0.7335 | 0.7394 | 0.7808 | 0.8015 | 0.808  | 0.8236 | 0.8117 | 0.8162 | 0.8221 | 0.8321 | 0.8433 | 0.8437 | 0.8464 |
| SVM-LP  | 0.2647 | 0.2727 | 0.3334 | 0.4439 | 0.5451 | 0.5929 | 0.6013 | 0.6808 | 0.7307 | 0.7808 | 0.8146 | 0.8295 | 0.8268 |


## AGVE-LP, LP gorunumundeki klasik modelleri geciyor mu? (gorev duzeyi AULC)

|                       |   delta |   tasks |   win |   loss |    p |       dz |   p_holm |
|:----------------------|--------:|--------:|------:|-------:|-----:|---------:|---------:|
| ('AGVE-LP', 'RF-LP')  | 0.01573 |       3 |     3 |      0 | 0.25 |  2.40038 |        1 |
| ('AGVE-LP', 'ET-LP')  | 0.01783 |       3 |     3 |      0 | 0.25 |  2.37382 |        1 |
| ('AGVE-LP', 'LR-LP')  | 0.01449 |       3 |     3 |      0 | 0.25 | 18.1036  |        1 |
| ('AGVE-LP', 'SVM-LP') | 0.31461 |       3 |     3 |      0 | 0.25 | 14.9087  |        1 |


**Yorum kurali:** fark kucuk/anlamsizsa, LP sonucundaki kazanc **ozelligin** (yardimci calisma etiketleri) kazancidir, AGVE'nin degil. Makalede transfer bolumu buna gore yazilmalidir; AGVE-LP'nin yuksek AUC'si tek basina AGVE lehine kanit olarak sunulamaz.

