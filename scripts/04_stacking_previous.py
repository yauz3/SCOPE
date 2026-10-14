"""
04_stacking.py — E8/E9: tamamlayicilik (complementarity) deneyi.

Soru: AGVE, klasik ogrenicilerin tasimadigi ek tahmin bilgisi tasiyor mu?
Tasarim (sizinti yok):
  * Meta-ogrenici (L2 lojistik regresyon) YALNIZCA META-EGITIM gorevlerinde egitilir
    (Tox21 gorev 0-8, SIDER 0-20). Test gorevlerinde YENIDEN EGITILMEZ, sadece cikarim yapar.
  * Meta-ozellikler: taban modellerin sorgu olasiliklarinin logit'i (+ istege bagli destek boyutu).
  * Stack-K  : RF + ET + LR + SVM            (yalnizca klasik)
  * Stack-KA : RF + ET + LR + SVM + AGVE-MV  (tek fark AGVE)
  * SoftVote karsilastirmasi ve bir-model-disarida-birak (LOMO) ablasyonu da uretilir.
Cesitlilik olcutleri: tahmin ve hata korelasyonu, anlasmazlik, cift-hata, Q-istatistigi.

  python scripts/04_stacking.py --dataset tox21 [--mode full|quick] [--jobs 8] [--sizes 4,6,10]
Cikti: results/stacking/
"""
import argparse, os, sys, time, json, itertools
import numpy as np, pandas as pd
from multiprocessing import Pool
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import (CFG, HYP, load, label_profile, episode_total_n, ep_rng, predict_all, metrics,
                    outdir, log, write_run_config, holm, cohen_dz, md, SIZES_MAIN, atomic_write_csv)

BASE_MODELS = ["RF-ECFP", "ET-ECFP", "LR-ECFP", "SVM-Tanimoto"]
AGVE_MODEL = "AGVE-MV"
ap = argparse.ArgumentParser()
ap.add_argument("--dataset", required=True, choices=list(CFG["datasets"]))
ap.add_argument("--mode", default=os.environ.get("MODE", "full"), choices=["quick", "full"])
ap.add_argument("--sizes", default=None); ap.add_argument("--reps", type=int, default=None)
ap.add_argument("--meta-reps", type=int, default=None, help="meta-egitim gorevi basina epizot")
ap.add_argument("--jobs", type=int, default=int(os.environ.get("JOBS", 1)))
ap.add_argument("--max-query", type=int, default=0)
a = ap.parse_args()
SIZES = ([int(x) for x in a.sizes.split(",")] if a.sizes
         else ([4, 6, 10, 20] if a.mode == "full" else [4, 10]))
REPS = a.reps or (20 if a.mode == "full" else 3)
META_REPS = a.meta_reps or (5 if a.mode == "full" else 2)
MODELS = BASE_MODELS + [AGVE_MODEL]
RD = outdir("stacking")
F = load(a.dataset)
TEST_TASKS = CFG["datasets"][a.dataset]["test_tasks"]
META_TASKS = list(range(TEST_TASKS[0]))


def episode(job):
    """Bir epizodun taban model tahminlerini dondurur."""
    kind, t, n, rep = job
    y_all = F["Y"][:, t]; idx = np.where(~np.isnan(y_all))[0]; y = y_all[idx].astype(int)
    s, q = episode_total_n(y, n, ep_rng("stack", kind, a.dataset, t, n, rep), rep)
    if s is None:
        return None
    if a.max_query and len(q) > a.max_query:
        q = ep_rng("stackq", kind, a.dataset, t, n, rep).choice(q, a.max_query, replace=False)
    S, Q = idx[s], idx[q]
    P, _ = predict_all(F, S, Q, y[s], rep, label_profile(F, t), MODELS)
    return dict(kind=kind, task=t, n=n, rep=rep, y=y[q],
                P={m: np.clip(P[m], 1e-6, 1 - 1e-6) for m in MODELS})


def logit(p):
    return np.log(p / (1 - p))


def fit_stacker(episodes, models):
    X = np.vstack([np.column_stack([logit(e["P"][m]) for m in models]) for e in episodes])
    y = np.concatenate([e["y"] for e in episodes])
    return LogisticRegression(C=1.0, max_iter=3000).fit(X, y)


def apply_stacker(st, e, models):
    return st.predict_proba(np.column_stack([logit(e["P"][m]) for m in models]))[:, 1]


