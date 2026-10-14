# Bilgi-eslesik topluluk katkisi ve coesitlilik — sider

27 gorev, n = [2, 4, 6, 10, 20], 20 tekrar, 2700 epizot. Butun uyeler ayni uc gorunumu gorur (desc+ECFP+MACCS): temsil butcesi esit.


## 1. Eslesik standalone performans

|            |    delta |   tasks |   win |   loss |       p |   p_holm |       dz |       rb |
|:-----------|---------:|--------:|------:|-------:|--------:|---------:|---------:|---------:|
| ('A', 'R') | -0.0021  |      27 |    10 |     17 | 0.02294 |  0.20646 | -0.49799 | -0.49735 |
| ('A', 'E') | -0.00176 |      27 |     9 |     18 | 0.03399 |  0.23924 | -0.4191  | -0.46561 |
| ('A', 'L') |  0.00077 |      27 |    18 |      9 | 0.27924 |  1       |  0.16417 |  0.24339 |


## 2. Eslesik hata coesitliligi (cift duzeyi ortalamalar)

|                                  |   err_corr |   disagree |   double_fault |   q_stat |   pred_corr |
|:---------------------------------|-----------:|-----------:|---------------:|---------:|------------:|
| ('AGVE-klasik', 'AGVE-MV|ET-MV') |     0.5505 |     0.2307 |         0.3532 |   0.8076 |      0.9262 |
| ('AGVE-klasik', 'AGVE-MV|LR-MV') |     0.5087 |     0.2504 |         0.3435 |   0.7777 |      0.8406 |
| ('AGVE-klasik', 'AGVE-MV|RF-MV') |     0.5485 |     0.2321 |         0.3539 |   0.8019 |      0.9315 |
| ('klasik-klasik', 'ET-MV|LR-MV') |     0.7076 |     0.1431 |         0.4079 |   0.9289 |      0.8796 |
| ('klasik-klasik', 'RF-MV|ET-MV') |     0.8038 |     0.0964 |         0.4325 |   0.9742 |      0.9679 |
| ('klasik-klasik', 'RF-MV|LR-MV') |     0.6704 |     0.1626 |         0.3996 |   0.9076 |      0.866  |


### Tur ozeti

| kind          |   err_corr |   disagree |   double_fault |   q_stat |
|:--------------|-----------:|-----------:|---------------:|---------:|
| AGVE-klasik   |     0.5359 |     0.2378 |         0.3502 |   0.7957 |
| klasik-klasik |     0.7273 |     0.134  |         0.4133 |   0.9369 |


Gorev duzeyi: ort(klasik-klasik hata kor.) − ort(AGVE-klasik hata kor.) = **+0.1914** · 27/27 gorev · p = 1.49e-08 · d_z = 5.51


## 3. Topluluk katkisi

C3 = (RF-MV + ET-MV + LR-MV)/3 · C3+A = dort uyenin ortalamasi.


|                      |   delta |   tasks |   win |   loss |       p |   p_holm |      dz |      rb |
|:---------------------|--------:|--------:|------:|-------:|--------:|---------:|--------:|--------:|
| ('A+R+E+L', 'R+E+L') |  0.0001 |      27 |    15 |     12 | 0.27924 |        1 | 0.21888 | 0.24339 |


### KRITIK — agirlik-eslesik dorduncu uye (0.75·C3 + 0.25·X)

|                                      |    delta |   tasks |   win |   loss |       p |   p_holm |       dz |       rb |
|:-------------------------------------|---------:|--------:|------:|-------:|--------:|---------:|---------:|---------:|
| ('C3+0.25*AGVE-MV', 'C3+0.25*RF-MV') | -0.00016 |      27 |    11 |     16 | 0.1286  |  0.7716  | -0.33271 | -0.33862 |
| ('C3+0.25*AGVE-MV', 'C3+0.25*ET-MV') | -0.0001  |      27 |    14 |     13 | 0.33614 |  1       | -0.22871 | -0.21693 |
| ('C3+0.25*AGVE-MV', 'C3+0.25*LR-MV') |  0.00064 |      27 |    21 |      6 | 6e-05   |  0.00063 |  0.87029 |  0.81481 |


