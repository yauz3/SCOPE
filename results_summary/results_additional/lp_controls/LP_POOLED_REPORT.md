# LP kontrolleri — iki veri seti havuzlanmis

Gorev sayisi = 9. Bu sayiyla Wilcoxon'un ulasabilecegi en kucuk p = 0.00391; 3 karsilastirma uzerinden Holm sonrasi taban 0.0117.

Dislanan modeller: SVM-LP


## AGVE-LP, ayni LP gorunumundeki klasik modelleri geciyor mu?

|                      |   delta |   tasks |   win |   loss |       p |      dz |   rb |   sider |   tox21 |   p_holm |
|:---------------------|--------:|--------:|------:|-------:|--------:|--------:|-----:|--------:|--------:|---------:|
| ('AGVE-LP', 'ET-LP') | 0.02236 |       9 |     9 |      0 | 0.00391 | 3.42931 |    1 | 0.02462 | 0.01783 |  0.01172 |
| ('AGVE-LP', 'LR-LP') | 0.01509 |       9 |     9 |      0 | 0.00391 | 5.04063 |    1 | 0.01539 | 0.01449 |  0.01172 |
| ('AGVE-LP', 'RF-LP') | 0.01582 |       9 |     9 |      0 | 0.00391 | 3.32743 |    1 | 0.01587 | 0.01573 |  0.01172 |


## Ortalama ROC-AUC (havuzlanmis)

| model   |      2 |      3 |      4 |      5 |      6 |      7 |      8 |      9 |     10 |     15 |     20 |     25 |     30 |
|:--------|-------:|-------:|-------:|-------:|-------:|-------:|-------:|-------:|-------:|-------:|-------:|-------:|-------:|
| AGVE-LP | 0.7223 | 0.7411 | 0.7734 | 0.7894 | 0.8013 | 0.816  | 0.8199 | 0.8197 | 0.8242 | 0.8425 | 0.8462 | 0.8498 | 0.8492 |
| ET-LP   | 0.7208 | 0.7369 | 0.7586 | 0.7691 | 0.7726 | 0.792  | 0.7875 | 0.7849 | 0.7868 | 0.8007 | 0.8042 | 0.8062 | 0.8126 |
| LR-LP   | 0.7198 | 0.7381 | 0.7655 | 0.7768 | 0.7809 | 0.7976 | 0.7991 | 0.7972 | 0.7967 | 0.8083 | 0.8093 | 0.8083 | 0.8123 |
| RF-LP   | 0.7171 | 0.7364 | 0.7594 | 0.7737 | 0.78   | 0.8028 | 0.7983 | 0.7977 | 0.8014 | 0.8182 | 0.8238 | 0.8258 | 0.8306 |


## AGVE-LP eksi digerleri, her n icin

| model   |      2 |      3 |      4 |      5 |      6 |      7 |      8 |      9 |     10 |     15 |     20 |     25 |     30 |
|:--------|-------:|-------:|-------:|-------:|-------:|-------:|-------:|-------:|-------:|-------:|-------:|-------:|-------:|
| ET-LP   | 0.0015 | 0.0042 | 0.0148 | 0.0202 | 0.0287 | 0.024  | 0.0325 | 0.0349 | 0.0374 | 0.0418 | 0.042  | 0.0436 | 0.0366 |
| LR-LP   | 0.0025 | 0.003  | 0.0079 | 0.0126 | 0.0204 | 0.0184 | 0.0209 | 0.0226 | 0.0276 | 0.0342 | 0.0369 | 0.0416 | 0.0369 |
| RF-LP   | 0.0052 | 0.0047 | 0.014  | 0.0157 | 0.0213 | 0.0132 | 0.0216 | 0.022  | 0.0229 | 0.0243 | 0.0224 | 0.0241 | 0.0186 |


## Nasil yazilmali

LP **ozelliginin** kendisi buyuk kazanci saglar (yapi track'inde ~0.57 olan AUC, LP ile ~0.79'a cikar) ve bu kazanc **her modele** aciktir — AGVE'ye ozgu degildir. AGVE'nin LP gorunumu uzerindeki EK katkisi yukaridaki delta sutunudur. Makalede iki buyuklugu ayri ayri vermek gerekir; AGVE-LP'nin ham AUC'sunu tek basina AGVE lehine kanit olarak sunmak, ozelligin kazancini modele yazmak olur.

