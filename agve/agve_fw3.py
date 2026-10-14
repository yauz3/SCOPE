"""
AGVE-FW3 = AGVE-FW2 + uc yeni mekanizma (hepsi yalnizca egitim verisiyle, kapali-form LOO):

  1. calibrate="loo"      : sicaklik T,  P <- P^(1/T) / sum.  T, LOO log-loss ile secilir
                            (1-SE kurali, T=1'e dogru). n < loo_min_n ise T = 1.
  2. feat_sharp="soft"    : ozellik-bazli keskinlik. Her ozellik j ve keskinlik s icin 1B LOO
                            log-loss l_js;  a_js = softmax_s(-l_js / fs_tau).
                            P1 = sum_j w_j sum_s a_js P_js   (FW2'de a_js = 1/S sabitti)
  3. AGVEHybrid(mix="loo"): FW3 ile Extra Trees karisim agirligi LOO ile secilir
                            (ET icin n adet kucuk yeniden egitim; n <= 20 icin ucuz).
"""
import numpy as np
from sklearn.base import BaseEstimator, ClassifierMixin
from sklearn.ensemble import ExtraTreesClassifier
from sklearn.utils.multiclass import unique_labels
from .agve_fw2 import AGVEFW2, _Core, EPS, DENSE_MAX_N

LOO_MAX_POINTS = 60


def _ll_vec(P, y):
    return -np.log(np.clip(P[np.arange(len(y)), y], 1e-6, 1))


def _one_se(res, default):
    """res: [(mean, se, value)]; en iyiden 1 SE icindeki, varsayilana en yakin deger."""
    bl, bse, _ = min(res)
    ok = [v for l, _, v in res if l <= bl + bse]
    return min(ok, key=lambda v: abs(v - default))


class AGVEFW3(AGVEFW2):
    def __init__(self, calibrate="loo", T_grid=(1.0, 0.8, 0.65, 0.5, 0.4, 0.3),
                 feat_sharp="soft", fs_tau=0.05, **kw):
        super().__init__(**kw)
        self.calibrate = calibrate
        self.T_grid = T_grid
        self.feat_sharp = feat_sharp
        self.fs_tau = fs_tau

    def get_params(self, deep=True):
        p = super().get_params(deep)
        p.update(calibrate=self.calibrate, T_grid=self.T_grid,
                 feat_sharp=self.feat_sharp, fs_tau=self.fs_tau)
        return p

    # ozellik-bazli keskinlik agirliklari cekirdeklere uygulanir
    def _cores(self, Z, y, scale2="default"):
        cs = super()._cores(Z, y, scale2)
        A = getattr(self, "sharpw_", None)                 # d x S
        if A is not None:
            S = len(self.sharpness_grid)
            for s, c in enumerate(cs):
                c.w = c.w * A[:, s] * S                     # mean_s -> sum_j w_j sum_s a_js P_js
        return cs

    def _loo(self, X, y, cand):
        n, d = X.shape
        S, C = len(self.sharpness_grid), self.C_
        self.sharpw_ = None
        Fs = np.full((n, S, C, d), 1.0 / C)
        W = np.zeros((n, d))
        P2 = np.full((n, C, len(cand)), 1.0 / C)
        ok = np.zeros(n, bool)
        # v1 paketi: n > DENSE_MAX_N ise LOO yalnizca LOO_MAX_POINTS nokta uzerinde (n<=30'da degisiklik yok)
        if n > DENSE_MAX_N and n > LOO_MAX_POINTS:
            eval_idx = np.sort(np.random.default_rng(self.random_state).choice(n, LOO_MAX_POINTS, replace=False))
        else:
            eval_idx = range(n)
        for i in eval_idx:
            m = np.arange(n) != i
            if len(np.unique(y[m])) < C:
                continue
            ok[i] = True
            cs = self._cores(X[m], y[m])
            xi = X[i:i + 1]
            for s, c in enumerate(cs):
                Fs[i, s] = c.post1(xi)[0]
            W[i] = cs[0].w
            if cand:
                P2[i] = np.mean([c.post2(xi, cand)[0] for c in cs], 0)
        # 1B LOO kayiplari: ozellik x keskinlik
        idx = np.arange(n)
        A = np.full((d, S), 1.0 / S)
        if self.feat_sharp in ("soft", "hard") and ok.sum() >= 3:
            L = -np.log(np.clip(Fs[idx[ok], :, y[ok], :], 1e-6, 1)).mean(0)   # S x d
            if self.feat_sharp == "hard":
                A = np.zeros((d, S)); A[np.arange(d), L.argmin(0)] = 1.0
            else:
                Z = -(L - L.min(0)) / self.fs_tau
                A = (np.exp(Z) / np.exp(Z).sum(0)).T
            self.sharpw_ = A
        P1 = np.einsum("nscd,nd,ds->nc", Fs, W, A)
        P1[~ok] = 1.0 / C
        self._loo_P1, self._loo_P2, self._loo_cand, self._loo_ok = P1, P2, list(cand), ok
        return P1, P2

    def fit(self, X, y, X_unlabeled=None):
        self.sharpw_ = None
        self._loo_P1 = None
        super().fit(X, y, X_unlabeled)
        yi = np.searchsorted(self.classes_, y)
        self.T_ = 1.0
        self.loo_proba_ = None
        if self._loo_P1 is not None:
            P = self._loo_P1
            if self.pairs_ and self.share_ > 0:
                ci = [self._loo_cand.index(p) for p in self.pairs_]
                P = (1 - self.share_) * P + self.share_ * self._loo_P2[:, :, ci].mean(2)
            self.loo_proba_ = P
            if self.calibrate == "loo":
                ok = self._loo_ok
                res = []
                for T in self.T_grid:
                    Q = P[ok] ** (1 / T); Q /= Q.sum(1, keepdims=True)
                    li = _ll_vec(Q, yi[ok])
                    res.append((li.mean(), li.std(ddof=1) / np.sqrt(ok.sum()), T))
                self.T_ = _one_se(res, 1.0)
        return self

    def predict_proba(self, X):
        P = super().predict_proba(X)
        if self.T_ != 1.0:
            P = P ** (1 / self.T_)
            P /= P.sum(1, keepdims=True)
        return P