### Topluluk vs en iyi tek uye

|                  |    delta |   tasks |   win |   loss |       p |   p_holm |       dz |       rb |
|:-----------------|---------:|--------:|------:|-------:|--------:|---------:|---------:|---------:|
| ('A+R+E+L', 'A') |  0.0016  |      27 |    18 |      9 | 0.0299  |  0.23924 |  0.39696 |  0.47619 |
| ('A+R+E+L', 'R') | -0.00049 |      27 |     9 |     18 | 0.13489 |  0.7716  | -0.27925 | -0.33333 |
| ('A+R+E+L', 'E') | -0.00016 |      27 |    13 |     14 | 0.64458 |  1       | -0.13665 | -0.10582 |
| ('A+R+E+L', 'L') |  0.00237 |      27 |    24 |      3 | 0       |  1e-05   |  1.31845 |  0.95238 |


## 4. Shapley tipi marjinal katki (gorev basina, v(S) = AULC(2-10))

|         |   phi_full |   phi_full_sd |   phi_nonempty |   phi_nonempty_sd |   gorev_sayisi |
|:--------|-----------:|--------------:|---------------:|------------------:|---------------:|
| AGVE-MV |    0.00911 |       0.00607 |        0.00014 |           0.00069 |             27 |
| RF-MV   |    0.01011 |       0.00746 |        0.00077 |           0.00081 |             27 |
| ET-MV   |    0.01002 |       0.00738 |        0.00077 |           0.00087 |             27 |
| LR-MV   |    0.00838 |       0.00708 |       -0.00057 |           0.00155 |             27 |


Tutarlilik: max |SUM phi − (AULC(C3+A) − 0.5)| = 6.94e-18 (0 olmali).


### phi(AGVE) vs phi(klasik) — eslesik testler

|                                                            |    delta |   tasks |   win |   loss |       p |   p_holm |       dz |
|:-----------------------------------------------------------|---------:|--------:|------:|-------:|--------:|---------:|---------:|
| ('4: Shapley — phi_full (v(bos)=0.5)', 'AGVE-MV', 'RF-MV') | -0.00099 |      27 |     9 |     18 | 0.02    |  0.12001 | -0.49706 |
| ('4: Shapley — phi_full (v(bos)=0.5)', 'AGVE-MV', 'ET-MV') | -0.00091 |      27 |    10 |     17 | 0.0319  |  0.14009 | -0.44369 |
| ('4: Shapley — phi_full (v(bos)=0.5)', 'AGVE-MV', 'LR-MV') |  0.00073 |      27 |    18 |      9 | 0.17752 |  0.19078 |  0.27256 |
| ('4: Shapley — phi_nonempty', 'AGVE-MV', 'RF-MV')          | -0.00063 |      27 |    10 |     17 | 0.02802 |  0.14009 | -0.49111 |
| ('4: Shapley — phi_nonempty', 'AGVE-MV', 'ET-MV')          | -0.00062 |      27 |    10 |     17 | 0.0299  |  0.14009 | -0.46419 |
| ('4: Shapley — phi_nonempty', 'AGVE-MV', 'LR-MV')          |  0.00071 |      27 |    18 |      9 | 0.09539 |  0.19078 |  0.34832 |


## 5. Bilinmeyen moleküller — Tanimoto bantlari ve iskele yeniligi

Bant basina en az 30 sorgu maskesi uygulanmistir.


