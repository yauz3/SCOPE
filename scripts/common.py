"""Ortak altyapi: veri yukleme, epizot ornekleme, model havuzu, metrikler, cikti yollari.

Tasarim kurallari:
  * Tum sonuclar results/ altina yazilir (veri degil). Veri data/ altinda kalir.
  * Tum modeller her epizotta AYNI destek ve AYNI sorgu setini gorur (eslestirilmis karsilastirma).
  * Epizot tohumlari icerikten turetilir (zlib.crc32), yani betik sirasindan bagimsizdir.
  * AGVE cekirdek parametreleri DONDURULMUSTUR (agve/frozen.py); hicbir betik onlari degistirmez.
"""
import os, sys, time, json, zlib, hashlib, platform, warnings
import numpy as np
import pandas as pd

warnings.filterwarnings("ignore")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "scripts"))
DATA = os.path.join(ROOT, os.environ.get("AGVE_DATA", "data"))
RESULTS = os.path.join(ROOT, os.environ.get("AGVE_RESULTS", "results"))

from sklearn.ensemble import RandomForestClassifier, ExtraTreesClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.naive_bayes import GaussianNB
from sklearn.svm import SVC
from sklearn.metrics import (roc_auc_score, average_precision_score, log_loss, brier_score_loss,
                             balanced_accuracy_score)
from agve import AGVE, TanimotoVoronoi, tanimoto_distance, FROZEN_TANIMOTO
import agve as _agve
from smalldata_baselines import ProtoNetTanimoto, GPTanimoto, ShrinkageLDA, tabpfn_factory

CFG = json.load(open(os.path.join(ROOT, "configs", "benchmarks.json")))
HYP = json.load(open(os.path.join(ROOT, "configs", "hypotheses.json")))
NOVELTY_BANDS = [tuple(b) for b in HYP["novelty_bands"]]
SIZES_MAIN = HYP["learning_curve_sizes"]
_T0 = time.time()


def log(msg):
    print(f"[{time.strftime('%H:%M:%S')} +{(time.time()-_T0)/60:6.1f}dk] {msg}", flush=True)


def outdir(*parts):
    p = os.path.join(RESULTS, *parts)
    os.makedirs(p, exist_ok=True)
    return p


def environment():
    env = dict(python=platform.python_version(), platform=platform.platform(),
               agve=getattr(_agve, "__version__", "?"))
    for m in ["numpy", "scipy", "pandas", "sklearn", "rdkit", "matplotlib", "statsmodels", "tabpfn"]:
        try:
            env[m] = __import__(m).__version__
        except Exception:
            env[m] = None
    return env


def write_run_config(res_dir, script, cfg):
    h = hashlib.sha256(json.dumps(cfg, sort_keys=True, default=str).encode()).hexdigest()[:12]
    frozen = json.load(open(os.path.join(ROOT, "configs", "frozen_config.json")))
    json.dump(dict(script=script, config=cfg, config_hash=h, environment=environment(),
                   frozen_config_id=frozen["selected_config_id"],
                   frozen_hash=hashlib.sha256(json.dumps(frozen["config"], sort_keys=True).encode()).hexdigest()[:12],
                   written=time.strftime("%Y-%m-%d %H:%M:%S")),
              open(os.path.join(res_dir, f"run_config_{script}.json"), "w"), indent=2, default=str)
    return h


# ------------------------------------------------------------------ veri
def load(dataset):
    Z = np.load(os.path.join(DATA, "features", f"{dataset}.npz"), allow_pickle=False)
    F = {k: Z[k] for k in Z.files}
    F["ecfp"] = F["ecfp"].astype(float); F["maccs"] = F["maccs"].astype(float); F["_name"] = dataset
    return F


def label_profile(F, task):
    """Meta-egitim gorevlerinin etiket profili (hedef ve diger TEST gorevleri haric; NaN -> 0.5)."""
    ntr = CFG["datasets"][F["_name"]]["test_tasks"][0]
    cols = [u for u in range(ntr) if u != task]
    return np.nan_to_num(F["Y"][:, cols], nan=0.5)