def diversity(e):
    out = []
    for i, j in itertools.combinations(MODELS, 2):
        pi, pj = e["P"][i], e["P"][j]
        ei, ej = (pi >= .5).astype(int) != e["y"], (pj >= .5).astype(int) != e["y"]
        n11 = float(np.mean(~ei & ~ej)); n00 = float(np.mean(ei & ej))
        n10 = float(np.mean(~ei & ej)); n01 = float(np.mean(ei & ~ej))
        q = ((n11 * n00 - n01 * n10) / (n11 * n00 + n01 * n10)) if (n11 * n00 + n01 * n10) > 0 else np.nan
        out.append(dict(task=e["task"], n=e["n"], rep=e["rep"], a=i, b=j,
                        pred_corr=float(np.corrcoef(pi, pj)[0, 1]),
                        err_corr=float(np.corrcoef(ei.astype(float), ej.astype(float))[0, 1])
                        if ei.std() > 0 and ej.std() > 0 else np.nan,
                        disagreement=float(np.mean(ei != ej)), double_fault=n00, q_stat=q))
    return out


def main():
    write_run_config(RD, f"04_{a.dataset}", dict(dataset=a.dataset, mode=a.mode, sizes=SIZES, reps=REPS,
                                                 meta_reps=META_REPS, base=BASE_MODELS, agve=AGVE_MODEL))
    meta_jobs = [("meta", t, n, r) for t in META_TASKS for n in SIZES for r in range(META_REPS)]
    test_jobs = [("test", t, n, r) for t in TEST_TASKS for n in SIZES for r in range(REPS)]
    log(f"[04] {a.dataset}: meta-egitim {len(meta_jobs)} epizot, test {len(test_jobs)} epizot")
    t0 = time.time()
    with Pool(max(1, a.jobs)) as pool:
        meta = [e for e in pool.imap_unordered(episode, meta_jobs) if e]
        log(f"  meta-egitim epizotlari hazir ({(time.time()-t0)/60:.1f} dk)")
        test = [e for e in pool.imap_unordered(episode, test_jobs) if e]
    log(f"  test epizotlari hazir ({(time.time()-t0)/60:.1f} dk)")

    # Her istifleyicinin UYE LISTESI acikca saklanir. (Onceki surumde LOMO uyeleri
    # k.split("-")[-1][1:-1] ile adtan geri cozulmeye calisiliyordu; "Stack-LOMO(-RF-ECFP)"
    # icin bu "CFP" uretiyor, filtre hicbir seyi dislamiyor ve katsayilar YANLIS modellerle
    # etiketleniyordu. Tahminler/AUC dogruydu, yalnizca JSON etiketleri bozuktu.)
    stackers, members = {}, {}
    stackers["Stack-K"], members["Stack-K"] = fit_stacker(meta, BASE_MODELS), list(BASE_MODELS)
    stackers["Stack-KA"], members["Stack-KA"] = fit_stacker(meta, MODELS), list(MODELS)
    for m in MODELS:                                   # bir-model-disarida-birak
        rest = [x for x in MODELS if x != m]
        k = f"Stack-LOMO(-{m})"
        stackers[k], members[k] = fit_stacker(meta, rest), rest
    for k, v in stackers.items():                      # saglama: uye sayisi = katsayi sayisi
        assert len(members[k]) == len(v.coef_[0]), f"{k}: uye/katsayi uyusmazligi"
    coef = {k: dict(zip(members[k], np.round(v.coef_[0], 4).tolist()))
            for k, v in stackers.items()}
    json.dump(coef, open(os.path.join(RD, f"stacker_coefficients_{a.dataset}.json"), "w"), indent=2)

    rows, divs, preds = [], [], []
    for e in test:
        y = e["y"]
        single = {m: e["P"][m] for m in MODELS}
        soft = {"SoftVote-K": np.mean([e["P"][m] for m in BASE_MODELS], 0),
                "SoftVote-KA": np.mean([e["P"][m] for m in MODELS], 0)}
        st = {}
        for name, s in stackers.items():
            use = BASE_MODELS if name == "Stack-K" else (MODELS if name == "Stack-KA"
                  else [x for x in MODELS if x != name.split("(-")[1][:-1]])
            st[name] = apply_stacker(s, e, use)
        for name, p in {**single, **soft, **st}.items():
            rows.append(dict(dataset=a.dataset, task=e["task"], n=e["n"], rep=e["rep"], model=name,
                             kind=("taban" if name in MODELS else "oylama" if name.startswith("SoftVote")
                                   else "istifleme"), **metrics(y, p)))
            if name in ("Stack-K", "Stack-KA", AGVE_MODEL):
                preds.append(pd.DataFrame(dict(dataset=a.dataset, task=e["task"], n=e["n"], rep=e["rep"],
                                               model=name, y=y, p=np.round(p, 6))))
        divs += diversity(e)
    D = pd.DataFrame(rows); atomic_write_csv(D, os.path.join(RD, f"stacking_{a.dataset}.csv"))
    atomic_write_csv(pd.DataFrame(divs), os.path.join(RD, f"diversity_{a.dataset}.csv"))
    atomic_write_csv(pd.concat(preds), os.path.join(RD, f"predictions_stacking_{a.dataset}.csv.gz"))

    # --- H3 testi. DIKKAT: asagidaki ilk tablonun birimi EPIZOT'tur (task x n x rep).
    # On kayit (configs/hypotheses.json -> inference.unit) cikarim birimini GOREV olarak
    # belirler; epizot duzeyi ayni gorevin tekrarlarini bagimsiz sayarak p'yi suni kucultur
    # (pseudo-replikasyon). Bu yuzden ikinci bir tablo, gorev duzeyinde hesaplanir ve
    # makalede H3 icin RAPORLANACAK OLAN odur.
    from scipy.stats import wilcoxon
    key = ["task", "n", "rep"]
    piv = D.pivot_table(index=key, columns="model", values="auc")
    lines = [f"# Tamamlayicilik (istifleme) — {a.dataset}\n",
             f"Meta-ogrenici {len(META_TASKS)} meta-egitim gorevinde egitildi ve test gorevlerinde "
             f"YENIDEN EGITILMEDI. Taban: {BASE_MODELS}; eklenen: {AGVE_MODEL}.\n",
             "\n## Ortalama ROC-AUC\n",
             md(D.pivot_table(index=["model", "kind"], columns="n", values="auc").round(4)
                .sort_values(max(SIZES), ascending=False))]
    tests = []
    for x, yv in [("Stack-KA", "Stack-K"), ("Stack-KA", AGVE_MODEL), ("SoftVote-KA", "SoftVote-K"),
                  ("Stack-K", "RF-ECFP")] + [(f"Stack-KA", f"Stack-LOMO(-{m})") for m in MODELS]:
        if x in piv and yv in piv:
            u, v = piv[x].align(piv[yv], join="inner")
            tests.append(dict(a=x, b=yv, delta=(u - v).mean(), win=int((u > v).sum()),
                              loss=int((u < v).sum()), p=wilcoxon(u, v).pvalue, dz=cohen_dz(u - v)))
    T = pd.DataFrame(tests)
    if len(T):
        T["p_holm"] = holm(T.p)
        T.round(5).to_csv(os.path.join(RD, f"stacking_tests_{a.dataset}.csv"), index=False)
        lines += ["\n## Eslestirilmis testler (epizot duzeyi — YALNIZCA tanisal; bkz. asagisi)\n",
                  md(T.round(5).set_index(["a", "b"]))]

    # --- H3, ON KAYITLI birimle: once gorev icinde n ve rep ortalamasi, sonra gorevler uzerinde
    pivT = D.pivot_table(index=["task"], columns="model", values="auc")
    testsT = []
    for x, yv in [("Stack-KA", "Stack-K"), ("Stack-KA", AGVE_MODEL), ("SoftVote-KA", "SoftVote-K"),
                  ("Stack-K", "RF-ECFP")] + [("Stack-KA", f"Stack-LOMO(-{m})") for m in MODELS]:
        if x in pivT and yv in pivT:
            u, v = pivT[x].align(pivT[yv], join="inner")
            d = (u - v).dropna()
            if len(d) < 2 or np.allclose(d, 0):
                continue
            testsT.append(dict(a=x, b=yv, delta=d.mean(), tasks=len(d), win=int((d > 0).sum()),
                               loss=int((d < 0).sum()), p=wilcoxon(d).pvalue, dz=cohen_dz(d)))
    TT = pd.DataFrame(testsT)
    if len(TT):
        TT["p_holm"] = holm(TT.p)
        TT.round(5).to_csv(os.path.join(RD, f"stacking_tests_tasklevel_{a.dataset}.csv"), index=False)
        lines += [f"\n## Eslestirilmis testler (GOREV duzeyi — on kayitli birim, H3 icin bu raporlanir)\n",
                  md(TT.round(5).set_index(["a", "b"])),
                  f"\n\nGorev sayisi = {pivT.shape[0]}. Tek veri setiyle bu sayi kucuktur; "
                  f"Wilcoxon'un ulasabilecegi en kucuk p 2/2^k ile sinirlidir. Iki veri setini "
                  f"birlestiren H3 testi results/statistics/ altinda uretilir.\n"]
    V = pd.DataFrame(divs)
    lines += ["\n## Cesitlilik: ortalama hata korelasyonu (dusuk = daha tamamlayici)\n",
              md(V.pivot_table(index="a", columns="b", values="err_corr").round(3)),
              "\n\n## Cesitlilik: cift-hata orani\n",
              md(V.pivot_table(index="a", columns="b", values="double_fault").round(3))]
    open(os.path.join(RD, f"STACKING_REPORT_{a.dataset}.md"), "w").write("\n".join(lines) + "\n")
    print("\n".join(lines)[:3500])
    log(f"[04] Kaydedildi: results/stacking/")


if __name__ == "__main__":
    main()
