# Parametre gelistirme — yoerunge, duyarlilik ve genelleme

Dondurulmus konfigurasyon: **stage_b:B0011**. Secim 29 kimyasal OLMAYAN gelistirme veri setinde yapildi; Tox21/SIDER KULLANILMADI.


## Yoerunge

| stage                        |   delta | note                                         |
|:-----------------------------|--------:|:---------------------------------------------|
| 0 DEFAULT (v5.3.1)           | 0       | arama oncesi                                 |
| 1 OFAT en iyi tek parametre  | 0.00323 | fw_min_frac                                  |
| 2 Asama B en iyi             | 0.00897 | stage_b:B0136                                |
| 3 1-SE secilen (DONDURULMUS) | 0.00713 | stage_b:B0011; DEFAULT'tan 8 parametre farki |
| 4 LODO (disarida birakilan)  | 0.00713 | 21/29 veri setinde pozitif                   |


1-SE araligindaki esdeger konfigurasyon sayisi: **50**. En yuksek skorlu konfigurasyon yerine DEFAULT'a en yakin olan secildi (0.00897 yerine 0.00713), yani 0.00184 AUC'den vazgecilerek daha sade bir model alindi.


## Parametre duyarliligi (ilk 15)

| param                 |   sensitivity |   best_delta |   levels | significant   |
|:----------------------|--------------:|-------------:|---------:|:--------------|
| fw_min_frac           |       0.00664 |      0.00323 |        7 | True          |
| w_full                |       0.00549 |      9e-05   |        7 | False         |
| fw_sep_power          |       0.00541 |      0.00102 |        6 | False         |
| fw_scale_source       |       0.00408 |     -0.00408 |        2 | False         |
| fw_pool               |       0.00392 |     -0.00392 |        2 | False         |
| fw_sharpness_grid     |       0.00316 |      0.00043 |        7 | False         |
| fw_feat_sharp         |       0.00289 |     -0.00036 |        3 | False         |
| fw_pair_select        |       0.00271 |     -0.00271 |        2 | False         |
| fw_n_pairs            |       0.00247 |      0.00037 |        6 | False         |
| fw_alpha              |       0.0021  |      0.00096 |        6 | True          |
| w_stump               |       0.0018  |      0.00081 |        7 | False         |
| fw_default_pair_share |       0.00173 |      0.00021 |        6 | False         |
| full_sep_power        |       0.00167 |     -0.00051 |        4 | False         |
| fw_one_se             |       0.00166 |     -0.00166 |        2 | False         |
| stump_feat_power      |       0.00165 |      0.00026 |        6 | False         |


30 parametrenin **2** tanesi veri seti duzeyinde anlamli bir iyilesme uretti; kalan **28** parametre icin varsayilan korundu. Model bu eksenlerde duyarsizdir.


## Gelistirme veri setlerinde dagilim (orman grafigi verisi)

| dataset               |   delta |
|:----------------------|--------:|
| kr_vs_kp              | 0.03161 |
| internet_ads          | 0.03031 |
| german_bundled        | 0.02713 |
| australian            | 0.0226  |
| spambase              | 0.02201 |
| credit_approval       | 0.01926 |
| adult_bundled         | 0.01762 |
| breast_cancer_bundled | 0.01672 |
| aps_failure           | 0.01359 |
| christine             | 0.01198 |


Ortalama +0.00713; medyan +0.00278; 21 veri setinde pozitif, 8 veri setinde negatif. Yani iyilesme 'her veri setinde' degil, ORTALAMA olarak genellenebilirdir.


## Kazancin destek boyutuna gore degisimi

|   n |    auc |    ece |   log_loss |   pr_auc |
|----:|-------:|-------:|-----------:|---------:|
|   4 | 0.0001 | 0.0013 |    -0.0048 |   0.0023 |
|   6 | 0.005  | 0.0043 |    -0.0007 |   0.0048 |
|  10 | 0.0081 | 0.0129 |     0.0045 |   0.0057 |
|  20 | 0.0144 | 0.0157 |     0.0119 |   0.018  |

> **Onemli:** kazanc n ile buyur. n=4'te AUC farki ihmal edilebilir. Dolayisiyla 'optimizasyon ozellikle ultra-kucuk n rejimini iyilestirdi' DENEMEZ. Ayrica arama hedefi ROC-AUC idi: n=10/20'de ECE ve log-loss bir miktar KOTULESIYOR (PR-AUC iyilesiyor). Kalibrasyon ayri degerlendirilir (07_calibration.py).