def ep_rng(*key):
    return np.random.default_rng(zlib.crc32("|".join(map(str, key)).encode()))


def episode_total_n(y, n, rng, rep):
    """Toplam n etiketli molekul; siniflar olabildigince dengeli. Tek n'de fazladan ornegin hangi
    sinifa gidecegi tekrarlar arasinda DONUSUMLU (rep % 2) -> sistematik yanlilik yok."""
    pos, neg = np.where(y == 1)[0], np.where(y == 0)[0]
    k1 = n // 2 + ((rep % 2) if n % 2 else 0)
    k0 = n - k1
    if k1 < 1 or k0 < 1 or k1 > len(pos) or k0 > len(neg):
        return None, None
    s = np.r_[rng.choice(pos, k1, replace=False), rng.choice(neg, k0, replace=False)]
    return s, np.setdiff1d(np.arange(len(y)), s)


def episode_per_class(y, k, rng):
    """Yayimlanmis protokoller: k pozitif + k negatif."""
    pos, neg = np.where(y == 1)[0], np.where(y == 0)[0]
    if k > len(pos) or k > len(neg):
        return None, None
    s = np.r_[rng.choice(pos, k, replace=False), rng.choice(neg, k, replace=False)]
    return s, np.setdiff1d(np.arange(len(y)), s)


# ------------------------------------------------------------------ modeller
def _agve_view(view):
    def f(F, S, Q, ys, r, c):
        if view == "desc":
            return AGVE(optimized="frozen", random_state=r).fit(
                F["desc"][S], ys, feature_names=list(F["desc_names"])).predict_proba(F["desc"][Q])[:, 1]
        return TanimotoVoronoi(random_state=r, **FROZEN_TANIMOTO).fit(
            F[view][S], ys).predict_proba(F[view][Q])[:, 1]
    return f


def _agve_lp(F, S, Q, ys, r, c):
    LP = c["LP"]
    return AGVE(optimized="frozen", random_state=r).fit(LP[S], ys).predict_proba(LP[Q])[:, 1]


def _agve_default_desc(F, S, Q, ys, r, c):
    return AGVE(optimized=False, random_state=r).fit(F["desc"][S], ys).predict_proba(F["desc"][Q])[:, 1]


def _sk(view, make):
    def f(F, S, Q, ys, r, c):
        return make(r).fit(F[view][S], ys).predict_proba(F[view][Q])[:, 1]
    return f


def _svm_tan(F, S, Q, ys, r, c):
    E = F["ecfp"]; Kss = 1 - tanimoto_distance(E[S], E[S]); Kqs = 1 - tanimoto_distance(E[Q], E[S])
    d = SVC(kernel="precomputed", C=1.0).fit(Kss, ys).decision_function(Kqs)
    return 1 / (1 + np.exp(-d))


def _knn_tan(F, S, Q, ys, r, c):
    K = 1 - tanimoto_distance(F["ecfp"][Q], F["ecfp"][S])
    return 0.5 + 0.5 * (K[:, ys == 1].max(1) - K[:, ys == 0].max(1))


BASE = {
    # --- AGVE (dondurulmus cekirdek), yapi izi
    "AGVE-Desc":      _agve_view("desc"),
    "AGVE-ECFP":      _agve_view("ecfp"),
    "AGVE-MACCS":     _agve_view("maccs"),
    # --- klasik referanslar
    "RF-ECFP":        _sk("ecfp", lambda s: RandomForestClassifier(500, random_state=s, n_jobs=1)),
    "ET-ECFP":        _sk("ecfp", lambda s: ExtraTreesClassifier(500, random_state=s, n_jobs=1)),
    "LR-ECFP":        _sk("ecfp", lambda s: LogisticRegression(C=0.1, max_iter=3000)),
    "GNB-Desc":       _sk("desc", lambda s: GaussianNB(var_smoothing=1e-2)),
    "SVM-Tanimoto":   _svm_tan,
    "kNN-Tanimoto":   _knn_tan,
    # --- kucuk-veri icin TASARLANMIS referanslar
    "ProtoNet-T":     _sk("ecfp", lambda s: ProtoNetTanimoto()),
    "GP-Tanimoto":    _sk("ecfp", lambda s: GPTanimoto(random_state=s)),
    "ShrinkLDA-Desc": _sk("desc", lambda s: ShrinkageLDA()),
    # --- ablasyon / transfer
    "AGVEdef-Desc":   _agve_default_desc,
    "AGVE-LP":        _agve_lp,
}
# TabPFN ~12x yavastir (epizot basina ~11 sn, AGVE ~0.9 sn). Kapatmak icin: AGVE_SKIP_TABPFN=1
_tab = None if os.environ.get("AGVE_SKIP_TABPFN") == "1" else tabpfn_factory()
HAVE_TABPFN = _tab is not None
if HAVE_TABPFN:
    BASE["TabPFN-Desc"] = _sk("desc", _tab)

