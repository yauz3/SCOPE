# Deney matrisi — ana metin / Supporting Information

| # | Deney | Betik | Amac | Konum |
|---|---|---|---|---|
| E1 | n = 2..30 ogrenme egrisi | `02_learning_curve.py` | Ultra-kucuk veri verimliligi | **Ana** (Fig 3) |
| E2 | AULC(2-10) ve AULC(2-30) | `05_statistics.py` | Tek ozet istatistik, H1 | **Ana** (Tablo 2) |
| E3 | FS-GCvTR protokolu tekrari | `03_published_protocols.py` | Literatur karsilastirmasi | **Ana** (Fig 7) |
| E4 | Meta-Mol protokolu tekrari | `03_published_protocols.py` | Literatur karsilastirmasi | **Ana** (Fig 7) |
| E5 | Tanimoto yenilik x n | `06_novelty.py` | Kimyasal ekstrapolasyon, H2 | **Ana** (Fig 4) |
| E6 | Bemis-Murcko iskele yeniligi | `06_novelty.py` | Iskele ekstrapolasyonu | **Ana** (Fig 4) |
| E7 | Gorunum (view) ablasyonu | `02_learning_curve.py` (AGVE-DE/DM/EM) | Multi-view mekanizmasi | **Ana** |
| E8 | Klasik vs +AGVE istifleme | `04_stacking.py` | Tamamlayicilik, H3 | **Ana** (Fig 5) |
| E9 | Ensemble cesitliligi | `04_stacking.py` | Farkli hata yapisi | Ana/SI |
| E10 | Optimizasyon yoerungesi | `10_optimization_report.py` | Gelistirme titizligi | **Ana** (Fig 2) |
| E11 | Parametre duyarliligi | `10_optimization_report.py` | Saglamlik | SI |
| E12 | Kilitli kimyasal-olmayan dogrulama | `10_optimization_report.py` (LODO) | Ayarlamanin genellemesi | SI/Ana |
| E13 | Aciklama sadakati | `08_interpretability.py` | Kesin aciklama | **Ana** (Fig 6) |
| E14 | Aciklama kararliligi | `08_interpretability.py` | Guvenilirlik | SI |
| E15 | Kalibrasyon (+ oncelik duzeltmesi) | `07_calibration.py` | Olasilik kalitesi | Ana/SI |
| E16 | Transfer / etiket profili | `02_learning_curve.py` (AGVE-LP, AGVE-TL) | Yardimci etiket sonucu | SI |
| E17 | Calisma suresi | `12_collect_results.py` (Tablo 7) | Uygulanabilirlik | SI |
| E18 | Hata analizi | `05_statistics.py` + `06_novelty.py` gorev duzeyi | Uygulama alani | **Ana** |
| E19 | Hic bakilmamis harici benchmark (ToxCast, 10 test gorevi) | `run_locked_external.sh` | Dis dogrulama | **Ana** — EN SON calistirilir, tek sefer |

## Figurler
1. `fig1_learning_curve.png` — E1/E2
2. `fig2_optimization.png` — E10/E11/E12
3. `fig3_novelty_heatmap.png` — E5/E6
4. `fig4_complementarity.png` — E8/E9
5. `fig5_calibration.png` — E15
6. `fig6_interpretability.png` + `fig6b_novel_ligand_explanations.png` — E13/E14
7. `fig7_published_protocols.png` — E3/E4
8. `fig8_feature_space.png` — E10 (temsil geometrisi)
