r"""
a10 — BILGI-ESLESIK TOPLULUK KATKISI VE COESITLILIK.  Cikti: results_additional/ensemble_diversity/

SORU (a9'un dogal devami).  a9 sunu gosterdi: AGVE-MV, ayni uc temsili goren klasik
modellerle (RF-MV/ET-MV/LR-MV) STANDALONE olarak esit. Bu betik standalone ustunluk
sorusunu tamamen birakir ve farkli bir soru sorar:

    Ayni bilgiye erisen modellerden FARKLI hatalar yapip, guclu bir cok-gorunum
    topluluguna EK DEGER getiriyor mu?
    ("Same information, different inductive bias => ensemble gain?")

Butun uyeler AYNI uc gorunumu gorur (desc + ECFP + MACCS), yani temsil butcesi esitlenmistir.
Boylece bulunacak her coesitlilik TEMSIL farkina degil MIMARIYE atfedilebilir — a8/a9'un
cozemedigi karisimi bu tasarim cozer.

    M = { AGVE-MV (A), RF-MV (R), ET-MV (E), LR-MV (L) }

OLCULENLER
  1. Eslesik standalone performans (A vs R/E/L) — a9'un dogrulanmasi, ayni epizotlarda.
  2. Eslesik hata coesitliligi: her cift icin hata korelasyonu (phi), uyusmazlik orani,
     cift-hata (double-fault), Yule Q. Kritik kiyas: ort(A,*) ile ort(klasik ciftleri).
     Klasikler birbirine A'dan daha benzer hata yapiyorsa, bu mimariye ozgu coesitliliktir.
  3. Topluluk katkisi. 15 bos olmayan alt kumenin HEPSI esit agirlikli yumusak oylamayla
     kurulur. Ana kiyas:
         C3   = (R + E + L)/3
         C3+A = (R + E + L + A)/4
     Dorduncu uye itirazina karsi AGIRLIK-ESLESIK kontroller: 0.75*C3 + 0.25*X,
     X in {R, E, L, A}. Dikkat: 0.75*C3 + 0.25*A, C3+A ile BIREBIR AYNI aritmetiktir;
     yani kontrol "dorduncu slota bir klasigin KOPYASINI koy" demektir. Soru tam olarak:
         delta_AGVE  >  delta_klasik-yeniden-agirliklandirma ?
  4. Shapley tipi marjinal katki. Dort uye oldugu icin tam Shapley hesaplanabilir (16 alt kume):
         phi_i = SUM_{S subset M\i} w(S) [ v(S + i) - v(S) ],   v(S) = gorev duzeyi AULC(2-10)
     Iki surum: phi_full (v(bos) = 0.5, dolayisiyla SUM phi_i = v(M) - 0.5) ve
     phi_nonempty (yalnizca bos olmayan S; v(bos) varsayimi gerekmez). Gorev BASINA
     hesaplanir, sonra phi_A - phi_R gibi farklar gorevler uzerinde Wilcoxon ile test edilir.
  5. BILINMEYEN MOLEKULLER. Her sey Tanimoto yenilik bantlarinda ve Bemis-Murcko iskele
     yeniliginde ayri ayri tekrarlanir (bant basina en az --band-min sorgu maskesi ile).
     "Az benzerli molekullerde topluluk katkisi artiyor mu?" sorusunun dogrudan cevabi.
  6. Munhasir dogruluk: A dogru + butun klasikler yanlis olan sorgu orani ve tersi.

Ayrica HER SORGU icin tahminler kaydedilir (kucultulmus izgara: --pred-sizes/--pred-reps),
boylece a11 hata analizini ve her turlu yeniden-topluluk hesabini MODEL KOSMADAN yapar.

Epizotlar ana deneyle ayni: ep_rng("lc", ...) ve idx[] geri haritalama; dolayisiyla sonuclar
02/a9 ile ayni epizot kumesi uzerinde karsilastirilabilir.

Kullanim:
  python scripts/a10_ensemble_diversity.py --dataset tox21 --tasks all --jobs 6
  python scripts/a10_ensemble_diversity.py --dataset sider --tasks all --jobs 6 \
         --sizes 2,4,6,10,20 --reps 20
"""
import argparse, os, sys, time, itertools, math
import numpy as np, pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from multiprocessing import Pool
from scipy.stats import wilcoxon
from sklearn.ensemble import RandomForestClassifier, ExtraTreesClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from common import (CFG, load, episode_total_n, ep_rng, metrics, outdir, log, write_run_config,
                    md, holm, cohen_dz, rank_biserial, tanimoto_distance, NOVELTY_BANDS,
                    atomic_write_csv, ShardWriter)
