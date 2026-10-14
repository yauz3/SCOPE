# a9 havuzlanmis sonuclar — 39 gorev + veri seti heterojenligi

Kaynak: `/home/yavuz/yavuz_proje/cryptic_binding_site/cryptobench_gridfusion_suite_github_3/agve_smalldata_suite/results_additional/mechanistic_controls/`. Veri setleri: tox21, sider. AULC(2–10), cikarim birimi GOREV. Model kosulmadi.


Havuzlanmis gorev sayisi: **39** (tox21=12, sider=27).


## 1. HAVUZLANMIS testler (H1/H2 ile ayni cerceve)

|                                                                     |    delta |   tasks |   win |   loss |       p |   p_holm |       dz |       rb |
|:--------------------------------------------------------------------|---------:|--------:|------:|-------:|--------:|---------:|---------:|---------:|
| ('A: ayni-bilgi cok-gorunum', 'AGVE-MV', 'Classical-MV')            |  8e-05   |      39 |    19 |     20 | 0.75618 |  1       |  0.01669 |  0.05897 |
| ('A: ayni-bilgi cok-gorunum', 'AGVE-MV', 'RF-MV')                   | -0.00078 |      39 |    20 |     19 | 0.5116  |  1       | -0.18275 | -0.12308 |
| ('A: ayni-bilgi cok-gorunum', 'AGVE-MV', 'ET-MV')                   | -0.00014 |      39 |    19 |     20 | 0.88482 |  1       | -0.02969 |  0.02821 |
| ('A: ayni-bilgi cok-gorunum', 'AGVE-MV', 'LR-MV')                   |  0.00346 |      39 |    29 |     10 | 0.00164 |  0.00818 |  0.54316 |  0.5641  |
| ('A: cok-gorunum kazanci (AGVE icinde)', 'AGVE-MV', 'AGVE-Desc')    |  0.00592 |      39 |    28 |     11 | 0.00063 |  0.00391 |  0.54203 |  0.60769 |
| ('B: topluluk kazanci', 'K+AGVE-Desc', 'K')                         |  0.00784 |      39 |    31 |      8 | 0       |  0       |  0.6926  |  0.87436 |
| ('B: topluluk kazanci', 'K+RF-Desc', 'K')                           |  0.00946 |      39 |    33 |      6 | 0       |  0       |  0.68397 |  0.89231 |
| ('B: topluluk kazanci', 'K+ET-Desc', 'K')                           |  0.00972 |      39 |    32 |      7 | 0       |  1e-05   |  0.65703 |  0.82051 |
| ('B: topluluk kazanci', 'K+LR-Desc', 'K')                           |  0.00503 |      39 |    20 |     19 | 0.19423 |  0.77693 |  0.34029 |  0.24103 |
| ('B: topluluk kazanci', 'K+AGVE-MV', 'K')                           |  0.00491 |      39 |    35 |      4 | 0       |  0       |  0.88157 |  0.94872 |
| ('B: KRITIK — AGVE mi temsil mi', 'K+AGVE-Desc', 'K+RF-Desc')       | -0.00162 |      39 |    10 |     29 | 0.0003  |  0.00242 | -0.56054 | -0.63846 |
| ('B: KRITIK — cok-gorunum uye vs klasik', 'K+AGVE-MV', 'K+RF-Desc') | -0.00455 |      39 |    12 |     27 | 0.00056 |  0.00391 | -0.5119  | -0.61282 |


## 2. Veri seti bazinda (a9 ciktisinin dogrulanmasi)

