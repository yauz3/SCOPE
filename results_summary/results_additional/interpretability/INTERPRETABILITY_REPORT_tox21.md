# Yorumlanabilirlik — tox21 (n=10, 40 tekrar, 100 sorgu/epizot)

**Kesinlik:** ortalama rekonstruksiyon hatasi = 3.87e-17, maksimum = 3.33e-16 (makine hassasiyeti beklenir)

**Toplamsal olmayan pay (chi):** ortalama 0.098

**Silme sadakati:** Spearman rho = 0.678 (medyan 0.729); AOPC/rastgele = 2.75; rastgeleden iyi oldugu sorgu orani 0.84

**Aciklama kararliligi:** farkli destek orneklemeleri arasinda ortalama siralama korelasyonu = 0.167 (2502 molekul)


## Gorev basina

|   task |   recon_error |    rho |   ratio |   chi_share |
|-------:|--------------:|-------:|--------:|------------:|
|      9 |             0 | 0.6448 |  2.5849 |      0.0904 |
|     10 |             0 | 0.7051 |  2.8731 |      0.0993 |
|     11 |             0 | 0.6837 |  2.7866 |      0.1041 |


## Yenilik bandina gore sadakat

| band        |   rho |   ratio |
|:------------|------:|--------:|
| (0.0, 0.3]  | 0.68  |   2.74  |
| (0.3, 0.5]  | 0.635 |   2.985 |
| (0.5, 0.7]  | 0.589 |   2.339 |
| (0.7, 1.01] | 0.599 |   2.212 |


## Yeni ligand vaka calismalari: 5 molekul (S_max < 0.3, dogru tahmin edilen aktif) -> novel_ligand_cases_tox21.csv
