"""
a9 — UC MEKANISTIK KONTROL, TEK KOSUDA.  Cikti: results_additional/mechanistic_controls/

Ayni epizotlari paylastiklari icin uc kontrol tek betikte toplanmistir:

  (A) AYNI-BILGI COK-GORUNUM TABANI.  AGVE-MV uc temsil goruyor (desc + ECFP + MACCS).
      Klasik modellere AYNI bilgiyi verirsek ne olur?
          RF-MV = mean(RF_desc, RF_ecfp, RF_maccs),  ET-MV, LR-MV ayni sekilde.
      Kritik karsilastirma: AGVE-MV - Classical-MV. Bu fark kucukse, cok-gorunum kazanci
      AGVE'ye degil, uc temsili birlikte kullanmaya aittir.

  (B) TEMSIL-ESLESIK TAMAMLAYICILIK (H3 kontrolu).  K = {RF-ECFP, ET-ECFP, LR-ECFP,
      SVM-Tanimoto} klasik tabanina esit agirlikli yumusak oylamayla sirayla eklenir:
          K+AGVE-Desc, K+RF-Desc, K+ET-Desc, K+LR-Desc, K+AGVE-MV
      Kritik karsilastirma: delta(K+AGVE-Desc) vs delta(K+RF-Desc). a8 hata korelasyonunun
      temsil kaynakli oldugunu gosterdi; bu test ayni soruyu DOGRUDAN topluluk kazanci
      uzerinden sorar. Yakinsa, H3 gecerli kalir ama mekanizma temsil kaynaklidir.

  (C) TUM-VORONOI-KAPALI (opsiyonel, --all-voronoi-off).  a7 yalnizca tanimlayici
      gorunumundeki Voronoi uzmanlarini kapatiyordu; ECFP/MACCS gorunumleri TanimotoVoronoi
      olarak kaliyordu. Tam ablasyon her gorunumde yalnizca SoftStump kullanir:
          mean(stump_desc, stump_ecfp, stump_maccs)
      MALIYET UYARISI: ECFP (2048 ozellik) uzerinde stump epizot basina ~134 s olcüldü.
      Tam kapsamda uygulanamaz; bu yuzden bu kisim AYRI bayrak ardindadir ve kucultulmus
      izgara ile (varsayilan: tek veri seti, n=4,10, 10 tekrar) kosulmalidir.

Epizotlar ana deneyle ayni: ep_rng("lc", ...) ve idx[] geri haritalama.

Kullanim:
  python scripts/a9_mechanistic_controls.py --dataset tox21 --tasks all --jobs 6
  python scripts/a9_mechanistic_controls.py --dataset tox21 --tasks all --jobs 6 \
         --all-voronoi-off --sizes 4,10 --reps 10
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
                    outdir, log, write_run_config, md, holm, cohen_dz, rank_biserial,
                    CLASSICAL, atomic_write_csv)
from agve import AGVE, TanimotoVoronoi, FROZEN_WEIGHTS

ap = argparse.ArgumentParser()
ap.add_argument("--dataset", required=True, choices=list(CFG["datasets"]))
ap.add_argument("--tasks", default="all", choices=["test", "all"])
ap.add_argument("--sizes", default="2,4,10")
ap.add_argument("--reps", type=int, default=10)
ap.add_argument("--jobs", type=int, default=int(os.environ.get("JOBS", 1)))
ap.add_argument("--all-voronoi-off", action="store_true",
                help="(C) bolumunu ekler. ECFP uzerinde stump ~134 s/epizot surer; "
                     "kucultulmus izgara ile kullanin.")
a = ap.parse_args()

SIZES = [int(x) for x in a.sizes.split(",")]
RD = outdir("mechanistic_controls")
F = load(a.dataset)
TASKS = (list(range(int(CFG["datasets"][a.dataset]["n_tasks"]))) if a.tasks == "all"
         else CFG["datasets"][a.dataset]["test_tasks"])
if TASKS == "auto":
    raise SystemExit(f"{a.dataset} gorevleri secilmedi")

VIEWS = ("desc", "ecfp", "maccs")
W_ON = tuple(FROZEN_WEIGHTS)
W_STUMP = (0.0, 0.0, 1.0)
MV_TANIMOTO_CFG = dict(alpha=-2.0, min_frac=0.25)   # agve_mv.py ile ayni (dogrulandi)

MAKERS = {
    "RF": lambda r: RandomForestClassifier(300, random_state=r, n_jobs=1),
    "ET": lambda r: ExtraTreesClassifier(300, random_state=r, n_jobs=1),
    "LR": lambda r: make_pipeline(StandardScaler(), LogisticRegression(max_iter=3000)),
}


def agve_mv(S, Q, ys, rep, voronoi=True):
    """AGVE-MV; voronoi=False ise desc gorunumunde stump-only (a7 ile ayni tanim)."""
    ps = [AGVE(optimized="frozen", weights=(W_ON if voronoi else W_STUMP),
               random_state=rep).fit(F["desc"][S], ys).predict_proba(F["desc"][Q])[:, 1]]
    for v in ("ecfp", "maccs"):
        ps.append(TanimotoVoronoi(random_state=rep, **MV_TANIMOTO_CFG)
                  .fit(F[v][S], ys).predict_proba(F[v][Q])[:, 1])
    return np.mean(ps, 0)


def run(job):
    t, n, rep = job
    y = F["Y"][:, t]
    ok = ~np.isnan(y)
    idx = np.where(ok)[0]
    yv = y[ok].astype(int)
    si, qi = episode_total_n(yv, n, ep_rng("lc", a.dataset, t, n, rep), rep)
    if si is None:
        return []
    S, Q = idx[si], idx[qi]
    ys, yq = yv[si], yv[qi]
    if len(np.unique(yq)) < 2:
        return []
    P = {}

    # --- AGVE referanslari
    try:
        P["AGVE-Desc"] = AGVE(optimized="frozen", weights=W_ON, random_state=rep
                              ).fit(F["desc"][S], ys).predict_proba(F["desc"][Q])[:, 1]
        P["AGVE-MV"] = agve_mv(S, Q, ys, rep, True)
    except Exception:
        pass

    # --- (A) klasik tek-gorunum ve cok-gorunum
    for fam, mk in MAKERS.items():
        per = {}
        for v in VIEWS:
            try:
                per[v] = mk(rep).fit(F[v][S], ys).predict_proba(F[v][Q])[:, 1]
            except Exception:
                pass
        if "desc" in per:
            P[f"{fam}-Desc"] = per["desc"]
        if len(per) == len(VIEWS):
            P[f"{fam}-MV"] = np.mean([per[v] for v in VIEWS], 0)
    if all(f"{f}-MV" in P for f in MAKERS):
        P["Classical-MV"] = np.mean([P[f"{f}-MV"] for f in MAKERS], 0)

    # --- K: ana deneydeki klasik taban
    try:
        Pc, _ = predict_all(F, S, Q, ys, rep, label_profile(F, t), CLASSICAL)
        Pc = {k: np.asarray(v, float) for k, v in Pc.items()}
        P.update(Pc)
        K = np.mean([Pc[m] for m in CLASSICAL], 0)
        P["K"] = K
        # --- (B) temsil-eslesik topluluk kontrolu
        for add in ["AGVE-Desc", "RF-Desc", "ET-Desc", "LR-Desc", "AGVE-MV"]:
            if add in P:
                P[f"K+{add}"] = (K * len(CLASSICAL) + P[add]) / (len(CLASSICAL) + 1)
    except Exception:
        pass

    # --- (C) tum-Voronoi-kapali (pahali)
    if a.all_voronoi_off:
        try:
            ps = [AGVE(optimized="frozen", weights=W_STUMP, random_state=rep
                       ).fit(F[v][S], ys).predict_proba(F[v][Q])[:, 1] for v in VIEWS]
            P["AGVE-MV(tum-Voronoi-kapali)"] = np.mean(ps, 0)
        except Exception:
            pass

    return [dict(dataset=a.dataset, task=int(t), n=n, rep=rep, model=m, **metrics(yq, p))
            for m, p in P.items()]


def main():
    jobs = [(t, n, r) for t in TASKS for n in SIZES for r in range(a.reps)]
    write_run_config(RD, f"a9_{a.dataset}", dict(dataset=a.dataset, tasks=a.tasks,
                                                 n_tasks=len(TASKS), sizes=SIZES, reps=a.reps,
                                                 all_voronoi_off=a.all_voronoi_off,
                                                 views=list(VIEWS), classical=CLASSICAL))
    log(f"[a9] {a.dataset}: {len(TASKS)} gorev x {len(SIZES)} boyut x {a.reps} tekrar "
        f"= {len(jobs)} epizot" + (" (+tum-Voronoi-kapali)" if a.all_voronoi_off else ""))
    rows, t0 = [], time.time()
    with Pool(max(1, a.jobs)) as pool:
        for i, r in enumerate(pool.imap_unordered(run, jobs), 1):
            rows += r
            if i % max(1, len(jobs) // 20) == 0 or i == len(jobs):
                log(f"  {i}/{len(jobs)} ({(time.time()-t0)/60:.1f} dk)")
    D = pd.DataFrame(rows)
    atomic_write_csv(D, os.path.join(RD, f"mechanistic_{a.dataset}.csv"))

    TZ = np.trapezoid if hasattr(np, "trapezoid") else np.trapz
    U = [n for n in SIZES if n <= 10]

    def aulc(s):
        s = s.sort_index(); x = s.index.values.astype(float)
        return float(TZ(s.values, x) / (x[-1] - x[0])) if len(s) > 1 else float(s.iloc[0])

    g = D[D.n.isin(U)].groupby(["task", "model", "n"]).auc.mean().reset_index()
    A = (g.groupby(["task", "model"]).apply(lambda d: aulc(d.set_index("n").auc),
                                            include_groups=False).rename("aulc").reset_index())
    P2 = A.pivot_table(index="task", columns="model", values="aulc")

    def test(x, y, grp):
        if x not in P2 or y not in P2:
            return None
        d = (P2[x] - P2[y]).dropna()
        if len(d) < 2 or np.allclose(d, 0):
            return None
        return dict(grup=grp, a=x, b=y, delta=float(d.mean()), tasks=int(len(d)),
                    win=int((d > 0).sum()), loss=int((d < 0).sum()),
                    p=float(wilcoxon(d).pvalue), dz=float(cohen_dz(d)),
                    rb=float(rank_biserial(d, np.zeros(len(d)))))

    pairs = []
    for c in ["Classical-MV", "RF-MV", "ET-MV", "LR-MV"]:
        pairs.append(("AGVE-MV", c, "A: ayni-bilgi cok-gorunum"))
    for add in ["AGVE-Desc", "RF-Desc", "ET-Desc", "LR-Desc", "AGVE-MV"]:
        pairs.append((f"K+{add}", "K", "B: topluluk kazanci"))
    pairs.append(("K+AGVE-Desc", "K+RF-Desc", "B: KRITIK — AGVE mi temsil mi"))
    if a.all_voronoi_off:
        pairs.append(("AGVE-MV", "AGVE-MV(tum-Voronoi-kapali)", "C: tum-Voronoi-kapali"))
    T = pd.DataFrame([r for r in (test(x, y, g_) for x, y, g_ in pairs) if r])
    if len(T):
        T["p_holm"] = holm(T.p)
        atomic_write_csv(T.round(6), os.path.join(RD, f"mechanistic_tests_{a.dataset}.csv"))

    L = [f"# Mekanistik kontroller — {a.dataset}\n",
         f"{len(TASKS)} gorev, n = {SIZES}, {a.reps} tekrar. Epizotlar ana deneyle ayni.\n",
         "\n## Ortalama ROC-AUC\n",
         md(D.pivot_table(index="model", columns="n", values="auc").round(4)
            .sort_values(max(SIZES), ascending=False)),
         "\n\n## Gorev duzeyi AULC testleri\n",
         md(T.round(5).set_index(["grup", "a", "b"])) if len(T) else "_(test uretilemedi)_",
         "\n\n## KARAR KURALLARI\n",
         "**A — ayni-bilgi cok-gorunum.** `AGVE-MV − Classical-MV` kucukse, cok-gorunum kazanci "
         "uc temsili birlikte kullanmaya aittir, AGVE mimarisine degil. O durumda makalenin "
         "katki cumlesi *'dondurulmus, yorumlanabilir bir modelde cok-gorunum butunlestirme'* "
         "olarak kalir ama 'AGVE daha iyi ogreniyor' denemez.\n\n"
         "**B — temsil-eslesik tamamlayicilik.** `K+AGVE-Desc` ile `K+RF-Desc` yakinsa, H3 "
         "gecerlidir ancak mekanizma **temsil** kaynaklidir; AGVE'ye atfedilemez. a8 bunu hata "
         "korelasyonu uzerinden gostermisti, bu test dogrudan topluluk kazanci uzerinden sorar.\n\n"
         "**C — tum-Voronoi-kapali.** Fark sifira yakinsa, Voronoi geometrisi performansin "
         "kaynagi degildir ve makale cok-gorunum/yorumlanabilirlik uzerine konumlandirilmalidir.\n"]
    open(os.path.join(RD, f"MECHANISTIC_CONTROLS_{a.dataset}.md"), "w").write("\n".join(L) + "\n")
    print("\n".join(L)[:3500])
    log(f"[a9] Kaydedildi: {RD}")


if __name__ == "__main__":
    main()
