# Denetim duzeltmeleri (a1)

Kaynak: `results_additional/`. Yeni model kosusu yok; yalnizca yeniden analiz.

Ortam: {"python": "3.13.11", "platform": "Linux-6.8.0-142-generic-x86_64-with-glibc2.39", "agve": "5.5.0-frozen", "numpy": "2.5.3", "scipy": "1.18.1", "pandas": "3.0.6", "sklearn": "1.9.1", "rdkit": "2026.03.6", "matplotlib": "3.11.2", "statsmodels": "0.15.0", "tabpfn": null}


## A. H3 — gorev duzeyi AULC (ON KAYITLI birim, makalede bu raporlanir)

|                                           |    delta |   tasks |   win |   loss |       p |       dz |       rb |   p_holm |
|:------------------------------------------|---------:|--------:|------:|-------:|--------:|---------:|---------:|---------:|
| ('Stack-KA', 'Stack-K')                   |  0.01115 |       9 |     9 |      0 | 0.00391 |  1.03371 |  1       |  0.03516 |
| ('SoftVote-KA', 'SoftVote-K')             |  0.00446 |       9 |     9 |      0 | 0.00391 |  0.92971 |  1       |  0.03516 |
| ('Stack-KA', 'AGVE-MV')                   | -0.01236 |       9 |     2 |      7 | 0.01953 | -0.97886 | -0.86667 |  0.11719 |
| ('Stack-K', 'RF-ECFP')                    | -0.01082 |       9 |     3 |      6 | 0.16406 | -0.46883 | -0.55556 |  0.65625 |
| ('Stack-KA', 'Stack-LOMO(-AGVE-MV)')      |  0.01115 |       9 |     9 |      0 | 0.00391 |  1.03371 |  1       |  0.03516 |
| ('Stack-KA', 'Stack-LOMO(-ET-ECFP)')      |  0.00039 |       9 |     5 |      4 | 0.25    |  0.44123 |  0.46667 |  0.75    |
| ('Stack-KA', 'Stack-LOMO(-LR-ECFP)')      | -0.00031 |       9 |     3 |      6 | 0.35938 | -0.20979 | -0.37778 |  0.75    |
| ('Stack-KA', 'Stack-LOMO(-RF-ECFP)')      | -0.00095 |       9 |     4 |      5 | 0.49609 | -0.32623 | -0.28889 |  0.75    |
| ('Stack-KA', 'Stack-LOMO(-SVM-Tanimoto)') | -0.00541 |       9 |     1 |      8 | 0.01953 | -0.94805 | -0.86667 |  0.11719 |


### Veri seti kirilimi (tanisal, guc dusuk)

|                                        |   delta |   tasks |   win |   loss |       p |      dz |   rb |   p_holm |
|:---------------------------------------|--------:|--------:|------:|-------:|--------:|--------:|-----:|---------:|
| ('tox21', 'Stack-KA', 'Stack-K')       | 0.02314 |       3 |     3 |      0 | 0.25    | 4.14635 |    1 |      nan |
| ('tox21', 'SoftVote-KA', 'SoftVote-K') | 0.0106  |       3 |     3 |      0 | 0.25    | 4.52571 |    1 |      nan |
| ('sider', 'Stack-KA', 'Stack-K')       | 0.00516 |       6 |     6 |      0 | 0.03125 | 0.77319 |    1 |      nan |
| ('sider', 'SoftVote-KA', 'SoftVote-K') | 0.0014  |       6 |     6 |      0 | 0.03125 | 1.55621 |    1 |      nan |


**H3 sonucu:** dAULC = +0.01115, 9/9 gorev, p = 0.003906 (iki yanli), d_z = 1.03, r_rb = 1.00.


## B. Yenilik bantlari — minimum 30 sorgu maskesi

**Raporlanabilir:** auc_sim_0.0_0.3 (ort. 2815 sorgu), auc_sim_0.3_0.5 (ort. 130 sorgu), auc_novel_scaffold (ort. 2169 sorgu), auc_seen_scaffold (ort. 804 sorgu)


**Yetersiz ornek (NA yapildi):** auc_sim_0.5_0.7 (ort. 22 sorgu), auc_sim_0.7_1.0 (ort. 6 sorgu)


