# Sorgu duzeyi hata analizi — sider

383,400 sorgu tahmini · 27 gorev · n = [4, 10] · 5 tekrar. Kaynak: `ensemble_diversity/ens_predictions_sider.csv.gz`. Model kosulmadi.


## 1. Hata profili — benzerlik ve iskele (dusuk = iyi)

| katman          |   n_query |   pos_rate |   mean_smax |   AGVE-MV |   RF-MV |   ET-MV |   LR-MV |   A_rescue |   A_miss |
|:----------------|----------:|-----------:|------------:|----------:|--------:|--------:|--------:|-----------:|---------:|
| sim_0.0_0.3     |    370792 |     0.5685 |      0.1353 |    0.4649 |  0.4876 |  0.4851 |  0.4845 |     0.0762 |   0.0612 |
| sim_0.3_0.5     |      9330 |     0.5521 |      0.3714 |    0.4541 |  0.4569 |  0.4559 |  0.4527 |     0.0155 |   0.0151 |
| sim_0.5_0.7     |      2455 |     0.5303 |      0.5803 |    0.3955 |  0.3996 |  0.398  |  0.3951 |     0.0073 |   0.0069 |
| sim_0.7_1.0     |       823 |     0.5857 |      0.7791 |    0.3196 |  0.3244 |  0.322  |  0.3183 |     0.0024 |   0.0036 |
| iskele_YENI     |    344614 |     0.5754 |      0.1437 |    0.4627 |  0.4848 |  0.4825 |  0.4819 |     0.0729 |   0.0584 |
| iskele_gorulmus |     38786 |     0.5017 |      0.159  |    0.4747 |  0.4963 |  0.4914 |  0.491  |     0.0846 |   0.0697 |


### Gorev duzeyi testler (AGVE-MV − klasik hata orani; negatif = AGVE daha az hata)

|                                     |    delta |   tasks |   win |   loss |       p |   p_holm |       dz |
|:------------------------------------|---------:|--------:|------:|-------:|--------:|---------:|---------:|
| ('sim_0.0_0.3', 'AGVE-MV', 'RF-MV') | -0.02267 |      27 |     8 |     19 | 0.07314 |  0.87768 | -0.33181 |
| ('sim_0.0_0.3', 'AGVE-MV', 'ET-MV') | -0.02012 |      27 |     9 |     18 | 0.09539 |  0.95388 | -0.26155 |
| ('sim_0.0_0.3', 'AGVE-MV', 'LR-MV') | -0.01956 |      27 |     9 |     18 | 0.10041 |  0.95388 | -0.27027 |
| ('sim_0.3_0.5', 'AGVE-MV', 'RF-MV') | -0.00318 |      27 |    10 |     16 | 0.42369 |  1       | -0.15429 |
| ('sim_0.3_0.5', 'AGVE-MV', 'ET-MV') | -0.00264 |      27 |    13 |     14 | 0.64458 |  1       | -0.12747 |
| ('sim_0.3_0.5', 'AGVE-MV', 'LR-MV') |  0.00068 |      27 |    15 |      9 | 0.66824 |  1       |  0.03027 |
| ('sim_0.5_0.7', 'AGVE-MV', 'RF-MV') | -0.00454 |      27 |     5 |     11 | 0.07873 |  0.87768 | -0.26743 |
| ('sim_0.5_0.7', 'AGVE-MV', 'ET-MV') | -0.00282 |      27 |     5 |     10 | 0.33418 |  1       | -0.16542 |
| ('sim_0.5_0.7', 'AGVE-MV', 'LR-MV') |  0.00062 |      27 |     9 |      8 | 0.86841 |  1       |  0.04487 |
| ('sim_0.7_1.0', 'AGVE-MV', 'RF-MV') | -0.0036  |      27 |     1 |      5 | 0.34545 |  1       | -0.24953 |
| ('sim_0.7_1.0', 'AGVE-MV', 'ET-MV') | -0.00145 |      27 |     1 |      3 | 0.715   |  1       | -0.11704 |
| ('sim_0.7_1.0', 'AGVE-MV', 'LR-MV') |  0.00061 |      27 |     2 |      2 | 0.46521 |  1       |  0.04366 |


