"""
AGVE-v4 = AGVE-Meta (ozellik-bazli 1B/2B uzmanlar) + TAM BOYUTLU soft-Voronoi uzmani.

Neden: 1B/2B yapi, az sayida ama birlikte calisan ozelliklerde (Iris gibi) yetersiz.
Tam boyutlu uzman:
   D^2(x, z) = sum_j v_j (x_j - z_j)^2 / s2_j ,  v_j = d * sep_j^p / sum sep^p  (ayrim agirlikli)
   K = exp(-sharp * D^2 / median(D^2)),  sharp grid'i uzerinden ortalama
   Ayni cok-olcekli alt-kume ensemble (k^alpha) -> AGVE ile ayni yapi, tam boyutta
   LOO sicaklik kalibrasyonu (kapali form: kosegen cikarilir)
Karisim:  P = (1 - lam) P_FW + lam P_full
   n >= loo_min_n : lam LOO log-loss ile {0, .25, .5, .75} (1-SE kurali, lam_default'a dogru)
   n <  loo_min_n : lam = lam_default(d) = lam_small if d <= d_small else lam_large
"""
from itertools import combinations
from math import comb
import numpy as np
from sklearn.base import BaseEstimator, ClassifierMixin
from sklearn.utils.multiclass import unique_labels
from .agve_fw2 import _feature_scale, subset_levels
from .agve_fw3 import AGVEFW3OOD, _one_se, _ll_vec

EPS = 1e-12
META_CFG = dict(sharpness_grid=(2.0, 8.0, 32.0, 128.0, 512.0), sep_power=1.0, alpha=-1.0,
                min_frac=0.25, max_subsets_per_size=20, n_pairs=20, loo_min_n=4, ood_scale=1.0)


def _subsets(n, y, C, alpha, min_frac, max_per, rng):
    k_min = max(C, int(np.ceil(min_frac * n)), 2)
    levels = []
    for k in subset_levels(n, k_min):
        if k == n:
            subs = [tuple(range(n))]
        elif comb(n, k) <= max_per:
            subs = list(combinations(range(n), k))
        else:
            subs = list({tuple(sorted(rng.choice(n, k, replace=False)))
                         for _ in range(4 * max_per)})[:max_per]
        subs = [np.array(s) for s in subs if len(np.unique(y[list(s)])) == C]
        if subs:
            levels.append((k, subs))
    w = np.array([k ** alpha for k, _ in levels], float)
    return levels, w / w.sum()


class FullVoronoi(BaseEstimator, ClassifierMixin):
    def __init__(self, sharpness_grid=(0.5, 1.0, 2.0, 4.0), sep_power=1.0, alpha=-1.0,
                 min_frac=0.25, max_subsets_per_size=20, calibrate=True, loo_min_n=4,
                 T_grid=(1.0, 0.8, 0.65, 0.5, 0.4, 0.3), random_state=0):
        self.sharpness_grid = sharpness_grid
        self.sep_power = sep_power
        self.alpha = alpha
        self.min_frac = min_frac
        self.max_subsets_per_size = max_subsets_per_size
        self.calibrate = calibrate
        self.loo_min_n = loo_min_n
        self.T_grid = T_grid
        self.random_state = random_state

    def _D2(self, A, B):
        return (((A[:, None, :] - B[None]) ** 2) * self.v_).sum(-1)

    def _post(self, K, cols, y):
        """K: N x n (tek keskinlik), cols: alt-kume indeksleri -> N x C."""
        S = np.stack([K[:, cols][:, y[cols] == c].sum(1) / max((y[cols] == c).sum(), 1)
                      for c in range(self.C_)], 1) + 1e-12
        return S / S.sum(1, keepdims=True)

    def fit(self, X, y):
        rng = np.random.default_rng(self.random_state)
        X = np.asarray(X, float)
        self.classes_ = unique_labels(y)
        yi = np.searchsorted(self.classes_, y)
        self.C_ = C = len(self.classes_)
        n, d = X.shape
        s2 = _feature_scale(X)
        valid = s2 > 1e-12
        s2 = np.where(valid, s2, 1.0)
        mu = np.stack([X[yi == c].mean(0) for c in range(C)])
        sep = np.where(valid, (mu.max(0) - mu.min(0)) / np.sqrt(s2) + 1e-3, 0.0) ** self.sep_power
        sep = np.where(valid, sep, 0.0)
        self.v_ = sep / (sep.sum() + EPS) * valid.sum() / s2
        D = self._D2(X, X)
        iu = np.triu_indices(n, 1)
        self.med_ = max(np.median(D[iu]), EPS) if n > 1 else 1.0
        self.X_, self.y_ = X, yi
        self.M_ = None
        self.levels_, self.level_w_ = _subsets(n, yi, C, self.alpha, self.min_frac,
                                               self.max_subsets_per_size, rng)
        # LOO (tam veri modeli, kapali form)
        self.T_ = 1.0
        self.loo_proba_ = None
        self.loo_ok_ = np.zeros(n, bool)
        cnt = np.bincount(yi, minlength=C)
        if n >= self.loo_min_n and cnt.min() >= 2:
            P = 0
            for sh in self.sharpness_grid:
                K = np.exp(-sh * D / self.med_)
                np.fill_diagonal(K, 0.0)
                S = np.stack([K[:, yi == c].sum(1) / (cnt[c] - (yi == c)) for c in range(C)], 1) + 1e-12
                P = P + S / S.sum(1, keepdims=True)
            P = P / len(self.sharpness_grid)
            self.loo_proba_, self.loo_ok_ = P, np.ones(n, bool)
            if self.calibrate:
                res = []
                for T in self.T_grid:
                    Q = P ** (1 / T); Q /= Q.sum(1, keepdims=True)
                    li = _ll_vec(Q, yi)
                    res.append((li.mean(), li.std(ddof=1) / np.sqrt(n), T))
                self.T_ = _one_se(res, 1.0)
        return self

    def _membership(self):
        """Tum alt-kumeler icin (n x L*C) agirlik matrisi: K @ M -> sinif ortalamalari."""
        if getattr(self, "M_", None) is None:
            cols, wts = [], []
            for wl, (k, subs) in zip(self.level_w_, self.levels_):
                for s in subs:
                    m = np.zeros(len(self.y_), bool); m[s] = True
                    cols.append(np.stack([(m & (self.y_ == c)) / max((m & (self.y_ == c)).sum(), 1)
                                          for c in range(self.C_)], 1))
                    wts.append(wl / len(subs))
            self.M_ = np.concatenate(cols, 1)            # n x (L*C)
            self.Mw_ = np.array(wts)
        return self.M_, self.Mw_

    def predict_proba(self, X, calibrated=True):
        X = np.asarray(X, float)
        D = self._D2(X, self.X_)
        M, w = self._membership()
        L = len(w)
        out = 0
        for sh in self.sharpness_grid:
            S = (np.exp(-sh * D / self.med_) @ M).reshape(len(X), L, self.C_) + 1e-12
            out = out + np.einsum("nlc,l->nc", S / S.sum(2, keepdims=True), w)
        P = out / len(self.sharpness_grid)
        if calibrated and self.T_ != 1.0:
            P = P ** (1 / self.T_); P /= P.sum(1, keepdims=True)
        return P

    def predict(self, X):
        return self.classes_[self.predict_proba(X).argmax(1)]