|   n |   auc_sim_0.0_0.3 |   auc_sim_0.3_0.5 |   auc_sim_0.5_0.7 |   auc_sim_0.7_1.0 |   auc_novel_scaffold |   auc_seen_scaffold |
|----:|------------------:|------------------:|------------------:|------------------:|---------------------:|--------------------:|
|   2 |            0.0099 |          nan      |          nan      |               nan |               0.01   |              0.0132 |
|   3 |            0.0092 |            0.0082 |          nan      |               nan |               0.0092 |              0.0099 |
|   4 |            0.0102 |            0.0066 |          nan      |               nan |               0.0098 |              0.0124 |
|   5 |            0.0115 |            0.0136 |          nan      |               nan |               0.0108 |              0.0099 |
|   6 |            0.0108 |            0.0113 |          nan      |               nan |               0.0102 |              0.0092 |
|   7 |            0.0139 |            0.0122 |          nan      |               nan |               0.0128 |              0.013  |
|   8 |            0.0127 |            0.0075 |          nan      |               nan |               0.0113 |              0.0108 |
|   9 |            0.0139 |            0.0135 |          nan      |               nan |               0.013  |              0.0111 |
|  10 |            0.0148 |            0.0171 |          nan      |               nan |               0.0131 |              0.0117 |
|  15 |            0.0154 |            0.0138 |          nan      |               nan |               0.0143 |              0.0113 |
|  20 |            0.0151 |            0.0149 |            0.0137 |               nan |               0.014  |              0.0145 |
|  25 |            0.0158 |            0.0171 |            0.009  |               nan |               0.0148 |              0.012  |
|  30 |            0.0186 |            0.0139 |            0.0122 |               nan |               0.0161 |              0.0173 |


*Esigin altindaki hucreler NA. Bu bantlardaki AUC oynamalari orneklem gurultusudur ve yorumlanmamalidir.*


## C. Kalibrasyon — cerceve uyarisi

`prior_adjust` duzeltmesi **gercek sorgu prevalansini** (pi_q) kullanir. Bu bir **oracle** duzeltmesidir: dagitimda sorgu etiketleri bilinmedigi icin bu sayilar 'AGVE iyi kalibre' iddiasini desteklemez.

Yazilabilecek: *oracle prior adjustment, gozlenen miskalibrasyonun buyuk kisminin yapay 50:50 destek orneklemesi ile dogal sorgu prevalansi arasindaki farktan kaynaklandigini gosterir.* Yazilamayacak: *AGVE duzeltmeden sonra iyi kalibredir.*


|   n |   ece_duzeltilmis |   ece_ham |
|----:|------------------:|----------:|
|   2 |            0.0428 |    0.3018 |
|   3 |            0.0875 |    0.2986 |
|   4 |            0.0351 |    0.3021 |
|   5 |            0.0554 |    0.3001 |
|   6 |            0.0275 |    0.2992 |
|   7 |            0.0398 |    0.297  |
|   8 |            0.0253 |    0.299  |
|   9 |            0.0343 |    0.3005 |
|  10 |            0.0213 |    0.2983 |
|  15 |            0.0245 |    0.2982 |
|  20 |            0.0171 |    0.2985 |
|  25 |            0.0189 |    0.2994 |
|  30 |            0.016  |    0.3008 |


*Ham ECE makalede mutlaka birlikte gosterilmeli.*


## D. Optimizasyon kazanci kimyasal alana transfer ediyor mu?

| katki                          |    delta |   tasks |   win |       p |       dz |    tox21 |    sider |
|:-------------------------------|---------:|--------:|------:|--------:|---------:|---------:|---------:|
| PARAMETRE (ayni gorunum: desc) | -0.00011 |      39 |    16 | 0.47658 | -0.07949 | -0.00018 | -7e-05   |
| COK-GORUNUM (ayni parametre)   |  0.0057  |      39 |    30 | 0.00014 |  0.52815 |  0.00573 |  0.00568 |
| ikisi birlikte                 |  0.00559 |      39 |    31 | 7e-05   |  0.55041 |  0.00555 |  0.00561 |


Dondurulmus konfigurasyon 29 kimyasal **olmayan** veri setinde secildi (+0.0071, p = 0.0048, LODO 29/29). Yukaridaki PARAMETRE satiri ayni karsilastirmanin kimyasal veri uzerindeki karsiligidir. Kazanc burada anlamli degilse makalede *'optimize edilmis varsayilanlar performansi artirdi'* **yazilamaz**; yazilabilecek olan, alan-disi secim protokolunun kendisi ve kazancin tasinmadigi gozlemidir.

