# Sorgu duzeyi hata analizi — tox21

777,800 sorgu tahmini · 12 gorev · n = [4, 10] · 5 tekrar. Kaynak: `ensemble_diversity/ens_predictions_tox21.csv.gz`. Model kosulmadi.


## 1. Hata profili — benzerlik ve iskele (dusuk = iyi)

| katman          |   n_query |   pos_rate |   mean_smax |   AGVE-MV |   RF-MV |   ET-MV |   LR-MV |   A_rescue |   A_miss |
|:----------------|----------:|-----------:|------------:|----------:|--------:|--------:|--------:|-----------:|---------:|
| sim_0.0_0.3     |    747563 |     0.0726 |      0.141  |    0.4713 |  0.4037 |  0.3937 |  0.406  |     0.0308 |   0.0845 |
| sim_0.3_0.5     |     26079 |     0.1163 |      0.359  |    0.3694 |  0.3253 |  0.3256 |  0.3346 |     0.0091 |   0.0369 |
| sim_0.5_0.7     |      3467 |     0.1849 |      0.564  |    0.2801 |  0.2596 |  0.261  |  0.2691 |     0.0003 |   0.0124 |
| sim_0.7_1.0     |       691 |     0.2562 |      0.8336 |    0.1968 |  0.1766 |  0.1809 |  0.1809 |     0      |   0.0174 |
| iskele_YENI     |    544278 |     0.0855 |      0.1394 |    0.5105 |  0.4355 |  0.4245 |  0.4373 |     0.0309 |   0.0889 |
| iskele_gorulmus |    233522 |     0.0497 |      0.1774 |    0.3647 |  0.3178 |  0.3116 |  0.3225 |     0.0274 |   0.0677 |


### Gorev duzeyi testler (AGVE-MV − klasik hata orani; negatif = AGVE daha az hata)

|                                     |   delta |   tasks |   win |   loss |       p |   p_holm |      dz |
|:------------------------------------|--------:|--------:|------:|-------:|--------:|---------:|--------:|
| ('sim_0.0_0.3', 'AGVE-MV', 'RF-MV') | 0.06639 |      12 |    10 |      2 | 0.00342 |  0.03418 | 1.04009 |
| ('sim_0.0_0.3', 'AGVE-MV', 'ET-MV') | 0.07589 |      12 |    12 |      0 | 0.00049 |  0.00586 | 1.21658 |
| ('sim_0.0_0.3', 'AGVE-MV', 'LR-MV') | 0.06395 |      12 |    10 |      2 | 0.00342 |  0.03418 | 1.20469 |
| ('sim_0.3_0.5', 'AGVE-MV', 'RF-MV') | 0.04324 |      12 |    10 |      2 | 0.00488 |  0.03906 | 0.81097 |
| ('sim_0.3_0.5', 'AGVE-MV', 'ET-MV') | 0.04389 |      12 |    11 |      1 | 0.00244 |  0.02686 | 0.86952 |
| ('sim_0.3_0.5', 'AGVE-MV', 'LR-MV') | 0.03449 |      12 |    11 |      1 | 0.00928 |  0.06494 | 0.78539 |
| ('sim_0.5_0.7', 'AGVE-MV', 'RF-MV') | 0.01712 |      12 |     8 |      3 | 0.06738 |  0.33691 | 0.49895 |
| ('sim_0.5_0.7', 'AGVE-MV', 'ET-MV') | 0.01814 |      12 |     8 |      3 | 0.02441 |  0.14648 | 0.5956  |
| ('sim_0.5_0.7', 'AGVE-MV', 'LR-MV') | 0.00952 |      12 |     6 |      4 | 0.32227 |  0.75    | 0.34712 |
| ('sim_0.7_1.0', 'AGVE-MV', 'RF-MV') | 0.01839 |      12 |     3 |      1 | 0.25    |  0.75    | 0.41459 |
| ('sim_0.7_1.0', 'AGVE-MV', 'ET-MV') | 0.01293 |      12 |     4 |      1 | 0.1875  |  0.75    | 0.50659 |
| ('sim_0.7_1.0', 'AGVE-MV', 'LR-MV') | 0.01293 |      12 |     4 |      1 | 0.1875  |  0.75    | 0.50659 |


## 2. Hata turu ayrismasi

