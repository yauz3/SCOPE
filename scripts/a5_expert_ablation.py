"""
a5 — UZMAN (BILESEN) ABLASYONU.  Cikti: results_additional/expert_ablation/

Neden gerekli: mevcut deney setinde GORUNUM ablasyonu var (desc / ECFP / MACCS ve ikili
birlesimleri) ama MIMARI ablasyon yok. AGVE uc uzmanin karisimi:

    P = w_FW * P_FW  +  w_full * P_full  +  w_stump * P_stump      w = (0.575, 0.125, 0.300)

Hicbir deney bu uc bilesenin kimyasal veride ne kadar katkida bulundugunu olcmuyor.
Bir yontem makalesinde hakemin soracagi ilk ablasyon budur, ve ozellikle kritiktir:
SoftStump'in agirligi 0.300'dur; eger tek basina stump performansin cogunu acikliyorsa
"soft-Voronoi" anlatisi coker. Bunu hakem sormadan once kendimiz olcmeliyiz.

Tasarim: uzman KONFIGURASYONLARI dondurulmus halde birakilir (optimized="frozen"), yalnizca
karisim agirliklari degistirilir. AGVEv51 agirliklari kendisi normalize eder (w / w.sum()),
yani (1,0,0) saf FW demektir. Epizotlar ana deneyle AYNI tohumdan uretilir (ep_rng).

Gorunum: tanimlayici (desc). Uzman ayrisimi bu gorunumde tanimlidir; ECFP/MACCS gorunumleri
TanimotoVoronoi kullanir ve ayni uc-uzman yapisina sahip degildir.

Kullanim:
  python scripts/a5_expert_ablation.py --dataset tox21 --jobs 8
  python scripts/a5_expert_ablation.py --dataset sider --mode quick --jobs 4
"""
import argparse, os, sys, time
import numpy as np, pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from multiprocessing import Pool
from scipy.stats import wilcoxon
from common import (CFG, HYP, load, episode_total_n, ep_rng, metrics, outdir, log,
                    write_run_config, md, holm, cohen_dz, SIZES_MAIN, atomic_write_csv)
from agve import AGVE, FROZEN_WEIGHTS

ap = argparse.ArgumentParser()
ap.add_argument("--dataset", required=True, choices=list(CFG["datasets"]))
ap.add_argument("--mode", default=os.environ.get("MODE", "full"), choices=["quick", "full"])
ap.add_argument("--sizes", default=None)
ap.add_argument("--reps", type=int, default=None)
ap.add_argument("--jobs", type=int, default=int(os.environ.get("JOBS", 1)))
a = ap.parse_args()

SIZES = [int(x) for x in a.sizes.split(",")] if a.sizes else (SIZES_MAIN if a.mode == "full" else [2, 4, 10])
RD = outdir("expert_ablation")
F = load(a.dataset)
TASKS = CFG["datasets"][a.dataset]["test_tasks"]
if TASKS == "auto":
    raise SystemExit(f"{a.dataset} gorevleri secilmedi: once scripts/00_download_data.py --with-locked")

