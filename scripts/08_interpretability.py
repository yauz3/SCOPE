"""
08_interpretability.py — E13/E14: kesin ayristirma, aciklama kararliligi, yeni-ligand aciklamasi.

  1) Sadakat (exactness): p = 0.5 + sum(phi) + sum(psi) + chi rekonstruksiyon hatasi (beklenen ~1e-15)
  2) Silme sadakati: Spearman(katki_j, p(x) - p(x, x_j <- destek medyani)) ve AOPC/rastgele orani
  3) Kararlilik: AYNI sorgu molekulu farkli destek orneklemeleriyle aciklandiginda ilk-k ozellik
     siralamasinin Spearman korelasyonu
  4) Yeni ligand vaka calismasi: dusuk Tanimoto benzerlikli, dogru tahmin edilen aktifler icin
     tam katki dokumu (CSV + figur girdisi)
  python scripts/08_interpretability.py --dataset tox21 [--n 10] [--reps 10] [--points 25]
Cikti: results/interpretability/
"""
import argparse, os, sys
import numpy as np, pandas as pd
from scipy.stats import spearmanr
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import (CFG, load, episode_total_n, ep_rng, outdir, log, md, write_run_config,
                    tanimoto_distance)
from agve import AGVE

ap = argparse.ArgumentParser()
ap.add_argument("--dataset", required=True, choices=list(CFG["datasets"]))
ap.add_argument("--n", type=int, default=10); ap.add_argument("--reps", type=int, default=10)
ap.add_argument("--points", type=int, default=25); ap.add_argument("--topk", type=int, default=8)
a = ap.parse_args()
RD = outdir("interpretability"); F = load(a.dataset); TASKS = CFG["datasets"][a.dataset]["test_tasks"]
write_run_config(RD, f"08_{a.dataset}", vars(a))
rows, stab, cases = [], [], []
for t in TASKS:
    y_all = F["Y"][:, t]; idx = np.where(~np.isnan(y_all))[0]; y = y_all[idx].astype(int)
    per_query = {}
    for rep in range(a.reps):
        s, q = episode_total_n(y, a.n, ep_rng("interp", a.dataset, t, a.n, rep), rep)
        if s is None:
            continue
        S = idx[s]; rng = ep_rng("interpq", a.dataset, t, rep)
        qs = rng.choice(q, min(a.points, len(q)), replace=False); Q = idx[qs]
        m = AGVE(optimized="frozen", random_state=rep).fit(F["desc"][S], y[s],
                                                           feature_names=list(F["desc_names"]))
        X = F["desc"][Q]
        D = m.decompose(X)
        recon = 0.5 + D["phi_cal"].sum(1) + D["psi_cal"].sum(1) + D["chi_cal"]
        p = m.predict_proba(X)[:, 1]
        A = m.feature_attributions(X)
        base = np.median(F["desc"][S], 0); d = X.shape[1]; K = min(d, 10)
        smax = (1 - tanimoto_distance(F["ecfp"][Q], F["ecfp"][S])).max(1)
        for i in range(len(Q)):
            x = X[i]
            Z = np.tile(x, (d, 1)); Z[np.arange(d), np.arange(d)] = base
            delta = p[i] - m.predict_proba(Z)[:, 1]
            rho = spearmanr(A[i], delta).correlation if np.std(A[i]) > 0 and np.std(delta) > 0 else np.nan
            o = np.argsort(-np.abs(A[i])); Zo = np.tile(x, (K, 1))
            for k in range(K):
                Zo[k:, o[k]] = base[o[k]]
            aopc = np.abs(m.predict_proba(Zo)[:, 1] - p[i]).mean()
            ro = rng.permutation(d); Zr = np.tile(x, (K, 1))
            for k in range(K):
                Zr[k:, ro[k]] = base[ro[k]]
            aopc_r = np.abs(m.predict_proba(Zr)[:, 1] - p[i]).mean()
            rows.append(dict(dataset=a.dataset, task=t, rep=rep, cid=str(F["cid"][Q[i]]),
                             recon_error=float(abs(recon[i] - p[i])), p=float(p[i]), y=int(y_all[Q[i]]),
                             smax=float(smax[i]), rho=rho, aopc=float(aopc), aopc_rand=float(aopc_r),
                             chi_share=float(abs(D["chi_cal"][i]) /
                                              (abs(D["phi_cal"][i]).sum() + abs(D["psi_cal"][i]).sum()
                                               + abs(D["chi_cal"][i]) + 1e-12))))
            per_query.setdefault(str(F["cid"][Q[i]]), []).append(A[i])
            if y_all[Q[i]] == 1 and p[i] > 0.5 and smax[i] < 0.3 and len(cases) < 40:
                e = m.explain(x, top=a.topk)
                for f in e["features"]:
                    cases.append(dict(dataset=a.dataset, task=t, rep=rep, cid=str(F["cid"][Q[i]]),
                                      smiles=str(F["smiles"][Q[i]]), p=float(e["p"]), smax=float(smax[i]),
                                      feature=f["feature"], value=f["value"], contribution=f["contribution"]))
    for cid, A_list in per_query.items():                     # kararlilik
        if len(A_list) < 2:
            continue
        rs = [spearmanr(A_list[i], A_list[j]).correlation for i in range(len(A_list))
              for j in range(i + 1, len(A_list))]
        stab.append(dict(dataset=a.dataset, task=t, cid=cid, n_expl=len(A_list),
                         mean_rank_corr=float(np.nanmean(rs))))