COMPOSITE = {
    "AGVE-MV":  ["AGVE-Desc", "AGVE-ECFP", "AGVE-MACCS"],      # BIRINCIL yapi modeli
    "AGVE-DE":  ["AGVE-Desc", "AGVE-ECFP"],                    # gorunum ablasyonu
    "AGVE-DM":  ["AGVE-Desc", "AGVE-MACCS"],
    "AGVE-EM":  ["AGVE-ECFP", "AGVE-MACCS"],
}
TRACK = {m: "yapi" for m in list(BASE) + list(COMPOSITE)}
TRACK.update({"AGVE-LP": "transfer", "AGVE-TL": "transfer", "TabPFN-Desc": "on-egitimli"})
PRIMARY = HYP["primary_model"]
CLASSICAL = HYP["primary_classical"]
SMALLDATA = [m for m in HYP["smalldata_baselines"] if m in BASE]
VIEW_ABLATION = ["AGVE-Desc", "AGVE-ECFP", "AGVE-MACCS", "AGVE-DE", "AGVE-DM", "AGVE-EM", "AGVE-MV"]
DEFAULT_MODELS = (["AGVE-MV", "AGVE-Desc", "AGVE-ECFP", "AGVE-MACCS", "AGVE-DE", "AGVE-DM", "AGVE-EM"]
                  + ["AGVEdef-Desc"] + CLASSICAL + ["GNB-Desc", "kNN-Tanimoto"] + SMALLDATA
                  + ["AGVE-LP", "AGVE-TL"])


def predict_all(F, S, Q, ys, seed, LP, models):
    """Istenen modelleri calistirir, bilesenleri paylasir. Donus: {model: p}, {model: saniye}."""
    need = set()
    for m in models:
        if m in COMPOSITE:
            need |= set(COMPOSITE[m])
        elif m == "AGVE-TL":
            need |= set(COMPOSITE["AGVE-MV"]) | {"AGVE-LP"}
        else:
            need.add(m)
    P, T = {}, {}
    ctx = {"LP": LP}
    for m in sorted(need):
        t = time.time(); P[m] = np.asarray(BASE[m](F, S, Q, ys, seed, ctx), float); T[m] = time.time() - t
    for m, parts in COMPOSITE.items():
        if m in models:
            P[m] = np.mean([P[p] for p in parts], 0); T[m] = sum(T[p] for p in parts)
    if "AGVE-TL" in models:
        mv = np.mean([P[p] for p in COMPOSITE["AGVE-MV"]], 0)
        P["AGVE-TL"] = 0.5 * mv + 0.5 * P["AGVE-LP"]
        T["AGVE-TL"] = sum(T[p] for p in COMPOSITE["AGVE-MV"]) + T["AGVE-LP"]
    return {m: P[m] for m in models}, {m: T[m] for m in models}


# ------------------------------------------------------------------ metrikler
def ece(y, p, bins=10):
    e = np.linspace(0, 1, bins + 1); b = np.clip(np.digitize(p, e[1:-1]), 0, bins - 1)
    return float(sum((b == k).mean() * abs(p[b == k].mean() - y[b == k].mean())
                     for k in range(bins) if (b == k).any()))