from agve import AGVE, TanimotoVoronoi, FROZEN_WEIGHTS

ap = argparse.ArgumentParser()
ap.add_argument("--dataset", required=True, choices=list(CFG["datasets"]))
ap.add_argument("--tasks", default="all", choices=["test", "all"])
ap.add_argument("--sizes", default="2,4,6,10,20")
ap.add_argument("--reps", type=int, default=20)
ap.add_argument("--jobs", type=int, default=int(os.environ.get("JOBS", 1)))
ap.add_argument("--band-min", type=int, default=30,
                help="Bir bantta AUC hesaplamak icin gereken en az sorgu sayisi (a1 maskesi).")
ap.add_argument("--pred-sizes", default="4,10", help="Sorgu duzeyi tahminlerin kaydedilecegi n'ler.")
ap.add_argument("--pred-reps", type=int, default=5, help="Tahmin kaydi icin tekrar siniri.")
ap.add_argument("--no-predictions", action="store_true")
ap.add_argument("--resume", action="store_true")
a = ap.parse_args()

SIZES = [int(x) for x in a.sizes.split(",")]
PRED_SIZES = set(int(x) for x in a.pred_sizes.split(",") if x.strip())
RD = outdir("ensemble_diversity")
F = load(a.dataset)
TASKS = (list(range(int(CFG["datasets"][a.dataset]["n_tasks"]))) if a.tasks == "all"
         else CFG["datasets"][a.dataset]["test_tasks"])
if TASKS == "auto":
    raise SystemExit(f"{a.dataset} gorevleri secilmedi")

VIEWS = ("desc", "ecfp", "maccs")
W_ON = tuple(FROZEN_WEIGHTS)
MV_TANIMOTO_CFG = dict(alpha=-2.0, min_frac=0.25)   # agve_mv.py ile birebir (a7'de dogrulandi)

# Kisa adlar -> uye adi.  Butun uyeler ayni uc gorunumu gorur (bilgi-eslesik).
MEMBERS = {"A": "AGVE-MV", "R": "RF-MV", "E": "ET-MV", "L": "LR-MV"}
KEYS = ("A", "R", "E", "L")
MAKERS = {
    "R": lambda r: RandomForestClassifier(300, random_state=r, n_jobs=1),
    "E": lambda r: ExtraTreesClassifier(300, random_state=r, n_jobs=1),
    "L": lambda r: make_pipeline(StandardScaler(), LogisticRegression(max_iter=3000)),
}
SUBSETS = [s for k in range(1, 5) for s in itertools.combinations(KEYS, k)]      # 15
C3 = ("R", "E", "L")
# Agirlik-eslesik dorduncu uye kontrolleri: 0.75*C3 + 0.25*X
MATCHED = {f"C3+0.25*{MEMBERS[x]}": x for x in KEYS}
# Katmanli analizde (bant / iskele) izlenen anahtarlar — kombinatorik patlamayi onler
STRAT_KEYS = ["A", "R", "E", "L", "R+E+L", "A+R+E+L"]
BAND_TAGS = [f"{lo:.1f}_{min(hi,1.0):.1f}" for lo, hi in NOVELTY_BANDS]


def sname(s):
    return "+".join(s)