| uye     |   hata_orani |   yanlis_negatif |   yanlis_pozitif |   FN_pay |   guven_dogru |   guven_yanlis |   emin_yanlis |   ort_tahmin |
|:--------|-------------:|-----------------:|-----------------:|---------:|--------------:|---------------:|--------------:|-------------:|
| AGVE-MV |       0.4668 |           0.3783 |           0.4739 |   0.0606 |        0.0643 |         0.0615 |        0.0045 |       0.4989 |
| RF-MV   |       0.4002 |           0.4393 |           0.397  |   0.0821 |        0.1177 |         0.0897 |        0.0052 |       0.468  |
| ET-MV   |       0.3906 |           0.4539 |           0.3855 |   0.0869 |        0.1669 |         0.1286 |        0.0537 |       0.4516 |
| LR-MV   |       0.4028 |           0.4539 |           0.3987 |   0.0843 |        0.2225 |         0.1796 |        0.1813 |       0.4435 |


`emin_yanlis` = yanlis VE |p−0.5| > 0.3 olan sorgularin orani. Yuksekse model yanlisinda emin; kucuk veriyle en tehlikeli davranis budur.


## 3. Hata kumesi ortusmesi

|                                  |   jaccard |   cift_hata |   yalniz_a |   yalniz_b |   uyusmazlik |
|:---------------------------------|----------:|------------:|-----------:|-----------:|-------------:|
| ('AGVE-klasik', 'AGVE-MV|RF-MV') |    0.6368 |      0.3373 |     0.1295 |     0.0629 |       0.1924 |
| ('AGVE-klasik', 'AGVE-MV|ET-MV') |    0.6395 |      0.3344 |     0.1323 |     0.0562 |       0.1885 |
| ('AGVE-klasik', 'AGVE-MV|LR-MV') |    0.6414 |      0.3398 |     0.127  |     0.063  |       0.19   |
| ('klasik-klasik', 'RF-MV|ET-MV') |    0.8009 |      0.3517 |     0.0485 |     0.0389 |       0.0874 |
| ('klasik-klasik', 'RF-MV|LR-MV') |    0.7222 |      0.3367 |     0.0634 |     0.0661 |       0.1295 |
| ('klasik-klasik', 'ET-MV|LR-MV') |    0.7586 |      0.3423 |     0.0484 |     0.0606 |       0.1089 |


Gorev duzeyi: ort(klasik-klasik Jaccard) − ort(AGVE-klasik Jaccard) = **+0.1202** · 12/12 gorev · p = 0.0004883 · d_z = 2.23


## 4. Tamamlayicilik haritasi

| kume                                            |      n |    pay |   mean_smax |   median_smax |   dusuk_benzerlik_pay |   yeni_iskele_pay |   pozitif_pay |   ort_n |
|:------------------------------------------------|-------:|-------:|------------:|--------------:|----------------------:|------------------:|--------------:|--------:|
| A-kurtarma (AGVE dogru, butun klasikler yanlis) |  23238 | 0.0299 |      0.1341 |        0.1296 |                0.9991 |            0.7244 |        0.187  |  7.1983 |
| A-kayip (AGVE yanlis, butun klasikler dogru)    |  64197 | 0.0825 |      0.138  |        0.1311 |                0.9968 |            0.7536 |        0.0231 |  7.1746 |
| hepsi yanlis                                    | 223661 | 0.2876 |      0.1525 |        0.1416 |                0.9887 |            0.7622 |        0.0751 |  6.8262 |
| hepsi dogru                                     | 339971 | 0.4371 |      0.1561 |        0.1429 |                0.9804 |            0.6222 |        0.0749 |  7.0242 |
| TUM sorgular                                    | 777800 | 1      |      0.1508 |        0.1389 |                0.9873 |            0.6998 |        0.0748 |  6.9986 |


### Kurtarma/kayip orani benzerlik bantlarina gore

| band    |   A_rescue |   A_miss |   n_query |
|:--------|-----------:|---------:|----------:|
| 0.0_0.3 |     0.0308 |   0.0845 |    747563 |
| 0.3_0.5 |     0.0091 |   0.0369 |     26079 |
| 0.5_0.7 |     0.0003 |   0.0124 |      3467 |
| 0.7_1.0 |     0      |   0.0174 |       691 |


### Gorev duzeyi testler

|                                                                        |    delta |   tasks |   win |   loss |       p |   p_holm |       dz |
|:-----------------------------------------------------------------------|---------:|--------:|------:|-------:|--------:|---------:|---------:|
| ('4: A-kurtarma benzerligi vs genel', 'kurtarma_smax', 'tum_smax')     | -0.01752 |      12 |     0 |     12 | 0.00049 |  0.00098 | -1.45874 |
| ('4: A-kurtarma vs A-kayip benzerligi', 'kurtarma_smax', 'kayip_smax') | -0.00467 |      12 |     5 |      7 | 0.46973 |  0.46973 | -0.27678 |