## 2. Hata turu ayrismasi

| uye     |   hata_orani |   yanlis_negatif |   yanlis_pozitif |   FN_pay |   guven_dogru |   guven_yanlis |   emin_yanlis |   ort_tahmin |
|:--------|-------------:|-----------------:|-----------------:|---------:|--------------:|---------------:|--------------:|-------------:|
| AGVE-MV |       0.4639 |           0.4096 |           0.5353 |   0.5014 |        0.0615 |         0.0552 |        0.0009 |       0.5115 |
| RF-MV   |       0.486  |           0.4867 |           0.485  |   0.5688 |        0.0912 |         0.0895 |        0.0103 |       0.4968 |
| ET-MV   |       0.4834 |           0.4969 |           0.4658 |   0.5837 |        0.1344 |         0.1303 |        0.0646 |       0.4905 |
| LR-MV   |       0.4828 |           0.4955 |           0.4661 |   0.5828 |        0.1871 |         0.1838 |        0.1941 |       0.4894 |


`emin_yanlis` = yanlis VE |p−0.5| > 0.3 olan sorgularin orani. Yuksekse model yanlisinda emin; kucuk veriyle en tehlikeli davranis budur.


## 3. Hata kumesi ortusmesi

|                                  |   jaccard |   cift_hata |   yalniz_a |   yalniz_b |   uyusmazlik |
|:---------------------------------|----------:|------------:|-----------:|-----------:|-------------:|
| ('AGVE-klasik', 'AGVE-MV|RF-MV') |    0.6371 |      0.3696 |     0.0943 |     0.1163 |       0.2106 |
| ('AGVE-klasik', 'AGVE-MV|ET-MV') |    0.6191 |      0.3622 |     0.1017 |     0.1212 |       0.2229 |
| ('AGVE-klasik', 'AGVE-MV|LR-MV') |    0.6017 |      0.3556 |     0.1083 |     0.1272 |       0.2354 |
| ('klasik-klasik', 'RF-MV|ET-MV') |    0.825  |      0.4382 |     0.0477 |     0.0452 |       0.093  |
| ('klasik-klasik', 'RF-MV|LR-MV') |    0.732  |      0.4094 |     0.0765 |     0.0734 |       0.1499 |
| ('klasik-klasik', 'ET-MV|LR-MV') |    0.7601 |      0.4173 |     0.0662 |     0.0655 |       0.1317 |


Gorev duzeyi: ort(klasik-klasik Jaccard) − ort(AGVE-klasik Jaccard) = **+0.1533** · 27/27 gorev · p = 1.49e-08 · d_z = 2.80


## 4. Tamamlayicilik haritasi

| kume                                            |      n |    pay |   mean_smax |   median_smax |   dusuk_benzerlik_pay |   yeni_iskele_pay |   pozitif_pay |   ort_n |
|:------------------------------------------------|-------:|-------:|------------:|--------------:|----------------------:|------------------:|--------------:|--------:|
| A-kurtarma (AGVE dogru, butun klasikler yanlis) |  28411 | 0.0741 |      0.1272 |        0.1233 |                0.9987 |            0.8846 |        0.7216 |  6.6607 |
| A-kayip (AGVE yanlis, butun klasikler dogru)    |  22847 | 0.0596 |      0.13   |        0.1268 |                0.9984 |            0.8816 |        0.3417 |  7.1758 |
| hepsi yanlis                                    | 121400 | 0.3166 |      0.1489 |        0.1373 |                0.9807 |            0.8877 |        0.5489 |  6.9447 |
| hepsi dogru                                     | 138945 | 0.3624 |      0.1529 |        0.1384 |                0.9749 |            0.8939 |        0.5912 |  7.0131 |
| TUM sorgular                                    | 383400 | 1      |      0.1453 |        0.1348 |                0.9842 |            0.8988 |        0.5679 |  6.9937 |


### Kurtarma/kayip orani benzerlik bantlarina gore

