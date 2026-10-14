# Uzman (bilesen) ablasyonu — sider

Dondurulmus karisim: w_FW=0.575, w_tamVor=0.125, w_stump=0.3. Uzman konfigurasyonlari DEGISTIRILMEDI; yalnizca karisim agirliklari. Gorunum: tanimlayici (desc).


## Ortalama ROC-AUC

| model         |      2 |      3 |      4 |      5 |      6 |      7 |      8 |      9 |     10 |     15 |     20 |     25 |     30 |
|:--------------|-------:|-------:|-------:|-------:|-------:|-------:|-------:|-------:|-------:|-------:|-------:|-------:|-------:|
| FW+tamVor     | 0.5187 | 0.5267 | 0.5296 | 0.5312 | 0.5387 | 0.5417 | 0.5427 | 0.5397 | 0.5469 | 0.5539 | 0.5527 | 0.5631 | 0.573  |
| yalniz-FW     | 0.5199 | 0.5277 | 0.5301 | 0.5311 | 0.5404 | 0.5418 | 0.5435 | 0.5405 | 0.5467 | 0.5525 | 0.5519 | 0.5628 | 0.5726 |
| AGVE-tam      | 0.5186 | 0.5266 | 0.529  | 0.5317 | 0.5394 | 0.5416 | 0.5431 | 0.5397 | 0.5467 | 0.5546 | 0.5531 | 0.5633 | 0.5717 |
| FW+stump      | 0.5196 | 0.5274 | 0.5293 | 0.5319 | 0.5407 | 0.5416 | 0.5437 | 0.5405 | 0.5465 | 0.5539 | 0.5524 | 0.5631 | 0.5709 |
| tamVor+stump  | 0.5154 | 0.5232 | 0.5254 | 0.5303 | 0.5351 | 0.5384 | 0.5399 | 0.5362 | 0.5439 | 0.5534 | 0.5509 | 0.5593 | 0.5666 |
| yalniz-tamVor | 0.5101 | 0.5196 | 0.5215 | 0.5256 | 0.5285 | 0.5342 | 0.5339 | 0.5313 | 0.5403 | 0.5494 | 0.5474 | 0.5558 | 0.566  |
| yalniz-stump  | 0.5182 | 0.5246 | 0.5258 | 0.5302 | 0.5373 | 0.5375 | 0.5406 | 0.5375 | 0.5424 | 0.5514 | 0.5477 | 0.557  | 0.5613 |


## Tam karisim eksi varyant (gorev duzeyi AULC)

|                               |    delta |   tasks |   win |   loss |       p |       dz |   p_holm |
|:------------------------------|---------:|--------:|------:|-------:|--------:|---------:|---------:|
| ('AGVE-tam', 'yalniz-FW')     | -0.00058 |       6 |     2 |      4 | 0.4375  | -0.43724 |  0.875   |
| ('AGVE-tam', 'yalniz-tamVor') |  0.00801 |       6 |     6 |      0 | 0.03125 |  1.01769 |  0.1875  |
| ('AGVE-tam', 'yalniz-stump')  |  0.0025  |       6 |     5 |      1 | 0.09375 |  0.92278 |  0.375   |
| ('AGVE-tam', 'FW+tamVor')     |  9e-05   |       6 |     2 |      4 | 1       |  0.06874 |  1       |
| ('AGVE-tam', 'FW+stump')      | -0.00057 |       6 |     2 |      4 | 0.21875 | -0.61438 |  0.65625 |
| ('AGVE-tam', 'tamVor+stump')  |  0.00321 |       6 |     5 |      1 | 0.0625  |  1.50427 |  0.3125  |


## Nasil okunmali

- `yalniz-stump` tam karisima yakinsa, performansin cogu basit esik kurallarindan geliyordur ve soft-Voronoi anlatisi zayiflar. Bu, makalenin en savunmasiz noktasidir; hakem sormadan once olculmelidir.
- `FW+tamVor` (stump cikarilmis) tam karisima yakinsa, stump yalnizca duzenlilestirici rol oynuyordur.
- Pozitif ve buyuk bir `delta`, o bilesenin gercekten gerekli oldugunu gosterir.