|                                        |    delta |   tasks |   win |   loss |       p |   p_holm |       dz |
|:---------------------------------------|---------:|--------:|------:|-------:|--------:|---------:|---------:|
| ('C3+A vs C3', 'scaffold_novel')       |  0.00011 |      27 |    16 |     11 | 0.25837 |  1       |  0.22355 |
| ('AGVE-MV vs RF-MV', 'scaffold_novel') | -0.0018  |      27 |    10 |     17 | 0.06923 |  0.20768 | -0.40048 |
| ('C3+A vs C3', 'scaffold_seen')        | -0.00061 |      27 |    12 |     15 | 0.37351 |  1       | -0.23921 |
| ('AGVE-MV vs RF-MV', 'scaffold_seen')  | -0.00482 |      27 |     5 |     22 | 0.00024 |  0.00118 | -0.68917 |
| ('C3+A vs C3', 'sim_0.0_0.3')          |  7e-05   |      27 |    15 |     12 | 0.36078 |  1       |  0.1564  |
| ('AGVE-MV vs RF-MV', 'sim_0.0_0.3')    | -0.00237 |      27 |     9 |     18 | 0.01208 |  0.04831 | -0.5361  |
| ('C3+A vs C3', 'sim_0.3_0.5')          | -0.00041 |      27 |    12 |     15 | 0.61093 |  1       | -0.16741 |
| ('AGVE-MV vs RF-MV', 'sim_0.3_0.5')    |  0.00244 |      27 |    14 |     13 | 0.87792 |  1       |  0.1273  |
| ('C3+A vs C3', 'sim_0.5_0.7')          |  0.00067 |      10 |     4 |      3 | 0.9375  |  1       |  0.0834  |
| ('AGVE-MV vs RF-MV', 'sim_0.5_0.7')    | -0.00757 |      10 |     5 |      5 | 0.625   |  1       | -0.22698 |


### Katman buyuklukleri ve pozitif oranlari

| stratum        |   n_query |   pos_rate |   mean_smax |
|:---------------|----------:|-----------:|------------:|
| scaffold_novel |  1270.5   |      0.579 |       0.145 |
| scaffold_seen  |   156.751 |      0.507 |       0.238 |
| sim_0.0_0.3    |  1364.88  |      0.568 |       0.135 |
| sim_0.3_0.5    |    39.822 |      0.563 |       0.372 |
| sim_0.5_0.7    |    11.631 |      0.56  |       0.58  |
| sim_0.7_1.0    |     4.876 |      0.573 |       0.78  |


## 6. Munhasir dogruluk ve oracle kapsami (n'ye gore)

|   n |   agve_err |   rf_err |   et_err |   lr_err |   excl_agve_right |   all_wrong |   oracle_cover_C3 |   oracle_cover_C3A |
|----:|-----------:|---------:|---------:|---------:|------------------:|------------:|------------------:|-------------------:|
|   2 |     0.4747 |   0.5045 |   0.4973 |   0.4956 |            0.0907 |      0.2916 |            0.6178 |             0.7084 |
|   4 |     0.4696 |   0.49   |   0.4914 |   0.4904 |            0.076  |      0.32   |            0.604  |             0.68   |
|   6 |     0.4613 |   0.4882 |   0.4839 |   0.4817 |            0.0822 |      0.3095 |            0.6083 |             0.6905 |
|  10 |     0.4502 |   0.4693 |   0.4685 |   0.4685 |            0.0734 |      0.2998 |            0.6268 |             0.7002 |
|  20 |     0.4331 |   0.4589 |   0.4554 |   0.4618 |            0.0709 |      0.287  |            0.6422 |             0.713  |


## 7. Butun alt kumeler — ortalama ROC-AUC