def calibration_slope_intercept(y, p):
    from sklearn.linear_model import LogisticRegression as LR
    q = np.clip(p, 1e-6, 1 - 1e-6); z = np.log(q / (1 - q)).reshape(-1, 1)
    if len(np.unique(y)) < 2 or np.std(z) < 1e-9:
        return np.nan, np.nan
    m = LR(C=1e6, max_iter=2000).fit(z, y)
    return float(m.coef_[0, 0]), float(m.intercept_[0])


def prior_adjust(p, pi_support, pi_query):
    """Destek dengeli (pi_support), sorgu dogal prevalansta (pi_query) -> oncelik (prior) duzeltmesi."""
    p = np.clip(np.asarray(p, float), 1e-6, 1 - 1e-6)
    odds = p / (1 - p) * (pi_query / (1 - pi_query)) * ((1 - pi_support) / pi_support)
    return odds / (1 + odds)


def metrics(y, p, extra=False):
    p = np.clip(np.asarray(p, float), 1e-6, 1 - 1e-6)
    out = dict(auc=roc_auc_score(y, p), pr_auc=average_precision_score(y, p),
               log_loss=log_loss(y, p, labels=[0, 1]), brier=brier_score_loss(y, p), ece=ece(y, p),
               bal_acc=balanced_accuracy_score(y, (p >= 0.5).astype(int)))
    if extra:
        s, i = calibration_slope_intercept(y, p)
        out.update(cal_slope=s, cal_intercept=i)
    return out


def band_metrics(y, p, smax):
    out = {}
    for lo, hi in NOVELTY_BANDS:
        m = (smax >= lo) & (smax < hi)
        tag = f"{lo:.1f}_{min(hi,1.0):.1f}"
        out[f"auc_sim_{tag}"] = (roc_auc_score(y[m], p[m])
                                 if m.sum() >= 10 and 0 < y[m].sum() < m.sum() else np.nan)
        out[f"n_sim_{tag}"] = int(m.sum())
        out[f"pos_sim_{tag}"] = float(y[m].mean()) if m.sum() else np.nan
    return out


def holm(pvals):
    p = np.asarray(pvals, float); o = np.argsort(p); m = len(p); adj = np.empty(m); run = 0.0
    for r, i in enumerate(o):
        run = max(run, (m - r) * p[i]); adj[i] = min(1.0, run)
    return adj


def cohen_dz(diff):
    d = np.asarray(diff, float); d = d[np.isfinite(d)]
    s = d.std(ddof=1) if len(d) > 1 else np.nan
    return float(d.mean() / s) if s and s > 1e-12 else np.nan


def rank_biserial(x, y):
    from scipy.stats import rankdata
    d = np.asarray(x, float) - np.asarray(y, float); d = d[np.isfinite(d) & (d != 0)]
    if len(d) == 0:
        return np.nan
    r = rankdata(np.abs(d))
    return float((r[d > 0].sum() - r[d < 0].sum()) / r.sum())


def aulc(series, nmin=2, nmax=10):
    """Ogrenme egrisi altindaki normalize alan (trapez). series: indeks n, deger metrik."""
    s = series[(series.index >= nmin) & (series.index <= nmax)].sort_index()
    if len(s) < 2:
        return np.nan
    x = s.index.values.astype(float)
    trapz = np.trapezoid if hasattr(np, "trapezoid") else np.trapz
    return float(trapz(s.values, x) / (x[-1] - x[0]))


def md(df):
    try:
        return df.to_markdown()
    except ImportError:
        return "```\n" + df.to_string() + "\n```"


# ---------------------------------------------------------------- atomik yazim
# Gerekce: tek bir .csv.gz dosyasina mode="a" ile eklemek, kosu yarida kesilirse
# (SIGTERM, kota, elektrik) yarim bir gzip uyesi birakir ve dosya KALICI olarak
# bozulur; --resume de bozuk dosyanin ustune eklemeye devam eder. Bu yuzden her
# flush ayri bir parca dosyasina atomik (tmp + os.replace) yazilir, kosu sonunda
# parcalar tek dosyada birlestirilir.

