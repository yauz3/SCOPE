"""
03_published_protocols.py — E3/E4: yayimlanmis protokollerin birebir tekrari.
  --protocol fsgcvtr : Torres ve ark., Pattern Recognition 166 (2025). k in {5,10} (k poz + k neg);
                       sorgu = gorevin kalan TUM etiketli molekulleri; 30 destek seti.
  --protocol metamol : Yi ve ark., Brief Bioinform 26(4) bbaf408 (2025). k in {1,3,5,10};
                       sorgu = 8 poz + 8 neg; test gorevi basina 20 bolum.
Bu betik ANA ogrenme egrisinden AYRI tutulur: "yayimlanmis sayilarla farkli destek tanimi
karsilastirildi" elestirisini onlemek icin.
  python scripts/03_published_protocols.py --protocol fsgcvtr --dataset tox21 [--jobs 8] [--resume]
"""
import argparse, os, sys, time
import numpy as np, pandas as pd
from multiprocessing import Pool
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import (CFG, load, label_profile, episode_per_class, ep_rng, predict_all, metrics,
                    band_metrics, outdir, log, write_run_config, TRACK, DEFAULT_MODELS, tanimoto_distance,
                    ShardWriter, atomic_write_csv)

ap = argparse.ArgumentParser()
ap.add_argument("--protocol", required=True, choices=["fsgcvtr", "metamol"])
ap.add_argument("--dataset", required=True, choices=list(CFG["datasets"]))
ap.add_argument("--mode", default=os.environ.get("MODE", "full"), choices=["quick", "full"])
ap.add_argument("--models", default=None); ap.add_argument("--jobs", type=int, default=int(os.environ.get("JOBS", 1)))
ap.add_argument("--shots", default=None); ap.add_argument("--reps", type=int, default=None)
ap.add_argument("--resume", action="store_true")
a = ap.parse_args()
P = CFG["protocols"][a.protocol]
SHOTS = [int(x) for x in a.shots.split(",")] if a.shots else P["shots"]
REPS = a.reps or (3 if a.mode == "quick" else P["reps"])
QCAP = 500 if a.mode == "quick" else 0
MODELS = a.models.split(",") if a.models else DEFAULT_MODELS
RD = outdir("published_protocols")
OUT = os.path.join(RD, f"{a.protocol}_{a.dataset}.csv")
PRED = os.path.join(RD, f"predictions_{a.protocol}_{a.dataset}.csv.gz")
F = load(a.dataset); TASKS = CFG["datasets"][a.dataset]["test_tasks"]


def run(job):
    t, k, r = job
    y_all = F["Y"][:, t]; idx = np.where(~np.isnan(y_all))[0]; y = y_all[idx].astype(int)
    rng = ep_rng(a.protocol, a.dataset, t, k, r)
    s, q = episode_per_class(y, k, rng)
    if s is None:
        return [], []
    if a.protocol == "metamol":
        rest = q; rp, rn = rest[y[rest] == 1], rest[y[rest] == 0]
        qs = P.get("query", 16) // 2
        if len(rp) < qs or len(rn) < qs:
            return [], []
        q = np.r_[rng.choice(rp, qs, replace=False), rng.choice(rn, qs, replace=False)]
    elif QCAP and len(q) > QCAP:
        q = rng.choice(q, QCAP, replace=False)
    S, Q = idx[s], idx[q]; ys, yq = y[s], y[q]
    Pm, Tm = predict_all(F, S, Q, ys, r, label_profile(F, t), MODELS)
    smax = (1 - tanimoto_distance(F["ecfp"][Q], F["ecfp"][S])).max(1)
    rows, preds = [], []
    for m in MODELS:
        row = dict(protocol=a.protocol, dataset=a.dataset, task=t, task_name=str(F["tasks"][t]), k=k,
                   rep=r, model=m, track=TRACK.get(m, "?"), n_support=len(S), n_query=len(Q),
                   seconds=Tm[m], **metrics(yq, Pm[m], extra=True))
        if a.protocol == "fsgcvtr":
            row.update(band_metrics(yq, Pm[m], smax))
        rows.append(row)
        preds.append(pd.DataFrame(dict(protocol=a.protocol, dataset=a.dataset, task=t, k=k, rep=r,
                                       model=m, cid=F["cid"][Q], y=yq, p=np.round(Pm[m], 6),
                                       smax=np.round(smax, 4))))
    return rows, preds


def main():
    jobs = [(t, k, r) for t in TASKS for k in SHOTS for r in range(REPS)]
    rows, done = [], set()
    if a.resume and os.path.exists(OUT):
        old = pd.read_csv(OUT); rows = old.to_dict("records"); done = set(zip(old.task, old.k, old.rep))
        jobs = [j for j in jobs if j not in done]
    write_run_config(RD, f"03_{a.protocol}_{a.dataset}", dict(protocol=a.protocol, dataset=a.dataset,
                                                              shots=SHOTS, reps=REPS, models=MODELS, mode=a.mode))
    log(f"[03] {a.protocol}/{a.dataset}: {len(jobs)} epizot, {len(MODELS)} model")
    t0 = time.time(); buf = []
    pw = ShardWriter(PRED, resume=a.resume)   # atomik parcalar; bkz. common.ShardWriter
    with Pool(max(1, a.jobs)) as pool:
        for i, (r, pr) in enumerate(pool.imap_unordered(run, jobs), 1):
            rows += r; buf += pr
            if i % max(1, len(jobs) // 20) == 0 or i == len(jobs):
                atomic_write_csv(pd.DataFrame(rows), OUT)
                if buf:
                    pw.write(pd.concat(buf)); buf = []
                log(f"  {i}/{len(jobs)} ({(time.time()-t0)/60:.1f} dk)")
    if buf:
        pw.write(pd.concat(buf))
    pw.finalize()
    d = pd.DataFrame(rows); atomic_write_csv(d, OUT)
    pd.set_option("display.width", 220)
    print(d.pivot_table(index="model", columns="k", values="auc").round(4).to_string())
    log(f"[03] Kaydedildi: {OUT}")


if __name__ == "__main__":
    main()
