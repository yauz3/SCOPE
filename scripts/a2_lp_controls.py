"""
a2 — ETIKET PROFILI (LP) KONTROLLERI.  Cikti: results_additional/lp_controls/

Neden gerekli: AGVE-LP, yapi track'indeki AGVE-MV'yi +0.23 AUC geciyor (0.85'e karsi 0.57).
Ancak mevcut deney setinde LP gorunumunu kullanan KLASIK bir referans yok. Bu haliyle sayi
iki ayri seyin toplami ve hangisinin ne kadar katkida bulundugu olculemiyor:

  (1) yardimci calisma etiketlerinin (label profile) tasidigi bilgi,
  (2) AGVE'nin bu gorunum uzerindeki modelleme avantaji.

Hakem bunu ilk soracaktir. Burada AYNI LP gorunumu uzerinde RF / ET / LR / SVM calistirilip
AGVE-LP ile eslestirilmis olarak karsilastirilir. Sonuc:
  - fark kucukse: kazanc OZELLIGE aittir, AGVE'ye degil -> makalede boyle yazilmali;
  - fark buyukse: AGVE'nin LP uzerindeki avantasi gercekten AGVE'ye atfedilebilir.

Epizotlar ana deneyle AYNI tohumla uretilir (ep_rng), yani esleme birebir korunur.

Kullanim:
  python scripts/a2_lp_controls.py --dataset tox21 --jobs 8
  python scripts/a2_lp_controls.py --dataset tox21 --mode quick --jobs 4   # hizli kontrol
"""
import argparse, os, sys, time
import numpy as np, pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from multiprocessing import Pool
from scipy.stats import wilcoxon
from sklearn.ensemble import RandomForestClassifier, ExtraTreesClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.svm import SVC
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from common import (CFG, HYP, load, label_profile, episode_total_n, ep_rng, metrics, outdir,
                    log, write_run_config, md, holm, cohen_dz, SIZES_MAIN, atomic_write_csv)
from agve import AGVE

ap = argparse.ArgumentParser()
ap.add_argument("--dataset", required=True, choices=list(CFG["datasets"]))
ap.add_argument("--mode", default=os.environ.get("MODE", "full"), choices=["quick", "full"])
ap.add_argument("--sizes", default=None)
ap.add_argument("--reps", type=int, default=None)
ap.add_argument("--jobs", type=int, default=int(os.environ.get("JOBS", 1)))
a = ap.parse_args()

SIZES = [int(x) for x in a.sizes.split(",")] if a.sizes else (SIZES_MAIN if a.mode == "full" else [2, 4, 10])
RD = outdir("lp_controls")
F = load(a.dataset)
TASKS = CFG["datasets"][a.dataset]["test_tasks"]
if TASKS == "auto":
    raise SystemExit(f"{a.dataset} gorevleri secilmedi: once scripts/00_download_data.py --with-locked")

# LP gorunumu uzerinde calisan modeller. AGVE-LP ana deneydekiyle AYNI cagri.
LP_MODELS = {
    "AGVE-LP":  lambda r: AGVE(optimized="frozen", random_state=r),
    "RF-LP":    lambda r: RandomForestClassifier(300, random_state=r, n_jobs=1),
    "ET-LP":    lambda r: ExtraTreesClassifier(300, random_state=r, n_jobs=1),
    "LR-LP":    lambda r: make_pipeline(StandardScaler(), LogisticRegression(max_iter=3000)),
    "SVM-LP":   lambda r: make_pipeline(StandardScaler(), SVC(probability=True, random_state=r)),
}


def reps_for(n):
    if a.reps:
        return a.reps
    if a.mode == "quick":
        return 5
    return HYP["reps"]["small"] if n < HYP["reps"]["large_from"] else HYP["reps"]["large"]