wF, wV, wS = FROZEN_WEIGHTS
# Agirliklar normalize edildigi icin oran korunur; sifir = o uzman tamamen kapali.
VARIANTS = {
    "AGVE-tam":        FROZEN_WEIGHTS,        # dondurulmus karisim (referans)
    "yalniz-FW":       (1.0, 0.0, 0.0),       # yalnizca ozellik-yonlu soft-Voronoi
    "yalniz-tamVor":   (0.0, 1.0, 0.0),       # yalnizca tam-boyutlu soft-Voronoi
    "yalniz-stump":    (0.0, 0.0, 1.0),       # yalnizca SoftStump  <-- kritik kontrol
    "FW+tamVor":       (wF, wV, 0.0),         # stump cikarildi
    "FW+stump":        (wF, 0.0, wS),         # tam-Voronoi cikarildi
    "tamVor+stump":    (0.0, wV, wS),         # FW cikarildi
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
    rng = ep_rng(a.dataset, t, n, rep)           # ana deneyle AYNI epizot
    si, qi = episode_total_n(yv, n, rng, rep)
    if si is None:
        return []
    X = F["desc"][idx]
    S, Q, ys, yq = X[si], X[qi], yv[si], yv[qi]
    out = []
    for name, w in VARIANTS.items():
        t0 = time.time()
        try:
            p = AGVE(optimized="frozen", weights=w,
                     random_state=rep).fit(S, ys).predict_proba(Q)[:, 1]
        except Exception:
            continue
        out.append(dict(dataset=a.dataset, task=int(t), n=n, rep=rep, model=name,
                        seconds=time.time() - t0, **metrics(yq, p)))
    return out


def main():
    jobs = [(t, n, r) for t in TASKS for n in SIZES for r in range(reps_for(n))]
    write_run_config(RD, f"a5_{a.dataset}", dict(dataset=a.dataset, mode=a.mode, sizes=SIZES,
                                                 variants={k: list(v) for k, v in VARIANTS.items()},
                                                 frozen_weights=list(FROZEN_WEIGHTS),
                                                 reps={n: reps_for(n) for n in SIZES}))
    log(f"[a5] {a.dataset}: {len(jobs)} epizot x {len(VARIANTS)} varyant (desc gorunumu)")
    rows, t0 = [], time.time()
    with Pool(max(1, a.jobs)) as pool:
        for i, r in enumerate(pool.imap_unordered(run, jobs), 1):
            rows += r
            if i % max(1, len(jobs) // 20) == 0 or i == len(jobs):
                log(f"  {i}/{len(jobs)} ({(time.time()-t0)/60:.1f} dk)")
    D = pd.DataFrame(rows)
    atomic_write_csv(D, os.path.join(RD, f"expert_ablation_{a.dataset}.csv"))

    TZ = np.trapezoid if hasattr(np, "trapezoid") else np.trapz
    U = [n for n in HYP["ultra_small"] if n in SIZES]

    def aulc(s):
        s = s.sort_index(); x = s.index.values.astype(float)
        return float(TZ(s.values, x) / (x[-1] - x[0]))

    g = D[D.n.isin(U)].groupby(["task", "model", "n"]).auc.mean().reset_index()
    A = (g.groupby(["task", "model"]).apply(lambda d: aulc(d.set_index("n").auc),
                                            include_groups=False).rename("aulc").reset_index())
    P = A.pivot_table(index="task", columns="model", values="aulc")
    rows2 = []
    for c in [m for m in VARIANTS if m != "AGVE-tam"]:
        if c not in P:
            continue
        d = (P["AGVE-tam"] - P[c]).dropna()
        if len(d) < 2 or np.allclose(d, 0):
            continue
        rows2.append(dict(a="AGVE-tam", b=c, delta=float(d.mean()), tasks=int(len(d)),
                          win=int((d > 0).sum()), loss=int((d < 0).sum()),
                          p=float(wilcoxon(d).pvalue), dz=float(cohen_dz(d))))
    T = pd.DataFrame(rows2)
    if len(T):
        T["p_holm"] = holm(T.p)
        atomic_write_csv(T.round(6), os.path.join(RD, f"expert_tests_{a.dataset}.csv"))

    L = [f"# Uzman (bilesen) ablasyonu — {a.dataset}\n",
         f"Dondurulmus karisim: w_FW={wF}, w_tamVor={wV}, w_stump={wS}. Uzman konfigurasyonlari "
         f"DEGISTIRILMEDI; yalnizca karisim agirliklari. Gorunum: tanimlayici (desc).\n",
         "\n## Ortalama ROC-AUC\n",
         md(D.pivot_table(index="model", columns="n", values="auc").round(4)
            .sort_values(max(SIZES), ascending=False)),
         "\n\n## Tam karisim eksi varyant (gorev duzeyi AULC)\n",
         md(T.round(5).set_index(["a", "b"])) if len(T) else "_(test uretilemedi)_",
         "\n\n## Nasil okunmali\n",
         "- `yalniz-stump` tam karisima yakinsa, performansin cogu basit esik kurallarindan "
         "geliyordur ve soft-Voronoi anlatisi zayiflar. Bu, makalenin en savunmasiz noktasidir; "
         "hakem sormadan once olculmelidir.\n"
         "- `FW+tamVor` (stump cikarilmis) tam karisima yakinsa, stump yalnizca duzenlilestirici "
         "rol oynuyordur.\n"
         "- Pozitif ve buyuk bir `delta`, o bilesenin gercekten gerekli oldugunu gosterir.\n"]
    open(os.path.join(RD, f"EXPERT_ABLATION_{a.dataset}.md"), "w").write("\n".join(L) + "\n")
    print("\n".join(L)[:3000])
    log(f"[a5] Kaydedildi: {RD}")


if __name__ == "__main__":
    main()