| ens             |      2 |      4 |      6 |     10 |     20 |
|:----------------|-------:|-------:|-------:|-------:|-------:|
| A+R             | 0.5255 | 0.5281 | 0.5373 | 0.5547 | 0.5656 |
| R               | 0.5257 | 0.529  | 0.5372 | 0.5548 | 0.5653 |
| A+R+E           | 0.5259 | 0.5285 | 0.5375 | 0.5545 | 0.5649 |
| C3+0.25*RF-MV   | 0.5246 | 0.5285 | 0.5368 | 0.5551 | 0.5648 |
| R+E             | 0.526  | 0.5289 | 0.5374 | 0.5545 | 0.5646 |
| C3+0.25*AGVE-MV | 0.5247 | 0.5282 | 0.5367 | 0.5549 | 0.5645 |
| A+R+E+L         | 0.5247 | 0.5282 | 0.5367 | 0.5549 | 0.5645 |
| R+E+L           | 0.5243 | 0.5283 | 0.5365 | 0.5549 | 0.5643 |
| C3+0.25*ET-MV   | 0.5249 | 0.5285 | 0.5368 | 0.5548 | 0.5643 |
| A+R+L           | 0.5239 | 0.5278 | 0.5361 | 0.5547 | 0.5641 |
| A+E             | 0.526  | 0.5282 | 0.5373 | 0.554  | 0.564  |
| R+L             | 0.523  | 0.5278 | 0.5357 | 0.5546 | 0.5637 |
| A+E+L           | 0.5244 | 0.5279 | 0.5363 | 0.5544 | 0.5635 |
| E               | 0.5261 | 0.5286 | 0.5371 | 0.5537 | 0.5634 |
| C3+0.25*LR-MV   | 0.5235 | 0.5279 | 0.5359 | 0.5545 | 0.5634 |
| A               | 0.5249 | 0.526  | 0.5358 | 0.552  | 0.5631 |
| E+L             | 0.5238 | 0.5279 | 0.5359 | 0.5542 | 0.563  |
| A+L             | 0.5232 | 0.5271 | 0.535  | 0.5531 | 0.5614 |
| L               | 0.522  | 0.5268 | 0.534  | 0.5522 | 0.5597 |


## KARAR KURALLARI

**Tasarim.** Butun uyeler ayni temsil butcesini gordugu icin, bulunan her coesitlilik temsil farkina DEGIL mimariye atfedilebilir. a8/a9 bu ikisini ayiramiyordu.

**Ana iddia ancak su kosullarin BIRLIKTE saglanmasi halinde kurulabilir:**
1. `C3+A > C3` (Bolum 3) — ve bu fark `0.75·C3 + 0.25·RF/ET/LR` kontrollerinden BUYUK olmali. Degilse kazanim 'dorduncu bir model eklendi' etkisidir; AGVE'ye ait degildir. (Not: `0.75·C3 + 0.25·AGVE`, `C3+A` ile birebir ayni aritmetiktir; kontrol dorduncu slota bir klasigin kopyasini koymaktir.)
2. `phi(AGVE) > phi(RF/ET/LR)` (Bolum 4) — marjinal katki butun alt kumeler uzerinde ortalandiginda da AGVE lehine olmali.
3. Hata korelasyonu: AGVE-klasik ciftleri klasik-klasik ciftlerinden DUSUK olmali (Bolum 2). Yakinsa, kazanim varsa bile mekanizma 'farkli tumevarim onyargisi' olarak adlandirilamaz.

**Negatif sonuc da yayinlanabilir bir sonuctur.** `C3+A ≈ C3` ve `phi(AGVE) ≈ phi(RF)` cikarsa, dogru cumle sudur: *bilgi eslesiklestirildiginde AGVE ne standalone ne de topluluk uyesi olarak ek deger getirmez; katki tam toplanabilir yorumlanabilirlik ve donduruimus yapilandirmanin aktarilabilirligidir.* Bu cumle a9 ile tutarlidir ve makalenin durusunu zayiflatmaz, netlestirir.

**Bolum 5 kendi basina bir sonuctur.** Katki yalnizca dusuk benzerlik bantlarinda (smax < 0.4) veya yeni iskelelerde ortaya cikiyorsa, iddia 'genel topluluk kazanci' degil *'dagilim-disi sorgularda tamamlayicilik'* olarak dar ve dogru bicimde kurulur.

Sorgu duzeyi hata analizi: `python scripts/a11_error_analysis.py --dataset sider`

