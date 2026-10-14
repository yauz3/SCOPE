"""
02_learning_curve.py — ANA DENEY (E1): toplam destek n = 2..30 ogrenme egrisi.

Her (test gorevi, n, tekrar) epizodunda TUM modeller AYNI destek ve AYNI sorgu setini gorur.
n TOPLAM etiketli molekul sayisidir (yayimlanmis "k-shot" degil): n=2 -> 1+1, n=3 -> 2+1/1+2 (donusumlu),
n=4 -> 2+2, ... Tek n'lerde fazladan ornegin hangi sinifa gidecegi tekrarlar arasinda dengelenir.

Kaydedilenler (results/learning_curve/):
  metrics_<dataset>.csv      epizot x model metrikleri (+ Tanimoto yenilik bantlari, iskele yeniligi)
  predictions_<dataset>.parquet|csv.gz   HER sorgu molekulu icin tahmin (bant/iskele analizleri ve
                             istiflenmis ogrenme bunlari yeniden kullanir)
  episodes_<dataset>.csv     her epizodun destek bilesik kimlikleri (tekrarlanabilirlik)

  python scripts/02_learning_curve.py --dataset tox21 [--mode full|quick] [--jobs 8] [--resume]
"""
import argparse, os, sys, time
import numpy as np, pandas as pd
from multiprocessing import Pool

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__))))
from common import (CFG, HYP, ROOT, load, label_profile, episode_total_n, ep_rng, predict_all,
                    metrics, band_metrics, outdir, log, write_run_config, TRACK, DEFAULT_MODELS,
                    SIZES_MAIN, tanimoto_distance)

ap = argparse.ArgumentParser()
ap.add_argument("--dataset", required=True, choices=list(CFG["datasets"]))
ap.add_argument("--mode", default=os.environ.get("MODE", "full"), choices=["quick", "full"])
ap.add_argument("--sizes", default=None); ap.add_argument("--reps", type=int, default=None)
ap.add_argument("--models", default=None); ap.add_argument("--jobs", type=int, default=int(os.environ.get("JOBS", 1)))
ap.add_argument("--max-query", type=int, default=0, help=">0: sorgu setini bu boyuta indir (yalnizca hiz testi)")
ap.add_argument("--resume", action="store_true")
ap.add_argument("--tasks", default="test", choices=["test", "all"],
                help="test: on kayitli test gorevleri (varsayilan). "
                     "all: veri setinin TUM gorevleri — yalnizca YAPI track'i (hedef gorevin destek "
                     "kumesinden baska bilgi kullanmayan modeller). Transfer/on-egitimli modeller "
                     "meta-egitim bolmesi gerektirdigi icin bu modda otomatik dislanir. "
                     "Cikti ayri dosyaya yazilir (sonek _alltasks), on kayitli kosu bozulmaz.")
a = ap.parse_args()

SIZES = [int(x) for x in a.sizes.split(",")] if a.sizes else (SIZES_MAIN if a.mode == "full" else [2, 4, 10])
MODELS = a.models.split(",") if a.models else DEFAULT_MODELS
RD = outdir("learning_curve")
SUF = "" if a.tasks == "test" else "_alltasks"
MET = os.path.join(RD, f"metrics_{a.dataset}{SUF}.csv")
PRED = os.path.join(RD, f"predictions_{a.dataset}{SUF}.csv.gz")
EPI = os.path.join(RD, f"episodes_{a.dataset}{SUF}.csv")
F = load(a.dataset); TASKS = CFG["datasets"][a.dataset]["test_tasks"]
if TASKS == "auto":
    raise SystemExit(f"{a.dataset} gorevleri henuz secilmedi: once 'python scripts/00_download_data.py --with-locked'")
if a.tasks == "all":
    # GUC: on kayitli bolme yalnizca 3 (tox21) / 6 (sider) gorev birakir; gorev duzeyinde
    # Wilcoxon'un 9 gorevle ulasabilecegi en kucuk p 0.0039, Holm(x10) sonrasi 0.039 — yani
    # tek bir gorev kaybinda H1 matematiksel olarak gecemez. YAPI track'i hedef gorevin
    # destek kumesi disinda hicbir sey kullanmadigi icin tum gorevlerde kosulabilir.
    TASKS = list(range(int(CFG["datasets"][a.dataset]["n_tasks"])))
    drop = [m for m in MODELS if TRACK.get(m, "yapi") != "yapi"]
    MODELS = [m for m in MODELS if TRACK.get(m, "yapi") == "yapi"]
    if drop:
        log(f"[02] --tasks all: transfer/on-egitimli modeller dislandi: {', '.join(drop)}")


def reps_for(n):
    if a.reps:
        return a.reps
    if a.mode == "quick":
        return 3
    return HYP["reps"]["small"] if n < HYP["reps"]["large_from"] else HYP["reps"]["large"]