## 5. En zor molekuller

Molekul basina hata sikligi (en az 3 epizotta gorulen 7,823 molekul).


### En zor 40

|   qidx | smiles                                                                                                  |   gorulme |   y |   mean_smax |   yeni_iskele |   AGVE-MV |   RF-MV |   ET-MV |   LR-MV |   ort_hata |   AGVE_avantaji |
|-------:|:--------------------------------------------------------------------------------------------------------|----------:|----:|------------:|--------------:|----------:|--------:|--------:|--------:|-----------:|----------------:|
|   6073 | COc1cc(OC)nc(O[C@H](C(=O)O)C(OC)(c2ccccc2)c2ccccc2)n1                                                   |        10 |   0 |       0.166 |         1     |     0.7   |   0.8   |   0.9   |   0.8   |      0.8   |           0.133 |
|   3201 | Cc1cc(=O)oc2cc(O[C@@H]3SC[C@@H](O)[C@H](O)[C@H]3O)ccc12                                                 |        20 |   0 |       0.138 |         1     |     0.85  |   0.8   |   0.75  |   0.75  |      0.788 |          -0.083 |
|   3129 | Cc1ccc(C(=O)Oc2ccc(C(O)CNC(C)(C)C)cc2OC(=O)c2ccc(C)cc2)cc1                                              |        10 |   0 |       0.174 |         1     |     0.9   |   0.7   |   0.8   |   0.7   |      0.775 |          -0.167 |
|   3988 | CC(=O)O[C@@H]1CC2C3CCc4cc(OC(=O)c5ccccc5)ccc4C3CCC2(C)[C@H]1OC(C)=O                                     |        20 |   0 |       0.16  |         1     |     0.85  |   0.8   |   0.75  |   0.7   |      0.775 |          -0.1   |
|   3340 | C[C@@H]1CC[C@H]2[C@@H](C)[C@H](OC(=O)CCC(=O)O)O[C@@H]3O[C@]4(C)CC[C@@H]1C23OO4                          |        50 |   0 |       0.142 |         1     |     0.8   |   0.78  |   0.74  |   0.74  |      0.765 |          -0.047 |
|   1791 | Cc1cccc(N(C)C(=S)Oc2ccc3c(c2)C2CCC3C2)c1                                                                |        10 |   0 |       0.14  |         1     |     0.8   |   0.7   |   0.7   |   0.8   |      0.75  |          -0.067 |
|   3494 | COc1ccc2cc1Oc1ccc(cc1)C[C@H]1c3c(cc4c(c3Oc3cc5c(cc3OC)CCN(C)[C@@H]5C2)OCO4)CCN1C                        |        10 |   0 |       0.098 |         1     |     0.7   |   0.8   |   0.7   |   0.8   |      0.75  |           0.067 |
|   5552 | c1cc(CN2CCCCC2)cc(OCCCNc2nc3ccccc3s2)c1                                                                 |        20 |   0 |       0.131 |         1     |     0.7   |   0.7   |   0.8   |   0.8   |      0.75  |           0.067 |
|   2483 | CN1CCC(O)(c2ccc(F)cc2)C(C(=O)c2ccc(F)cc2)C1                                                             |        10 |   0 |       0.13  |         1     |     0.7   |   0.8   |   0.7   |   0.8   |      0.75  |           0.067 |
|    164 | Cc1cc(SC2=C(O)C[C@@](CCc3ccc(N)cc3)(C(C)C)OC2=O)c(C(C)(C)C)cc1CO                                        |       100 |   0 |       0.13  |         1     |     0.79  |   0.72  |   0.69  |   0.74  |      0.735 |          -0.073 |
|   5715 | C[C@H]1[C@@H]2Cc3ccc(O)cc3[C@@]1(C)CCN2C.C[C@H]1[C@@H]2Cc3ccc(O)cc3[C@@]1(C)CCN2C                       |       110 |   0 |       0.145 |         1     |     0.782 |   0.736 |   0.7   |   0.709 |      0.732 |          -0.067 |
|   1760 | C[C@@H]1CC[C@H]2[C@@H](C)C(=O)O[C@@H]3O[C@]4(C)CC[C@@H]1C32OO4                                          |        10 |   0 |       0.073 |         1     |     0.8   |   0.7   |   0.6   |   0.8   |      0.725 |          -0.1   |
|   3467 | CC(C)(c1ccc(Oc2ccc3c(c2)C(=O)OC3=O)cc1)c1ccc(Oc2ccc3c(c2)C(=O)OC3=O)cc1                                 |       120 |   0 |       0.16  |         1     |     0.775 |   0.725 |   0.7   |   0.7   |      0.725 |          -0.067 |
|   6645 | CN(C)[C@@H](CCOc1cccc2ccccc12)c1ccccc1                                                                  |        10 |   0 |       0.18  |         1     |     0.7   |   0.8   |   0.7   |   0.7   |      0.725 |           0.033 |
|   6921 | CC(C)C(=O)OCc1cccc(OC(=O)[C@@H]2N3C(=O)[C@@H](NC(=O)Cc4ccccc4)[C@H]3SC2(C)C)c1                          |        20 |   0 |       0.152 |         1     |     0.65  |   0.7   |   0.8   |   0.75  |      0.725 |           0.1   |
|   3205 | Cc1ccc([N+](=O)[O-])c2c1O[Hg]2                                                                          |        10 |   1 |       0.148 |         1     |     0.6   |   0.6   |   0.8   |   0.9   |      0.725 |           0.167 |
|   6918 | Cc1ccccc1C(=O)Nc1ccc(C(=O)N2CCCC(N(C)C)c3ccccc32)cc1                                                    |        20 |   0 |       0.146 |         1     |     0.75  |   0.75  |   0.65  |   0.75  |      0.725 |          -0.033 |
|   6356 | Cc1ccc(CCn2c3c(c4cc(Cl)ccc42)CN(C)CC3)cn1                                                               |        10 |   0 |       0.144 |         1     |     0.6   |   0.8   |   0.6   |   0.9   |      0.725 |           0.167 |
|   7090 | COCC(=O)O[C@]1(CCN(C)CCCc2nc3ccccc3[nH]2)CCc2cc(F)ccc2[C@@H]1C(C)C                                      |        20 |   0 |       0.149 |         1     |     0.8   |   0.75  |   0.75  |   0.6   |      0.725 |          -0.1   |
|   6644 | CC(C)C[C@@H]1[C@H](c2ccccc2)OC(=O)N1CCCN1CCCCCC1                                                        |        20 |   0 |       0.15  |         1     |     0.7   |   0.7   |   0.7   |   0.8   |      0.725 |           0.033 |
|   1842 | C[C@H]1CN(CCCn2c3ccccc3c3ccccc32)C[C@@H](C)N1                                                           |        10 |   0 |       0.129 |         1     |     0.6   |   0.8   |   0.7   |   0.8   |      0.725 |           0.167 |
|   1367 | C[C@H]1NCc2cc(-c3ccc4c(=O)c(C(=O)O)cn(C5CC5)c4c3OC(F)F)ccc21                                            |        19 |   0 |       0.121 |         1     |     0.737 |   0.789 |   0.737 |   0.632 |      0.724 |          -0.018 |
|   1555 | CC(C)=CC1C(C(=O)OC(C#N)c2cccc(Oc3ccccc3)c2)C1(C)C                                                       |       100 |   0 |       0.159 |         0.99  |     0.79  |   0.7   |   0.69  |   0.71  |      0.722 |          -0.09  |
|    702 | COc1ccc(-c2noc(CC(=O)O)c2-c2ccc(OC)cc2)cc1                                                              |        70 |   0 |       0.176 |         1     |     0.786 |   0.743 |   0.671 |   0.686 |      0.721 |          -0.086 |
|   3406 | O=C1OC2(c3cc(Br)c([O-])cc3Oc3c2cc(Br)c([O-])c3[Hg]O)c2ccccc21                                           |        90 |   0 |       0.117 |         0.989 |     0.778 |   0.7   |   0.678 |   0.722 |      0.719 |          -0.078 |
|    369 | COc1cc2c3cc1Oc1cc(ccc1O)C[C@@H]1c4c(cc(OC)c(O)c4Oc4ccc(cc4)C[C@@H]3N(C)CC2)CC[N+]1(C)C                  |       120 |   0 |       0.111 |         1     |     0.758 |   0.733 |   0.658 |   0.717 |      0.717 |          -0.056 |
|   1342 | Cc1oc(=O)oc1COC(=O)[C@@H]1N2C(=O)[C@@H](NC(=O)[C@H](N)c3ccccc3)[C@H]2SC1(C)C                            |        20 |   0 |       0.157 |         1     |     0.75  |   0.6   |   0.8   |   0.7   |      0.713 |          -0.05  |
|    995 | O=C1OC2(c3ccc([O-])cc3Oc3cc([O-])ccc32)c2ccccc21                                                        |        60 |   0 |       0.139 |         0.983 |     0.817 |   0.7   |   0.7   |   0.633 |      0.712 |          -0.139 |
|   5419 | CCN(CC)CC(=O)OCC(=O)[C@@]1(O)CC[C@H]2[C@@H]3CCC4=CC(=O)CC[C@]4(C)[C@H]3[C@@H](O)C[C@@]21C               |        20 |   0 |       0.119 |         1     |     0.7   |   0.75  |   0.7   |   0.7   |      0.712 |           0.017 |
|   6347 | CCC(=O)Oc1ccc2c(c1)CC[C@@H]1[C@@H]2CC[C@@]2(C)[C@H]1C[C@@H](OC(=O)CC)[C@@H]2OC(=O)CC                    |        20 |   0 |       0.153 |         1     |     0.75  |   0.7   |   0.7   |   0.7   |      0.712 |          -0.05  |
|    915 | CC(C)(C)CC(=O)OCC(=O)[C@@]1(O)CC[C@H]2[C@@H]3CCC4=CC(=O)C=C[C@]4(C)[C@H]3[C@@H](O)C[C@@]21C             |        20 |   0 |       0.113 |         1     |     0.7   |   0.7   |   0.75  |   0.7   |      0.712 |           0.017 |
|   2675 | C=C1/C(=C\C=C2/CCC[C@@]3(C)[C@H]2CC[C@@H]3[C@H](C)CCCC(C)(C)O)C[C@@H](O)C[C@@H]1O                       |        50 |   0 |       0.129 |         1     |     0.7   |   0.74  |   0.72  |   0.68  |      0.71  |           0.013 |
|   5636 | CC1(C)C(C=C(Cl)Cl)C1C(=O)OCc1cccc(Oc2ccccc2)c1                                                          |       120 |   0 |       0.181 |         0.975 |     0.783 |   0.683 |   0.675 |   0.683 |      0.706 |          -0.103 |
|    311 | COc1ccc2cc1Oc1cc3c(cc1OC)CC[N+](C)(C)[C@H]3Cc1ccc(cc1)Oc1c(OC)c(OC)cc3c1[C@@H](C2)[N+](C)(C)CC3         |       120 |   0 |       0.105 |         1     |     0.75  |   0.7   |   0.658 |   0.7   |      0.702 |          -0.064 |
|    965 | C[C@@H]1CC2=CC(=O)CC[C@@H]2[C@H]2CC[C@@]3(C)[C@@H](CC[C@]3(C)O)[C@@H]21                                 |        10 |   0 |       0.097 |         1     |     0.8   |   0.6   |   0.6   |   0.8   |      0.7   |          -0.133 |
|   4823 | CN1C2CCC(C)(C)C1CC(OC(=O)C(O)(c1cccs1)c1cccs1)C2                                                        |        20 |   0 |       0.143 |         1     |     0.7   |   0.7   |   0.65  |   0.75  |      0.7   |           0     |
|   2064 | C[C@]12CC[C@@H]3c4ccc(OC(=O)N(CCCl)CCCl)cc4CC[C@H]3[C@@H]1CC[C@@H]2O                                    |        10 |   0 |       0.145 |         1     |     0.6   |   0.7   |   0.7   |   0.8   |      0.7   |           0.133 |
|   1264 | C[C@H]1[C@H]2[C@H](C[C@H]3[C@@H]4CC[C@H]5C[C@@H](O)CC[C@]5(C)[C@H]4CC(=O)[C@@]32C)O[C@]12CC[C@@H](C)CO2 |       120 |   0 |       0.124 |         1     |     0.708 |   0.692 |   0.692 |   0.7   |      0.698 |          -0.014 |
|   4053 | CO[C@@H]1[C@@H](OC(N)=O)[C@@H](O)[C@H](Oc2ccc3c([O-])c(NC(=O)c4ccc(O)c(CC=C(C)C)c4)c(=O)oc3c2C)OC1(C)C  |       110 |   0 |       0.13  |         1     |     0.718 |   0.7   |   0.673 |   0.7   |      0.698 |          -0.027 |
|   6237 | COc1cc2c(c(OC)c1OC)-c1c(cc3c(c1OC)OCO3)C[C@@H](C)[C@](C)(O)C2                                           |       100 |   0 |       0.129 |         1     |     0.71  |   0.7   |   0.72  |   0.66  |      0.698 |          -0.017 |


### Yalnizca AGVE'nin bildigi molekuller (AGVE_avantaji en yuksek)

|   qidx | smiles                                                                                                         |   gorulme |   y |   mean_smax |   yeni_iskele |   AGVE-MV |   RF-MV |   ET-MV |   LR-MV |   ort_hata |   AGVE_avantaji |
|-------:|:---------------------------------------------------------------------------------------------------------------|----------:|----:|------------:|--------------:|----------:|--------:|--------:|--------:|-----------:|----------------:|
|   2609 | CCN(CC)CCNC(=O)C1C(C)=NC(/C=C2\C(=O)Nc3ccc(F)cc32)=C1C.O=C(O)CC(O)C(=O)O                                       |        10 |   0 |       0.129 |         1     |     0.3   |   0.4   |   0.6   |   0.6   |      0.475 |           0.233 |
|   7714 | COc1cccc2c1C(=O)c1c(O)c3c(c(O)c1C2=O)C[C@@](O)(C(=O)CO)C[C@@H]3O[C@H]1C[C@H](N)[C@H](O[C@@H]2CCCCO2)[C@H](C)O1 |        10 |   0 |       0.106 |         1     |     0.5   |   0.7   |   0.7   |   0.7   |      0.65  |           0.2   |
|   7712 | COc1ccc(C=CC(=O)c2ccc(OC)cc2OC)cc1                                                                             |        19 |   1 |       0.161 |         1     |     0.211 |   0.368 |   0.474 |   0.316 |      0.342 |           0.175 |
|   3205 | Cc1ccc([N+](=O)[O-])c2c1O[Hg]2                                                                                 |        10 |   1 |       0.148 |         1     |     0.6   |   0.6   |   0.8   |   0.9   |      0.725 |           0.167 |
|   6356 | Cc1ccc(CCn2c3c(c4cc(Cl)ccc42)CN(C)CC3)cn1                                                                      |        10 |   0 |       0.144 |         1     |     0.6   |   0.8   |   0.6   |   0.9   |      0.725 |           0.167 |
|   1842 | C[C@H]1CN(CCCn2c3ccccc3c3ccccc32)C[C@@H](C)N1                                                                  |        10 |   0 |       0.129 |         1     |     0.6   |   0.8   |   0.7   |   0.8   |      0.725 |           0.167 |
|   5775 | c1csc(-c2ccc(-c3cccs3)s2)c1                                                                                    |        90 |   1 |       0.118 |         1     |     0.422 |   0.578 |   0.644 |   0.5   |      0.536 |           0.152 |
|   2631 | CCCCC(O)/C=C(C)/C=C/C=C/C(=O)N1CCCC1=O                                                                         |        20 |   0 |       0.132 |         1     |     0.4   |   0.6   |   0.55  |   0.5   |      0.512 |           0.15  |
|   3993 | CC(=O)c1cc2ccccc2s1                                                                                            |        20 |   0 |       0.172 |         1     |     0.4   |   0.55  |   0.5   |   0.6   |      0.513 |           0.15  |
|   3321 | CCCCCCCCCCCCn1cc[n+](C)c1.F[B-](F)(F)F                                                                         |        40 |   0 |       0.196 |         0.875 |     0.425 |   0.55  |   0.575 |   0.575 |      0.531 |           0.142 |
|    788 | Nc1ccc2cc3ccccc3cc2c1                                                                                          |        59 |   0 |       0.194 |         0.983 |     0.254 |   0.373 |   0.407 |   0.407 |      0.36  |           0.141 |
|   2064 | C[C@]12CC[C@@H]3c4ccc(OC(=O)N(CCCl)CCCl)cc4CC[C@H]3[C@@H]1CC[C@@H]2O                                           |        10 |   0 |       0.145 |         1     |     0.6   |   0.7   |   0.7   |   0.8   |      0.7   |           0.133 |
|   6073 | COc1cc(OC)nc(O[C@H](C(=O)O)C(OC)(c2ccccc2)c2ccccc2)n1                                                          |        10 |   0 |       0.166 |         1     |     0.7   |   0.8   |   0.9   |   0.8   |      0.8   |           0.133 |
|   6074 | CC(Cc1ccccc1)NCCCCl                                                                                            |        20 |   0 |       0.165 |         0.3   |     0.3   |   0.4   |   0.4   |   0.5   |      0.4   |           0.133 |
|   7725 | CC[C@@]1(O)C(=O)OCc2c1cc1n(c2=O)Cc2c-1nc1ccccc1c2/C=N/OC(C)(C)C                                                |        10 |   1 |       0.131 |         1     |     0.3   |   0.4   |   0.4   |   0.5   |      0.4   |           0.133 |


### Yalnizca klasiklerin bildigi molekuller

|   qidx | smiles                                                           |   gorulme |   y |   mean_smax |   yeni_iskele |   AGVE-MV |   RF-MV |   ET-MV |   LR-MV |   ort_hata |   AGVE_avantaji |
|-------:|:-----------------------------------------------------------------|----------:|----:|------------:|--------------:|----------:|--------:|--------:|--------:|-----------:|----------------:|
|   1457 | CCCCCCOc1ccc(C(=N)N(CCCC)CCCC)c2ccccc12                          |        10 |   0 |       0.183 |         0.8   |     0.6   |   0.2   |   0.1   |   0.3   |      0.3   |          -0.4   |
|    322 | CCCCC(CC)CNC(=N)NC(=N)NCCCCCCNC(=N)NC(=N)NCC(CC)CCCC             |        10 |   0 |       0.111 |         0.5   |     0.6   |   0.2   |   0.2   |   0.3   |      0.325 |          -0.367 |
|   7477 | C[C@@H](NCCCc1cccc(C(F)(F)F)c1)c1cccc2ccccc12                    |        20 |   0 |       0.144 |         1     |     0.65  |   0.35  |   0.35  |   0.35  |      0.425 |          -0.3   |
|   2630 | Cc1cc2c(cc1CC(=O)c1sccc1S(=O)(=O)Nc1onc(C)c1Cl)OCO2              |        10 |   0 |       0.155 |         1     |     0.6   |   0.3   |   0.3   |   0.3   |      0.375 |          -0.3   |
|   1400 | ClC1(Cl)C2(Cl)C3(Cl)C4(Cl)C(Cl)(Cl)C5(Cl)C3(Cl)C1(Cl)C5(Cl)C24Cl |       100 |   0 |       0.034 |         1     |     0.75  |   0.48  |   0.47  |   0.42  |      0.53  |          -0.293 |
|   5114 | C[Si](NC1CCCCC1)(NC1CCCCC1)NC1CCCCC1                             |       120 |   0 |       0.084 |         1     |     0.675 |   0.417 |   0.383 |   0.358 |      0.458 |          -0.289 |
|   6059 | CNCC[C@H](Oc1cccc2ccccc12)c1cccs1                                |        30 |   0 |       0.134 |         1     |     0.5   |   0.2   |   0.167 |   0.267 |      0.283 |          -0.289 |
|   7505 | CN[C@H]1CC[C@@H](c2ccc(Cl)c(Cl)c2)c2ccccc21                      |        40 |   0 |       0.131 |         1     |     0.65  |   0.325 |   0.35  |   0.425 |      0.438 |          -0.283 |
|   4238 | CC(C)c1ccc2c(c1)CC[C@@H]1[C@]2(C)CCC[C@@]1(C)CN                  |        20 |   0 |       0.142 |         1     |     0.75  |   0.5   |   0.45  |   0.5   |      0.55  |          -0.267 |
|   2754 | CCOC(=O)c1c(N)sc2c1CCN(Cc1ccccc1)C2                              |        10 |   0 |       0.171 |         1     |     0.7   |   0.5   |   0.4   |   0.4   |      0.5   |          -0.267 |
|   4970 | CC1(C)C[C@@H]1C(=O)N/C(=C\CCCCSC[C@H](N)C(=O)O)C(=O)[O-]         |       100 |   0 |       0.112 |         1     |     0.61  |   0.37  |   0.34  |   0.39  |      0.428 |          -0.243 |
|    189 | N#CC1(N=NC2(C#N)CCCCC2)CCCCC1                                    |       119 |   0 |       0.058 |         1     |     0.588 |   0.345 |   0.336 |   0.361 |      0.408 |          -0.241 |
|    411 | CCC(Cc1c(I)cc(I)c(O)c1I)C(=O)O                                   |        60 |   0 |       0.157 |         0.417 |     0.667 |   0.417 |   0.4   |   0.467 |      0.488 |          -0.239 |
|   3605 | OC[C@@H](O)[C@H]1O[C@@H]2O[C@@H](C(Cl)(Cl)Cl)O[C@@H]2[C@H]1O     |       100 |   0 |       0.079 |         1     |     0.65  |   0.43  |   0.4   |   0.42  |      0.475 |          -0.233 |
|   1784 | CCN(CC)CCOc1ccc(C(O)(Cc2ccc(Cl)cc2)c2ccc(C)cc2)cc1               |        30 |   0 |       0.151 |         1     |     0.7   |   0.467 |   0.433 |   0.5   |      0.525 |          -0.233 |


## 6. Katmanli kalibrasyon (ECE)

| katman      |   n_query |   pos_rate |   ece__AGVE-MV |   ort_p__AGVE-MV |   ece__RF-MV |   ort_p__RF-MV |   ece__ET-MV |   ort_p__ET-MV |   ece__LR-MV |   ort_p__LR-MV |
|:------------|----------:|-----------:|---------------:|-----------------:|-------------:|---------------:|-------------:|---------------:|-------------:|---------------:|
| sim_0.0_0.3 |    747563 |     0.0726 |         0.4272 |           0.4999 |       0.3963 |         0.469  |       0.3802 |         0.4529 |       0.3719 |         0.4445 |
| sim_0.3_0.5 |     26079 |     0.1163 |         0.3582 |           0.4745 |       0.3268 |         0.4431 |       0.3045 |         0.4208 |       0.3008 |         0.4171 |
| sim_0.5_0.7 |      3467 |     0.1849 |         0.2871 |           0.472  |       0.2595 |         0.4442 |       0.2377 |         0.4226 |       0.2412 |         0.426  |
| sim_0.7_1.0 |       691 |     0.2562 |         0.2224 |           0.4703 |       0.1867 |         0.4404 |       0.162  |         0.4181 |       0.1693 |         0.4254 |


## 7. Karar kararliligi (destek kumesi degisirken)

| uye     |   isaret_degisim |   p_std |
|:--------|-----------------:|--------:|
| AGVE-MV |           0.5739 |  0.0711 |
| RF-MV   |           0.5488 |  0.111  |
| ET-MV   |           0.5469 |  0.1559 |
| LR-MV   |           0.5598 |  0.2101 |


`isaret_degisim` = 0 ise model ayni molekule her tekrarda ayni etiketi verir; 1'e yaklastikca karar destek secimine bagimli hale gelir.


## NASIL OKUNMALI

- **Bolum 1 + 4 birlikte**, makalenin 'bilinmeyen molekul' iddiasini belirler. AGVE'nin hata orani dusuk benzerlik bantlarinda klasiklerden anlamli olcude dusukse VE A-kurtarma kumesi genel sorgu havuzundan dusuk benzerlikliyse (Bolum 4 testi), iddia sudur: *tamamlayicilik dagilim-disi sorgularda yogunlasiyor.* Bu, a10'un topluluk kazanci ile ayni yonu gostermek zorundadir; gostermiyorsa iki sonuc birbirini yalanlar ve ikisi de raporlanmalidir.
- **Bolum 2**, standalone performans esit oldugunda bile anlamli bir fark uretebilir: ayni AUC'ye sahip iki model hatalarini farkli SINIFTA yapabilir. Yanlis negatif agirlikli bir model, toksisite taramasinda yanlis pozitif agirlikli bir modelden kotudur; bu, AUC'nin gizledigi uygulamali bir ayrimdir.
- **Bolum 3**, a10 Bolum 2'nin bagimsiz dogrulamasidir (farkli metrik: korelasyon yerine kume ortusmesi). Ikisi ayni yone isaret etmiyorsa coesitlilik iddiasi zayiftir.
- **Bolum 5**, makaleye somut ornek verir: AGVE'nin kurtardigi molekullerin yapisal olarak ne oldugu, 08_interpretability ciktisindaki ayrismayla birlikte sunulabilir — tam toplanabilir ayrisma zaten bu molekuller icin 'neden' sorusunu cevaplayabiliyor.
- **Bolum 7**, kucuk-veri rejiminin asil riskidir: yuksek isaret degisimi, iyi ortalama AUC'ye ragmen tek bir epizotta modele guvenilemeyecegi anlamina gelir. Aileler arasinda fark varsa bu, yorumlanabilirlik iddiasini dogrudan etkiler.

