# Tamamlayicilik hangi bilesenden geliyor? — sider

Klasik taban: ['RF-ECFP', 'ET-ECFP', 'LR-ECFP', 'SVM-Tanimoto']. Gorunum: tanimlayici (desc). Uzman konfigurasyonlari dondurulmus; yalnizca karisim agirliklari degisiyor.


## 1. Hata korelasyonu (DUSUK = daha tamamlayici)

| variant       |   ET-ECFP |   LR-ECFP |   RF-ECFP |   SVM-Tanimoto |   ORTALAMA |
|:--------------|----------:|----------:|----------:|---------------:|-----------:|
| yalniz-stump  |    0.1875 |    0.2433 |    0.164  |         0.2661 |     0.2152 |
| yalniz-FW     |    0.211  |    0.2609 |    0.1928 |         0.2399 |     0.2262 |
| yalniz-tamVor |    0.2035 |    0.2576 |    0.1862 |         0.2575 |     0.2262 |
| tamVor+stump  |    0.2059 |    0.265  |    0.1828 |         0.2806 |     0.2336 |
| AGVE-tam      |    0.2136 |    0.2701 |    0.1916 |         0.271  |     0.2366 |


## 2. Klasik oylamaya eklemenin kazanci (gorev duzeyi)

| varyant       |    delta |   tasks |   win |   loss |       p |       dz |   p_holm |
|:--------------|---------:|--------:|------:|-------:|--------:|---------:|---------:|
| yalniz-FW     |  0.00216 |       6 |     5 |      1 | 0.0625  |  1.38708 |   0.3125 |
| AGVE-tam      |  0.00186 |       6 |     5 |      1 | 0.09375 |  1.07255 |   0.3125 |
| yalniz-stump  |  0.00154 |       6 |     5 |      1 | 0.0625  |  0.96243 |   0.3125 |
| tamVor+stump  |  0.00118 |       6 |     4 |      2 | 0.3125  |  0.5659  |   0.625  |
| yalniz-tamVor | -0.00037 |       6 |     3 |      3 | 1       | -0.09118 |   1      |


## 3. Ortalama ROC-AUC

| model                |      4 |      6 |     10 |     20 |
|:---------------------|-------:|-------:|-------:|-------:|
| Oylama+yalniz-FW     | 0.5337 | 0.5415 | 0.5481 | 0.573  |
| Oylama+AGVE-tam      | 0.5335 | 0.5412 | 0.5476 | 0.5729 |
| Oylama+yalniz-stump  | 0.5333 | 0.5413 | 0.5468 | 0.5726 |
| Oylama+tamVor+stump  | 0.533  | 0.5404 | 0.5468 | 0.5725 |
| Oylama-klasik        | 0.5309 | 0.5392 | 0.5462 | 0.5718 |
| Oylama+yalniz-tamVor | 0.5314 | 0.5375 | 0.5461 | 0.5717 |
| AGVE-tam             | 0.5311 | 0.5333 | 0.5367 | 0.5557 |
| tamVor+stump         | 0.529  | 0.5306 | 0.5339 | 0.5542 |
| yalniz-FW            | 0.5304 | 0.5336 | 0.5377 | 0.5533 |
| yalniz-stump         | 0.5306 | 0.5335 | 0.534  | 0.5522 |
| yalniz-tamVor        | 0.5231 | 0.5246 | 0.5305 | 0.5498 |


## Nasil okunmali — KARAR KURALI

- `yalniz-stump` hem **dusuk hata korelasyonu** hem **tam karisima yakin oylama kazanci** veriyorsa: tamamlayicilik Voronoi makinesinden GELMIYOR. H3 bir AGVE sonucu degil, bir yumusak-karar-kutugu sonucudur ve makalenin ana iddiasi buna gore yeniden yazilmalidir.
- `yalniz-FW` veya `yalniz-tamVor` belirgin sekilde daha dusuk hata korelasyonu ya da daha buyuk oylama kazanci veriyorsa: tamamlayicilik Voronoi geometrisinden gelir. a5'teki ham AUC kaybi o zaman ikincil bir kalibrasyon/agirlik sorunudur ve mimari tam da onemli oldugu yerde aklanir.
- Her iki varyant da benzerse: bilesenler ayni bilgiyi tasiyor; en sade olani (stump) tercih edilmeli ve makale sadelik uzerinden yazilmalidir.

