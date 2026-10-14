# Bilgi-eslesik topluluk katkisi ve coesitlilik — tox21

12 gorev, n = [2, 4, 6, 10, 20], 20 tekrar, 1200 epizot. Butun uyeler ayni uc gorunumu gorur (desc+ECFP+MACCS): temsil butcesi esit.


## 1. Eslesik standalone performans

|            |   delta |   tasks |   win |   loss |       p |   p_holm |      dz |      rb |
|:-----------|--------:|--------:|------:|-------:|--------:|---------:|--------:|--------:|
| ('A', 'R') | 0.00218 |      12 |    10 |      2 | 0.01611 |  0.08057 | 0.80393 | 0.76923 |
| ('A', 'E') | 0.00352 |      12 |    10 |      2 | 0.00244 |  0.01465 | 1.17884 | 0.92308 |
| ('A', 'L') | 0.00951 |      12 |    11 |      1 | 0.00098 |  0.00781 | 1.716   | 0.97436 |


## 2. Eslesik hata coesitliligi (cift duzeyi ortalamalar)

|                                  |   err_corr |   disagree |   double_fault |   q_stat |   pred_corr |
|:---------------------------------|-----------:|-----------:|---------------:|---------:|------------:|
| ('AGVE-klasik', 'AGVE-MV|ET-MV') |     0.6033 |     0.2053 |         0.3179 |   0.9178 |      0.9354 |
| ('AGVE-klasik', 'AGVE-MV|LR-MV') |     0.5791 |     0.2132 |         0.3181 |   0.8966 |      0.8586 |
| ('AGVE-klasik', 'AGVE-MV|RF-MV') |     0.5937 |     0.2117 |         0.3121 |   0.9099 |      0.941  |
| ('klasik-klasik', 'ET-MV|LR-MV') |     0.7206 |     0.1212 |         0.332  |   0.9518 |      0.8939 |
| ('klasik-klasik', 'RF-MV|ET-MV') |     0.8038 |     0.0844 |         0.3436 |   0.9852 |      0.9697 |
| ('klasik-klasik', 'RF-MV|LR-MV') |     0.6786 |     0.1412 |         0.3195 |   0.9379 |      0.8787 |


### Tur ozeti

| kind          |   err_corr |   disagree |   double_fault |   q_stat |
|:--------------|-----------:|-----------:|---------------:|---------:|
| AGVE-klasik   |     0.592  |     0.2101 |         0.316  |   0.9081 |
| klasik-klasik |     0.7343 |     0.1156 |         0.3317 |   0.9583 |


Gorev duzeyi: ort(klasik-klasik hata kor.) − ort(AGVE-klasik hata kor.) = **+0.1423** · 12/12 gorev · p = 0.0004883 · d_z = 4.54


## 3. Topluluk katkisi

C3 = (RF-MV + ET-MV + LR-MV)/3 · C3+A = dort uyenin ortalamasi.


|                      |   delta |   tasks |   win |   loss |       p |   p_holm |      dz |      rb |
|:---------------------|--------:|--------:|------:|-------:|--------:|---------:|--------:|--------:|
| ('A+R+E+L', 'R+E+L') | 0.00104 |      12 |    11 |      1 | 0.00098 |  0.00781 | 1.97997 | 0.97436 |


### KRITIK — agirlik-eslesik dorduncu uye (0.75·C3 + 0.25·X)

|                                      |   delta |   tasks |   win |   loss |       p |   p_holm |      dz |      rb |
|:-------------------------------------|--------:|--------:|------:|-------:|--------:|---------:|--------:|--------:|
| ('C3+0.25*AGVE-MV', 'C3+0.25*RF-MV') | 0.00033 |      12 |     9 |      3 | 0.07715 |  0.23145 | 0.63365 | 0.58974 |
| ('C3+0.25*AGVE-MV', 'C3+0.25*ET-MV') | 0.00065 |      12 |    12 |      0 | 0.00049 |  0.00537 | 1.64773 | 1       |
| ('C3+0.25*AGVE-MV', 'C3+0.25*LR-MV') | 0.0024  |      12 |    12 |      0 | 0.00049 |  0.00537 | 1.94241 | 1       |