R = pd.DataFrame(rows); R.to_csv(os.path.join(RD, f"faithfulness_{a.dataset}.csv"), index=False)
ST = pd.DataFrame(stab, columns=["dataset", "task", "cid", "n_expl", "mean_rank_corr"]); ST.to_csv(os.path.join(RD, f"stability_{a.dataset}.csv"), index=False)
if cases:
    pd.DataFrame(cases).to_csv(os.path.join(RD, f"novel_ligand_cases_{a.dataset}.csv"), index=False)
R["ratio"] = R.aopc / R.aopc_rand.replace(0, np.nan)
L = [f"# Yorumlanabilirlik — {a.dataset} (n={a.n}, {a.reps} tekrar, {a.points} sorgu/epizot)\n",
     f"**Kesinlik:** ortalama rekonstruksiyon hatasi = {R.recon_error.mean():.2e}, "
     f"maksimum = {R.recon_error.max():.2e} (makine hassasiyeti beklenir)\n",
     f"**Toplamsal olmayan pay (chi):** ortalama {R.chi_share.mean():.3f}\n",
     f"**Silme sadakati:** Spearman rho = {R.rho.mean():.3f} (medyan {R.rho.median():.3f}); "
     f"AOPC/rastgele = {R.ratio.mean():.2f}; rastgeleden iyi oldugu sorgu orani "
     f"{(R.ratio > 1).mean():.2f}\n",
     f"**Aciklama kararliligi:** farkli destek orneklemeleri arasinda ortalama siralama korelasyonu = "
     f"{ST.mean_rank_corr.mean() if len(ST) else float('nan'):.3f} ({len(ST)} molekul)\n",
     "\n## Gorev basina\n",
     md(R.groupby("task")[["recon_error", "rho", "ratio", "chi_share"]].mean().round(4)),
     "\n\n## Yenilik bandina gore sadakat\n",
     md(R.assign(band=pd.cut(R.smax, [0, .3, .5, .7, 1.01])).groupby("band", observed=True)
        [["rho", "ratio"]].mean().round(3))]
if cases:
    L += [f"\n\n## Yeni ligand vaka calismalari: {pd.DataFrame(cases).cid.nunique()} molekul "
          f"(S_max < 0.3, dogru tahmin edilen aktif) -> novel_ligand_cases_{a.dataset}.csv"]
open(os.path.join(RD, f"INTERPRETABILITY_REPORT_{a.dataset}.md"), "w").write("\n".join(L) + "\n")
print("\n".join(L)[:2500]); log(f"[08] Kaydedildi: {RD}")