| band    |   A_rescue |   A_miss |   n_query |
|:--------|-----------:|---------:|----------:|
| 0.0_0.3 |     0.0762 |   0.0612 |    370792 |
| 0.3_0.5 |     0.0155 |   0.0151 |      9330 |
| 0.5_0.7 |     0.0073 |   0.0069 |      2455 |
| 0.7_1.0 |     0.0024 |   0.0036 |       823 |


### Gorev duzeyi testler

|                                                                        |    delta |   tasks |   win |   loss |       p |   p_holm |       dz |
|:-----------------------------------------------------------------------|---------:|--------:|------:|-------:|--------:|---------:|---------:|
| ('4: A-kurtarma benzerligi vs genel', 'kurtarma_smax', 'tum_smax')     | -0.01809 |      27 |     0 |     27 | 0       |  0       | -2.09153 |
| ('4: A-kurtarma vs A-kayip benzerligi', 'kurtarma_smax', 'kayip_smax') | -0.00219 |      27 |    13 |     14 | 0.67895 |  0.67895 | -0.19416 |


## 5. En zor molekuller

Molekul basina hata sikligi (en az 3 epizotta gorulen 1,427 molekul).


### En zor 40

|   qidx | smiles                                                                                     |   gorulme |   y |   mean_smax |   yeni_iskele |   AGVE-MV |   RF-MV |   ET-MV |   LR-MV |   ort_hata |   AGVE_avantaji |
|-------:|:-------------------------------------------------------------------------------------------|----------:|----:|------------:|--------------:|----------:|--------:|--------:|--------:|-----------:|----------------:|
|    431 | [NH2-].[NH2-].Cl[Pt+2]Cl                                                                   |       267 |   1 |       0.022 |         0.479 |     0.603 |   0.622 |   0.629 |   0.603 |      0.614 |           0.015 |
|    510 | CCCC(CCC)C(=O)O                                                                            |       265 |   1 |       0.154 |         0.483 |     0.547 |   0.623 |   0.645 |   0.634 |      0.612 |           0.087 |
|   1364 | [Gd]                                                                                       |       268 |   0 |       0.002 |         0.478 |     0.604 |   0.608 |   0.612 |   0.608 |      0.608 |           0.005 |
|   1352 | [Fe]                                                                                       |       269 |   0 |       0.001 |         0.476 |     0.61  |   0.61  |   0.606 |   0.602 |      0.607 |          -0.004 |
|    141 | C1=CC(=CN=C1)C(=O)[O-]                                                                     |       268 |   1 |       0.148 |         0.97  |     0.571 |   0.619 |   0.623 |   0.608 |      0.605 |           0.046 |
|    468 | [Li+].[Li+].C(=O)([O-])[O-]                                                                |       268 |   0 |       0.114 |         0.478 |     0.619 |   0.601 |   0.601 |   0.593 |      0.604 |          -0.021 |
|    251 | [As]                                                                                       |       270 |   0 |       0.001 |         0.474 |     0.607 |   0.607 |   0.6   |   0.596 |      0.603 |          -0.006 |
|     27 | CN1C(CNC2=C1C(=O)N=C(N2)N)CNC3=CC=C(C=C3)C(=O)NC(CCC(=O)O)C(=O)O                           |       268 |   0 |       0.17  |         0.993 |     0.623 |   0.627 |   0.593 |   0.563 |      0.602 |          -0.029 |
|   1228 | C(CS)N                                                                                     |       270 |   1 |       0.064 |         0.474 |     0.589 |   0.615 |   0.604 |   0.596 |      0.601 |           0.016 |
|     66 | CC1=CC(=C(C(=C1C=CC(=CC=CC(=CC(=O)O)C)C)C)C)OC                                             |       269 |   1 |       0.129 |         0.55  |     0.543 |   0.599 |   0.621 |   0.639 |      0.6   |           0.077 |
|    821 | C1=CC=C(C(=C1)C(C2=CC=C(C=C2)Cl)C(Cl)Cl)Cl                                                 |       270 |   1 |       0.125 |         0.952 |     0.526 |   0.589 |   0.615 |   0.648 |      0.594 |           0.091 |
|    484 | CC(C)C[C@H](CC(=O)O)CN                                                                     |       269 |   1 |       0.144 |         0.476 |     0.55  |   0.599 |   0.61  |   0.617 |      0.594 |           0.058 |
|     84 | C(CS(=O)(=O)O)S                                                                            |       267 |   1 |       0.089 |         0.479 |     0.599 |   0.61  |   0.588 |   0.577 |      0.594 |          -0.007 |
|   1297 | [O-2].[O-2].[O-2].[As+3].[As+3]                                                            |       269 |   1 |       0.008 |         0.476 |     0.61  |   0.602 |   0.584 |   0.576 |      0.593 |          -0.022 |
|    292 | C(CC(=O)O)CO                                                                               |       270 |   1 |       0.149 |         0.474 |     0.596 |   0.589 |   0.589 |   0.593 |      0.592 |          -0.006 |
|    482 | CC(CC1=CC=CC=C1)N                                                                          |       270 |   0 |       0.191 |         0.548 |     0.544 |   0.611 |   0.6   |   0.607 |      0.591 |           0.062 |
|   1420 | C1=CC(=CC=C1CCCC(=O)O)N(CCCl)CCCl                                                          |       266 |   1 |       0.164 |         0.556 |     0.526 |   0.609 |   0.598 |   0.628 |      0.59  |           0.085 |
|    641 | C1=CC(=C(C(=C1)Cl)C=NN=C(N)N)Cl                                                            |       269 |   0 |       0.121 |         0.55  |     0.528 |   0.572 |   0.617 |   0.639 |      0.589 |           0.082 |
|     50 | I                                                                                          |       268 |   0 |       0.001 |         0.478 |     0.578 |   0.59  |   0.597 |   0.59  |      0.589 |           0.014 |
|    295 | CC(=O)OC1=CC=CC=C1C(=O)O                                                                   |       268 |   1 |       0.189 |         0.552 |     0.571 |   0.571 |   0.597 |   0.593 |      0.583 |           0.016 |
|   1258 | C(C(F)(F)F)(C(F)(F)F)(F)F                                                                  |       270 |   0 |       0.027 |         0.474 |     0.574 |   0.57  |   0.585 |   0.593 |      0.581 |           0.009 |
|   1110 | CC1CC2=C(CCC(=O)C2)C3C1C4CCC(C4(CC3)C)(C#C)O                                               |       270 |   1 |       0.148 |         1     |     0.559 |   0.607 |   0.589 |   0.567 |      0.581 |           0.028 |
|    185 | CC(C1=CC2=C(C=C1)C=C(C=C2)OC)C(=O)[O-].[Na+]                                               |       269 |   1 |       0.167 |         0.974 |     0.513 |   0.599 |   0.599 |   0.61  |      0.58  |           0.089 |
|   1051 | C(OC(C(F)(F)F)C(F)(F)F)F                                                                   |       269 |   1 |       0.064 |         0.476 |     0.587 |   0.565 |   0.58  |   0.587 |      0.58  |          -0.01  |
|   1137 | CC1=C(C(CCC1)(C)C)C=CC(=CC=CC(=CC(=O)O)C)C                                                 |       269 |   1 |       0.118 |         0.993 |     0.513 |   0.591 |   0.61  |   0.599 |      0.578 |           0.087 |
|    120 | C[C@H](C1=CC=CC2=CC=CC=C21)NCCCC3=CC(=CC=C3)C(F)(F)F.Cl                                    |       270 |   0 |       0.148 |         1     |     0.5   |   0.622 |   0.578 |   0.611 |      0.578 |           0.104 |
|    764 | CN(CCCl)CCCl                                                                               |       264 |   1 |       0.084 |         0.485 |     0.576 |   0.587 |   0.564 |   0.583 |      0.578 |           0.003 |
|    642 | C1=CC(=C(C(=C1)Cl)CC(=O)N=C(N)N)Cl                                                         |       270 |   0 |       0.157 |         0.548 |     0.515 |   0.585 |   0.589 |   0.619 |      0.577 |           0.083 |
|   1046 | C[C@H]1[C@H](O1)P(=O)(O)[O-].C(C(CO)(CO)[NH3+])O                                           |       268 |   1 |       0.112 |         0.981 |     0.537 |   0.623 |   0.601 |   0.545 |      0.576 |           0.052 |
|   1212 | C(C(C(=O)[O-])[S-])C(=O)[O-].[Na+].[Na+].[Au+]                                             |       270 |   1 |       0.11  |         0.474 |     0.548 |   0.589 |   0.589 |   0.578 |      0.576 |           0.037 |
|   1092 | CC(C)(C)C#CC=CCN(C)CC1=CC=CC2=CC=CC=C21                                                    |       268 |   1 |       0.128 |         0.978 |     0.53  |   0.575 |   0.59  |   0.608 |      0.576 |           0.061 |
|    457 | C[C@]12CC[C@H]3[C@H]([C@@H]1CCC2=O)CC(=C)C4=CC(=O)C=C[C@]34C                               |       269 |   1 |       0.158 |         1     |     0.546 |   0.58  |   0.599 |   0.572 |      0.574 |           0.037 |
|     40 | CCCCCC(C=CC1C(CC(=O)C1CCCCCCC(=O)O)O)O                                                     |       266 |   1 |       0.163 |         0.989 |     0.56  |   0.59  |   0.583 |   0.564 |      0.574 |           0.019 |
|    265 | C1C2CC3CC1CC(C2)(C3)N                                                                      |       270 |   0 |       0.07  |         0.989 |     0.548 |   0.596 |   0.596 |   0.556 |      0.574 |           0.035 |
|   1173 | C=CC(CCC(=O)O)N                                                                            |       270 |   1 |       0.144 |         0.474 |     0.563 |   0.578 |   0.578 |   0.578 |      0.574 |           0.015 |
|    165 | C(C[Ge](=O)O[Ge](=O)CCC(=O)O)C(=O)O                                                        |       269 |   1 |       0.127 |         0.476 |     0.528 |   0.599 |   0.595 |   0.572 |      0.573 |           0.061 |
|   1166 | CC(CCC(=O)O)C1CCC2C1(CCC3C2C(CC4C3(CCC(C4)O)C)O)C                                          |       268 |   1 |       0.151 |         0.996 |     0.541 |   0.601 |   0.59  |   0.56  |      0.573 |           0.042 |
|    153 | CC/C=C\C/C=C\C/C=C\C/C=C\C/C=C\CCCC(=O)OCC.CC/C=C\C/C=C\C/C=C\C/C=C\C/C=C\C/C=C\CCC(=O)OCC |       268 |   0 |       0.14  |         0.478 |     0.463 |   0.627 |   0.623 |   0.578 |      0.573 |           0.147 |
|    795 | CC1C(O1)P(=O)(O)O                                                                          |       269 |   1 |       0.107 |         0.978 |     0.565 |   0.565 |   0.576 |   0.584 |      0.572 |           0.01  |
|    196 | CCCCCCCCC1=CC=C(C=C1)CCC(CO)(CO)N.Cl                                                       |       270 |   1 |       0.149 |         0.548 |     0.511 |   0.622 |   0.581 |   0.574 |      0.572 |           0.081 |


### Yalnizca AGVE'nin bildigi molekuller (AGVE_avantaji en yuksek)

|   qidx | smiles                                                                                     |   gorulme |   y |   mean_smax |   yeni_iskele |   AGVE-MV |   RF-MV |   ET-MV |   LR-MV |   ort_hata |   AGVE_avantaji |
|-------:|:-------------------------------------------------------------------------------------------|----------:|----:|------------:|--------------:|----------:|--------:|--------:|--------:|-----------:|----------------:|
|   1027 | C1=CC2=C(C=C1OC(F)(F)F)SC(=N2)N                                                            |       270 |   1 |       0.11  |         1     |     0.422 |   0.574 |   0.585 |   0.574 |      0.539 |           0.156 |
|    383 | C(CCl)NC(=O)N(CCCl)N=O                                                                     |       270 |   1 |       0.108 |         0.474 |     0.43  |   0.585 |   0.604 |   0.556 |      0.544 |           0.152 |
|    377 | C1=CC=C2C(=C1)C=CC3=CC=CC=C3N2C(=O)N                                                       |       269 |   1 |       0.152 |         1     |     0.413 |   0.569 |   0.55  |   0.572 |      0.526 |           0.151 |
|    504 | C1[C@@H]([C@@H]2[C@H](O1)[C@@H](CO2)O[N+](=O)[O-])O                                        |       270 |   1 |       0.096 |         0.993 |     0.456 |   0.607 |   0.604 |   0.604 |      0.568 |           0.149 |
|    530 | C1CC1C#CC2(C3=C(C=CC(=C3)Cl)NC(=O)O2)C(F)(F)F                                              |       270 |   1 |       0.132 |         1     |     0.411 |   0.548 |   0.563 |   0.567 |      0.522 |           0.148 |
|   1059 | C1=CC(=CN=C1)CC(O)(P(=O)(O)O)P(=O)(O)O                                                     |       270 |   1 |       0.145 |         0.963 |     0.444 |   0.589 |   0.589 |   0.596 |      0.555 |           0.147 |
|    153 | CC/C=C\C/C=C\C/C=C\C/C=C\C/C=C\CCCC(=O)OCC.CC/C=C\C/C=C\C/C=C\C/C=C\C/C=C\C/C=C\CCC(=O)OCC |       268 |   0 |       0.14  |         0.478 |     0.463 |   0.627 |   0.623 |   0.578 |      0.573 |           0.147 |
|    731 | CC1=C(C=NO1)C(=O)NC2=CC=C(C=C2)C(F)(F)F                                                    |       268 |   1 |       0.145 |         1     |     0.388 |   0.534 |   0.53  |   0.537 |      0.497 |           0.146 |
|    603 | COCCCCC(=NOCCN)C1=CC=C(C=C1)C(F)(F)F                                                       |       269 |   1 |       0.131 |         0.55  |     0.416 |   0.558 |   0.546 |   0.572 |      0.523 |           0.143 |
|   1106 | C1CN1P(=S)(N2CC2)N3CC3                                                                     |       269 |   1 |       0.049 |         1     |     0.461 |   0.599 |   0.61  |   0.58  |      0.562 |           0.135 |
|    258 | C(CC(O)(P(=O)(O)O)P(=O)(O)O)CN                                                             |       269 |   0 |       0.108 |         0.476 |     0.461 |   0.602 |   0.602 |   0.558 |      0.556 |           0.126 |
|   1052 | CC(C)CC(C1(CCC1)C2=CC=C(C=C2)Cl)N(C)C                                                      |       270 |   1 |       0.135 |         1     |     0.433 |   0.541 |   0.53  |   0.607 |      0.528 |           0.126 |
|    636 | CCCCCN(C)CCC(O)(P(=O)(O)O)P(=O)(O)O                                                        |       267 |   1 |       0.119 |         0.479 |     0.461 |   0.588 |   0.607 |   0.562 |      0.554 |           0.125 |
|   1278 | CC1=CC=C(C=C1)C(=O)C2=CC(=C(C(=C2)O)O)[N+](=O)[O-]                                         |       267 |   1 |       0.144 |         0.981 |     0.442 |   0.569 |   0.558 |   0.573 |      0.536 |           0.125 |
|    357 | CS(=O)(=O)OCCCCOS(=O)(=O)C                                                                 |       269 |   1 |       0.097 |         0.476 |     0.476 |   0.591 |   0.591 |   0.617 |      0.569 |           0.124 |


### Yalnizca klasiklerin bildigi molekuller

|   qidx | smiles                                                    |   gorulme |   y |   mean_smax |   yeni_iskele |   AGVE-MV |   RF-MV |   ET-MV |   LR-MV |   ort_hata |   AGVE_avantaji |
|-------:|:----------------------------------------------------------|----------:|----:|------------:|--------------:|----------:|--------:|--------:|--------:|-----------:|----------------:|
|    726 | C(C1C(C(C(C(O1)OC2C(OC(C2O)(CO)O)CO)O)O)O)O               |       267 |   0 |       0.128 |         1     |     0.607 |   0.491 |   0.461 |   0.457 |      0.504 |          -0.137 |
|    160 | CC1=C(C(CCC1)(C)C)C=CC(=CC=CC(=CCO)C)C                    |       269 |   0 |       0.105 |         0.993 |     0.543 |   0.405 |   0.405 |   0.413 |      0.441 |          -0.135 |
|    532 | CCC=CCC=CCC=CCC=CCC=CCCCC(=O)O                            |       268 |   0 |       0.155 |         0.478 |     0.526 |   0.41  |   0.384 |   0.403 |      0.431 |          -0.127 |
|   1372 | C1=CC2=C(C=C1C(=O)O)OC(=N2)C3=CC(=CC(=C3)Cl)Cl            |       269 |   0 |       0.14  |         1     |     0.565 |   0.45  |   0.446 |   0.435 |      0.474 |          -0.121 |
|    758 | CCOC(=O)CC(C(=O)OCC)SP(=S)(OC)OC                          |       270 |   0 |       0.123 |         0.474 |     0.537 |   0.422 |   0.43  |   0.4   |      0.447 |          -0.12  |
|     62 | C1=CC2=C(C(=C1)Cl)SC=C2COC(CN3C=CN=C3)C4=C(C=C(C=C4)Cl)Cl |       268 |   0 |       0.135 |         1     |     0.526 |   0.418 |   0.403 |   0.407 |      0.438 |          -0.117 |
|    843 | C(CN(CC(=O)O)CC(=O)O)N(CCN(CC(=O)O)CC(=O)O)CC(=O)O.[In]   |       270 |   0 |       0.135 |         0.474 |     0.563 |   0.459 |   0.448 |   0.433 |      0.476 |          -0.116 |
|    246 | C([C@@H]([C@@H]1C(=O)C(=C(O1)[O-])[O-])O)O.[Ca+2]         |       266 |   0 |       0.117 |         1     |     0.515 |   0.417 |   0.391 |   0.395 |      0.43  |          -0.114 |
|   1408 | CNC1=CC=C(C=C1)/C=C/C2=CC=C(C=C2)OCCOCCOCC[18F]           |       269 |   0 |       0.125 |         1     |     0.532 |   0.42  |   0.413 |   0.431 |      0.449 |          -0.11  |
|    342 | C1C(C(C(C(N1CCO)CO)O)O)O                                  |       267 |   0 |       0.107 |         0.996 |     0.573 |   0.449 |   0.457 |   0.483 |      0.491 |          -0.11  |
|    527 | C1=CC(=CC=C1COC(CN2C=CN=C2)C3=C(C=C(C=C3)Cl)Cl)Cl         |       267 |   0 |       0.14  |         1     |     0.509 |   0.419 |   0.397 |   0.386 |      0.428 |          -0.109 |
|   1073 | C1=CC(=CC=C1CSC(CN2C=CN=C2)C3=C(C=C(C=C3)Cl)Cl)Cl         |       269 |   0 |       0.137 |         1     |     0.532 |   0.446 |   0.424 |   0.42  |      0.455 |          -0.102 |
|    187 | C1[C@H](SC(=C(C#N)N2C=CN=C2)S1)C3=C(C=C(C=C3)Cl)Cl        |       268 |   0 |       0.125 |         1     |     0.537 |   0.463 |   0.422 |   0.425 |      0.462 |          -0.101 |
|   1015 | CC1=CC(=C(C(=C1NC(=O)CN(CC(=O)O)CC(=O)O)C)Br)C            |       268 |   0 |       0.144 |         0.552 |     0.545 |   0.47  |   0.455 |   0.407 |      0.469 |          -0.101 |
|    918 | C1=CC(=C(C=C1Cl)Cl)CON=C(CN2C=CN=C2)C3=C(C=C(C=C3)Cl)Cl   |       265 |   0 |       0.131 |         1     |     0.528 |   0.445 |   0.419 |   0.43  |      0.456 |          -0.097 |


## 6. Katmanli kalibrasyon (ECE)

| katman      |   n_query |   pos_rate |   ece__AGVE-MV |   ort_p__AGVE-MV |   ece__RF-MV |   ort_p__RF-MV |   ece__ET-MV |   ort_p__ET-MV |   ece__LR-MV |   ort_p__LR-MV |
|:------------|----------:|-----------:|---------------:|-----------------:|-------------:|---------------:|-------------:|---------------:|-------------:|---------------:|
| sim_0.0_0.3 |    370792 |     0.5685 |         0.0571 |           0.5115 |       0.0953 |         0.4965 |       0.1242 |         0.49   |       0.1743 |         0.4888 |
| sim_0.3_0.5 |      9330 |     0.5521 |         0.0579 |           0.5113 |       0.1141 |         0.5045 |       0.1991 |         0.5018 |       0.2546 |         0.5044 |
| sim_0.5_0.7 |      2455 |     0.5303 |         0.054  |           0.511  |       0.118  |         0.5086 |       0.2348 |         0.5066 |       0.2693 |         0.506  |
| sim_0.7_1.0 |       823 |     0.5857 |         0.0761 |           0.5174 |       0.1036 |         0.5231 |       0.2305 |         0.5316 |       0.2264 |         0.5297 |


## 7. Karar kararliligi (destek kumesi degisirken)

| uye     |   isaret_degisim |   p_std |
|:--------|-----------------:|--------:|
| AGVE-MV |           0.5743 |  0.0658 |
| RF-MV   |           0.5783 |  0.0989 |
| ET-MV   |           0.5923 |  0.1455 |
| LR-MV   |           0.6023 |  0.2025 |


`isaret_degisim` = 0 ise model ayni molekule her tekrarda ayni etiketi verir; 1'e yaklastikca karar destek secimine bagimli hale gelir.


## NASIL OKUNMALI

- **Bolum 1 + 4 birlikte**, makalenin 'bilinmeyen molekul' iddiasini belirler. AGVE'nin hata orani dusuk benzerlik bantlarinda klasiklerden anlamli olcude dusukse VE A-kurtarma kumesi genel sorgu havuzundan dusuk benzerlikliyse (Bolum 4 testi), iddia sudur: *tamamlayicilik dagilim-disi sorgularda yogunlasiyor.* Bu, a10'un topluluk kazanci ile ayni yonu gostermek zorundadir; gostermiyorsa iki sonuc birbirini yalanlar ve ikisi de raporlanmalidir.
- **Bolum 2**, standalone performans esit oldugunda bile anlamli bir fark uretebilir: ayni AUC'ye sahip iki model hatalarini farkli SINIFTA yapabilir. Yanlis negatif agirlikli bir model, toksisite taramasinda yanlis pozitif agirlikli bir modelden kotudur; bu, AUC'nin gizledigi uygulamali bir ayrimdir.
- **Bolum 3**, a10 Bolum 2'nin bagimsiz dogrulamasidir (farkli metrik: korelasyon yerine kume ortusmesi). Ikisi ayni yone isaret etmiyorsa coesitlilik iddiasi zayiftir.
- **Bolum 5**, makaleye somut ornek verir: AGVE'nin kurtardigi molekullerin yapisal olarak ne oldugu, 08_interpretability ciktisindaki ayrismayla birlikte sunulabilir — tam toplanabilir ayrisma zaten bu molekuller icin 'neden' sorusunu cevaplayabiliyor.
- **Bolum 7**, kucuk-veri rejiminin asil riskidir: yuksek isaret degisimi, iyi ortalama AUC'ye ragmen tek bir epizotta modele guvenilemeyecegi anlamina gelir. Aileler arasinda fark varsa bu, yorumlanabilirlik iddiasini dogrudan etkiler.

