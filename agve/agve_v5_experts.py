"""
AGVE-v5 yeni uzmanlar.

LinProto: olcek-normalize (median |x_ij-x_lj|^2) uzayda sinif-merkezi prototip siniflandirici
          (diyagonal LDA / nearest-centroid ailesi). Dogrusal karar siniri verir; v4'un
          zayif oldugu, Logistic'in kazandigi gorevleri (AbaloneRings, BCWOriginal) hedefler.
   D_c(x) = sum_j v_j (z_j - mu_cj)^2 ,  v_j ~ sep_j^p (normalize)
   P(c|x) ~ exp(-beta * D_c(x) / m),   m = median_i D_{y_i}(x_i)
   beta: n >= loo_min_n ise kapali-form LOO log-loss ile (merkez i'siz yeniden hesaplanir).
"""
import numpy as np
from sklearn.base import BaseEstimator, ClassifierMixin
from sklearn.utils.multiclass import unique_labels
from .agve_fw2 import _feature_scale

EPS = 1e-12


class LinProto(BaseEstimator, ClassifierMixin):
    def __init__(self, sep_power=1.0, beta_grid=(0.5, 1.0, 2.0, 4.0, 8.0), beta_default=2.0,
                 loo_min_n=4):
        self.sep_power = sep_power
        self.beta_grid = beta_grid
        self.beta_default = beta_default
        self.loo_min_n = loo_min_n

    def _D(self, Z, mu):
        return ((Z[:, None, :] - mu[None]) ** 2 * self.v_).sum(-1)        # N x C

    @staticmethod
    def _soft(D, beta, m):
        L = -beta * D / (m + EPS)
        L -= L.max(1, keepdims=True)
        P = np.exp(L)
        return P / P.sum(1, keepdims=True)

    def fit(self, X, y):
        X = np.asarray(X, float)
        self.classes_ = unique_labels(y)
        yi = np.searchsorted(self.classes_, y)
        n, d = X.shape
        C = len(self.classes_)
        s2 = _feature_scale(X)
        self.valid_ = s2 > 1e-12
        self.sc_ = np.sqrt(np.where(self.valid_, s2, 1.0))
        Z = X / self.sc_
        mu = np.stack([Z[yi == c].mean(0) for c in range(C)])
        sep = (mu.max(0) - mu.min(0))
        v = np.where(self.valid_, (sep + 1e-3) ** self.sep_power, 0.0)
        self.v_ = v / (v.sum() + EPS)
        self.mu_ = mu
        Dtr = self._D(Z, mu)
        self.m_ = float(np.median(Dtr[np.arange(n), yi])) + EPS
        # kapali-form LOO: i'nin kendi sinif merkezi i'siz
        nc = np.bincount(yi, minlength=C)
        Dloo = Dtr.copy()
        ok = nc[yi] >= 2
        for i in np.where(ok)[0]:
            c = yi[i]
            mu_i = (nc[c] * mu[c] - Z[i]) / (nc[c] - 1)
            Dloo[i, c] = ((Z[i] - mu_i) ** 2 * self.v_).sum()
        self.beta_ = self.beta_default
        self.loo_ok_ = ok
        if n >= self.loo_min_n and ok.sum() >= 4:
            best = []
            for b in self.beta_grid:
                P = self._soft(Dloo[ok], b, self.m_)
                li = -np.log(np.clip(P[np.arange(ok.sum()), yi[ok]], 1e-6, 1))
                best.append((li.mean(), li.std(ddof=1) / np.sqrt(ok.sum()), b))
            bl, bse, _ = min(best)
            cand = [b for l, _, b in best if l <= bl + bse]
            self.beta_ = min(cand, key=lambda b: abs(np.log(b / self.beta_default)))
        self.loo_proba_ = self._soft(Dloo, self.beta_, self.m_)
        return self

    def predict_proba(self, X):
        Z = np.asarray(X, float) / self.sc_
        return self._soft(self._D(Z, self.mu_), self.beta_, self.m_)

    def predict(self, X):
        return self.classes_[self.predict_proba(X).argmax(1)]


class SoftStump(BaseEstimator, ClassifierMixin):
    """Ozellik-bazli yumusak esik (soft-stump) uzmani.
    Her ozellik j ve her ardisik egitim degeri orta noktasi t icin:
        p_L, p_R = Laplace-duzeltilmis sinif oranlari (sol / sag)
        P_jt(1|x) = (1 - s) p_L + s p_R ,  s = sigmoid((x_j - t) / (tau * scale_j))
    Esikler bilgi kazanci ile, ozellikler toplam kazanc^power ile agirliklandirilir.
    Kutu disinda uc yapraga doyar (agac benzeri ekstrapolasyon), olcek-bagimsizdir."""

    def __init__(self, tau=0.1, laplace=0.5, gain_power=1.0, feat_power=1.0):
        self.tau = tau
        self.laplace = laplace
        self.gain_power = gain_power
        self.feat_power = feat_power

    def fit(self, X, y):
        X = np.asarray(X, float)
        self.classes_ = unique_labels(y)
        yi = np.searchsorted(self.classes_, y).astype(float)
        n, d = X.shape
        s2 = _feature_scale(X)
        sc = np.sqrt(np.where(s2 > 1e-12, s2, 1.0))
        a = self.laplace
        p0 = (yi.sum() + a) / (n + 2 * a)
        H = lambda p: -(p * np.log(p + EPS) + (1 - p) * np.log(1 - p + EPS))
        T, PL, PR, W, J, S = [], [], [], [], [], []
        fw = np.zeros(d)
        for j in range(d):
            u = np.unique(X[:, j])
            if len(u) < 2:
                continue
            for t in (u[:-1] + u[1:]) / 2:
                L = X[:, j] <= t
                nl, nr = L.sum(), (~L).sum()
                pl = (yi[L].sum() + a) / (nl + 2 * a)
                pr = (yi[~L].sum() + a) / (nr + 2 * a)
                g = H(p0) - (nl * H(pl) + nr * H(pr)) / n
                g = max(g, 0.0) + 1e-6
                T.append(t); PL.append(pl); PR.append(pr); W.append(g ** self.gain_power); J.append(j); S.append(sc[j])
                fw[j] += g
        if not T:
            self.empty_ = True; self.p0_ = p0; return self
        self.empty_ = False
        self.T_, self.PL_, self.PR_ = map(np.array, (T, PL, PR))
        self.J_, self.S_ = np.array(J), np.array(S)
        W = np.array(W)
        fwp = (fw + 1e-6) ** self.feat_power
        # esik agirligi: ozellik icinde normalize, ozellikler arasi fwp ile
        wn = np.zeros_like(W)
        for j in np.unique(self.J_):
            m = self.J_ == j
            wn[m] = W[m] / W[m].sum() * fwp[j]
        self.W_ = wn / wn.sum()
        return self

    def predict_proba(self, X):
        X = np.asarray(X, float)
        if self.empty_:
            p = np.full(len(X), self.p0_)
        else:
            z = (X[:, self.J_] - self.T_[None]) / (self.tau * self.S_[None])
            s = 1 / (1 + np.exp(-np.clip(z, -50, 50)))
            p = ((1 - s) * self.PL_ + s * self.PR_) @ self.W_
        return np.column_stack([1 - p, p])

    def predict(self, X):
        return self.classes_[(self.predict_proba(X)[:, 1] > 0.5).astype(int)]