def agve_mv(S, Q, ys, rep):
    ps = [AGVE(optimized="frozen", weights=W_ON, random_state=rep
               ).fit(F["desc"][S], ys).predict_proba(F["desc"][Q])[:, 1]]
    for v in ("ecfp", "maccs"):
        ps.append(TanimotoVoronoi(random_state=rep, **MV_TANIMOTO_CFG)
                  .fit(F[v][S], ys).predict_proba(F[v][Q])[:, 1])
    return np.mean(ps, 0)


def family_mv(mk, S, Q, ys, rep):
    per = []
    for v in VIEWS:
        per.append(mk(rep).fit(F[v][S], ys).predict_proba(F[v][Q])[:, 1])
    return np.mean(per, 0)


def safe_auc(y, p, nmin):
    y = np.asarray(y); p = np.asarray(p, float)
    if len(y) < nmin or not (0 < y.sum() < len(y)):
        return np.nan
    return float(roc_auc_score(y, p))


def run(job):
    t, n, rep = job
    y = F["Y"][:, t]
    ok = ~np.isnan(y)
    idx = np.where(ok)[0]
    yv = y[ok].astype(int)
    si, qi = episode_total_n(yv, n, ep_rng("lc", a.dataset, t, n, rep), rep)
    if si is None:
        return [], [], [], [], None
    S, Q = idx[si], idx[qi]                      # ORIJINAL uzaya geri haritalama (a6 hatasi)
    ys, yq = yv[si], yv[qi]
    if len(np.unique(yq)) < 2:
        return [], [], [], [], None

    # --- uyeler
    P = {}
    try:
        P["A"] = agve_mv(S, Q, ys, rep)
        for k, mk in MAKERS.items():
            P[k] = family_mv(mk, S, Q, ys, rep)
    except Exception:
        return [], [], [], [], None
    if len(P) < 4:
        return [], [], [], [], None

    # --- yenilik ekseni: destek kumesine en yakin ECFP-Tanimoto benzerligi + iskele
    smax = (1 - tanimoto_distance(F["ecfp"][Q], F["ecfp"][S])).max(1)
    sup_scaf = set(F["scaffold"][S].tolist())
    novel = np.array([sc not in sup_scaf for sc in F["scaffold"][Q]])

    base = dict(dataset=a.dataset, task=int(t), n=n, rep=rep)

    # --- 15 alt kume (esit agirlikli yumusak oylama) + agirlik-eslesik kontroller
    ENS = {sname(s): np.mean([P[k] for k in s], 0) for s in SUBSETS}
    c3 = ENS["R+E+L"]
    for nm, x in MATCHED.items():
        ENS[nm] = 0.75 * c3 + 0.25 * P[x]
    perf = [dict(base, ens=k, members=len(k.split("+")) if "*" not in k else 4, **metrics(yq, p))
            for k, p in ENS.items()]

    # --- katmanli performans: Tanimoto bantlari + iskele yeniligi
    strata = []
    masks = [(f"sim_{tag}", (smax >= lo) & (smax < hi))
             for (lo, hi), tag in zip(NOVELTY_BANDS, BAND_TAGS)]
    masks += [("scaffold_novel", novel), ("scaffold_seen", ~novel)]
    for sk, m in masks:
        if m.sum() == 0:
            continue
        row = dict(base, stratum=sk, n_query=int(m.sum()),
                   pos_rate=float(yq[m].mean()), mean_smax=float(smax[m].mean()))
        for k in STRAT_KEYS:
            row[f"auc__{k}"] = safe_auc(yq[m], ENS[k][m], a.band_min)
        strata.append(row)

    # --- eslesik hata coesitliligi (ikili hata vektorleri, 0.5 esigi)
    wrong = {k: ((P[k] > 0.5).astype(int) != yq) for k in KEYS}
    div = []
    for x, z in itertools.combinations(KEYS, 2):
        ex, ez = wrong[x].astype(float), wrong[z].astype(float)
        n11 = float(((1 - ex) * (1 - ez)).sum())   # ikisi de dogru
        n00 = float((ex * ez).sum())               # ikisi de yanlis
        n10 = float(((1 - ex) * ez).sum())
        n01 = float((ex * (1 - ez)).sum())
        q_num, q_den = n11 * n00 - n01 * n10, n11 * n00 + n01 * n10
        div.append(dict(base, pair=f"{MEMBERS[x]}|{MEMBERS[z]}",
                        kind=("AGVE-klasik" if "A" in (x, z) else "klasik-klasik"),
                        err_corr=(float(np.corrcoef(ex, ez)[0, 1])
                                  if ex.std() > 0 and ez.std() > 0 else np.nan),
                        disagree=float(np.mean(ex != ez)),
                        double_fault=float(np.mean(ex * ez)),
                        q_stat=(q_num / q_den if q_den > 0 else np.nan),
                        pred_corr=float(np.corrcoef(P[x], P[z])[0, 1])))

    # --- munhasir dogruluk: A dogru + butun klasikler yanlis (ve tersi)
    cls_all_wrong = wrong["R"] & wrong["E"] & wrong["L"]
    cls_any_right = ~cls_all_wrong
    excl = dict(base,
                excl_agve_right=float(np.mean((~wrong["A"]) & cls_all_wrong)),
                excl_agve_wrong=float(np.mean(wrong["A"] & cls_any_right & (
                    (~wrong["R"]) & (~wrong["E"]) & (~wrong["L"])))),
                all_wrong=float(np.mean(cls_all_wrong & wrong["A"])),
                oracle_cover_C3=float(np.mean(cls_any_right)),
                oracle_cover_C3A=float(np.mean(cls_any_right | (~wrong["A"]))),
                agve_err=float(wrong["A"].mean()),
                rf_err=float(wrong["R"].mean()),
                et_err=float(wrong["E"].mean()),
                lr_err=float(wrong["L"].mean()))

    # --- sorgu duzeyi tahminler (kucultulmus izgara) -> a11
    pred = None
    if (not a.no_predictions) and n in PRED_SIZES and rep < a.pred_reps:
        pred = pd.DataFrame(dict(task=int(t), n=n, rep=rep, qidx=Q.astype(np.int32), y=yq,
                                 smax=np.round(smax, 4),
                                 novel_scaffold=novel.astype(np.int8),
                                 **{f"p_{k}": np.round(P[k], 5) for k in KEYS}))
    return perf, strata, div, [excl], pred


