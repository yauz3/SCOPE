"""
a7 — VORONOI ANAHTARI (voronoi = True / False).  Cikti: results_additional/voronoi_switch/

TANIM (a5 ile BIREBIR AYNI mantik, yeni bir sey tanimlanmiyor):
    voronoi=True   -> karisim agirliklari (0.575, 0.125, 0.300)  = a5'teki "AGVE-tam"
    voronoi=False  -> karisim agirliklari (0.0,   0.0,   1.0  )  = a5'teki "yalniz-stump"
Uzman konfigurasyonlari her iki durumda da DONDURULMUS halde kalir; yalnizca tanimlayici
(desc) gorunumundeki iki yumusak-Voronoi uzmani (FW ve tam-Voronoi) devre disi birakilir.
Bu yuzden a5'in yeniden kosulmasina gerek YOKTUR; a7 ayni ablasyonu klasik referanslarla
ayni epizotlarda olcer.

ADLANDIRMA UYARISI (makaleye aynen gecmeli): AGVE-MV'de ECFP ve MACCS gorunumleri
TanimotoVoronoi kullanir ve bu anahtar onlara DOKUNMAZ. Dolayisiyla dogru ifade
"tanimlayici gorunumundeki yumusak-Voronoi uzmanlari devre disi"dir; "Voronoi tamamen
kapali" DEGILDIR.

EPIZOTLAR: ana deneyle ayni tohum (ep_rng("lc", ...)) ve ayni indis uzayi (idx[] ile geri
haritalama) kullanilir, boylece sonuclar 39 gorevlik kosudaki RF/ET/LR/SVM sayilariyla
dogrudan eslesir. a5 farkli bir tohum oneki kullaniyordu; bu bir ORNEKLEM farkidir,
mantik farki degildir, ve a5'in kendi ic karsilastirmalarini gecersiz kilmaz.

Kullanim:
  python scripts/a7_voronoi_switch.py --dataset tox21 --tasks all --jobs 6
  python scripts/a7_voronoi_switch.py --dataset tox21 --tasks all --jobs 6 --with-mv   # MV cifti de
"""
import argparse, os, sys, time
import numpy as np, pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from multiprocessing import Pool
from scipy.stats import wilcoxon
from common import (CFG, HYP, load, label_profile, episode_total_n, ep_rng, predict_all, metrics,
                    outdir, log, write_run_config, md, holm, cohen_dz, rank_biserial,
                    CLASSICAL, atomic_write_csv)
from agve import AGVE, AGVEMultiView, TanimotoVoronoi, FROZEN_WEIGHTS

ap = argparse.ArgumentParser()
ap.add_argument("--dataset", required=True, choices=list(CFG["datasets"]))
ap.add_argument("--tasks", default="all", choices=["test", "all"],
                help="all: veri setinin TUM gorevleri (tox21 12, sider 27) — 39 gorevlik ana "
                     "kosuyla ayni kapsam. test: yalnizca on kayitli test gorevleri.")
ap.add_argument("--sizes", default="2,4,6,10,20",
                help="Tam ogrenme egrisi (13 boyut) bu deney icin gereksiz pahalidir; anahtarin "
                     "etkisi n ile duzgun degisiyorsa 5 nokta yeterlidir.")
ap.add_argument("--reps", type=int, default=20)
ap.add_argument("--jobs", type=int, default=int(os.environ.get("JOBS", 1)))
ap.add_argument("--with-mv", action="store_true",
                help="AGVE-MV icin de True/False cifti kosar (desc gorunumu anahtarlanir, "
                     "Tanimoto gorunumleri degismez). Maliyeti kabaca ikiye katlar.")
a = ap.parse_args()

SIZES = [int(x) for x in a.sizes.split(",")]
RD = outdir("voronoi_switch")
F = load(a.dataset)
if a.tasks == "all":
    TASKS = list(range(int(CFG["datasets"][a.dataset]["n_tasks"])))
else:
    TASKS = CFG["datasets"][a.dataset]["test_tasks"]
    if TASKS == "auto":
        raise SystemExit(f"{a.dataset} gorevleri secilmedi")

W_ON = tuple(FROZEN_WEIGHTS)      # (0.575, 0.125, 0.300)
# agve/agve_mv.py, optimized truthy dalinda bu degerleri kullanir:
MV_TANIMOTO_CFG = dict(alpha=-2.0, min_frac=0.25)
W_OFF = (0.0, 0.0, 1.0)           # yalnizca SoftStump