def run(job):
    t, n, rep = job
    y_all = F["Y"][:, t]; idx = np.where(~np.isnan(y_all))[0]; y = y_all[idx].astype(int)
    s, q = episode_total_n(y, n, ep_rng("lc", a.dataset, t, n, rep), rep)
    if s is None:
        return [], [], []
    if a.max_query and len(q) > a.max_query:
        q = ep_rng("lcq", a.dataset, t, n, rep).choice(q, a.max_query, replace=False)
    S, Q = idx[s], idx[q]; ys, yq = y[s], y[q]
    LP = label_profile(F, t)
    P, T = predict_all(F, S, Q, ys, rep, LP, MODELS)
    smax = (1 - tanimoto_distance(F["ecfp"][Q], F["ecfp"][S])).max(1)
    sup_scaf = set(F["scaffold"][S].tolist()); novel = np.array([sc not in sup_scaf for sc in F["scaffold"][Q]])
    rows, preds = [], []
    for m in MODELS:
        p = P[m]
        row = dict(dataset=a.dataset, task=t, task_name=str(F["tasks"][t]), n=n, rep=rep, model=m,
                   track=TRACK.get(m, "?"), n_support=len(S), n_query=len(Q), n_pos_support=int(ys.sum()),
                   pos_rate_query=float(yq.mean()), seconds=T[m], **metrics(yq, p, extra=True),
                   **band_metrics(yq, p, smax))
        from sklearn.metrics import roc_auc_score
        for lab, msk in [("novel_scaffold", novel), ("seen_scaffold", ~novel)]:
            row[f"auc_{lab}"] = (roc_auc_score(yq[msk], p[msk])
                                 if msk.sum() >= 10 and 0 < yq[msk].sum() < msk.sum() else np.nan)
            row[f"n_{lab}"] = int(msk.sum())
        rows.append(row)
        preds.append(pd.DataFrame(dict(dataset=a.dataset, task=t, n=n, rep=rep, model=m,
                                       cid=F["cid"][Q] if "cid" in F else Q, y=yq,
                                       p=np.round(p, 6), smax=np.round(smax, 4),
                                       novel_scaffold=novel.astype(int))))
    epi = [dict(dataset=a.dataset, task=t, n=n, rep=rep, support_rows="|".join(map(str, S.tolist())),
                support_smiles="|".join(str(x) for x in F["smiles"][S]))]
    return rows, preds, epi


def main():
    jobs = [(t, n, r) for t in TASKS for n in SIZES for r in range(reps_for(n))]
    done = set()
    rows = []
    if a.resume and os.path.exists(MET):
        old = pd.read_csv(MET); rows = old.to_dict("records")
        done = set(zip(old.task, old.n, old.rep))
        jobs = [j for j in jobs if (j[0], j[1], j[2]) not in done]
    write_run_config(RD, f"02_{a.dataset}{SUF}", dict(dataset=a.dataset, mode=a.mode, sizes=SIZES,
                                                 models=MODELS, max_query=a.max_query,
                                                 reps={n: reps_for(n) for n in SIZES}))
    log(f"[02] {a.dataset}: {len(TASKS)} gorev x n={SIZES} -> {len(jobs)} epizot ({len(done)} hazir), "
        f"{len(MODELS)} model, {a.jobs} is parcacigi")
    t0 = time.time(); preds_all = []; epis = []
    first_pred = not (a.resume and os.path.exists(PRED))
    with Pool(max(1, a.jobs)) as pool:
        for i, (r, pr, ep) in enumerate(pool.imap_unordered(run, jobs), 1):
            rows += r; preds_all += pr; epis += ep
            if i % max(1, len(jobs) // 40) == 0 or i == len(jobs):
                pd.DataFrame(rows).to_csv(MET, index=False)
                if preds_all:
                    pd.concat(preds_all).to_csv(PRED, index=False, mode="w" if first_pred else "a",
                                                header=first_pred, compression="gzip")
                    first_pred = False; preds_all = []
                if epis:
                    pd.DataFrame(epis).to_csv(EPI, index=False, mode="a",
                                              header=not os.path.exists(EPI)); epis = []
                log(f"  {i}/{len(jobs)} epizot ({(time.time()-t0)/60:.1f} dk)")
    if preds_all:
        pd.concat(preds_all).to_csv(PRED, index=False, mode="w" if first_pred else "a",
                                    header=first_pred, compression="gzip")
    if epis:
        pd.DataFrame(epis).to_csv(EPI, index=False, mode="a", header=not os.path.exists(EPI))
    d = pd.DataFrame(rows); d.to_csv(MET, index=False)
    pd.set_option("display.width", 250)
    print(d.pivot_table(index="model", columns="n", values="auc").round(3).to_string())
    log(f"[02] Kaydedildi: {MET}, {PRED}")


if __name__ == "__main__":
    main()
