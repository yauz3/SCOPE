"""
a6 — TAMAMLAYICILIK HANGI BILESENDEN GELIYOR?  Cikti: results_additional/component_complementarity/

a5 (uzman ablasyonu) sunu gosterdi: tanimlayici gorunumunde, FW uzmani (dondurulmus agirligi
0.575 ile EN BUYUK agirliga sahip bilesen) tek basina EN ZAYIF bilesendir ve FW'yi tamamen
cikarmak (tamVor+stump) tam karisimi her n'de geciyor. Bu, mimari anlatiyi dogrudan tehdit
eder ve su soruyu zorunlu kilar:

    Makalenin EN GUCLU sonucu olan tamamlayicilik (H3: +0.01115, 9/9 gorev, p=0.0039)
    soft-Voronoi makinesinden mi, yoksa yalnizca SoftStump'tan mi geliyor?

Eger ciplak bir SoftStump klasik modellerle ayni dusuk hata korelasyonunu ve ayni topluluk
kazancini veriyorsa, H3 AGVE'ye ait degildir; makalenin ana iddiasi "yumusak karar kutugu
toplulugu RF'ye tamamlayicidir"a iner. Eger tamamlayicilik Voronoi bilesenlerinden geliyorsa,
mimari tam da onemli oldugu yerde aklanir — ve a5'teki ham AUC kaybi ikincil kalir.

Olculen (ayni epizotlar, ep_rng ile ana deneyle eslesik):
  1. Her AGVE varyantinin her klasik modelle HATA KORELASYONU (dusuk = tamamlayici).
  2. Her varyantin klasik tabana eklenmesiyle olusan YUMUSAK OYLAMA kazanci.
     Yumusak oylama bilerek secildi: meta-ogrenici yok, dolayisiyla istiflemedeki
     meta-egitim transferi sorunu bu olcume karismaz.

Kullanim:
  python scripts/a6_component_complementarity.py --dataset tox21 --jobs 6
"""
import argparse, os, sys, time
import numpy as np, pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from multiprocessing import Pool
from scipy.stats import wilcoxon
from common import (CFG, HYP, load, label_profile, episode_total_n, ep_rng, predict_all, metrics,
                    outdir, log, write_run_config, md, holm, cohen_dz, CLASSICAL, atomic_write_csv)
from agve import AGVE, FROZEN_WEIGHTS

ap = argparse.ArgumentParser()
ap.add_argument("--dataset", required=True, choices=list(CFG["datasets"]))
ap.add_argument("--mode", default=os.environ.get("MODE", "full"), choices=["quick", "full"])
ap.add_argument("--sizes", default="4,6,10,20")
ap.add_argument("--reps", type=int, default=None)
ap.add_argument("--jobs", type=int, default=int(os.environ.get("JOBS", 1)))
a = ap.parse_args()

SIZES = [int(x) for x in a.sizes.split(",")]
RD = outdir("component_complementarity")
F = load(a.dataset)
TASKS = CFG["datasets"][a.dataset]["test_tasks"]
if TASKS == "auto":
    raise SystemExit(f"{a.dataset} gorevleri secilmedi")

wF, wV, wS = FROZEN_WEIGHTS
VARIANTS = {
    "AGVE-tam":      FROZEN_WEIGHTS,
    "yalniz-FW":     (1.0, 0.0, 0.0),
    "yalniz-tamVor": (0.0, 1.0, 0.0),
    "yalniz-stump":  (0.0, 0.0, 1.0),     # kritik kontrol
    "tamVor+stump":  (0.0, wV, wS),       # a5'te tam karisimi gecen varyant
}


def reps_for(n):
    return a.reps if a.reps else (5 if a.mode == "quick" else (30 if n >= 15 else 50))


def run(job):
    t, n, rep = job
    y = F["Y"][:, t]
    ok = ~np.isnan(y)
    idx = np.where(ok)[0]
    yv = y[ok].astype(int)
    # DIKKAT: episode_total_n maskelenmis dizide (0..len(yv)-1) indis uretir; predict_all ise
    # F dizilerini ORIJINAL indis uzayinda okur. idx[] ile geri haritalamazsak klasik modeller
    # yanlis molekullerle egitilir ve AUC ~0.50 cikar. 02_learning_curve.py ile ayni yol:
    #   S, Q = idx[s], idx[q];  ayrica ayni "lc" tohum oneki -> epizotlar ana deneyle ozdes.
    rng = ep_rng("lc", a.dataset, t, n, rep)
    si, qi = episode_total_n(yv, n, rng, rep)
    if si is None:
        return [], []
    S, Q = idx[si], idx[qi]
    ys, yq = yv[si], yv[qi]
    if len(np.unique(yq)) < 2:
        return [], []
    LP = label_profile(F, t)
    # klasik referanslar (ana deneyle ayni cagri yolu ve ayni indis uzayi)
    Pc, _ = predict_all(F, S, Q, ys, rep, LP, CLASSICAL)
    Pc = {k: np.asarray(v, float) for k, v in Pc.items()}
    # AGVE varyantlari (desc gorunumu, uzman konfigurasyonlari dondurulmus)
    Pv = {}
    for name, w in VARIANTS.items():
        try:
            Pv[name] = AGVE(optimized="frozen", weights=w,
                            random_state=rep).fit(F["desc"][S], ys).predict_proba(F["desc"][Q])[:, 1]
        except Exception:
            continue
    base = np.mean([Pc[m] for m in CLASSICAL], 0)      # klasik yumusak oylama
    rows, divs = [], []
    rows.append(dict(dataset=a.dataset, task=int(t), n=n, rep=rep, model="Oylama-klasik",
                     **metrics(yq, base)))
    for name, p in Pv.items():
        rows.append(dict(dataset=a.dataset, task=int(t), n=n, rep=rep, model=name,
                         **metrics(yq, p)))
        comb = (base * len(CLASSICAL) + p) / (len(CLASSICAL) + 1)
        rows.append(dict(dataset=a.dataset, task=int(t), n=n, rep=rep,
                         model=f"Oylama+{name}", **metrics(yq, comb)))
        ev = (p > 0.5).astype(int) != yq
        for cm in CLASSICAL:
            ec = (Pc[cm] > 0.5).astype(int) != yq
            if ev.std() == 0 or ec.std() == 0:
                continue
            divs.append(dict(dataset=a.dataset, task=int(t), n=n, rep=rep, variant=name,
                             classical=cm, err_corr=float(np.corrcoef(ev.astype(float),
                                                                      ec.astype(float))[0, 1])))
    return rows, divs