class AGVEHybrid(BaseEstimator, ClassifierMixin):
    """FW3 + Extra Trees. mix='loo': agirlik LOO log-loss ile (1-SE, 0.5'e dogru)."""

    def __init__(self, fw_params=None, mix="loo", mix_grid=(0.25, 0.4, 0.5, 0.6, 0.75),
                 n_trees=500, loo_trees=150, loo_min_n=6, random_state=0):
        self.fw_params = fw_params
        self.mix = mix
        self.mix_grid = mix_grid
        self.n_trees = n_trees
        self.loo_trees = loo_trees
        self.loo_min_n = loo_min_n
        self.random_state = random_state

    def fit(self, X, y):
        X = np.asarray(X, float)
        self.classes_ = unique_labels(y)
        yi = np.searchsorted(self.classes_, y)
        self.fw_ = AGVEFW3(random_state=self.random_state, **(self.fw_params or {})).fit(X, y)
        self.et_ = ExtraTreesClassifier(self.n_trees, random_state=self.random_state,
                                        n_jobs=1).fit(X, y)
        self.w_ = 0.5
        n = len(y)
        Pf = self.fw_.loo_proba_
        if self.mix == "loo" and n >= self.loo_min_n and Pf is not None:
            if self.fw_.T_ != 1.0:
                Pf = Pf ** (1 / self.fw_.T_); Pf /= Pf.sum(1, keepdims=True)
            Pe = np.full((n, len(self.classes_)), 1.0 / len(self.classes_))
            ok = np.zeros(n, bool)
            for i in range(n):
                m = np.arange(n) != i
                if len(np.unique(yi[m])) < len(self.classes_):
                    continue
                et = ExtraTreesClassifier(self.loo_trees, random_state=self.random_state,
                                          n_jobs=1).fit(X[m], yi[m])
                Pe[i, et.classes_] = et.predict_proba(X[i:i + 1])[0]
                ok[i] = True
            ok &= self.fw_._loo_ok
            if ok.sum() >= 4:
                res = []
                for w in self.mix_grid:
                    li = _ll_vec(w * Pf[ok] + (1 - w) * Pe[ok], yi[ok])
                    res.append((li.mean(), li.std(ddof=1) / np.sqrt(ok.sum()), w))
                self.w_ = _one_se(res, 0.5)
        return self

    def predict_proba(self, X):
        return self.w_ * self.fw_.predict_proba(X) + (1 - self.w_) * self.et_.predict_proba(X)

    def predict(self, X):
        return self.classes_[self.predict_proba(X).argmax(1)]


class AGVEFW3OOD(AGVEFW3):
    """LOO sicakligi yalnizca egitim kutusu icinde tam uygulanir; kutu disina cikildikca
    T_eff(x) -> 1 (keskinlestirme geri alinir):
        out(x) = mean_j max(0, x_j - max_j, min_j - x_j) / sqrt(scale2_j)
        T_eff  = 1 + (T - 1) * exp(-out(x) / ood_scale)"""

    def __init__(self, ood_scale=0.5, **kw):
        super().__init__(**kw)
        self.ood_scale = ood_scale

    def get_params(self, deep=True):
        p = super().get_params(deep); p.update(ood_scale=self.ood_scale); return p

    def fit(self, X, y, X_unlabeled=None):
        super().fit(X, y, X_unlabeled)
        X = np.asarray(X, float)
        self.lo_, self.hi_ = X.min(0), X.max(0)
        s = np.sqrt(np.median(((X[:, None] - X[None]) ** 2)[np.triu_indices(len(X), 1)], 0))
        self.sd_ = np.where(s > 1e-9, s, np.inf)
        return self

    def predict_proba(self, X):
        T = self.T_
        self.T_ = 1.0
        P = super().predict_proba(X)
        self.T_ = T
        if T == 1.0:
            return P
        X = np.asarray(X, float)
        out = (np.maximum(0, X - self.hi_) + np.maximum(0, self.lo_ - X)) / self.sd_
        Te = 1 + (T - 1) * np.exp(-out.mean(1) / self.ood_scale)
        Q = P ** (1 / Te[:, None])
        return Q / Q.sum(1, keepdims=True)
