# Uzman (bilesen) ablasyonu — tox21

Dondurulmus karisim: w_FW=0.575, w_tamVor=0.125, w_stump=0.3. Uzman konfigurasyonlari DEGISTIRILMEDI; yalnizca karisim agirliklari. Gorunum: tanimlayici (desc).


## Ortalama ROC-AUC

| model         |      2 |      3 |      4 |      5 |      6 |      7 |      8 |      9 |     10 |     15 |     20 |     25 |     30 |
|:--------------|-------:|-------:|-------:|-------:|-------:|-------:|-------:|-------:|-------:|-------:|-------:|-------:|-------:|
| tamVor+stump  | 0.5497 | 0.5776 | 0.5887 | 0.6081 | 0.6227 | 0.6062 | 0.6308 | 0.6182 | 0.6415 | 0.667  | 0.6765 | 0.6921 | 0.6926 |
| yalniz-stump  | 0.5492 | 0.5752 | 0.5868 | 0.6067 | 0.6194 | 0.6047 | 0.6294 | 0.6159 | 0.6394 | 0.6678 | 0.6725 | 0.6904 | 0.6911 |
| AGVE-tam      | 0.5497 | 0.5756 | 0.5852 | 0.6038 | 0.6153 | 0.6039 | 0.6256 | 0.6151 | 0.6358 | 0.6559 | 0.6696 | 0.6832 | 0.6845 |
| FW+stump      | 0.547  | 0.5729 | 0.583  | 0.6021 | 0.6118 | 0.6021 | 0.6233 | 0.613  | 0.6332 | 0.6537 | 0.6664 | 0.6804 | 0.6821 |
| yalniz-tamVor | 0.5414 | 0.5748 | 0.5836 | 0.5974 | 0.6139 | 0.598  | 0.6206 | 0.6111 | 0.6335 | 0.6445 | 0.6643 | 0.6718 | 0.675  |
| FW+tamVor     | 0.5496 | 0.5744 | 0.5827 | 0.5996 | 0.6101 | 0.5995 | 0.6202 | 0.611  | 0.6292 | 0.6426 | 0.661  | 0.6701 | 0.6713 |
| yalniz-FW     | 0.5454 | 0.5694 | 0.5785 | 0.5955 | 0.6035 | 0.5954 | 0.6149 | 0.6061 | 0.6227 | 0.6345 | 0.6533 | 0.6612 | 0.6633 |


## Tam karisim eksi varyant (gorev duzeyi AULC)

|                               |    delta |   tasks |   win |   loss |    p |       dz |   p_holm |
|:------------------------------|---------:|--------:|------:|-------:|-----:|---------:|---------:|
| ('AGVE-tam', 'yalniz-FW')     |  0.00874 |       3 |     3 |      0 | 0.25 |  2.57899 |        1 |
| ('AGVE-tam', 'yalniz-tamVor') |  0.00383 |       3 |     3 |      0 | 0.25 |  1.1626  |        1 |
| ('AGVE-tam', 'yalniz-stump')  | -0.00189 |       3 |     1 |      2 | 0.75 | -0.52837 |        1 |
| ('AGVE-tam', 'FW+tamVor')     |  0.00379 |       3 |     3 |      0 | 0.25 |  1.54742 |        1 |
| ('AGVE-tam', 'FW+stump')      |  0.00236 |       3 |     3 |      0 | 0.25 |  9.48749 |        1 |
| ('AGVE-tam', 'tamVor+stump')  | -0.00383 |       3 |     0 |      3 | 0.25 | -2.06428 |        1 |


## Nasil okunmali

- `yalniz-stump` tam karisima yakinsa, performansin cogu basit esik kurallarindan geliyordur ve soft-Voronoi anlatisi zayiflar. Bu, makalenin en savunmasiz noktasidir; hakem sormadan once olculmelidir.
- `FW+tamVor` (stump cikarilmis) tam karisima yakinsa, stump yalnizca duzenlilestirici rol oynuyordur.
- Pozitif ve buyuk bir `delta`, o bilesenin gercekten gerekli oldugunu gosterir.