|                                                                              |    delta |   tasks |   win |   loss |       p |   p_holm |       dz |       rb |
|:-----------------------------------------------------------------------------|---------:|--------:|------:|-------:|--------:|---------:|---------:|---------:|
| ('A: ayni-bilgi cok-gorunum', 'AGVE-MV', 'Classical-MV', 'tox21')            |  0.00365 |      12 |     9 |      3 | 0.01221 |  0.03662 |  1.04777 |  0.79487 |
| ('A: ayni-bilgi cok-gorunum', 'AGVE-MV', 'Classical-MV', 'sider')            | -0.00151 |      27 |    10 |     17 | 0.08593 |  0.34373 | -0.33967 | -0.38095 |
| ('A: ayni-bilgi cok-gorunum', 'AGVE-MV', 'RF-MV', 'tox21')                   |  0.00218 |      12 |    10 |      2 | 0.01611 |  0.03662 |  0.80393 |  0.76923 |
| ('A: ayni-bilgi cok-gorunum', 'AGVE-MV', 'RF-MV', 'sider')                   | -0.0021  |      27 |    10 |     17 | 0.02294 |  0.16058 | -0.49799 | -0.49735 |
| ('A: ayni-bilgi cok-gorunum', 'AGVE-MV', 'ET-MV', 'tox21')                   |  0.00352 |      12 |    10 |      2 | 0.00244 |  0.01465 |  1.17884 |  0.92308 |
| ('A: ayni-bilgi cok-gorunum', 'AGVE-MV', 'ET-MV', 'sider')                   | -0.00176 |      27 |     9 |     18 | 0.03399 |  0.16997 | -0.4191  | -0.46561 |
| ('A: ayni-bilgi cok-gorunum', 'AGVE-MV', 'LR-MV', 'tox21')                   |  0.00951 |      12 |    11 |      1 | 0.00098 |  0.00781 |  1.716   |  0.97436 |
| ('A: ayni-bilgi cok-gorunum', 'AGVE-MV', 'LR-MV', 'sider')                   |  0.00077 |      27 |    18 |      9 | 0.27924 |  0.55848 |  0.16417 |  0.24339 |
| ('A: cok-gorunum kazanci (AGVE icinde)', 'AGVE-MV', 'AGVE-Desc', 'tox21')    |  0.00677 |      12 |     8 |      4 | 0.12939 |  0.12939 |  0.39141 |  0.51282 |
| ('A: cok-gorunum kazanci (AGVE icinde)', 'AGVE-MV', 'AGVE-Desc', 'sider')    |  0.00554 |      27 |    20 |      7 | 0.0006  |  0.00539 |  0.80654 |  0.71958 |
| ('B: topluluk kazanci', 'K+AGVE-Desc', 'K', 'tox21')                         |  0.01977 |      12 |    12 |      0 | 0.00049 |  0.00586 |  1.40275 |  1       |
| ('B: topluluk kazanci', 'K+AGVE-Desc', 'K', 'sider')                         |  0.00254 |      27 |    19 |      8 | 0.00038 |  0.00381 |  0.87256 |  0.74074 |
| ('B: topluluk kazanci', 'K+RF-Desc', 'K', 'tox21')                           |  0.0238  |      12 |    12 |      0 | 0.00049 |  0.00586 |  1.36376 |  1       |
| ('B: topluluk kazanci', 'K+RF-Desc', 'K', 'sider')                           |  0.00309 |      27 |    21 |      6 | 0.00016 |  0.00179 |  0.8341  |  0.77778 |
| ('B: topluluk kazanci', 'K+ET-Desc', 'K', 'tox21')                           |  0.02531 |      12 |    12 |      0 | 0.00049 |  0.00586 |  1.40409 |  1       |
| ('B: topluluk kazanci', 'K+ET-Desc', 'K', 'sider')                           |  0.00279 |      27 |    20 |      7 | 0.00297 |  0.02373 |  0.61891 |  0.63492 |
| ('B: topluluk kazanci', 'K+LR-Desc', 'K', 'tox21')                           |  0.0183  |      12 |     9 |      3 | 0.00684 |  0.02734 |  0.89225 |  0.84615 |
| ('B: topluluk kazanci', 'K+LR-Desc', 'K', 'sider')                           | -0.00087 |      27 |    11 |     16 | 0.44104 |  0.55848 | -0.17889 | -0.1746  |
| ('B: topluluk kazanci', 'K+AGVE-MV', 'K', 'tox21')                           |  0.01088 |      12 |    12 |      0 | 0.00049 |  0.00586 |  1.73861 |  1       |
| ('B: topluluk kazanci', 'K+AGVE-MV', 'K', 'sider')                           |  0.00226 |      27 |    23 |      4 | 1e-05   |  7e-05   |  0.99682 |  0.89418 |
| ('B: KRITIK — AGVE mi temsil mi', 'K+AGVE-Desc', 'K+RF-Desc', 'tox21')       | -0.00404 |      12 |     2 |     10 | 0.00342 |  0.01709 | -1.0032  | -0.89744 |
| ('B: KRITIK — AGVE mi temsil mi', 'K+AGVE-Desc', 'K+RF-Desc', 'sider')       | -0.00055 |      27 |     8 |     19 | 0.02454 |  0.16058 | -0.44876 | -0.49206 |
| ('B: KRITIK — cok-gorunum uye vs klasik', 'K+AGVE-MV', 'K+RF-Desc', 'tox21') | -0.01293 |      12 |     1 |     11 | 0.00098 |  0.00781 | -1.08386 | -0.97436 |
| ('B: KRITIK — cok-gorunum uye vs klasik', 'K+AGVE-MV', 'K+RF-Desc', 'sider') | -0.00082 |      27 |    11 |     16 | 0.16981 |  0.50944 | -0.28466 | -0.30688 |