def main():
    jobs = [(t, n, r) for t in TASKS for n in SIZES for r in range(reps_for(n))]
    write_run_config(RD, f"a6_{a.dataset}", dict(dataset=a.dataset, sizes=SIZES, mode=a.mode,
                                                 variants={k: list(v) for k, v in VARIANTS.items()},
                                                 classical=CLASSICAL))
    log(f"[a6] {a.dataset}: {len(jobs)} epizot x ({len(VARIANTS)} varyant + {len(CLASSICAL)} klasik)")
    rows, divs, t0 = [], [], time.time()
    with Pool(max(1, a.jobs)) as pool:
        for i, (r, d) in enumerate(pool.imap_unordered(run, jobs), 1):
            rows += r; divs += d
            if i % max(1, len(jobs) // 20) == 0 or i == len(jobs):
                log(f"  {i}/{len(jobs)} ({(time.time()-t0)/60:.1f} dk)")
    D, V = pd.DataFrame(rows), pd.DataFrame(divs)
    atomic_write_csv(D, os.path.join(RD, f"component_perf_{a.dataset}.csv"))
    atomic_write_csv(V, os.path.join(RD, f"component_diversity_{a.dataset}.csv"))

    # --- 1) hata korelasyonu: varyant x klasik
    EC = V.pivot_table(index="variant", columns="classical", values="err_corr").round(4)
    EC["ORTALAMA"] = EC.mean(1).round(4)
    EC = EC.sort_values("ORTALAMA")

    # --- 2) oylama kazanci, gorev duzeyi (on kayitli birim)
    piv = D.pivot_table(index=["task"], columns="model", values="auc")
    tests = []
    for name in VARIANTS:
        x, y = f"Oylama+{name}", "Oylama-klasik"
        if x not in piv or y not in piv:
            continue
        d = (piv[x] - piv[y]).dropna()
        if len(d) < 2 or np.allclose(d, 0):
            continue
        tests.append(dict(varyant=name, delta=float(d.mean()), tasks=int(len(d)),
                          win=int((d > 0).sum()), loss=int((d < 0).sum()),
                          p=float(wilcoxon(d).pvalue), dz=float(cohen_dz(d))))
    T = pd.DataFrame(tests)
    if len(T):
        T["p_holm"] = holm(T.p)
        T = T.sort_values("delta", ascending=False)
        atomic_write_csv(T.round(6), os.path.join(RD, f"voting_gain_{a.dataset}.csv"))

    L = [f"# Tamamlayicilik hangi bilesenden geliyor? — {a.dataset}\n",
         f"Klasik taban: {CLASSICAL}. Gorunum: tanimlayici (desc). Uzman konfigurasyonlari "
         f"dondurulmus; yalnizca karisim agirliklari degisiyor.\n",
         "\n## 1. Hata korelasyonu (DUSUK = daha tamamlayici)\n", md(EC),
         "\n\n## 2. Klasik oylamaya eklemenin kazanci (gorev duzeyi)\n",
         md(T.round(5).set_index("varyant")) if len(T) else "_(test uretilemedi)_",
         "\n\n## 3. Ortalama ROC-AUC\n",
         md(D.pivot_table(index="model", columns="n", values="auc").round(4)
            .sort_values(max(SIZES), ascending=False)),
         "\n\n## Nasil okunmali — KARAR KURALI\n",
         "- `yalniz-stump` hem **dusuk hata korelasyonu** hem **tam karisima yakin oylama kazanci** "
         "veriyorsa: tamamlayicilik Voronoi makinesinden GELMIYOR. H3 bir AGVE sonucu degil, bir "
         "yumusak-karar-kutugu sonucudur ve makalenin ana iddiasi buna gore yeniden yazilmalidir.\n"
         "- `yalniz-FW` veya `yalniz-tamVor` belirgin sekilde daha dusuk hata korelasyonu ya da "
         "daha buyuk oylama kazanci veriyorsa: tamamlayicilik Voronoi geometrisinden gelir. "
         "a5'teki ham AUC kaybi o zaman ikincil bir kalibrasyon/agirlik sorunudur ve mimari "
         "tam da onemli oldugu yerde aklanir.\n"
         "- Her iki varyant da benzerse: bilesenler ayni bilgiyi tasiyor; en sade olani (stump) "
         "tercih edilmeli ve makale sadelik uzerinden yazilmalidir.\n"]
    open(os.path.join(RD, f"COMPONENT_COMPLEMENTARITY_{a.dataset}.md"), "w").write("\n".join(L) + "\n")
    print("\n".join(L)[:3500])
    log(f"[a6] Kaydedildi: {RD}")


if __name__ == "__main__":
    main()