FULL_DEFAULT = dict(sharpness_grid=(1.0, 2.0, 4.0, 8.0), sep_power=0.0)


class AGVEv4(BaseEstimator, ClassifierMixin):
    # Varsayilanlar Kat A'da secildi (Tur 9): sabit lam=0.25, Full uzman grid (1,2,4,8), sep_power=0.
    # LOO ile adaptif lam denendi, sabit 0.25'ten iyi degildi -> lam_grid=(0.0,.25,.5,.75) ile acilabilir.
    def __init__(self, fw_params=None, full_params=None, lam_grid=(0.25,),
                 lam_small=0.25, lam_large=0.25, d_small=8, loo_min_n=6, random_state=0):
        self.fw_params = fw_params
        self.full_params = full_params
        self.lam_grid = lam_grid
        self.lam_small = lam_small
        self.lam_large = lam_large
        self.d_small = d_small
        self.loo_min_n = loo_min_n
        self.random_state = random_state

    def fit(self, X, y):
        X = np.asarray(X, float)
        self.classes_ = unique_labels(y)
        yi = np.searchsorted(self.classes_, y)
        n, d = X.shape
        self.fw_ = AGVEFW3OOD(random_state=self.random_state,
                              **{**META_CFG, **(self.fw_params or {})}).fit(X, y)
        self.lam_default_ = self.lam_small if d <= self.d_small else self.lam_large
        self.lam_ = self.lam_default_
        need_full = max(self.lam_grid) > 0 or self.lam_ > 0
        self.full_ = FullVoronoi(random_state=self.random_state,
                                 **{**FULL_DEFAULT, **(self.full_params or {})}).fit(X, y) if need_full else None
        Pf, Pv = self.fw_.loo_proba_, getattr(self.full_, "loo_proba_", None)
        if n >= self.loo_min_n and Pf is not None and Pv is not None:
            ok = getattr(self.fw_, "_loo_ok", np.zeros(n, bool)) & self.full_.loo_ok_
            if ok.sum() >= 4:
                Tf, Tv = self.fw_.T_, self.full_.T_
                A = Pf[ok] ** (1 / Tf); A /= A.sum(1, keepdims=True)
                B = Pv[ok] ** (1 / Tv); B /= B.sum(1, keepdims=True)
                res = []
                for lam in self.lam_grid:
                    li = _ll_vec((1 - lam) * A + lam * B, yi[ok])
                    res.append((li.mean(), li.std(ddof=1) / np.sqrt(ok.sum()), lam))
                self.lam_ = _one_se(res, self.lam_default_)
        return self

    def predict_proba(self, X):
        P = self.fw_.predict_proba(X)
        if self.lam_ > 0:
            P = (1 - self.lam_) * P + self.lam_ * self.full_.predict_proba(X)
        return P

    def predict(self, X):
        return self.classes_[self.predict_proba(X).argmax(1)]


class AGVEv4ET(BaseEstimator, ClassifierMixin):
    """AGVE-v4 + Extra Trees, esit agirlik (LOO ile agirlik secimi fayda saglamadi)."""
    def __init__(self, n_trees=500, random_state=0):
        self.n_trees = n_trees
        self.random_state = random_state

    def fit(self, X, y):
        from sklearn.ensemble import ExtraTreesClassifier
        self.classes_ = unique_labels(y)
        self.a_ = AGVEv4(random_state=self.random_state).fit(X, y)
        self.b_ = ExtraTreesClassifier(self.n_trees, random_state=self.random_state).fit(X, y)
        return self

    def predict_proba(self, X):
        return 0.5 * self.a_.predict_proba(X) + 0.5 * self.b_.predict_proba(X)

    def predict(self, X):
        return self.classes_[self.predict_proba(X).argmax(1)]