## 3. Heterojenlik — etki veri setine gore degisiyor mu?

|                              |   delta_tox21 |   delta_sider | isaret_tersi   |   p_heterojenlik |   p_holm |
|:-----------------------------|--------------:|--------------:|:---------------|-----------------:|---------:|
| ('AGVE-MV', 'Classical-MV')  |       0.00365 |      -0.00151 | True           |          0.00119 |  0.00596 |
| ('AGVE-MV', 'RF-MV')         |       0.00218 |      -0.0021  | True           |          0.00201 |  0.00603 |
| ('AGVE-MV', 'ET-MV')         |       0.00352 |      -0.00176 | True           |          0.00025 |  0.00153 |
| ('AGVE-MV', 'LR-MV')         |       0.00951 |       0.00077 | False          |          0.00022 |  0.00153 |
| ('AGVE-MV', 'AGVE-Desc')     |       0.00677 |       0.00554 | False          |          0.84321 |  0.84321 |
| ('K+AGVE-Desc', 'K')         |       0.01977 |       0.00254 | False          |          0       |  1e-05   |
| ('K+RF-Desc', 'K')           |       0.0238  |       0.00309 | False          |          0       |  2e-05   |
| ('K+ET-Desc', 'K')           |       0.02531 |       0.00279 | False          |          0       |  2e-05   |
| ('K+LR-Desc', 'K')           |       0.0183  |      -0.00087 | True           |          0.00147 |  0.00596 |
| ('K+AGVE-MV', 'K')           |       0.01088 |       0.00226 | False          |          0       |  4e-05   |
| ('K+AGVE-Desc', 'K+RF-Desc') |      -0.00404 |      -0.00055 | False          |          0.00537 |  0.01073 |
| ('K+AGVE-MV', 'K+RF-Desc')   |      -0.01293 |      -0.00082 | False          |          7e-05   |  0.00057 |


## 4. Cok-gorunum kazanci aileye gore (F-MV − F-Desc)

Cok-gorunum birlestirmeden hangi aile daha fazla yararlaniyor? Kazanc AGVE'de belirgin sekilde buyukse, birlestirme mimariye ait bir avantaj olur; esitse cok-gorunum kazanci HERKESE aittir ve AGVE'ye atfedilemez.