def atomic_write_csv(df, path, **kw):
    """df -> path, atomik: once .tmp, sonra os.replace. Yarim dosya olusmaz."""
    tmp = path + ".tmp"
    if path.endswith(".gz"):
        kw.setdefault("compression", "gzip")
    df.to_csv(tmp, index=False, **kw)
    os.replace(tmp, path)


def _shard_dir(path):
    d, b = os.path.dirname(path), os.path.basename(path)
    return os.path.join(d, "_shards_" + b.split(".")[0])


def csv_is_readable(path):
    """Dosya butun bir sekilde okunabiliyor mu (bozuk gzip tespiti)."""
    try:
        for _ in pd.read_csv(path, chunksize=200_000):
            pass
        return True
    except Exception:
        return False


class ShardWriter:
    """Akis halinde buyuk tahmin tablolari icin bozulmaya dayanikli yazici.

    w = ShardWriter(PRED, resume=a.resume)
    w.write(df) ...            # her cagri atomik bir parca dosyasi
    w.finalize()               # parcalari PRED icinde birlestirir, parcalari siler
    """

    def __init__(self, path, resume=False):
        self.path, self.dir = path, _shard_dir(path)
        os.makedirs(self.dir, exist_ok=True)
        self.i = 0
        if not resume:
            for f in sorted(os.listdir(self.dir)):
                os.remove(os.path.join(self.dir, f))
            if os.path.exists(path):
                os.remove(path)
            return
        # resume: tamamlanmis onceki kosunun dosyasi varsa ilk parca olarak devral
        if os.path.exists(path):
            if not csv_is_readable(path):
                raise SystemExit(
                    f"\n[HATA] {path} bozuk (yarida kesilmis bir kosudan kalma).\n"
                    f"       Metrik dosyasi bu epizotlari 'hazir' sayacagi icin tahminler\n"
                    f"       kurtarilamaz. --resume ile devam etmek yerine bu veri setinin\n"
                    f"       sonuclarini silip bastan calistirin:\n"
                    f"       rm -f {os.path.join(os.path.dirname(path), '*_' + os.path.basename(path).split('_', 1)[1].split('.')[0] + '.*')}\n")
            os.replace(path, os.path.join(self.dir, "part0000.csv.gz"))
        self.i = len([f for f in os.listdir(self.dir) if f.startswith("part")])

    def write(self, df):
        if df is None or len(df) == 0:
            return
        atomic_write_csv(df, os.path.join(self.dir, f"part{self.i:04d}.csv.gz"))
        self.i += 1

    def finalize(self):
        parts = sorted(f for f in os.listdir(self.dir) if f.startswith("part"))
        if not parts:
            return self.path
        frames = []
        for f in parts:
            p = os.path.join(self.dir, f)
            try:
                frames.append(pd.read_csv(p))
            except Exception as e:      # parca bozuksa atla, kosuyu dusurme
                log(f"  [uyari] bozuk parca atlandi: {f} ({e})")
        if frames:
            atomic_write_csv(pd.concat(frames, ignore_index=True), self.path)
        for f in parts:
            os.remove(os.path.join(self.dir, f))
        try:
            os.rmdir(self.dir)
        except OSError:
            pass
        return self.path


def read_predictions(path):
    """Tahmin arsivini oku; bozuksa ham zlib hatasi yerine anlasilir mesaj ver."""
    try:
        return pd.read_csv(path)
    except Exception as e:
        raise SystemExit(
            f"\n[HATA] Tahmin dosyasi okunamadi: {path}\n"
            f"       ({type(e).__name__}: {e})\n"
            f"       Muhtemelen yarida kesilmis bir kosudan kalmis bozuk bir arsiv.\n"
            f"       Bu veri setinin ogrenme egrisi sonuclarini silip yeniden uretin:\n"
            f"       rm -f {os.path.dirname(path)}/*_<veriseti>.* && bash run_experiment.sh E1 <veriseti>\n")