# ------------------------------------------------------------------ analiz yardimcilari
TZ = np.trapezoid if hasattr(np, "trapezoid") else np.trapz


def aulc_of(s):
    s = s.sort_index()
    if len(s) < 2:
        return float(s.iloc[0]) if len(s) else np.nan
    x = s.index.values.astype(float)
    return float(TZ(s.values, x) / (x[-1] - x[0]))


def task_aulc(D, value="auc", key="ens", nmax=10):
    """Gorev x anahtar -> AULC(2..nmax). Cikarim birimi GOREV (on-kayitli tanim)."""
    g = D[D.n <= nmax].groupby(["task", key, "n"])[value].mean().reset_index()
    A = (g.groupby(["task", key])
         .apply(lambda d: aulc_of(d.set_index("n")[value]), include_groups=False)
         .rename("aulc").reset_index())
    return A.pivot_table(index="task", columns=key, values="aulc")


def paired(P2, x, z, grup, extra=None):
    if x not in P2.columns or z not in P2.columns:
        return None
    d = (P2[x] - P2[z]).dropna()
    if len(d) < 2 or np.allclose(d, 0):
        return None
    r = dict(grup=grup, a=x, b=z, delta=float(d.mean()), tasks=int(len(d)),
             win=int((d > 0).sum()), loss=int((d < 0).sum()),
             p=float(wilcoxon(d).pvalue), dz=float(cohen_dz(d)),
             rb=float(rank_biserial(d, np.zeros(len(d)))))
    if extra:
        r.update(extra)
    return r


