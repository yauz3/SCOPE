# Yorumlanabilirlik — tox21 (n=10, 10 tekrar, 25 sorgu/epizot)

**Kesinlik:** ortalama rekonstruksiyon hatasi = 3.55e-17, maksimum = 2.22e-16 (makine hassasiyeti beklenir)

**Toplamsal olmayan pay (chi):** ortalama 0.095

**Silme sadakati:** Spearman rho = 0.678 (medyan 0.721); AOPC/rastgele = 2.63; rastgeleden iyi oldugu sorgu orani 0.83

**Aciklama kararliligi:** farkli destek orneklemeleri arasinda ortalama siralama korelasyonu = 0.179 (11 molekul)


## Gorev basina

|   task |   recon_error |    rho |   ratio |   chi_share |
|-------:|--------------:|-------:|--------:|------------:|
|      9 |             0 | 0.5891 |  2.3756 |      0.0852 |
|     10 |             0 | 0.7106 |  2.6305 |      0.1002 |
|     11 |             0 | 0.7331 |  2.8815 |      0.0987 |


## Yenilik bandina gore sadakat

| band       |   rho |   ratio |
|:-----------|------:|--------:|
| (0.0, 0.3] | 0.681 |   2.652 |
| (0.3, 0.5] | 0.628 |   2.229 |
| (0.5, 0.7] | 0.501 |   1.448 |


## Yeni ligand vaka calismalari: 5 molekul (S_max < 0.3, dogru tahmin edilen aktif) -> novel_ligand_cases_tox21.csv
