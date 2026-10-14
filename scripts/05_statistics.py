"""
05_statistics.py — E2: onceden belirlenmis istatistiksel analiz (configs/hypotheses.json).

Cikarim birimi GOREV'dir: once (gorev x n x model) icin tekrarlarin ortalamasi alinir, sonra
gorevler uzerinde eslestirilmis test yapilir. 50 epizodu bagimsiz deney saymak yanlis olurdu.

Uretilenler (results/statistics/):
  aulc.csv                 gorev basina AULC(2-10) ve AULC(2-30)
  primary_tests.csv        H1 (AULC 2-10) ve H2 (S_max<0.3) icin birincil testler
  per_n_tests.csv          ikincil: her n icin delta AUC + Wilcoxon + Holm + Cohen dz + rank-biserial
  crossover.csv            AGVE avantajinin kayboldugu destek boyutu n*
  label_efficiency.csv     hedef AUC'ye ulasmak icin gereken etiketli molekul sayisi
  mixed_effects.txt        AUC ~ Model*log(n) + (1|Task) (statsmodels varsa)
  STATISTICS_REPORT.md
  python scripts/05_statistics.py [--datasets tox21,sider] [--ref AGVE-MV]
"""
import argparse, os, sys, json
import numpy as np, pandas as pd
from scipy.stats import wilcoxon

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import (HYP, RESULTS, outdir, log, holm, cohen_dz, rank_biserial, aulc, md,
                    CLASSICAL, SMALLDATA, NOVELTY_BANDS, write_run_config)

ap = argparse.ArgumentParser()
ap.add_argument("--datasets", default="tox21,sider")
ap.add_argument("--ref", default=HYP["primary_model"])
ap.add_argument("--metric", default="auc")
ap.add_argument("--tasks", default="test", choices=["test", "all"],
                help="all: 02_learning_curve.py --tasks all ciktisini (metrics_*_alltasks.csv) analiz eder; "
                     "sonuclar results/statistics/ icine _alltasks sonekiyle yazilir.")
a = ap.parse_args()
RD = outdir("statistics")
SUF = "" if a.tasks == "test" else "_alltasks"
LC = os.path.join(RESULTS, "learning_curve")
frames = []
for d in a.datasets.split(","):
    f = os.path.join(LC, f"metrics_{d}{SUF}.csv")
    if os.path.exists(f):
        frames.append(pd.read_csv(f))
if not frames:
    raise SystemExit(f"Once scripts/02_learning_curve.py --tasks {a.tasks} calistirin")
D = pd.concat(frames, ignore_index=True)
write_run_config(RD, f"05{SUF}", dict(datasets=a.datasets, ref=a.ref, metric=a.metric,
                                hypotheses=HYP["primary_hypotheses"]))
ULTRA = HYP["ultra_small"]
TASK = ["dataset", "task", "task_name"]
# gorev x n x model ortalamasi (cikarim birimi gorev)
G = D.groupby(TASK + ["n", "model"])[a.metric].mean().reset_index()
MODELS = sorted(G.model.unique())
COMPARATORS = [m for m in CLASSICAL + SMALLDATA + ["GNB-Desc", "kNN-Tanimoto", "AGVEdef-Desc"]
               if m in MODELS and m != a.ref]

# ---------------------------------------------------------------- AULC
rows = []
for (ds, t, tn, m), g in G.groupby(TASK + ["model"]):
    s = g.set_index("n")[a.metric]
    rows.append(dict(dataset=ds, task=t, task_name=tn, model=m,
                     aulc_2_10=aulc(s, 2, 10), aulc_2_30=aulc(s, 2, max(s.index)),
                     auc_mean_ultra=s[s.index.isin(ULTRA)].mean()))
A = pd.DataFrame(rows); A.to_csv(os.path.join(RD, f"aulc{SUF}.csv"), index=False)


def paired(col, ref, other, frame):
    p = frame.pivot_table(index=TASK, columns="model", values=col)
    if ref not in p or other not in p:
        return None
    x, y = p[ref].align(p[other], join="inner")
    m = x.notna() & y.notna()
    x, y = x[m], y[m]
    if len(x) < 3 or np.allclose(x, y):
        return None
    return dict(comparator=other, metric=col, delta=float((x - y).mean()),
                ref_mean=float(x.mean()), cmp_mean=float(y.mean()),
                tasks=len(x), win=int((x > y).sum()), loss=int((x < y).sum()),
                p=float(wilcoxon(x, y).pvalue), dz=cohen_dz(x - y), rb=rank_biserial(x, y))


# ---------------------------------------------------------------- H1 + H2
prim = []
for col in ["aulc_2_10", "aulc_2_30", "auc_mean_ultra"]:
    blk = [r for o in COMPARATORS if (r := paired(col, a.ref, o, A))]
    for r, h in zip(blk, holm([r["p"] for r in blk])):
        r["p_holm"] = h; r["hypothesis"] = "H1" if col == "aulc_2_10" else "ikincil"
    prim += blk