| aile   |   kazanc |   tasks |   win |       p |      dz |   kazanc_tox21 |   kazanc_sider |
|:-------|---------:|--------:|------:|--------:|--------:|---------------:|---------------:|
| AGVE   |  0.00592 |      39 |    28 | 0.00063 | 0.54203 |        0.00677 |        0.00554 |
| RF     |  0.00799 |      39 |    29 | 3e-05   | 0.70857 |        0.00723 |        0.00832 |
| ET     |  0.00635 |      39 |    31 | 0.00012 | 0.59037 |        0.00365 |        0.00755 |
| LR     |  0.01367 |      39 |    36 | 0       | 0.90936 |        0.01694 |        0.01222 |


### Aile karsilastirmasi (eslesik, fark-farki)

|                                                |    delta |   tasks |   win |   loss |       p |   p_holm |       dz |       rb |
|:-----------------------------------------------|---------:|--------:|------:|-------:|--------:|---------:|---------:|---------:|
| ('d(AGVE-MV)', 'd(RF-MV)', 'HAVUZ (39 gorev)') | -0.00206 |      39 |    14 |     25 | 0.01895 |  0.0379  | -0.46069 | -0.42821 |
| ('d(AGVE-MV)', 'd(RF-MV)', 'tox21')            | -0.00046 |      12 |     7 |      5 | 0.8501  |  0.8501  | -0.10354 | -0.07692 |
| ('d(AGVE-MV)', 'd(RF-MV)', 'sider')            | -0.00278 |      27 |     7 |     20 | 0.00138 |  0.00277 | -0.63227 | -0.67725 |
| ('d(AGVE-MV)', 'd(ET-MV)', 'HAVUZ (39 gorev)') | -0.00043 |      39 |    18 |     21 | 0.84143 |  0.84143 | -0.08349 | -0.03846 |
| ('d(AGVE-MV)', 'd(ET-MV)', 'tox21')            |  0.00312 |      12 |     9 |      3 | 0.021   |  0.04199 |  0.71545 |  0.74359 |
| ('d(AGVE-MV)', 'd(ET-MV)', 'sider')            | -0.002   |      27 |     9 |     18 | 0.07723 |  0.07723 | -0.42929 | -0.39153 |
| ('d(AGVE-MV)', 'd(LR-MV)', 'HAVUZ (39 gorev)') | -0.00775 |      39 |     3 |     36 | 0       |  0       | -0.89826 | -0.91026 |
| ('d(AGVE-MV)', 'd(LR-MV)', 'tox21')            | -0.01016 |      12 |     2 |     10 | 0.01221 |  0.03662 | -0.79506 | -0.79487 |
| ('d(AGVE-MV)', 'd(LR-MV)', 'sider')            | -0.00668 |      27 |     1 |     26 | 0       |  0       | -1.11598 | -0.97884 |


## NASIL RAPORLANMALI

- `isaret_tersi = True` olan bir kiyasta **havuzlanmis ortalama tek basina raporlanamaz**. Dogru cumle: *etki veri setine bagli olarak isaret degistiriyor*; her iki veri seti ayri ayri verilmeli ve heterojenlik p degeri belirtilmeli.
- Havuzlanmis test anlamsiz, veri setlerinden biri anlamli ise: bu bir **kosullu** sonuctur. Hangi veri setinde hangi yonde oldugu ve veri setlerinin rejimi (or. sider'da butun modeller 0.52–0.57 AUC bandinda, yani ayrim gucu zayif) aciklanmali. Zayif ayrim rejiminde 0.002 AULC farki pratik olarak anlamsizdir.
- Etki buyuklugu H1 ile kiyaslanmali: H1'de AGVE-MV vs RF farki +0.0120 idi. Burada bulunan ±0.002–0.01 bandindaki farklar ANA iddiadan kucuktur; makalede ikincil kontrol olarak sunulmalidir, yeni bir performans iddiasi olarak degil.
- `B: KRITIK` satiri H3'un MEKANIZMASINI belirler: `K+AGVE-Desc < K+RF-Desc` ise H3 ampirik olarak gecerli kalir (butun `K+X > K` satirlari anlamli) ama tamamlayicilik AGVE mimarisine atfedilemez.

