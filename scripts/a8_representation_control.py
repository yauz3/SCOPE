"""
a8 — TAMAMLAYICILIK MIMARIDEN MI, TEMSILDEN MI?  Cikti: results_additional/representation_control/

a6 sunu gosterdi: AGVE varyantlarinin klasik modellerle hata korelasyonu dusuk (0.16-0.27) ve
hepsi klasik topluluga katki yapiyor. ANCAK a6'da butun AGVE varyantlari `desc` gorunumunde,
butun klasik referanslar ise ECFP/Tanimoto tabanliydi. Dolayisiyla olculen dekorelasyon
MIMARIDEN (Voronoi/stump vs agaclar) degil, TEMSILDEN (tanimlayicilar vs parmak izleri)
kaynaklaniyor olabilir. a6 bu ikisini ayiramaz.

Bu betik ayirir. Ayni `desc` gorunumu uzerinde KLASIK modeller (RF-Desc, LR-Desc, ET-Desc)
kosulur ve sorulur:

    corr(AGVE-Desc, RF-ECFP)  ile  corr(RF-Desc, RF-ECFP)  birbirine yakin mi?

  - YAKIN ise  -> dekorelasyon temsil etkisidir. "AGVE tamamlayici bir HATA YAPISINA sahip"
                  iddiasi, "tanimlayici uzayinda calismak parmak izi modellerine tamamlayicidir"
                  iddiasina iner. H3 ampirik olarak gecerli kalir ama mekanizma degisir.
  - AGVE BELIRGIN SEKILDE DAHA DUSUK ise -> dekorelasyonun bir kismi mimariye aittir.

Ayrica ayni `desc` gorunumunde AGVE-Desc vs RF-Desc dogrudan karsilastirilir: temsil sabit
tutuldugunda AGVE'nin model katkisi ne kadar? (a2'deki LP kontrolunun mantiginin aynisi.)

Epizotlar ana deneyle ayni: ep_rng("lc", ...) ve idx[] geri haritalama.

Kullanim:
  python scripts/a8_representation_control.py --dataset tox21 --tasks all --jobs 6
"""
import argparse, os, sys, time
import numpy as np, pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from multiprocessing import Pool
from scipy.stats import wilcoxon
from sklearn.ensemble import RandomForestClassifier, ExtraTreesClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from common import (CFG, HYP, load, label_profile, episode_total_n, ep_rng, predict_all, metrics,
                    outdir, log, write_run_config, md, holm, cohen_dz, CLASSICAL, atomic_write_csv)
from agve import AGVE, FROZEN_WEIGHTS

ap = argparse.ArgumentParser()
ap.add_argument("--dataset", required=True, choices=list(CFG["datasets"]))
ap.add_argument("--tasks", default="all", choices=["test", "all"])
ap.add_argument("--sizes", default="2,4,6,10,20")
ap.add_argument("--reps", type=int, default=20)
ap.add_argument("--jobs", type=int, default=int(os.environ.get("JOBS", 1)))
a = ap.parse_args()

SIZES = [int(x) for x in a.sizes.split(",")]
RD = outdir("representation_control")
F = load(a.dataset)
TASKS = (list(range(int(CFG["datasets"][a.dataset]["n_tasks"]))) if a.tasks == "all"
         else CFG["datasets"][a.dataset]["test_tasks"])
if TASKS == "auto":
    raise SystemExit(f"{a.dataset} gorevleri secilmedi")

# Ayni desc gorunumu uzerinde klasik modeller — KRITIK KONTROL
DESC_MODELS = {
    "RF-Desc": lambda r: RandomForestClassifier(300, random_state=r, n_jobs=1),
    "ET-Desc": lambda r: ExtraTreesClassifier(300, random_state=r, n_jobs=1),
    "LR-Desc": lambda r: make_pipeline(StandardScaler(), LogisticRegression(max_iter=3000)),
}


def run(job):
    t, n, rep = job
    y = F["Y"][:, t]
    ok = ~np.isnan(y)
    idx = np.where(ok)[0]
    yv = y[ok].astype(int)
    si, qi = episode_total_n(yv, n, ep_rng("lc", a.dataset, t, n, rep), rep)
    if si is None:
        return [], []
    S, Q = idx[si], idx[qi]
    ys, yq = yv[si], yv[qi]
    if len(np.unique(yq)) < 2:
        return [], []

    P = {}
    # AGVE, desc gorunumu (dondurulmus karisim)
    try:
        P["AGVE-Desc"] = AGVE(optimized="frozen", weights=tuple(FROZEN_WEIGHTS),
                              random_state=rep).fit(F["desc"][S], ys).predict_proba(F["desc"][Q])[:, 1]
    except Exception:
        pass
    # klasik modeller, AYNI desc gorunumu
    for nm, mk in DESC_MODELS.items():
        try:
            P[nm] = mk(rep).fit(F["desc"][S], ys).predict_proba(F["desc"][Q])[:, 1]
        except Exception:
            pass
    # klasik modeller, ECFP/Tanimoto gorunumleri (ana deneydeki referanslar)
    try:
        Pc, _ = predict_all(F, S, Q, ys, rep, label_profile(F, t), CLASSICAL)
        P.update({k: np.asarray(v, float) for k, v in Pc.items()})
    except Exception:
        pass

    rows = [dict(dataset=a.dataset, task=int(t), n=n, rep=rep, model=m, **metrics(yq, p))
            for m, p in P.items()]
    # hata korelasyonlari: desc-tabanli her model x ECFP-tabanli her klasik
    divs = []
    err = {m: ((p > 0.5).astype(int) != yq) for m, p in P.items()}
    for dm in ["AGVE-Desc"] + list(DESC_MODELS):
        if dm not in err or err[dm].std() == 0:
            continue
        for cm in CLASSICAL:
            if cm not in err or err[cm].std() == 0:
                continue
            divs.append(dict(dataset=a.dataset, task=int(t), n=n, rep=rep,
                             desc_model=dm, ecfp_model=cm,
                             err_corr=float(np.corrcoef(err[dm].astype(float),
                                                        err[cm].astype(float))[0, 1])))
    return rows, divs


