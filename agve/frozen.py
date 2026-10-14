"""
AGVE-v5.5 (FROZEN) — iki asamali parametre aramasiyla secilen ve DONDURULAN global konfigurasyon.

Koken (configs/frozen_config.json, konfigurasyon kimligi stage_b:B0011):
  * 29 acik, kimyasal OLMAYAN kesif veri seti; n = 4, 6, 10, 20; 2-3 tekrar.
  * Asama A (OFAT): 30 parametre x tum seviyeler = 121 konfigurasyon, hepsi DEFAULT ile ayni
    hucrede (ayni destek, ayni sorgu, ayni tohum) eslestirildi.
  * Asama B: kisa listeden 200 rastgele kombinasyon (parametreler arasi etkilesim).
  * Secim: en iyinin veri seti duzeyinde 1-SE araligindaki 50 konfigurasyon esdeger sayildi;
    icinden DEFAULT'a en yakin olani (8 parametre farki) secildi.
        en iyi  B0136  delta AUC = +0.00897
        secilen B0011  delta AUC = +0.00713   %95 GA [+0.0028, +0.0116]  21/29 veri seti  p = 0.0048
  * LODO: 29 katin 29'unda da ayni konfigurasyon secildi; disarida birakilan veri setinde
    ortalama kazanc +0.00713.
  * Tox21/SIDER veya herhangi bir kimyasal veri bu secimde KULLANILMADI.

DEFAULT (v5.3.1) -> FROZEN (v5.5) farklari (8 parametre):
    weights            0.750/0.125/0.125 -> 0.575/0.125/0.300   (stump uzmaninin payi artti)
    fw_sep_power       1.0   -> 0.0        (ozellik-ayrim agirligi kapali, daha duzenlenmis)
    fw_alpha          -1.0   -> -3.0       (kucuk alt-kumelere cok daha fazla agirlik)
    fw_min_frac        0.50  -> 0.15       (alt-kume ensemble'i cok daha derine iniyor)
    fw_fs_tau          0.05  -> 0.10
    full_sharpness   [1,2,4,8] -> [.5,1,2,4]
    full_min_frac      0.50  -> 0.40
    stump_feat_power   2.0   -> 1.0

DURUST UYARILAR (makalede yazilmali):
  1. Kazanc n ile buyuyor: n=4 icin +0.0001, n=6 +0.0050, n=10 +0.0081, n=20 +0.0144.
     Yani "optimizasyon ozellikle n=2-4 rejimini iyilestirdi" DENEMEZ.
  2. Arama hedefi ROC-AUC idi. Kalibrasyon ayrica degerlendirilmelidir: n=10/20'de ECE
     +0.013/+0.016 ve log-loss +0.005/+0.012 kotulesiyor (PR-AUC ise her n'de iyilesiyor).
"""
FROZEN_FW = dict(
    sharpness_grid=(2.0, 8.0, 32.0, 128.0, 512.0), sep_power=0.0, alpha=-3.0, min_frac=0.15,
    max_subsets_per_size=10, n_pairs=20, n_pair_candidates=60, default_pair_share="by_d",
    share_grid=(0.0, 0.15, 0.3, 0.5, 0.7, 0.9), fs_tau=0.1, feat_sharp="soft", pool="arith",
    ood_scale=1e9, loo_min_n=4, pair_select="random", scale_source="subset", one_se=True,
    T_grid=(1.0, 0.8, 0.65, 0.5, 0.4, 0.3),
)
FROZEN_FULL = dict(sharpness_grid=(0.5, 1.0, 2.0, 4.0), sep_power=0.0, alpha=-1.0, min_frac=0.4,
                   max_subsets_per_size=10, loo_min_n=4)
FROZEN_STUMP = dict(tau=0.1, gain_power=1.0, feat_power=1.0, laplace=0.5)
FROZEN_WEIGHTS = (0.575, 0.125, 0.300)
# Tanimoto uzmani: Full uzmaninin alt-kume ayarlari devralinir (ayrica aranmadi; bu da belirtilmeli)
FROZEN_TANIMOTO = dict(alpha=FROZEN_FULL["alpha"], min_frac=FROZEN_FULL["min_frac"],
                       max_subsets_per_size=FROZEN_FULL["max_subsets_per_size"],
                       loo_min_n=FROZEN_FULL["loo_min_n"], T_grid=FROZEN_FW["T_grid"])

PROVENANCE = dict(config_id="stage_b:B0011", stages=["A_ofat", "B_random"], datasets=29,
                  sizes=[4, 6, 10, 20], metric="paired delta ROC-AUC vs DEFAULT",
                  delta=0.00713, ci=[0.0028, 0.0116], p_wilcoxon=0.0048, lodo_mean_gain=0.00713,
                  chemical_data_used=False, frozen=True)