### Topluluk vs en iyi tek uye

|                  |    delta |   tasks |   win |   loss |       p |   p_holm |       dz |       rb |
|:-----------------|---------:|--------:|------:|-------:|--------:|---------:|---------:|---------:|
| ('A+R+E+L', 'A') | -0.00261 |      12 |     3 |      9 | 0.01611 |  0.08057 | -0.86439 | -0.76923 |
| ('A+R+E+L', 'R') | -0.00043 |      12 |     6 |      6 | 0.7334  |  0.7334  | -0.14825 | -0.12821 |
| ('A+R+E+L', 'E') |  0.00091 |      12 |     8 |      4 | 0.09229 |  0.23145 |  0.64475 |  0.5641  |
| ('A+R+E+L', 'L') |  0.0069  |      12 |    12 |      0 | 0.00049 |  0.00537 |  2.20447 |  1       |


## 4. Shapley tipi marjinal katki (gorev basina, v(S) = AULC(2-10))

|         |   phi_full |   phi_full_sd |   phi_nonempty |   phi_nonempty_sd |   gorev_sayisi |
|:--------|-----------:|--------------:|---------------:|------------------:|---------------:|
| AGVE-MV |    0.03255 |       0.01448 |        0.00177 |           0.00079 |             12 |
| RF-MV   |    0.03168 |       0.01432 |        0.00135 |           0.00093 |             12 |
| ET-MV   |    0.03094 |       0.01493 |        0.0008  |           0.00092 |             12 |
| LR-MV   |    0.02709 |       0.01411 |       -0.00233 |           0.00239 |             12 |


Tutarlilik: max |SUM phi − (AULC(C3+A) − 0.5)| = 1.39e-17 (0 olmali).


### phi(AGVE) vs phi(klasik) — eslesik testler

|                                                            |   delta |   tasks |   win |   loss |       p |   p_holm |      dz |
|:-----------------------------------------------------------|--------:|--------:|------:|-------:|--------:|---------:|--------:|
| ('4: Shapley — phi_full (v(bos)=0.5)', 'AGVE-MV', 'RF-MV') | 0.00086 |      12 |     8 |      4 | 0.07715 |  0.1543  | 0.5917  |
| ('4: Shapley — phi_full (v(bos)=0.5)', 'AGVE-MV', 'ET-MV') | 0.00161 |      12 |    10 |      2 | 0.00342 |  0.01465 | 1.08767 |
| ('4: Shapley — phi_full (v(bos)=0.5)', 'AGVE-MV', 'LR-MV') | 0.00545 |      12 |    10 |      2 | 0.00244 |  0.01465 | 1.50925 |
| ('4: Shapley — phi_nonempty', 'AGVE-MV', 'RF-MV')          | 0.00042 |      12 |     8 |      4 | 0.20361 |  0.20361 | 0.39525 |
| ('4: Shapley — phi_nonempty', 'AGVE-MV', 'ET-MV')          | 0.00097 |      12 |    10 |      2 | 0.00684 |  0.02051 | 0.9666  |
| ('4: Shapley — phi_nonempty', 'AGVE-MV', 'LR-MV')          | 0.0041  |      12 |    10 |      2 | 0.00244 |  0.01465 | 1.3712  |


## 5. Bilinmeyen moleküller — Tanimoto bantlari ve iskele yeniligi

Bant basina en az 30 sorgu maskesi uygulanmistir.


