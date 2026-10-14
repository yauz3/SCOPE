"""
07_calibration.py — E15: olasilik kalitesi ve ONCELIK (prior) KAYMASI duzeltmesi.

Protokol geregi destek seti dengelidir (50/50) ama sorgu dogal prevalansta. Bu, AUC'yi etkilemez
ama ECE/log-loss/Brier'i bozar. Burada ikisi birden raporlanir:
  ham            : modelin dogrudan ciktisi
  duzeltilmis    : p' = sigmoid(logit(p) + log[pi_q/(1-pi_q)] - log[pi_s/(1-pi_s)])
                   pi_s = destek prevalansi, pi_q = sorgu prevalansi (BILINDIGI varsayilir; gercek
                   taramada bilinmez, bu yuzden ikisi de verilir)
Ayrica kalibrasyon egimi/kesisimi ve guvenilirlik egrisi verisi uretilir.
  python scripts/07_calibration.py [--datasets tox21,sider]
Cikti: results/calibration/
"""
import argparse, os, sys
import numpy as np, pandas as pd
from scipy.stats import wilcoxon
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import (RESULTS, outdir, log, metrics, prior_adjust, md, holm, write_run_config, HYP,
                    read_predictions, atomic_write_csv)

ap = argparse.ArgumentParser(); ap.add_argument("--datasets", default="tox21,sider")
ap.add_argument("--bins", type=int, default=10)
ap.add_argument("--max-reps", type=int, default=10,
                help="Hucre basina kullanilacak tekrar sayisi (rep < N). 39 gorevlik kosuda "
                     "tahmin arsivi yuz milyonlarca satirdir ve tamamini belleye almak RAM'i "
                     "tuketir. Kalibrasyon metrikleri (ECE, Brier, log-loss, egim) sorgular "
                     "uzerinde ortalamadir; 10 tekrar zaten cok dar guven araligi verir. "
                     "0 = sinirsiz (yalnizca kucuk kosularda).")
ap.add_argument("--chunk", type=int, default=2_000_000, help="okuma parcasi (satir)")
ap.add_argument("--tasks", default="test", choices=["test", "all"],
                help="all: 39 gorevlik kosuyu (metrics_*_alltasks.csv) okur. Cikti zaten "
                     "AGVE_RESULTS ile ayrildigi icin cikti adlari degismez.")
a = ap.parse_args()
SUF = "" if a.tasks == "test" else "_alltasks"
RD = outdir("calibration"); LC = os.path.join(RESULTS, "learning_curve")
write_run_config(RD, "07", dict(datasets=a.datasets, bins=a.bins,
                               tasks=a.tasks, max_reps=a.max_reps))
rows, rel = [], []
for d in a.datasets.split(","):
    f = os.path.join(LC, f"predictions_{d}{SUF}.csv.gz")
    if not os.path.exists(f):
        continue
    # Parcali okuma + tekrar filtresi: dosyanin tamami asla ayni anda bellekte olmaz.
    try:
        parts = []
        kept = total = 0
        for ch in pd.read_csv(f, chunksize=a.chunk):
            total += len(ch)
            if a.max_reps:
                ch = ch[ch.rep < a.max_reps]
            kept += len(ch)
            if len(ch):
                parts.append(ch)
        P = pd.concat(parts, ignore_index=True) if parts else pd.DataFrame()
        del parts
    except Exception as e:
        raise SystemExit(f"\n[HATA] {f} okunamadi ({type(e).__name__}: {e})\n")
    if not len(P):
        continue
    log(f"[07] {d}: {kept:,}/{total:,} satir (rep < {a.max_reps or 'hepsi'}), "
        f"{P.groupby(['task','n','rep']).ngroups:,} epizot")
    for (t, n, rep, m), g in P.groupby(["task", "n", "rep", "model"]):
        y = g.y.values; p = g.p.values
        pi_q = float(y.mean()); pi_s = 0.5 if n % 2 == 0 else (n // 2 + rep % 2) / n
        if not (0 < pi_q < 1):
            continue
        for kind, q in [("ham", p), ("duzeltilmis", prior_adjust(p, pi_s, pi_q))]:
            rows.append(dict(dataset=d, task=t, n=n, rep=rep, model=m, kind=kind,
                             pi_support=pi_s, pi_query=pi_q, **metrics(y, q, extra=True)))
    # guvenilirlik egrisi (n birlestirilmis)
    for (m, kind) in [(m, k) for m in P.model.unique() for k in ("ham", "duzeltilmis")]:
        g = P[P.model == m]
        if not len(g):
            continue
        q = g.p.values if kind == "ham" else prior_adjust(g.p.values, 0.5, float(g.y.mean()))
        b = np.clip((q * a.bins).astype(int), 0, a.bins - 1)
        tt = pd.DataFrame(dict(b=b, p=q, y=g.y.values)).groupby("b").agg(
            p=("p", "mean"), obs=("y", "mean"), count=("y", "size")).reset_index()
        tt["dataset"] = d; tt["model"] = m; tt["kind"] = kind
        rel.append(tt)
C = pd.DataFrame(rows)
if not len(C):
    raise SystemExit("Once scripts/02_learning_curve.py calistirin")
C.to_csv(os.path.join(RD, "calibration_episodes.csv"), index=False)
pd.concat(rel).to_csv(os.path.join(RD, "reliability_curves.csv"), index=False)
S = C.groupby(["model", "kind", "n"])[["auc", "log_loss", "brier", "ece", "cal_slope", "cal_intercept"]].mean()
S.round(4).to_csv(os.path.join(RD, "calibration_summary.csv"))
# ham vs duzeltilmis eslestirilmis test
piv = C.pivot_table(index=["dataset", "task", "n", "rep", "model"], columns="kind", values="ece")
t = []
for m, g in piv.groupby(level="model"):
    x, y = g["ham"].dropna(), g["duzeltilmis"].dropna()
    idx = x.index.intersection(y.index)
    if len(idx) > 5:
        t.append(dict(model=m, ece_ham=x[idx].mean(), ece_duzeltilmis=y[idx].mean(),
                      delta=(y[idx] - x[idx]).mean(), p=wilcoxon(x[idx], y[idx]).pvalue))
T = pd.DataFrame(t)
if len(T):
    T["p_holm"] = holm(T.p); T.round(5).to_csv(os.path.join(RD, "prior_correction_tests.csv"), index=False)
L = ["# Kalibrasyon — ham ve oncelik-duzeltilmis\n",
     "Destek seti dengeli, sorgu dogal prevalansta: bu bir ONCELIK KAYMASIDIR. AUC etkilenmez; "
     "ECE/log-loss/Brier etkilenir. Duzeltme, sorgu prevalansinin bilindigini varsayar (gercek "
     "taramada bilinmez) — bu yuzden iki sonuc da raporlanir.\n",
     "\n## Ozet (model x kind x n)\n", md(S.round(4)),
     "\n\n## Oncelik duzeltmesinin ECE'ye etkisi\n",
     md(T.round(5).set_index("model")) if len(T) else "(veri yok)"]
open(os.path.join(RD, "CALIBRATION_REPORT.md"), "w").write("\n".join(L) + "\n")
print("\n".join(L)[:2500]); log(f"[07] Kaydedildi: {RD}")