def shapley(P2):
    """Gorev basina tam Shapley: v(S) = AULC(esit agirlikli S toplulugu)."""
    m = len(KEYS)
    fact = math.factorial
    out_full, out_ne = [], []
    for task, row in P2.iterrows():
        v = {}
        for s in SUBSETS:
            nm = sname(s)
            if nm not in row or not np.isfinite(row[nm]):
                v = None
                break
            v[s] = float(row[nm])
        if v is None:
            continue
        v[()] = 0.5                                   # rasgele tahmin referansi
        rf, rn = {}, {}
        for i in KEYS:
            rest = [k for k in KEYS if k != i]
            tf = tn = 0.0
            for k in range(0, m):
                for s in itertools.combinations(rest, k):
                    w = fact(len(s)) * fact(m - len(s) - 1) / fact(m)
                    su = tuple(x for x in KEYS if x in set(s) | {i})
                    g = v[su] - v[s]
                    tf += w * g
                    if len(s) > 0:
                        # bos olmayan S'ler uzerinde yeniden normalize edilmis agirlik
                        tn += w * g
            rf[i], rn[i] = tf, tn
        # bos olmayan S'lerin Shapley agirlik toplami = 1 - 1/m (m=4 icin 0.75)
        wsum = 1.0 - 1.0 / m
        out_full.append(dict(task=task, **{MEMBERS[i]: rf[i] for i in KEYS}))
        out_ne.append(dict(task=task, **{MEMBERS[i]: rn[i] / wsum for i in KEYS}))
    return pd.DataFrame(out_full).set_index("task"), pd.DataFrame(out_ne).set_index("task")


