# Tamamlayicilik hangi bilesenden geliyor? — tox21

Klasik taban: ['RF-ECFP', 'ET-ECFP', 'LR-ECFP', 'SVM-Tanimoto']. Gorunum: tanimlayici (desc). Uzman konfigurasyonlari dondurulmus; yalnizca karisim agirliklari degisiyor.


## 1. Hata korelasyonu (DUSUK = daha tamamlayici)

| variant       |   ET-ECFP |   LR-ECFP |   RF-ECFP |   SVM-Tanimoto |   ORTALAMA |
|:--------------|----------:|----------:|----------:|---------------:|-----------:|
| yalniz-stump  |    0.1761 |    0.2108 |    0.1579 |         0.2175 |     0.1906 |
| tamVor+stump  |    0.1967 |    0.2323 |    0.1788 |         0.2291 |     0.2092 |
| yalniz-FW     |    0.2068 |    0.2382 |    0.197  |         0.2097 |     0.2129 |
| AGVE-tam      |    0.2085 |    0.2427 |    0.194  |         0.2255 |     0.2177 |
| yalniz-tamVor |    0.2164 |    0.2503 |    0.2031 |         0.2234 |     0.2233 |


## 2. Klasik oylamaya eklemenin kazanci (gorev duzeyi)

| varyant       |   delta |   tasks |   win |   loss |    p |      dz |   p_holm |
|:--------------|--------:|--------:|------:|-------:|-----:|--------:|---------:|
| tamVor+stump  | 0.02354 |       3 |     3 |      0 | 0.25 | 3.02218 |        1 |
| yalniz-stump  | 0.02301 |       3 |     3 |      0 | 0.25 | 2.77748 |        1 |
| yalniz-tamVor | 0.02221 |       3 |     3 |      0 | 0.25 | 4.03862 |        1 |
| AGVE-tam      | 0.01994 |       3 |     3 |      0 | 0.25 | 2.88367 |        1 |
| yalniz-FW     | 0.01642 |       3 |     3 |      0 | 0.25 | 2.75119 |        1 |


## 3. Ortalama ROC-AUC

| model                |      4 |      6 |     10 |     20 |
|:---------------------|-------:|-------:|-------:|-------:|
| yalniz-stump         | 0.5814 | 0.6023 | 0.6378 | 0.6697 |
| tamVor+stump         | 0.5847 | 0.6039 | 0.639  | 0.669  |
| AGVE-tam             | 0.5817 | 0.5959 | 0.6331 | 0.6562 |
| yalniz-tamVor        | 0.5815 | 0.5958 | 0.6279 | 0.6462 |
| Oylama+yalniz-stump  | 0.5807 | 0.5937 | 0.6194 | 0.6403 |
| Oylama+tamVor+stump  | 0.5825 | 0.5946 | 0.6192 | 0.6392 |
| Oylama+yalniz-tamVor | 0.5832 | 0.5938 | 0.6166 | 0.6356 |
| Oylama+AGVE-tam      | 0.581  | 0.5909 | 0.6145 | 0.6342 |
| yalniz-FW            | 0.5749 | 0.5841 | 0.6202 | 0.6307 |
| Oylama+yalniz-FW     | 0.5787 | 0.5873 | 0.6102 | 0.63   |
| Oylama-klasik        | 0.5613 | 0.5707 | 0.592  | 0.6185 |


## Nasil okunmali — KARAR KURALI

- `yalniz-stump` hem **dusuk hata korelasyonu** hem **tam karisima yakin oylama kazanci** veriyorsa: tamamlayicilik Voronoi makinesinden GELMIYOR. H3 bir AGVE sonucu degil, bir yumusak-karar-kutugu sonucudur ve makalenin ana iddiasi buna gore yeniden yazilmalidir.
- `yalniz-FW` veya `yalniz-tamVor` belirgin sekilde daha dusuk hata korelasyonu ya da daha buyuk oylama kazanci veriyorsa: tamamlayicilik Voronoi geometrisinden gelir. a5'teki ham AUC kaybi o zaman ikincil bir kalibrasyon/agirlik sorunudur ve mimari tam da onemli oldugu yerde aklanir.
- Her iki varyant da benzerse: bilesenler ayni bilgiyi tasiyor; en sade olani (stump) tercih edilmeli ve makale sadelik uzerinden yazilmalidir.

