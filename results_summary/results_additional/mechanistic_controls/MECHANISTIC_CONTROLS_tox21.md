# Mekanistik kontroller — tox21

12 gorev, n = [2, 4, 6, 10, 20], 20 tekrar. Epizotlar ana deneyle ayni.


## Ortalama ROC-AUC

| model        |      2 |      4 |      6 |     10 |     20 |
|:-------------|-------:|-------:|-------:|-------:|-------:|
| AGVE-MV      | 0.5754 | 0.6089 | 0.6336 | 0.6525 | 0.6883 |
| RF-MV        | 0.577  | 0.6053 | 0.6292 | 0.6532 | 0.6863 |
| Classical-MV | 0.5737 | 0.6034 | 0.6288 | 0.6514 | 0.6847 |
| AGVE-Desc    | 0.5791 | 0.604  | 0.6228 | 0.6446 | 0.6813 |
| K+RF-Desc    | 0.5727 | 0.6057 | 0.6286 | 0.6495 | 0.6804 |
| ET-MV        | 0.5766 | 0.6036 | 0.629  | 0.65   | 0.6802 |
| K+LR-Desc    | 0.5649 | 0.5996 | 0.6238 | 0.6447 | 0.6794 |
| K+ET-Desc    | 0.578  | 0.6075 | 0.6298 | 0.6493 | 0.6784 |
| RF-Desc      | 0.5769 | 0.6003 | 0.6192 | 0.6442 | 0.6772 |
| LR-MV        | 0.5669 | 0.5992 | 0.6231 | 0.6441 | 0.6764 |
| ET-Desc      | 0.579  | 0.6028 | 0.6219 | 0.6457 | 0.674  |
| K+AGVE-Desc  | 0.5748 | 0.605  | 0.6248 | 0.6387 | 0.6666 |
| LR-Desc      | 0.5492 | 0.5847 | 0.604  | 0.6284 | 0.6619 |
| K+AGVE-MV    | 0.5645 | 0.5947 | 0.6166 | 0.631  | 0.6602 |
| K            | 0.5522 | 0.5823 | 0.606  | 0.6217 | 0.6534 |
| LR-ECFP      | 0.5548 | 0.5838 | 0.6061 | 0.6208 | 0.6521 |
| ET-ECFP      | 0.5519 | 0.5806 | 0.6051 | 0.6194 | 0.6514 |
| SVM-Tanimoto | 0.5509 | 0.5807 | 0.6047 | 0.6211 | 0.6513 |
| RF-ECFP      | 0.5521 | 0.5819 | 0.6038 | 0.6207 | 0.6512 |


## Gorev duzeyi AULC testleri

|                                                               |    delta |   tasks |   win |   loss |       p |       dz |       rb |   p_holm |
|:--------------------------------------------------------------|---------:|--------:|------:|-------:|--------:|---------:|---------:|---------:|
| ('A: ayni-bilgi cok-gorunum', 'AGVE-MV', 'Classical-MV')      |  0.00365 |      12 |     9 |      3 | 0.01221 |  1.04777 |  0.79487 |  0.02441 |
| ('A: ayni-bilgi cok-gorunum', 'AGVE-MV', 'RF-MV')             |  0.00218 |      12 |    10 |      2 | 0.01611 |  0.80393 |  0.76923 |  0.02441 |
| ('A: ayni-bilgi cok-gorunum', 'AGVE-MV', 'ET-MV')             |  0.00352 |      12 |    10 |      2 | 0.00244 |  1.17884 |  0.92308 |  0.01221 |
| ('A: ayni-bilgi cok-gorunum', 'AGVE-MV', 'LR-MV')             |  0.00951 |      12 |    11 |      1 | 0.00098 |  1.716   |  0.97436 |  0.00586 |
| ('B: topluluk kazanci', 'K+AGVE-Desc', 'K')                   |  0.01977 |      12 |    12 |      0 | 0.00049 |  1.40275 |  1       |  0.00488 |
| ('B: topluluk kazanci', 'K+RF-Desc', 'K')                     |  0.0238  |      12 |    12 |      0 | 0.00049 |  1.36376 |  1       |  0.00488 |
| ('B: topluluk kazanci', 'K+ET-Desc', 'K')                     |  0.02531 |      12 |    12 |      0 | 0.00049 |  1.40409 |  1       |  0.00488 |
| ('B: topluluk kazanci', 'K+LR-Desc', 'K')                     |  0.0183  |      12 |     9 |      3 | 0.00684 |  0.89225 |  0.84615 |  0.02051 |
| ('B: topluluk kazanci', 'K+AGVE-MV', 'K')                     |  0.01088 |      12 |    12 |      0 | 0.00049 |  1.73861 |  1       |  0.00488 |
| ('B: KRITIK — AGVE mi temsil mi', 'K+AGVE-Desc', 'K+RF-Desc') | -0.00404 |      12 |     2 |     10 | 0.00342 | -1.0032  | -0.89744 |  0.01367 |


## KARAR KURALLARI

**A — ayni-bilgi cok-gorunum.** `AGVE-MV − Classical-MV` kucukse, cok-gorunum kazanci uc temsili birlikte kullanmaya aittir, AGVE mimarisine degil. O durumda makalenin katki cumlesi *'dondurulmus, yorumlanabilir bir modelde cok-gorunum butunlestirme'* olarak kalir ama 'AGVE daha iyi ogreniyor' denemez.

**B — temsil-eslesik tamamlayicilik.** `K+AGVE-Desc` ile `K+RF-Desc` yakinsa, H3 gecerlidir ancak mekanizma **temsil** kaynaklidir; AGVE'ye atfedilemez. a8 bunu hata korelasyonu uzerinden gostermisti, bu test dogrudan topluluk kazanci uzerinden sorar.

**C — tum-Voronoi-kapali.** Fark sifira yakinsa, Voronoi geometrisi performansin kaynagi degildir ve makale cok-gorunum/yorumlanabilirlik uzerine konumlandirilmalidir.