# H2: dusuk benzerlik bandi (ultra-small n ortalamasi)
band = f"auc_sim_{NOVELTY_BANDS[0][0]:.1f}_{NOVELTY_BANDS[0][1]:.1f}"
if band in D.columns:
    B = D[D.n.isin(ULTRA)].groupby(TASK + ["model"])[band].mean().reset_index()
    blk = [r for o in COMPARATORS if (r := paired(band, a.ref, o, B))]
    for r, h in zip(blk, holm([r["p"] for r in blk])):
        r["p_holm"] = h; r["hypothesis"] = "H2"
    prim += blk
P = pd.DataFrame(prim)
P.round(5).to_csv(os.path.join(RD, f"primary_tests{SUF}.csv"), index=False)

# ---------------------------------------------------------------- her n icin
per = []
for n, g in G.groupby("n"):
    blk = [r for o in COMPARATORS if (r := paired(a.metric, a.ref, o, g))]
    for r, h in zip(blk, holm([r["p"] for r in blk])):
        r["n"] = n; r["p_holm"] = h
    per += blk
PN = pd.DataFrame(per); PN.round(5).to_csv(os.path.join(RD, f"per_n_tests{SUF}.csv"), index=False)

# ---------------------------------------------------------------- cross-over ve etiket verimliligi
cross, eff = [], []
M = G.groupby(["model", "n"])[a.metric].mean().unstack(0)
for o in COMPARATORS:
    if o not in M:
        continue
    d = (M[a.ref] - M[o]).sort_index()
    pos = d[d > 0].index.tolist(); neg = d[d <= 0].index.tolist()
    cross.append(dict(comparator=o, advantage_at=";".join(map(str, pos)),
                      first_loss_n=min([x for x in neg if pos and x > min(pos)], default=np.nan),
                      delta_at_min_n=float(d.iloc[0]), delta_at_max_n=float(d.iloc[-1])))
for target in [0.60, 0.65, 0.70, 0.75]:
    row = dict(target_auc=target)
    for m in M.columns:
        s = M[m].sort_index(); hit = s[s >= target]
        row[m] = int(hit.index[0]) if len(hit) else np.nan
    eff.append(row)
pd.DataFrame(cross).round(5).to_csv(os.path.join(RD, f"crossover{SUF}.csv"), index=False)
pd.DataFrame(eff).to_csv(os.path.join(RD, f"label_efficiency{SUF}.csv"), index=False)

# ---------------------------------------------------------------- karma etkiler
mix = "statsmodels kurulu degil; karma etkiler modeli atlandi."
try:
    import statsmodels.formula.api as smf
    sub = D[D.model.isin([a.ref] + CLASSICAL)].copy()
    sub["logn"] = np.log(sub.n); sub["is_ref"] = (sub.model == a.ref).astype(int)
    sub["task_id"] = sub.dataset + ":" + sub.task.astype(str)
    fit = smf.mixedlm(f"{a.metric} ~ is_ref * logn", sub, groups=sub.task_id).fit()
    mix = str(fit.summary())
except Exception as e:
    mix = f"{mix}\n({e})"
open(os.path.join(RD, f"mixed_effects{SUF}.txt"), "w").write(mix + "\n")

# ---------------------------------------------------------------- rapor
L = [f"# Istatistik raporu — referans: **{a.ref}**\n",
     f"Cikarim birimi: gorev ({A.groupby(['dataset']).task.nunique().to_dict()} test gorevi). "
     f"Once tekrarlarin ortalamasi, sonra gorevler uzerinde eslestirilmis Wilcoxon + Holm.\n",
     f"Onceden belirlenmis hipotezler: {json.dumps(HYP['primary_hypotheses'], ensure_ascii=False)}\n",
     "\n## Ogrenme egrisi (ortalama ROC-AUC)\n", md(M.round(4)),
     "\n\n## H1 — AULC(2-10)\n"]
h1 = P[P.hypothesis == "H1"] if "hypothesis" in P else pd.DataFrame()
L.append(md(h1.round(5).set_index("comparator")[["delta", "ref_mean", "cmp_mean", "win", "loss",
                                                 "p", "p_holm", "dz", "rb"]]) if len(h1) else "(veri yok)")
h2 = P[P.hypothesis == "H2"] if "hypothesis" in P else pd.DataFrame()
L += ["\n\n## H2 — dusuk Tanimoto benzerligi (S_max < 0.3), n = 2-10\n",
      md(h2.round(5).set_index("comparator")[["delta", "ref_mean", "cmp_mean", "win", "loss",
                                              "p", "p_holm", "dz"]]) if len(h2) else "(veri yok)"]
if len(PN):
    L += ["\n\n## Her n icin delta AUC (birincil referans - rakip)\n",
          md(PN.pivot_table(index="comparator", columns="n", values="delta").round(4)),
          "\n\nHolm duzeltmeli p:\n",
          md(PN.pivot_table(index="comparator", columns="n", values="p_holm").round(4))]
L += ["\n\n## Etiket verimliligi (hedef AUC'ye ulasmak icin gereken n)\n",
      md(pd.DataFrame(eff).set_index("target_auc")),
      "\n\n## Cross-over\n", md(pd.DataFrame(cross).set_index("comparator").round(4)),
      "\n\n## Karma etkiler modeli\n```\n" + mix[:3000] + "\n```\n"]
open(os.path.join(RD, f"STATISTICS_REPORT{SUF}.md"), "w").write("\n".join(L) + "\n")
print("\n".join(L)[:4000])
log(f"[05] Kaydedildi: results/statistics/")