def main():
    jobs = [(t, n, r) for t in TASKS for n in SIZES for r in range(a.reps)]
    write_run_config(RD, f"a8_{a.dataset}", dict(dataset=a.dataset, tasks=a.tasks,
                                                 n_tasks=len(TASKS), sizes=SIZES, reps=a.reps,
                                                 desc_models=list(DESC_MODELS), classical=CLASSICAL))
    log(f"[a8] {a.dataset}: {len(TASKS)} gorev x {len(SIZES)} boyut x {a.reps} tekrar "
        f"= {len(jobs)} epizot")
    rows, divs, t0 = [], [], time.time()
    with Pool(max(1, a.jobs)) as pool:
        for i, (r, d) in enumerate(pool.imap_unordered(run, jobs), 1):
            rows += r; divs += d
            if i % max(1, len(jobs) // 20) == 0 or i == len(jobs):
                log(f"  {i}/{len(jobs)} ({(time.time()-t0)/60:.1f} dk)")
    D, V = pd.DataFrame(rows), pd.DataFrame(divs)
    atomic_write_csv(D, os.path.join(RD, f"repr_perf_{a.dataset}.csv"))
    atomic_write_csv(V, os.path.join(RD, f"repr_diversity_{a.dataset}.csv"))

    EC = V.pivot_table(index="desc_model", columns="ecfp_model", values="err_corr").round(4)
    EC["ORTALAMA"] = EC.mean(1).round(4)
    EC = EC.sort_values("ORTALAMA")

    # AGVE-Desc vs klasik-desc: temsil sabitken model katkisi (gorev duzeyi AULC)
    TZ = np.trapezoid if hasattr(np, "trapezoid") else np.trapz
    U = [n for n in SIZES if n <= 10]

    def aulc(s):
        s = s.sort_index(); x = s.index.values.astype(float)
        return float(TZ(s.values, x) / (x[-1] - x[0]))

    g = D[D.n.isin(U)].groupby(["task", "model", "n"]).auc.mean().reset_index()
    A = (g.groupby(["task", "model"]).apply(lambda d: aulc(d.set_index("n").auc),
                                            include_groups=False).rename("aulc").reset_index())
    P2 = A.pivot_table(index="task", columns="model", values="aulc")
    rows2 = []
    for c in list(DESC_MODELS):
        if c not in P2 or "AGVE-Desc" not in P2:
            continue
        d = (P2["AGVE-Desc"] - P2[c]).dropna()
        if len(d) < 2 or np.allclose(d, 0):
            continue
        rows2.append(dict(a="AGVE-Desc", b=c, delta=float(d.mean()), tasks=int(len(d)),
                          win=int((d > 0).sum()), loss=int((d < 0).sum()),
                          p=float(wilcoxon(d).pvalue), dz=float(cohen_dz(d))))
    T = pd.DataFrame(rows2)
    if len(T):
        T["p_holm"] = holm(T.p)
        atomic_write_csv(T.round(6), os.path.join(RD, f"repr_tests_{a.dataset}.csv"))

    agve_m = float(EC.loc["AGVE-Desc", "ORTALAMA"]) if "AGVE-Desc" in EC.index else float("nan")
    rf_m = float(EC.loc["RF-Desc", "ORTALAMA"]) if "RF-Desc" in EC.index else float("nan")
    L = [f"# Tamamlayicilik: mimari mi, temsil mi? — {a.dataset}\n",
         f"{len(TASKS)} gorev, n = {SIZES}, {a.reps} tekrar.\n",
         "\n## 1. Hata korelasyonu — desc tabanli modeller x ECFP tabanli klasikler\n", md(EC),
         f"\n\nAGVE-Desc ortalama: **{agve_m:.4f}** · RF-Desc ortalama: **{rf_m:.4f}** · "
         f"fark: **{agve_m - rf_m:+.4f}**\n",
         "\n## 2. Temsil sabitken AGVE'nin model katkisi (gorev duzeyi AULC)\n",
         md(T.round(5).set_index(["a", "b"])) if len(T) else "_(test uretilemedi)_",
         "\n\n## 3. Ortalama ROC-AUC\n",
         md(D.pivot_table(index="model", columns="n", values="auc").round(4)
            .sort_values(max(SIZES), ascending=False)),
         "\n\n## KARAR KURALI\n",
         "- `RF-Desc` de `AGVE-Desc` kadar dusuk korelasyon veriyorsa (fark ~0): dekorelasyon "
         "**temsil** etkisidir. H3 ampirik olarak gecerli kalir, ancak mekanizma cumlesi "
         "*'tanimlayici uzayinda calismak parmak izi modellerine tamamlayicidir'* olmalidir; "
         "AGVE mimarisine atfedilemez.\n"
         "- `AGVE-Desc` belirgin sekilde daha dusukse: dekorelasyonun bir kismi **mimariye** "
         "aittir ve bu fark raporlanmalidir.\n"
         "- Bolum 2 ayrica temsil sabitken AGVE'nin saf model katkisini verir — a2'deki LP "
         "kontrolunun tanimlayici uzayindaki karsiligi.\n"]
    open(os.path.join(RD, f"REPRESENTATION_CONTROL_{a.dataset}.md"), "w").write("\n".join(L) + "\n")
    print("\n".join(L)[:3000])
    log(f"[a8] Kaydedildi: {RD}")


if __name__ == "__main__":
    main()