def run(job):
    t, n, rep = job
    y = F["Y"][:, t]
    ok = ~np.isnan(y)
    idx = np.where(ok)[0]
    yv = y[ok].astype(int)
    rng = ep_rng(a.dataset, t, n, rep)           # ana deneyle ayni epizot
    si, qi = episode_total_n(yv, n, rng, rep)
    if si is None:
        return []
    LP = label_profile(F, t)[idx]
    S, Q, ys, yq = LP[si], LP[qi], yv[si], yv[qi]
    out = []
    for name, make in LP_MODELS.items():
        t0 = time.time()
        try:
            p = make(rep).fit(S, ys).predict_proba(Q)[:, 1]
        except Exception:
            continue
        out.append(dict(dataset=a.dataset, task=int(t), n=n, rep=rep, model=name,
                        seconds=time.time() - t0, **metrics(yq, p)))
    return out


def main():
    jobs = [(t, n, r) for t in TASKS for n in SIZES for r in range(reps_for(n))]
    write_run_config(RD, f"a2_{a.dataset}", dict(dataset=a.dataset, mode=a.mode, sizes=SIZES,
                                                 models=list(LP_MODELS),
                                                 reps={n: reps_for(n) for n in SIZES}))
    log(f"[a2] {a.dataset}: {len(jobs)} epizot x {len(LP_MODELS)} LP modeli")
    rows, t0 = [], time.time()
    with Pool(max(1, a.jobs)) as pool:
        for i, r in enumerate(pool.imap_unordered(run, jobs), 1):
            rows += r
            if i % max(1, len(jobs) // 20) == 0 or i == len(jobs):
                log(f"  {i}/{len(jobs)} ({(time.time()-t0)/60:.1f} dk)")
    D = pd.DataFrame(rows)
    atomic_write_csv(D, os.path.join(RD, f"lp_controls_{a.dataset}.csv"))

    # --- gorev duzeyi AULC karsilastirmasi (ON KAYITLI birim)
    TZ = np.trapezoid if hasattr(np, "trapezoid") else np.trapz
    U = [n for n in HYP["ultra_small"] if n in SIZES]
    g = D[D.n.isin(U)].groupby(["task", "model", "n"]).auc.mean().reset_index()

    def aulc(s):
        s = s.sort_index(); x = s.index.values.astype(float)
        return float(TZ(s.values, x) / (x[-1] - x[0]))

    A = (g.groupby(["task", "model"]).apply(lambda d: aulc(d.set_index("n").auc),
                                            include_groups=False).rename("aulc").reset_index())
    P = A.pivot_table(index="task", columns="model", values="aulc")
    rows2 = []
    for c in [m for m in LP_MODELS if m != "AGVE-LP"]:
        if c not in P:
            continue
        d = (P["AGVE-LP"] - P[c]).dropna()
        if len(d) < 2 or np.allclose(d, 0):
            continue
        rows2.append(dict(a="AGVE-LP", b=c, delta=float(d.mean()), tasks=int(len(d)),
                          win=int((d > 0).sum()), loss=int((d < 0).sum()),
                          p=float(wilcoxon(d).pvalue), dz=float(cohen_dz(d))))
    T = pd.DataFrame(rows2)
    if len(T):
        T["p_holm"] = holm(T.p)
        atomic_write_csv(T.round(6), os.path.join(RD, f"lp_tests_{a.dataset}.csv"))

    L = [f"# Etiket profili kontrolleri — {a.dataset}\n",
         "Tum modeller **ayni LP gorunumu** uzerinde, **ayni epizotlarda** calisti.\n",
         "\n## Ortalama ROC-AUC\n",
         md(D.pivot_table(index="model", columns="n", values="auc").round(4)),
         "\n\n## AGVE-LP, LP gorunumundeki klasik modelleri geciyor mu? (gorev duzeyi AULC)\n",
         md(T.round(5).set_index(["a", "b"])) if len(T) else "_(test uretilemedi)_",
         "\n\n**Yorum kurali:** fark kucuk/anlamsizsa, LP sonucundaki kazanc **ozelligin**"
         " (yardimci calisma etiketleri) kazancidir, AGVE'nin degil. Makalede transfer bolumu"
         " buna gore yazilmalidir; AGVE-LP'nin yuksek AUC'si tek basina AGVE lehine kanit"
         " olarak sunulamaz.\n"]
    open(os.path.join(RD, f"LP_CONTROL_REPORT_{a.dataset}.md"), "w").write("\n".join(L) + "\n")
    print("\n".join(L)[:3000])
    log(f"[a2] Kaydedildi: {RD}")


if __name__ == "__main__":
    main()