def mv(Xv, S, Q, ys, rep, voronoi):
    """AGVE-MV; desc gorunumu anahtarlanir, ECFP/MACCS TanimotoVoronoi degismez."""
    # AGVEMultiView'in desc gorunumu agirlik parametresi almadigi icin MV'yi gorunum
    # olasiliklarini ortalayarak kuruyoruz. Tanimoto gorunumleri AGVEMultiView'in
    # KENDI kullandigi konfigurasyonla kurulmalidir (agve/agve_mv.py icinde sabit
    # yazilmis alpha=-2.0, min_frac=0.25); FROZEN_TANIMOTO kullanmak farkli bir
    # model uretir (dogrulandi: maks fark 0.047).
    p_desc = AGVE(optimized="frozen", weights=(W_ON if voronoi else W_OFF),
                  random_state=rep).fit(Xv["desc"][S], ys).predict_proba(Xv["desc"][Q])[:, 1]
    ps = [p_desc]
    for v in ("ecfp", "maccs"):
        tv = TanimotoVoronoi(random_state=rep, **MV_TANIMOTO_CFG)
        ps.append(tv.fit(Xv[v][S], ys).predict_proba(Xv[v][Q])[:, 1])
    return np.mean(ps, 0)


def run(job):
    t, n, rep = job
    y = F["Y"][:, t]
    ok = ~np.isnan(y)
    idx = np.where(ok)[0]
    yv = y[ok].astype(int)
    rng = ep_rng("lc", a.dataset, t, n, rep)          # ana deneyle AYNI epizot
    si, qi = episode_total_n(yv, n, rng, rep)
    if si is None:
        return []
    S, Q = idx[si], idx[qi]                            # ORIJINAL indis uzayina geri haritala
    ys, yq = yv[si], yv[qi]
    if len(np.unique(yq)) < 2:
        return []
    out = []
    X = F["desc"]
    for lbl, w in [("AGVE-Desc(voronoi=True)", W_ON), ("AGVE-Desc(voronoi=False)", W_OFF)]:
        t0 = time.time()
        try:
            p = AGVE(optimized="frozen", weights=w,
                     random_state=rep).fit(X[S], ys).predict_proba(X[Q])[:, 1]
        except Exception:
            continue
        out.append(dict(dataset=a.dataset, task=int(t), n=n, rep=rep, model=lbl,
                        seconds=time.time() - t0, **metrics(yq, p)))
    if a.with_mv:
        Xv = {v: F[v] for v in ("desc", "ecfp", "maccs")}
        for lbl, vor in [("AGVE-MV(voronoi=True)", True), ("AGVE-MV(voronoi=False)", False)]:
            t0 = time.time()
            try:
                p = mv(Xv, S, Q, ys, rep, vor)
            except Exception:
                continue
            out.append(dict(dataset=a.dataset, task=int(t), n=n, rep=rep, model=lbl,
                            seconds=time.time() - t0, **metrics(yq, p)))
    # klasik referanslar: ayni epizot, ayni cagri yolu
    LP = label_profile(F, t)
    try:
        Pc, Tc = predict_all(F, S, Q, ys, rep, LP, CLASSICAL)
        for m_, p in Pc.items():
            out.append(dict(dataset=a.dataset, task=int(t), n=n, rep=rep, model=m_,
                            seconds=Tc[m_], **metrics(yq, np.asarray(p, float))))
    except Exception:
        pass
    return out


