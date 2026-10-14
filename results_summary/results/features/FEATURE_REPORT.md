# Temsil (ozellik) karakterizasyonu

`rel_contrast` = ikili uzakliklarin standart sapmasi / ortalamasi. Dusuk deger uzaklik yogunlasmasini (distance concentration) gosterir: tum noktalar birbirine 'esit uzak' goruntusu verir ve Oklid tabanli yontemler coker. MACCS/ECFP icin Tanimoto kullanilmasinin nedeni budur.


## Temsil profili

|                            | metric   |   n_features |   const_frac |   sparsity |   dist_mean |   dist_sd |   dist_p05 |   dist_p95 |   rel_contrast |   nn_dist_mean |   intrinsic_dim_pca95 |   nn_label_agreement |
|:---------------------------|:---------|-------------:|-------------:|-----------:|------------:|----------:|-----------:|-----------:|---------------:|---------------:|----------------------:|---------------------:|
| ('sider', 'desc')          | euclid   |           20 |       0      |     0.1628 |      4.3484 |    4.5998 |     1.3854 |    13.4091 |         1.0578 |         0.7786 |                     6 |               0.675  |
| ('sider', 'ecfp')          | tanimoto |         2048 |       0.0029 |     0.9773 |      0.9142 |    0.0525 |     0.8387 |     1      |         0.0574 |         0.5698 |                   418 |               0.7067 |
| ('sider', 'maccs')         | tanimoto |          166 |       0.0181 |     0.7192 |      0.6959 |    0.151  |     0.4507 |     0.963  |         0.217  |         0.2646 |                    91 |               0.6989 |
| ('sider', 'label_profile') | euclid   |           21 |       0      |     0.4349 |      6.2576 |    1.7065 |     3.6162 |     9.1302 |         0.2727 |         1.7361 |                    19 |               0.8    |
| ('tox21', 'desc')          | euclid   |           20 |       0      |     0.2452 |      5.4195 |    3.2704 |     2.2965 |    11.043  |         0.6035 |         1.5405 |                     9 |               0.8785 |
| ('tox21', 'ecfp')          | tanimoto |         2048 |       0      |     0.9854 |      0.9145 |    0.0554 |     0.8197 |     1      |         0.0606 |         0.6078 |                   425 |               0.8885 |
| ('tox21', 'maccs')         | tanimoto |          166 |       0.0181 |     0.8028 |      0.7778 |    0.1307 |     0.54   |     0.9643 |         0.168  |         0.2952 |                    85 |               0.8776 |
| ('tox21', 'label_profile') | euclid   |            9 |       0      |     0.7767 |      3.6012 |    2.2497 |     0      |     7.2638 |         0.6247 |         0.4758 |                     8 |               0.9152 |


## Temsiller arasi uzaklik sirasi korelasyonu (dusuk = tamamlayici geometri)

|                                     |   dist_rank_corr |
|:------------------------------------|-----------------:|
| ('sider', 'desc', 'ecfp')           |           0.3801 |
| ('sider', 'desc', 'maccs')          |           0.0965 |
| ('sider', 'desc', 'label_profile')  |           0.0378 |
| ('sider', 'ecfp', 'maccs')          |           0.6067 |
| ('sider', 'ecfp', 'label_profile')  |           0.1197 |
| ('sider', 'maccs', 'label_profile') |           0.1434 |
| ('tox21', 'desc', 'ecfp')           |           0.3428 |
| ('tox21', 'desc', 'maccs')          |           0.1271 |
| ('tox21', 'desc', 'label_profile')  |           0.0977 |
| ('tox21', 'ecfp', 'maccs')          |           0.5924 |
| ('tox21', 'ecfp', 'label_profile')  |          -0.0738 |
| ('tox21', 'maccs', 'label_profile') |          -0.1114 |