|                                        |   delta |   tasks |   win |   loss |       p |   p_holm |      dz |
|:---------------------------------------|--------:|--------:|------:|-------:|--------:|---------:|--------:|
| ('C3+A vs C3', 'scaffold_novel')       | 0.00113 |      12 |    11 |      1 | 0.00098 |  0.00488 | 2.11438 |
| ('AGVE-MV vs RF-MV', 'scaffold_novel') | 0.00336 |      12 |    11 |      1 | 0.00342 |  0.02051 | 1.0685  |
| ('C3+A vs C3', 'scaffold_seen')        | 0.00111 |      12 |    12 |      0 | 0.00049 |  0.00293 | 1.38184 |
| ('AGVE-MV vs RF-MV', 'scaffold_seen')  | 0.00103 |      12 |     7 |      5 | 0.51855 |  1       | 0.22693 |
| ('C3+A vs C3', 'sim_0.0_0.3')          | 0.00106 |      12 |    11 |      1 | 0.00098 |  0.00488 | 1.94567 |
| ('AGVE-MV vs RF-MV', 'sim_0.0_0.3')    | 0.0021  |      12 |    11 |      1 | 0.01221 |  0.06104 | 0.78845 |
| ('C3+A vs C3', 'sim_0.3_0.5')          | 0.00089 |      12 |    11 |      1 | 0.03418 |  0.10254 | 0.65957 |
| ('AGVE-MV vs RF-MV', 'sim_0.3_0.5')    | 0.00133 |      12 |     8 |      4 | 0.30127 |  1       | 0.24255 |
| ('C3+A vs C3', 'sim_0.5_0.7')          | 0.0007  |      12 |     7 |      5 | 0.62207 |  1       | 0.14138 |
| ('AGVE-MV vs RF-MV', 'sim_0.5_0.7')    | 0.00449 |      12 |     6 |      6 | 0.8501  |  1       | 0.20237 |
| ('C3+A vs C3', 'sim_0.7_1.0')          | 0.00417 |       3 |     1 |      0 | 1       |  1       | 0.57735 |
| ('AGVE-MV vs RF-MV', 'sim_0.7_1.0')    | 0.02083 |       3 |     1 |      0 | 1       |  1       | 0.57735 |


### Katman buyuklukleri ve pozitif oranlari

| stratum        |   n_query |   pos_rate |   mean_smax |
|:---------------|----------:|-----------:|------------:|
| scaffold_novel |  4473.94  |      0.092 |       0.142 |
| scaffold_seen  |  2036.88  |      0.077 |       0.198 |
| sim_0.0_0.3    |  6190.76  |      0.075 |       0.141 |
| sim_0.3_0.5    |   252.35  |      0.137 |       0.356 |
| sim_0.5_0.7    |    32.009 |      0.213 |       0.564 |
| sim_0.7_1.0    |     7.832 |      0.288 |       0.815 |


## 6. Munhasir dogruluk ve oracle kapsami (n'ye gore)

|   n |   agve_err |   rf_err |   et_err |   lr_err |   excl_agve_right |   all_wrong |   oracle_cover_C3 |   oracle_cover_C3A |
|----:|-----------:|---------:|---------:|---------:|------------------:|------------:|------------------:|-------------------:|
|   2 |     0.4908 |   0.3999 |   0.4231 |   0.4335 |            0.0641 |      0.2558 |            0.6801 |             0.7442 |
|   4 |     0.4622 |   0.4178 |   0.4062 |   0.4171 |            0.043  |      0.2918 |            0.6652 |             0.7082 |
|   6 |     0.4478 |   0.389  |   0.4019 |   0.4053 |            0.0402 |      0.2766 |            0.6831 |             0.7234 |
|  10 |     0.4391 |   0.3751 |   0.373  |   0.3778 |            0.0299 |      0.2621 |            0.708  |             0.7379 |
|  20 |     0.4233 |   0.3348 |   0.3375 |   0.3505 |            0.0214 |      0.236  |            0.7426 |             0.764  |


## 7. Butun alt kumeler — ortalama ROC-AUC