def main():
    jobs = [(t, n, r) for t in TASKS for n in SIZES for r in range(a.reps)]
    write_run_config(RD, f"a7_{a.dataset}", dict(dataset=a.dataset, tasks=a.tasks,
                                                 n_tasks=len(TASKS), sizes=SIZES, reps=a.reps,
                                                 with_mv=a.with_mv, classical=CLASSICAL,
                                                 weights_on=list(W_ON), weights_off=list(W_OFF),
                                                 equivalent_to="a5: AGVE-tam / yalniz-stump"))
    log(f"[a7] {a.dataset}: {len(TASKS)} gorev x {len(SIZES)} boyut x {a.reps} tekrar "
        f"= {len(jobs)} epizot" + (" (+MV cifti)" if a.with_mv else ""))
    rows, t0 = [], time.time()
    with Pool(max(1, a.jobs)) as pool:
        for i, r in enumerate(pool.imap_unordered(run, jobs), 1):
            rows += r
            if i % max(1, len(jobs) // 20) == 0 or i == len(jobs):
                log(f"  {i}/{len(jobs)} ({(time.time()-t0)/60:.1f} dk)")
    D = pd.DataFrame(rows)
    atomic_write_csv(D, os.path.join(RD, f"voronoi_switch_{a.dataset}.csv"))

    TZ = np.trapezoid if hasattr(np, "trapezoid") else np.trapz
    U = [n for n in SIZES if n <= 10]

    def aulc(s):
        s = s.sort_index(); x = s.index.values.astype(float)
        return float(TZ(s.values, x) / (x[-1] - x[0]))

    g = D[D.n.isin(U)].groupby(["task", "model", "n"]).auc.mean().reset_index()
    A = (g.groupby(["task", "model"]).apply(lambda d: aulc(d.set_index("n").auc),
                                            include_groups=False).rename("aulc").reset_index())
    P = A.pivot_table(index="task", columns="model", values="aulc")

    def test(x, y):
        if x not in P or y not in P:
            return None
        d = (P[x] - P[y]).dropna()
        if len(d) < 2 or np.allclose(d, 0):
            return None
        return dict(a=x, b=y, delta=float(d.mean()), tasks=int(len(d)),
                    win=int((d > 0).sum()), loss=int((d < 0).sum()),
                    p=float(wilcoxon(d).pvalue), dz=float(cohen_dz(d)),
                    rb=float(rank_biserial(d, np.zeros(len(d)))))

    pairs = [("AGVE-Desc(voronoi=True)", "AGVE-Desc(voronoi=False)")]
    if a.with_mv:
        pairs.append(("AGVE-MV(voronoi=True)", "AGVE-MV(voronoi=False)"))
    for side in ["AGVE-Desc(voronoi=True)", "AGVE-Desc(voronoi=False)"] + (
            ["AGVE-MV(voronoi=True)", "AGVE-MV(voronoi=False)"] if a.with_mv else []):
        pairs += [(side, c) for c in CLASSICAL]
    T = pd.DataFrame([r for r in (test(x, y) for x, y in pairs) if r])
    if len(T):
        T["p_holm"] = holm(T.p)
        atomic_write_csv(T.round(6), os.path.join(RD, f"voronoi_tests_{a.dataset}.csv"))

    L = [f"# Voronoi anahtari — {a.dataset}\n",
         f"{len(TASKS)} gorev, n = {SIZES}, {a.reps} tekrar. Epizotlar ana deneyle ayni.\n",
         "`voronoi=True` = agirliklar (0.575, 0.125, 0.300) = a5'teki **AGVE-tam**. "
         "`voronoi=False` = (0, 0, 1) = a5'teki **yalniz-stump**. Uzman konfigurasyonlari "
         "dondurulmus; yalnizca tanimlayici gorunumundeki Voronoi uzmanlari kapatiliyor "
         "(ECFP/MACCS gorunumlerindeki TanimotoVoronoi DEGISMEZ).\n",
         "\n## Ortalama ROC-AUC\n",
         md(D.pivot_table(index="model", columns="n", values="auc").round(4)
            .sort_values(max(SIZES), ascending=False)),
         "\n\n## Gorev duzeyi AULC testleri\n",
         md(T.round(5).set_index(["a", "b"])) if len(T) else "_(test uretilemedi)_",
         "\n\n## Nasil yazilmali\n",
         "- Anahtarin etkisi **alana gore degisiyorsa** (a5'te Tox21 ile SIDER zit yondeydi), "
         "bu bir 'Voronoi gereksiz' bulgusu DEGILDIR; sabit karisimin alan belirsizligi "
         "altindaki tercih edilebilirligini destekler.\n"
         "- Her iki ayarda da klasik referanslara karsi delta raporlanmali: okuyucu, anahtarin "
         "AGVE'yi klasiklerin altina dusurup dusurmedigini gormek ister.\n"]
    open(os.path.join(RD, f"VORONOI_SWITCH_{a.dataset}.md"), "w").write("\n".join(L) + "\n")
    print("\n".join(L)[:3000])
    log(f"[a7] Kaydedildi: {RD}")


if __name__ == "__main__":
    main()
