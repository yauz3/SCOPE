"""
06_novelty.py — E5/E6: kimyasal yenilik analizi (02'nin kaydettigi tahminlerden).

  * Tanimoto yenilik bantlari x destek boyutu n: delta AUC (birincil model - en iyi klasik)
  * Bemis-Murcko iskele yeniligi: destek setinde GORULMEMIS iskeleler
  * Her bantta eslestirilmis Wilcoxon + Holm (yalnizca ortalama degil)
  * YANLILIK KONTROLU: her bantta pozitif orani raporlanir. Bant icinde sinif dengesi cok
    farkliysa bantlar arasi karsilastirma yaniltici olur; rapor bunu acikca uyarir.
  python scripts/06_novelty.py [--datasets tox21,sider] [--ref AGVE-MV]
Cikti: results/novelty/
"""
import argparse, os, sys
import numpy as np, pandas as pd
from scipy.stats import wilcoxon
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import (HYP, RESULTS, outdir, log, holm, cohen_dz, md, CLASSICAL, SMALLDATA,
                    NOVELTY_BANDS, write_run_config)

ap = argparse.ArgumentParser()
ap.add_argument("--datasets", default="tox21,sider"); ap.add_argument("--ref", default=HYP["primary_model"])
ap.add_argument("--tasks", default="test", choices=["test", "all"],
                help="all: 39 gorevlik kosuyu (metrics_*_alltasks.csv) okur. Cikti zaten "
                     "AGVE_RESULTS ile ayrildigi icin cikti adlari degismez.")
a = ap.parse_args()
SUF = "" if a.tasks == "test" else "_alltasks"
RD = outdir("novelty"); LC = os.path.join(RESULTS, "learning_curve")
F = [pd.read_csv(os.path.join(LC, f"metrics_{d}{SUF}.csv")) for d in a.datasets.split(",")
     if os.path.exists(os.path.join(LC, f"metrics_{d}{SUF}.csv"))]
if not F:
    raise SystemExit("Once scripts/02_learning_curve.py calistirin")
D = pd.concat(F, ignore_index=True)
write_run_config(RD, "06", dict(datasets=a.datasets, ref=a.ref, bands=NOVELTY_BANDS))
TASK = ["dataset", "task"]
BANDS = [f"{lo:.1f}_{min(hi,1.0):.1f}" for lo, hi in NOVELTY_BANDS]
COMP = [m for m in CLASSICAL + SMALLDATA if m in set(D.model) and m != a.ref]
cols = [f"auc_sim_{b}" for b in BANDS] + ["auc_novel_scaffold", "auc_seen_scaffold"]
cols = [c for c in cols if c in D.columns]

# --- bant basina ortalama ve orneklem buyuklugu
G = D.groupby(["model", "n"])[cols].mean()
G.round(4).to_csv(os.path.join(RD, "band_auc_by_n.csv"))
SZ = D.groupby("n")[[f"n_sim_{b}" for b in BANDS] + ["n_novel_scaffold", "n_seen_scaffold"]].mean()
POS = D.groupby("n")[[f"pos_sim_{b}" for b in BANDS]].mean()
SZ.round(1).to_csv(os.path.join(RD, "band_sizes.csv")); POS.round(3).to_csv(os.path.join(RD, "band_pos_rate.csv"))

# --- eslestirilmis testler (gorev duzeyi), her bant x n grubu
rows = []
for col in cols:
    for label, mask in [("n=2-10", D.n.isin(HYP["ultra_small"])), ("tum n", D.n > 0)]:
        T = D[mask].groupby(TASK + ["model"])[col].mean().reset_index()
        p = T.pivot_table(index=TASK, columns="model", values=col)
        if a.ref not in p:
            continue
        blk = []
        for o in COMP:
            if o not in p:
                continue
            x, y = p[a.ref].align(p[o], join="inner"); m = x.notna() & y.notna(); x, y = x[m], y[m]
            if len(x) < 3 or np.allclose(x, y):
                continue
            blk.append(dict(band=col, n_group=label, comparator=o, delta=float((x - y).mean()),
                            ref=float(x.mean()), cmp=float(y.mean()), tasks=len(x),
                            win=int((x > y).sum()), loss=int((x < y).sum()),
                            p=float(wilcoxon(x, y).pvalue), dz=cohen_dz(x - y)))
        for r, h in zip(blk, holm([r["p"] for r in blk])):
            r["p_holm"] = h
        rows += blk
R = pd.DataFrame(rows); R.round(5).to_csv(os.path.join(RD, "novelty_tests.csv"), index=False)

# --- ana isi haritasi verisi: delta(ref - en iyi klasik) her (n, bant)
best_cls = (D[D.model.isin(CLASSICAL)].groupby(["model"])["auc"].mean().idxmax()
            if any(m in set(D.model) for m in CLASSICAL) else None)
H = []
for n, g in D.groupby("n"):
    piv = g.groupby(["model"])[cols].mean()
    if a.ref in piv.index and best_cls in piv.index:
        H.append(dict(n=n, **{c: float(piv.loc[a.ref, c] - piv.loc[best_cls, c]) for c in cols}))
HM = pd.DataFrame(H).set_index("n"); HM.round(4).to_csv(os.path.join(RD, "heatmap_delta.csv"))

L = [f"# Kimyasal yenilik — referans {a.ref}, en iyi klasik {best_cls}\n",
     "## Bant basina ortalama AUC (model x n)\n", md(G.round(4)),
     "\n\n## Bant basina ortalama sorgu sayisi\n", md(SZ.round(1)),
     "\n\n## Bant basina pozitif orani (YANLILIK KONTROLU)\n", md(POS.round(3)),
     "\n> Bantlar arasinda pozitif orani belirgin farkliysa bantlar arasi AUC karsilastirmasi "
     "yaniltici olabilir; bu durumda yalnizca bant ICI model karsilastirmasi yorumlanmalidir.\n",
     "\n## Eslestirilmis testler (gorev duzeyi)\n",
     md(R[R.n_group == "n=2-10"].round(5).set_index(["band", "comparator"])
        [["delta", "win", "loss", "p", "p_holm", "dz"]]) if len(R) else "(veri yok)",
     "\n\n## Isi haritasi verisi: delta AUC (referans - en iyi klasik)\n", md(HM.round(4))]
open(os.path.join(RD, "NOVELTY_REPORT.md"), "w").write("\n".join(L) + "\n")
print("\n".join(L)[:3000]); log(f"[06] Kaydedildi: {RD}")
