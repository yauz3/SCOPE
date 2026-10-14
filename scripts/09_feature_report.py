"""
09_feature_report.py — E10: ozellik (temsil) uretiminin karakterizasyonu.

Her temsil icin (desc / ECFP4 / MACCS / etiket profili):
  boyut, sabit-ozellik orani, seyreklik, ikili uzaklik dagilimi (Oklid veya Tanimoto),
  destek-sorgu en yakin komsu uzakligi, icsel boyut (PCA %95), en yakin komsu etiket uyumu,
  sinif ayrimi (Fisher benzeri) ve temsiller arasi sira korelasyonu.
Amac: "neden AGVE tanimlayici uzayinda baska, parmak izi uzayinda baska davraniyor?" sorusunu
olcumlerle yanitlamak ve MACCS'in neden Oklid uzaklikla cokdugunu belgelemek.
  python scripts/09_feature_report.py [--datasets tox21,sider]
Cikti: results/features/
"""
import argparse, os, sys, json
import numpy as np, pandas as pd
from scipy.stats import spearmanr
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import CFG, load, label_profile, outdir, log, md, write_run_config, tanimoto_distance

ap = argparse.ArgumentParser(); ap.add_argument("--datasets", default="tox21,sider")
ap.add_argument("--sample", type=int, default=600)
a = ap.parse_args()
RD = outdir("features"); write_run_config(RD, "09", vars(a))
rows, pair_rows, agree = [], [], []
for d in a.datasets.split(","):
    F = load(d); rng = np.random.default_rng(0)
    n = len(F["desc"]); sub = rng.choice(n, min(a.sample, n), replace=False)
    views = {"desc": (F["desc"], "euclid"), "ecfp": (F["ecfp"], "tanimoto"),
             "maccs": (F["maccs"], "tanimoto"),
             "label_profile": (label_profile(F, CFG["datasets"][d]["test_tasks"][0]), "euclid")}
    Dmat = {}
    for name, (X, metric) in views.items():
        Xs = X[sub]
        const = float(np.mean(X.std(0) < 1e-12))
        sparsity = float(np.mean(X == 0))
        if metric == "tanimoto":
            Dm = tanimoto_distance((Xs > 0).astype(float), (Xs > 0).astype(float))
        else:
            Z = (Xs - Xs.mean(0)) / (Xs.std(0) + 1e-9)
            Dm = np.sqrt(np.maximum(((Z[:, None] - Z[None]) ** 2).sum(-1), 0))
        Dmat[name] = Dm
        iu = np.triu_indices(len(Xs), 1); dv = Dm[iu]
        np.fill_diagonal(Dm, np.inf); nn = Dm.argmin(1); np.fill_diagonal(Dm, 0)
        Zc = (Xs - Xs.mean(0)) / (Xs.std(0) + 1e-9)
        ev = np.linalg.svd(Zc - Zc.mean(0), compute_uv=False) ** 2
        intr = int(np.searchsorted(np.cumsum(ev) / ev.sum(), 0.95) + 1)
        # en yakin komsu etiket uyumu (tum test gorevleri uzerinde ortalama)
        ag = []
        for t in CFG["datasets"][d]["test_tasks"]:
            yv = F["Y"][sub, t]; ok = ~np.isnan(yv)
            pair_ok = ok & ok[nn]
            if pair_ok.sum() > 20:
                ag.append(float(np.mean(yv[pair_ok] == yv[nn][pair_ok])))
        rows.append(dict(dataset=d, view=name, metric=metric, n_features=X.shape[1],
                         const_frac=round(const, 4), sparsity=round(sparsity, 4),
                         dist_mean=round(float(dv.mean()), 4), dist_sd=round(float(dv.std()), 4),
                         dist_p05=round(float(np.percentile(dv, 5)), 4),
                         dist_p95=round(float(np.percentile(dv, 95)), 4),
                         rel_contrast=round(float(dv.std() / (dv.mean() + 1e-12)), 4),
                         nn_dist_mean=round(float(Dm[np.arange(len(Xs)), nn].mean()), 4),
                         intrinsic_dim_pca95=intr,
                         nn_label_agreement=round(float(np.mean(ag)), 4) if ag else np.nan))
    names = list(views)
    for i in range(len(names)):
        for j in range(i + 1, len(names)):
            iu = np.triu_indices(len(sub), 1)
            r = spearmanr(Dmat[names[i]][iu], Dmat[names[j]][iu]).correlation
            pair_rows.append(dict(dataset=d, view_a=names[i], view_b=names[j],
                                  dist_rank_corr=round(float(r), 4)))
R = pd.DataFrame(rows); R.to_csv(os.path.join(RD, "representation_profile.csv"), index=False)
PR = pd.DataFrame(pair_rows); PR.to_csv(os.path.join(RD, "representation_distance_correlation.csv"), index=False)
L = ["# Temsil (ozellik) karakterizasyonu\n",
     "`rel_contrast` = ikili uzakliklarin standart sapmasi / ortalamasi. Dusuk deger uzaklik "
     "yogunlasmasini (distance concentration) gosterir: tum noktalar birbirine 'esit uzak' goruntusu "
     "verir ve Oklid tabanli yontemler coker. MACCS/ECFP icin Tanimoto kullanilmasinin nedeni budur.\n",
     "\n## Temsil profili\n", md(R.set_index(["dataset", "view"])),
     "\n\n## Temsiller arasi uzaklik sirasi korelasyonu (dusuk = tamamlayici geometri)\n",
     md(PR.set_index(["dataset", "view_a", "view_b"]))]
open(os.path.join(RD, "FEATURE_REPORT.md"), "w").write("\n".join(L) + "\n")
print("\n".join(L)[:2500]); log(f"[09] Kaydedildi: {RD}")
