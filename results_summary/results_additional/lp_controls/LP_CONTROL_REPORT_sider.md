# Etiket profili kontrolleri — sider

Tum modeller **ayni LP gorunumu** uzerinde, **ayni epizotlarda** calisti.


## Ortalama ROC-AUC

| model   |      2 |      3 |      4 |      5 |      6 |      7 |      8 |      9 |     10 |     15 |     20 |     25 |     30 |
|:--------|-------:|-------:|-------:|-------:|-------:|-------:|-------:|-------:|-------:|-------:|-------:|-------:|-------:|
| AGVE-LP | 0.712  | 0.7373 | 0.7638 | 0.7762 | 0.7868 | 0.8082 | 0.811  | 0.8104 | 0.8183 | 0.8343 | 0.8373 | 0.8424 | 0.8416 |
| ET-LP   | 0.7081 | 0.7305 | 0.7448 | 0.753  | 0.7571 | 0.7811 | 0.7792 | 0.7741 | 0.776  | 0.7938 | 0.7949 | 0.7979 | 0.8053 |
| LR-LP   | 0.7109 | 0.7342 | 0.7568 | 0.763  | 0.7661 | 0.7894 | 0.7908 | 0.7873 | 0.7853 | 0.7993 | 0.7959 | 0.7935 | 0.7982 |
| RF-LP   | 0.7089 | 0.7349 | 0.7487 | 0.7599 | 0.766  | 0.7923 | 0.7916 | 0.7885 | 0.791  | 0.8112 | 0.814  | 0.8168 | 0.8227 |
| SVM-LP  | 0.2932 | 0.2742 | 0.2687 | 0.3538 | 0.3939 | 0.4098 | 0.4494 | 0.5253 | 0.559  | 0.6814 | 0.7555 | 0.7727 | 0.8075 |


## AGVE-LP, LP gorunumundeki klasik modelleri geciyor mu? (gorev duzeyi AULC)

|                       |   delta |   tasks |   win |   loss |       p |      dz |   p_holm |
|:----------------------|--------:|--------:|------:|-------:|--------:|--------:|---------:|
| ('AGVE-LP', 'RF-LP')  | 0.01587 |       6 |     6 |      0 | 0.03125 | 3.64068 |    0.125 |
| ('AGVE-LP', 'ET-LP')  | 0.02462 |       6 |     6 |      0 | 0.03125 | 4.73597 |    0.125 |
| ('AGVE-LP', 'LR-LP')  | 0.01539 |       6 |     6 |      0 | 0.03125 | 4.1495  |    0.125 |
| ('AGVE-LP', 'SVM-LP') | 0.3947  |       6 |     6 |      0 | 0.03125 | 7.73274 |    0.125 |


**Yorum kurali:** fark kucuk/anlamsizsa, LP sonucundaki kazanc **ozelligin** (yardimci calisma etiketleri) kazancidir, AGVE'nin degil. Makalede transfer bolumu buna gore yazilmalidir; AGVE-LP'nin yuksek AUC'si tek basina AGVE lehine kanit olarak sunulamaz.