| ens             |      2 |      4 |      6 |     10 |     20 |
|:----------------|-------:|-------:|-------:|-------:|-------:|
| A               | 0.5754 | 0.6089 | 0.6336 | 0.6525 | 0.6883 |
| A+R             | 0.5767 | 0.6077 | 0.6321 | 0.6543 | 0.6883 |
| R               | 0.577  | 0.6053 | 0.6292 | 0.6532 | 0.6863 |
| A+R+L           | 0.5732 | 0.6042 | 0.6294 | 0.6516 | 0.686  |
| C3+0.25*RF-MV   | 0.5746 | 0.604  | 0.6294 | 0.6524 | 0.6858 |
| C3+0.25*AGVE-MV | 0.5747 | 0.6046 | 0.63   | 0.6521 | 0.6857 |
| A+R+E+L         | 0.5747 | 0.6046 | 0.63   | 0.6521 | 0.6857 |
| A+R+E           | 0.5769 | 0.6063 | 0.6314 | 0.6532 | 0.6854 |
| R+E+L           | 0.5737 | 0.6034 | 0.6288 | 0.6514 | 0.6847 |
| R+L             | 0.5708 | 0.6024 | 0.6274 | 0.6503 | 0.6843 |
| C3+0.25*ET-MV   | 0.5748 | 0.6037 | 0.6292 | 0.6515 | 0.6842 |
| R+E             | 0.577  | 0.6048 | 0.6299 | 0.6524 | 0.684  |
| A+E+L           | 0.5739 | 0.604  | 0.6293 | 0.6506 | 0.6839 |
| A+E             | 0.5766 | 0.6062 | 0.6315 | 0.652  | 0.6835 |
| C3+0.25*LR-MV   | 0.5716 | 0.6024 | 0.6276 | 0.6499 | 0.6833 |
| E+L             | 0.5722 | 0.6023 | 0.6275 | 0.6492 | 0.6821 |
| A+L             | 0.5714 | 0.6029 | 0.6275 | 0.6481 | 0.6815 |
| E               | 0.5766 | 0.6036 | 0.629  | 0.65   | 0.6802 |
| L               | 0.5669 | 0.5992 | 0.6231 | 0.6441 | 0.6764 |


## KARAR KURALLARI

**Tasarim.** Butun uyeler ayni temsil butcesini gordugu icin, bulunan her coesitlilik temsil farkina DEGIL mimariye atfedilebilir. a8/a9 bu ikisini ayiramiyordu.

**Ana iddia ancak su kosullarin BIRLIKTE saglanmasi halinde kurulabilir:**
1. `C3+A > C3` (Bolum 3) — ve bu fark `0.75·C3 + 0.25·RF/ET/LR` kontrollerinden BUYUK olmali. Degilse kazanim 'dorduncu bir model eklendi' etkisidir; AGVE'ye ait degildir. (Not: `0.75·C3 + 0.25·AGVE`, `C3+A` ile birebir ayni aritmetiktir; kontrol dorduncu slota bir klasigin kopyasini koymaktir.)
2. `phi(AGVE) > phi(RF/ET/LR)` (Bolum 4) — marjinal katki butun alt kumeler uzerinde ortalandiginda da AGVE lehine olmali.
3. Hata korelasyonu: AGVE-klasik ciftleri klasik-klasik ciftlerinden DUSUK olmali (Bolum 2). Yakinsa, kazanim varsa bile mekanizma 'farkli tumevarim onyargisi' olarak adlandirilamaz.

**Negatif sonuc da yayinlanabilir bir sonuctur.** `C3+A ≈ C3` ve `phi(AGVE) ≈ phi(RF)` cikarsa, dogru cumle sudur: *bilgi eslesiklestirildiginde AGVE ne standalone ne de topluluk uyesi olarak ek deger getirmez; katki tam toplanabilir yorumlanabilirlik ve donduruimus yapilandirmanin aktarilabilirligidir.* Bu cumle a9 ile tutarlidir ve makalenin durusunu zayiflatmaz, netlestirir.

**Bolum 5 kendi basina bir sonuctur.** Katki yalnizca dusuk benzerlik bantlarinda (smax < 0.4) veya yeni iskelelerde ortaya cikiyorsa, iddia 'genel topluluk kazanci' degil *'dagilim-disi sorgularda tamamlayicilik'* olarak dar ve dogru bicimde kurulur.

Sorgu duzeyi hata analizi: `python scripts/a11_error_analysis.py --dataset tox21`