def main():
    jobs = [(t, n, r) for t in TASKS for n in SIZES for r in range(a.reps)]
    write_run_config(RD, f"a10_{a.dataset}", dict(
        dataset=a.dataset, tasks=a.tasks, n_tasks=len(TASKS), sizes=SIZES, reps=a.reps,
        members=MEMBERS, views=list(VIEWS), band_min=a.band_min,
        mv_tanimoto=MV_TANIMOTO_CFG, frozen_weights=list(W_ON),
        subsets=[sname(s) for s in SUBSETS], matched_controls=list(MATCHED),
        pred_sizes=sorted(PRED_SIZES), pred_reps=a.pred_reps))
    log(f"[a10] {a.dataset}: {len(TASKS)} gorev x {len(SIZES)} boyut x {a.reps} tekrar "
        f"= {len(jobs)} epizot · uyeler {list(MEMBERS.values())}")

    PRED = os.path.join(RD, f"ens_predictions_{a.dataset}.csv.gz")
    W = None if a.no_predictions else ShardWriter(PRED, resume=a.resume)
    perf, strata, div, excl, buf, t0 = [], [], [], [], [], time.time()
    with Pool(max(1, a.jobs)) as pool:
        for i, (pf, st, dv, ex, pr) in enumerate(pool.imap_unordered(run, jobs), 1):
            perf += pf; strata += st; div += dv; excl += ex
            if pr is not None:
                buf.append(pr)
                if W is not None and len(buf) >= 64:
                    W.write(pd.concat(buf, ignore_index=True)); buf = []
            if i % max(1, len(jobs) // 20) == 0 or i == len(jobs):
                log(f"  {i}/{len(jobs)} ({(time.time()-t0)/60:.1f} dk)")
    if W is not None:
        if buf:
            W.write(pd.concat(buf, ignore_index=True))
        W.finalize()

    D = pd.DataFrame(perf); ST = pd.DataFrame(strata)
    V = pd.DataFrame(div); EX = pd.DataFrame(excl)
    atomic_write_csv(D, os.path.join(RD, f"ens_perf_{a.dataset}.csv"))
    atomic_write_csv(ST, os.path.join(RD, f"ens_strata_{a.dataset}.csv"))
    atomic_write_csv(V, os.path.join(RD, f"ens_diversity_{a.dataset}.csv"))
    atomic_write_csv(EX, os.path.join(RD, f"ens_exclusive_{a.dataset}.csv"))
    if not len(D):
        raise SystemExit("[a10] epizot uretilemedi")

    P2 = task_aulc(D)
    A_, R_, E_, L_ = (MEMBERS[k] for k in KEYS)

    # ---- 1. eslesik standalone (a9 dogrulamasi)
    tests = [paired(P2, "A", c, "1: eslesik standalone") for c in ("R", "E", "L")]
    # ---- 3. topluluk katkisi
    tests += [paired(P2, "A+R+E+L", "R+E+L", "3: C3+A vs C3")]
    tests += [paired(P2, f"C3+0.25*{A_}", f"C3+0.25*{MEMBERS[x]}",
                     "3: KRITIK — agirlik-eslesik dorduncu uye") for x in ("R", "E", "L")]
    tests += [paired(P2, "A+R+E+L", c, "3: C3+A vs en iyi tek uye")
              for c in ("A", "R", "E", "L")]
    T = pd.DataFrame([r for r in tests if r])
    if len(T):
        T["p_holm"] = holm(T.p)
        atomic_write_csv(T.round(6), os.path.join(RD, f"ens_tests_{a.dataset}.csv"))

    # ---- 4. Shapley
    SH_F, SH_N = shapley(P2)
    SHT = []
    for lab, SH in (("phi_full (v(bos)=0.5)", SH_F), ("phi_nonempty", SH_N)):
        if not len(SH):
            continue
        for c in (R_, E_, L_):
            r = paired(SH, A_, c, f"4: Shapley — {lab}")
            if r:
                SHT.append(r)
    if len(SH_F):
        SUM = pd.DataFrame({"phi_full": SH_F.mean(), "phi_full_sd": SH_F.std(),
                            "phi_nonempty": SH_N.mean(), "phi_nonempty_sd": SH_N.std(),
                            "gorev_sayisi": len(SH_F)}).round(5)
        atomic_write_csv(SH_F.reset_index().round(6), os.path.join(RD, f"ens_shapley_full_{a.dataset}.csv"))
        atomic_write_csv(SH_N.reset_index().round(6), os.path.join(RD, f"ens_shapley_nonempty_{a.dataset}.csv"))
        # tutarlilik: SUM phi_full = v(M) - 0.5
        chk = float((SH_F.sum(1) - (P2.loc[SH_F.index, "A+R+E+L"] - 0.5)).abs().max())
    else:
        SUM, chk = pd.DataFrame(), float("nan")
    SHT = pd.DataFrame(SHT)
    if len(SHT):
        SHT["p_holm"] = holm(SHT.p)
        atomic_write_csv(SHT.round(6), os.path.join(RD, f"ens_shapley_tests_{a.dataset}.csv"))

    # ---- 2. coesitlilik ozeti
    DV = V.groupby(["kind", "pair"])[["err_corr", "disagree", "double_fault", "q_stat",
                                      "pred_corr"]].mean().round(4)
    KD = V.groupby("kind")[["err_corr", "disagree", "double_fault", "q_stat"]].mean().round(4)
    # gorev duzeyinde: ort(AGVE-klasik) vs ort(klasik-klasik) hata korelasyonu
    kp = (V.groupby(["task", "kind"]).err_corr.mean().unstack())
    dvt = None
    if {"AGVE-klasik", "klasik-klasik"} <= set(kp.columns):
        d = (kp["klasik-klasik"] - kp["AGVE-klasik"]).dropna()
        if len(d) >= 2:
            dvt = dict(delta=float(d.mean()), tasks=int(len(d)), win=int((d > 0).sum()),
                       p=float(wilcoxon(d).pvalue), dz=float(cohen_dz(d)))

    # ---- 5. katmanli (bant / iskele) topluluk katkisi
    SB = []
    if len(ST):
        for sk, g in ST.groupby("stratum"):
            long = g.melt(id_vars=["task", "n", "rep"],
                          value_vars=[f"auc__{k}" for k in STRAT_KEYS],
                          var_name="ens", value_name="auc").dropna(subset=["auc"])
            long["ens"] = long.ens.str.replace("auc__", "", regex=False)
            if long.ens.nunique() < 2:
                continue
            Pb = task_aulc(long)
            for x, z, lab in [("A+R+E+L", "R+E+L", "C3+A vs C3"),
                              ("A", "R", "AGVE-MV vs RF-MV")]:
                r = paired(Pb, x, z, f"5: {sk}", extra=dict(stratum=sk, etiket=lab))
                if r:
                    SB.append(r)
    SBT = pd.DataFrame(SB)
    if len(SBT):
        for lab, g in SBT.groupby("etiket"):
            SBT.loc[g.index, "p_holm"] = holm(g.p)       # aile = katman seti, etiket basina
        atomic_write_csv(SBT.round(6), os.path.join(RD, f"ens_strata_tests_{a.dataset}.csv"))

    # ---- 6. munhasir dogruluk
    EXS = EX.groupby("n")[["agve_err", "rf_err", "et_err", "lr_err", "excl_agve_right",
                           "all_wrong", "oracle_cover_C3", "oracle_cover_C3A"]].mean().round(4)

    # ---------------------------------------------------------------- rapor
    def topdelta(T_, grup):
        g = T_[T_.grup == grup] if len(T_) else T_
        return md(g.round(5).set_index(["a", "b"])[
            ["delta", "tasks", "win", "loss", "p", "p_holm", "dz", "rb"]]) if len(g) else "_(yok)_"

    L = [f"# Bilgi-eslesik topluluk katkisi ve coesitlilik — {a.dataset}\n",
         f"{len(TASKS)} gorev, n = {SIZES}, {a.reps} tekrar, {len(D.groupby(['task','n','rep']))} "
         f"epizot. Butun uyeler ayni uc gorunumu gorur (desc+ECFP+MACCS): temsil butcesi esit.\n",
         "\n## 1. Eslesik standalone performans\n", topdelta(T, "1: eslesik standalone"),
         "\n\n## 2. Eslesik hata coesitliligi (cift duzeyi ortalamalar)\n", md(DV),
         "\n\n### Tur ozeti\n", md(KD),
         ("\n\nGorev duzeyi: ort(klasik-klasik hata kor.) − ort(AGVE-klasik hata kor.) = "
          f"**{dvt['delta']:+.4f}** · {dvt['win']}/{dvt['tasks']} gorev · p = {dvt['p']:.4g} · "
          f"d_z = {dvt['dz']:.2f}\n" if dvt else "\n"),
         "\n## 3. Topluluk katkisi\n",
         f"C3 = ({R_} + {E_} + {L_})/3 · C3+A = dort uyenin ortalamasi.\n\n",
         topdelta(T, "3: C3+A vs C3"),
         "\n\n### KRITIK — agirlik-eslesik dorduncu uye (0.75·C3 + 0.25·X)\n",
         topdelta(T, "3: KRITIK — agirlik-eslesik dorduncu uye"),
         "\n\n### Topluluk vs en iyi tek uye\n", topdelta(T, "3: C3+A vs en iyi tek uye"),
         "\n\n## 4. Shapley tipi marjinal katki (gorev basina, v(S) = AULC(2-10))\n",
         md(SUM) if len(SUM) else "_(yok)_",
         f"\n\nTutarlilik: max |SUM phi − (AULC(C3+A) − 0.5)| = {chk:.2e} (0 olmali).\n",
         "\n### phi(AGVE) vs phi(klasik) — eslesik testler\n",
         md(SHT.round(5).set_index(["grup", "a", "b"])[["delta", "tasks", "win", "loss", "p",
                                                        "p_holm", "dz"]]) if len(SHT) else "_(yok)_",
         "\n\n## 5. Bilinmeyen moleküller — Tanimoto bantlari ve iskele yeniligi\n",
         f"Bant basina en az {a.band_min} sorgu maskesi uygulanmistir.\n\n",
         md(SBT.round(5).set_index(["etiket", "stratum"])[
             ["delta", "tasks", "win", "loss", "p", "p_holm", "dz"]]) if len(SBT) else "_(yok)_",
         "\n\n### Katman buyuklukleri ve pozitif oranlari\n",
         md(ST.groupby("stratum")[["n_query", "pos_rate", "mean_smax"]].mean().round(3))
         if len(ST) else "_(yok)_",
         "\n\n## 6. Munhasir dogruluk ve oracle kapsami (n'ye gore)\n", md(EXS),
         "\n\n## 7. Butun alt kumeler — ortalama ROC-AUC\n",
         md(D.pivot_table(index="ens", columns="n", values="auc").round(4)
            .sort_values(max(SIZES), ascending=False)),
         "\n\n## KARAR KURALLARI\n",
         "**Tasarim.** Butun uyeler ayni temsil butcesini gordugu icin, bulunan her coesitlilik "
         "temsil farkina DEGIL mimariye atfedilebilir. a8/a9 bu ikisini ayiramiyordu.\n\n"
         "**Ana iddia ancak su kosullarin BIRLIKTE saglanmasi halinde kurulabilir:**\n"
         "1. `C3+A > C3` (Bolum 3) — ve bu fark `0.75·C3 + 0.25·RF/ET/LR` kontrollerinden "
         "BUYUK olmali. Degilse kazanim 'dorduncu bir model eklendi' etkisidir; AGVE'ye ait "
         "degildir. (Not: `0.75·C3 + 0.25·AGVE`, `C3+A` ile birebir ayni aritmetiktir; kontrol "
         "dorduncu slota bir klasigin kopyasini koymaktir.)\n"
         "2. `phi(AGVE) > phi(RF/ET/LR)` (Bolum 4) — marjinal katki butun alt kumeler uzerinde "
         "ortalandiginda da AGVE lehine olmali.\n"
         "3. Hata korelasyonu: AGVE-klasik ciftleri klasik-klasik ciftlerinden DUSUK olmali "
         "(Bolum 2). Yakinsa, kazanim varsa bile mekanizma 'farkli tumevarim onyargisi' olarak "
         "adlandirilamaz.\n\n"
         "**Negatif sonuc da yayinlanabilir bir sonuctur.** `C3+A ≈ C3` ve `phi(AGVE) ≈ phi(RF)` "
         "cikarsa, dogru cumle sudur: *bilgi eslesiklestirildiginde AGVE ne standalone ne de "
         "topluluk uyesi olarak ek deger getirmez; katki tam toplanabilir yorumlanabilirlik ve "
         "donduruimus yapilandirmanin aktarilabilirligidir.* Bu cumle a9 ile tutarlidir ve "
         "makalenin durusunu zayiflatmaz, netlestirir.\n\n"
         "**Bolum 5 kendi basina bir sonuctur.** Katki yalnizca dusuk benzerlik bantlarinda "
         "(smax < 0.4) veya yeni iskelelerde ortaya cikiyorsa, iddia 'genel topluluk kazanci' "
         "degil *'dagilim-disi sorgularda tamamlayicilik'* olarak dar ve dogru bicimde kurulur.\n\n"
         "Sorgu duzeyi hata analizi: `python scripts/a11_error_analysis.py --dataset "
         f"{a.dataset}`\n"]
    open(os.path.join(RD, f"ENSEMBLE_DIVERSITY_{a.dataset}.md"), "w").write("\n".join(L) + "\n")
    print("\n".join(L)[:4000])
    log(f"[a10] Kaydedildi: {RD}")


if __name__ == "__main__":
    main()
