# Mekanistik kontroller — sider

27 gorev, n = [2, 4, 6, 10, 20], 20 tekrar. Epizotlar ana deneyle ayni.


## Ortalama ROC-AUC

| model        |      2 |      4 |      6 |     10 |     20 |
|:-------------|-------:|-------:|-------:|-------:|-------:|
| RF-MV        | 0.5257 | 0.529  | 0.5372 | 0.5548 | 0.5653 |
| Classical-MV | 0.5243 | 0.5283 | 0.5365 | 0.5549 | 0.5643 |
| ET-MV        | 0.5261 | 0.5286 | 0.5371 | 0.5537 | 0.5634 |
| AGVE-MV      | 0.5249 | 0.526  | 0.5358 | 0.552  | 0.5631 |
| K+RF-Desc    | 0.5218 | 0.5269 | 0.5351 | 0.5515 | 0.562  |
| K+ET-Desc    | 0.522  | 0.5267 | 0.5348 | 0.5508 | 0.5611 |
| K+AGVE-Desc  | 0.5216 | 0.5264 | 0.5349 | 0.5502 | 0.5607 |
| K+AGVE-MV    | 0.5226 | 0.5265 | 0.5342 | 0.5495 | 0.5605 |
| LR-MV        | 0.522  | 0.5268 | 0.534  | 0.5522 | 0.5597 |
| RF-ECFP      | 0.5187 | 0.5244 | 0.5317 | 0.5469 | 0.559  |
| K            | 0.5194 | 0.5248 | 0.532  | 0.5471 | 0.5589 |
| LR-ECFP      | 0.5207 | 0.524  | 0.5317 | 0.5471 | 0.5586 |
| K+LR-Desc    | 0.5155 | 0.5237 | 0.5305 | 0.5489 | 0.5583 |
| ET-ECFP      | 0.5192 | 0.5251 | 0.5317 | 0.5462 | 0.5577 |
| AGVE-Desc    | 0.5192 | 0.5234 | 0.53   | 0.5439 | 0.5515 |
| SVM-Tanimoto | 0.5171 | 0.5203 | 0.5275 | 0.5403 | 0.5513 |
| RF-Desc      | 0.5193 | 0.5237 | 0.5286 | 0.5429 | 0.5506 |
| ET-Desc      | 0.5199 | 0.5232 | 0.5298 | 0.5431 | 0.5493 |
| LR-Desc      | 0.5094 | 0.517  | 0.5219 | 0.5376 | 0.5399 |


## Gorev duzeyi AULC testleri

|                                                               |    delta |   tasks |   win |   loss |       p |       dz |       rb |   p_holm |
|:--------------------------------------------------------------|---------:|--------:|------:|-------:|--------:|---------:|---------:|---------:|
| ('A: ayni-bilgi cok-gorunum', 'AGVE-MV', 'Classical-MV')      | -0.00151 |      27 |    10 |     17 | 0.08593 | -0.33967 | -0.38095 |  0.2578  |
| ('A: ayni-bilgi cok-gorunum', 'AGVE-MV', 'RF-MV')             | -0.0021  |      27 |    10 |     17 | 0.02294 | -0.49799 | -0.49735 |  0.13764 |
| ('A: ayni-bilgi cok-gorunum', 'AGVE-MV', 'ET-MV')             | -0.00176 |      27 |     9 |     18 | 0.03399 | -0.4191  | -0.46561 |  0.13764 |
| ('A: ayni-bilgi cok-gorunum', 'AGVE-MV', 'LR-MV')             |  0.00077 |      27 |    18 |      9 | 0.27924 |  0.16417 |  0.24339 |  0.55848 |
| ('B: topluluk kazanci', 'K+AGVE-Desc', 'K')                   |  0.00254 |      27 |    19 |      8 | 0.00038 |  0.87256 |  0.74074 |  0.00305 |
| ('B: topluluk kazanci', 'K+RF-Desc', 'K')                     |  0.00309 |      27 |    21 |      6 | 0.00016 |  0.8341  |  0.77778 |  0.00146 |
| ('B: topluluk kazanci', 'K+ET-Desc', 'K')                     |  0.00279 |      27 |    20 |      7 | 0.00297 |  0.61891 |  0.63492 |  0.02077 |
| ('B: topluluk kazanci', 'K+LR-Desc', 'K')                     | -0.00087 |      27 |    11 |     16 | 0.44104 | -0.17889 | -0.1746  |  0.55848 |
| ('B: topluluk kazanci', 'K+AGVE-MV', 'K')                     |  0.00226 |      27 |    23 |      4 | 1e-05   |  0.99682 |  0.89418 |  6e-05   |
| ('B: KRITIK — AGVE mi temsil mi', 'K+AGVE-Desc', 'K+RF-Desc') | -0.00055 |      27 |     8 |     19 | 0.02454 | -0.44876 | -0.49206 |  0.13764 |


## KARAR KURALLARI

**A — ayni-bilgi cok-gorunum.** `AGVE-MV − Classical-MV` kucukse, cok-gorunum kazanci uc temsili birlikte kullanmaya aittir, AGVE mimarisine degil. O durumda makalenin katki cumlesi *'dondurulmus, yorumlanabilir bir modelde cok-gorunum butunlestirme'* olarak kalir ama 'AGVE daha iyi ogreniyor' denemez.

**B — temsil-eslesik tamamlayicilik.** `K+AGVE-Desc` ile `K+RF-Desc` yakinsa, H3 gecerlidir ancak mekanizma **temsil** kaynaklidir; AGVE'ye atfedilemez. a8 bunu hata korelasyonu uzerinden gostermisti, bu test dogrudan topluluk kazanci uzerinden sorar.

**C — tum-Voronoi-kapali.** Fark sifira yakinsa, Voronoi geometrisi performansin kaynagi degildir ve makale cok-gorunum/yorumlanabilirlik uzerine konumlandirilmalidir.

