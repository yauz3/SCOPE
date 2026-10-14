"""
AGVE-FW2 — AGVE-FW'nin sadeleştirilmiş ve güçlendirilmiş sürümü (n = 3-20).

Değişiklikler (AGVE-FW'ye göre):
  1. scale_source="pool": özellik ölçeği (median |x_ij - x_lj|^2) etiketsiz havuzdan
     (X_unlabeled) tahmin edilir. Etiket kullanılmaz; n=3'te en büyük gürültü kaynağını kaldırır.
  2. 2B etkileşim çiftleri: varsayılan pair_select="random" -> aday havuzundan (n_pair_candidates)
     RASTGELE n_pairs çift (rastgele etkileşim alt-uzayı ensemble'ı). pair_select="loo" seçeneği
     çiftleri LOO log-loss'a göre seçer ama AGVE-v5.x'te KULLANILMAZ. 1B/2B karışım oranı
     (pair_share="auto") LOO ile seçilir.
  3. pair_share="auto": 1B / 2B karışım oranı LOO ile seçilir (n >= loo_min_n).
  4. Replikalar ve overlap skoru kaldırıldı (ablasyonda etkisizdi) -> daha az parametre.
  5. pool="arith" | "geo": 1B uzman birleştirme (aritmetik = mixture, geometrik = log-opinion).

Model:
  P_j(c|x)  = sum_{i in c} exp(-g_j (x_j - x_ij)^2) / n_c , normalize      (1B uzman)
  P_ab(c|x) = 2B RBF soft-Voronoi, çift (a,b)                               (etkileşim uzmanı)
  P = (1-s) * sum_j w_j P_j + s * mean_(a,b) P_ab ,  w_j ∝ sep_j^sep_power
  Çok-ölçekli alt-küme ensemble:  P = sum_k k^alpha mean_{|S|=k} P_S
"""
from itertools import combinations
from math import comb
import warnings
import numpy as np

# ---- alt-küme seviye takvimi (v1 paketi): küçük n'de yoğun, büyük n'de kesirli
DENSE_MAX_N = 30                          # n <= 30: {n, n-1, ..., ceil(min_frac*n)} (makale ayarı)
SUBSET_FRACTIONS = (1.0, 0.85, 0.67, 0.50)  # n > 30: {n, .85n, .67n, .50n}


def subset_levels(n, k_min, schedule="auto"):
    """Alt-küme boyutları. schedule: 'auto' | 'dense' | 'fractional'.
    'auto' = n<=DENSE_MAX_N ise 'dense', değilse 'fractional'. n<=30 için davranış eskisiyle birebir aynıdır."""
    if schedule == "auto":
        schedule = "dense" if n <= DENSE_MAX_N else "fractional"
    if schedule == "dense":
        if n > DENSE_MAX_N:
            warnings.warn(f"Yoğun alt-küme takvimi küçük n için tasarlandı (n={n}); hesap maliyeti yüksek olabilir.")
        return list(range(n, k_min - 1, -1))
    return sorted({max(k_min, int(np.ceil(f * n))) for f in SUBSET_FRACTIONS}, reverse=True)
from sklearn.base import BaseEstimator, ClassifierMixin
from sklearn.utils.multiclass import unique_labels

EPS = 1e-12


def _feature_scale(Z, rng=None, max_pairs=3000):
    """Özellik başına median kare fark (tüm çiftler ya da rastgele çift örneklemi)."""
    n = len(Z)
    if n < 2:
        return np.ones(Z.shape[1])
    if n * (n - 1) // 2 <= max_pairs:
        i, j = np.triu_indices(n, 1)
    else:
        rng = rng or np.random.default_rng(0)
        i, j = rng.integers(0, n, max_pairs), rng.integers(0, n, max_pairs)
        m = i != j
        i, j = i[m], j[m]
    return np.median((Z[i] - Z[j]) ** 2, axis=0)


class _Core:
    """Tek bir eğitim (alt)kümesi, tek bir keskinlik değeri."""

    def __init__(self, Z, y, C, sharpness, sep_power, scale2=None):
        self.Z, self.y, self.C = Z, y, C
        s2 = _feature_scale(Z) if scale2 is None else scale2
        self.valid = s2 > 1e-12
        self.s2 = np.where(self.valid, s2, 1.0)
        self.g = sharpness / self.s2
        self.sharp = sharpness
        self.nc = np.maximum(np.bincount(y, minlength=C).astype(float), 1.0)
        mu = np.stack([Z[y == c].mean(0) if np.any(y == c) else np.zeros(Z.shape[1])
                       for c in range(C)])
        sep = (mu.max(0) - mu.min(0)) / np.sqrt(self.s2)
        w = np.where(self.valid, (sep + 1e-3) ** sep_power, 0.0)
        self.w = w / (w.sum() + EPS)

    def post1(self, X):                                    # N x C x d
        K = np.exp(-self.g * (X[:, None, :] - self.Z[None]) ** 2)
        S = np.stack([K[:, self.y == c].sum(1) / self.nc[c] for c in range(self.C)], 1) + 1e-12
        return S / S.sum(1, keepdims=True)

    def post1_j(self, xj, j):                              # N x C  (yalnizca ozellik j; sekil egrileri icin)
        K = np.exp(-self.g[j] * (np.asarray(xj, float)[:, None] - self.Z[None, :, j]) ** 2)
        S = np.stack([K[:, self.y == c].sum(1) / self.nc[c] for c in range(self.C)], 1) + 1e-12
        return S / S.sum(1, keepdims=True)

    def pool1(self, X, how="arith", groups=None):          # N x C
        P = self.post1(X)
        if how == "subgeo" and groups:
            # alt-uzay log-opinion: grup icinde carpim (AND benzeri), gruplar arasi ortalama (OR/oylama)
            out, wt = 0.0, 0.0
            lp = np.log(P)
            for g in groups:
                g = [j for j in g if self.valid[j]]
                if not g:
                    continue
                L = lp[:, :, g].sum(2)
                L -= L.max(1, keepdims=True)
                Q = np.exp(L); Q /= Q.sum(1, keepdims=True)
                wg = self.w[g].mean()
                out, wt = out + wg * Q, wt + wg
            return out / wt if wt > 0 else np.einsum("ncd,d->nc", P, self.w)
        if how == "geo":
            L = np.einsum("ncd,d->nc", np.log(P), self.w)
            L -= L.max(1, keepdims=True)
            Q = np.exp(L)
            return Q / Q.sum(1, keepdims=True)
        return np.einsum("ncd,d->nc", P, self.w)

    def post2(self, X, pairs):                             # N x C x len(pairs)
        out = np.full((len(X), self.C, len(pairs)), 1.0 / self.C)
        for t, (a, b) in enumerate(pairs):
            if not (self.valid[a] and self.valid[b]):
                continue
            sc = np.sqrt(self.s2[[a, b]])
            Za, Xa = self.Z[:, [a, b]] / sc, X[:, [a, b]] / sc
            D2 = ((Xa[:, None] - Za[None]) ** 2).sum(-1)
            K = np.exp(-self.sharp * D2 / 2.0)
            S = np.stack([K[:, self.y == c].sum(1) / self.nc[c] for c in range(self.C)], 1) + 1e-12
            out[:, :, t] = S / S.sum(1, keepdims=True)
        return out


class AGVEFW2(BaseEstimator, ClassifierMixin):
    def __init__(self, sharpness_grid=(2.0, 8.0, 32.0, 128.0), sep_power=1.0,
                 pair_share="auto", pair_select="random", n_pairs=10, n_pair_candidates=60,
                 default_pair_share="by_d", share_grid=(0.0, 0.15, 0.3, 0.5, 0.7, 0.9),
                 scale_source="subset", pool="arith", subset_ensemble=True, alpha=2.0,
                 max_subsets_per_size=10, min_frac=0.5, loo_min_n=6, one_se=True,
                 feat_weight="sep", fw_power=1.0, rank_transform="none", n_groups=30,
                 group_size=3, random_state=0):
        self.sharpness_grid = sharpness_grid
        self.rank_transform = rank_transform
        self.n_groups = n_groups
        self.group_size = group_size
        self.sep_power = sep_power
        self.pair_share = pair_share
        self.pair_select = pair_select
        self.n_pairs = n_pairs
        self.n_pair_candidates = n_pair_candidates
        self.default_pair_share = default_pair_share
        self.share_grid = share_grid
        self.scale_source = scale_source
        self.pool = pool
        self.subset_ensemble = subset_ensemble
        self.alpha = alpha
        self.max_subsets_per_size = max_subsets_per_size
        self.min_frac = min_frac
        self.loo_min_n = loo_min_n
        self.one_se = one_se
        self.feat_weight = feat_weight
        self.fw_power = fw_power
        self.random_state = random_state

    # --------------------------------------------------------------- yardımcılar
    def _cores(self, Z, y, scale2="default"):
        s2 = self.scale2_ if isinstance(scale2, str) else scale2
        cs = [_Core(Z, y, self.C_, sh, self.sep_power, s2) for sh in self.sharpness_grid]
        fm = getattr(self, "fmult_", None)
        if fm is not None:                       # LOO tabanli ozellik guvenilirligi
            for c in cs:
                w = c.w * fm
                c.w = w / (w.sum() + EPS) if w.sum() > 0 else c.w
        return cs

    def _loo(self, X, y, cand):
        """Her i için i'siz modelle x_i'de 1B ve aday-çift posterior'ları."""
        n = len(y)
        P1 = np.zeros((n, self.C_))
        P2 = np.zeros((n, self.C_, len(cand)))
        self._F = np.full((n, self.C_, X.shape[1]), 1.0 / self.C_)
        for i in range(n):
            m = np.arange(n) != i
            if len(np.unique(y[m])) < self.C_:
                P1[i] = P2[i] = 1.0 / self.C_
                continue
            cs = self._cores(X[m], y[m])
            xi = X[i:i + 1]
            P1[i] = np.mean([c.pool1(xi, self.pool, self.groups_)[0] for c in cs], 0)
            self._F[i] = np.mean([c.post1(xi)[0] for c in cs], 0)
            if cand:
                P2[i] = np.mean([c.post2(xi, cand)[0] for c in cs], 0)
        return P1, P2

    # --------------------------------------------------------------- fit
    def fit(self, X, y, X_unlabeled=None):
        rng = np.random.default_rng(self.random_state)
        X = np.asarray(X, float)
        self.classes_ = unique_labels(y)
        yi = np.searchsorted(self.classes_, y)
        n, d = X.shape
        self.C_ = C = len(self.classes_)
        self.ref_ = None
        if self.rank_transform == "pool" and X_unlabeled is not None:
            # monoton-degismez temsil (Extra Trees gibi): etiketsiz havuzun ECDF'i -> normal skor
            self.ref_ = np.sort(np.vstack([X, np.asarray(X_unlabeled, float)]), 0)
            X = self._rank(X)
            X_unlabeled = self._rank(np.asarray(X_unlabeled, float))
        self.groups_ = None
        if self.pool == "subgeo":
            gs = min(self.group_size, d)
            mu = np.stack([X[yi == c].mean(0) for c in range(C)])
            sd = np.sqrt(_feature_scale(X)) + 1e-9
            p = (mu.max(0) - mu.min(0)) / sd + 1e-3
            p = p / p.sum()
            self.groups_ = [tuple(rng.choice(d, gs, replace=False, p=p)) for _ in range(self.n_groups)]

        # 1) ölçek
        pool_s2 = None
        if self.scale_source in ("pool", "both") and X_unlabeled is not None:
            U = np.vstack([X, np.asarray(X_unlabeled, float)])
            if len(U) > 600:
                U = U[rng.choice(len(U), 600, replace=False)]
            pool_s2 = _feature_scale(U, rng)
        if self.scale_source == "both":
            self.scale2_ = None
            self.scale_list_ = [None] + ([pool_s2] if pool_s2 is not None else [])
        elif self.scale_source == "pool" and X_unlabeled is not None:
            U = np.vstack([X, np.asarray(X_unlabeled, float)])
            if len(U) > 600:
                U = U[rng.choice(len(U), 600, replace=False)]
            self.scale2_ = _feature_scale(U, rng)
        elif self.scale_source == "subset":
            self.scale2_ = None                    # her alt küme kendi ölçeği (AGVE-FW gibi)
        else:
            self.scale2_ = _feature_scale(X)

        if self.scale_source != "both":
            self.scale_list_ = [self.scale2_]
        # 2) aday çiftler
        allp = list(combinations(range(d), 2))
        if len(allp) <= self.n_pair_candidates:
            cand = allp
        else:
            cand = [allp[i] for i in rng.choice(len(allp), self.n_pair_candidates, replace=False)]

        self.fmult_ = None
        use_loo = n >= self.loo_min_n and (self.pair_select == "loo" or self.pair_share == "auto"
                                           or self.feat_weight == "loo")
        dflt = self.default_pair_share
        if dflt == "by_d":                    # düşük boyutta 2B uzman = tam ortak model
            dflt = 0.7 if d <= 3 else 0.3
        self.default_share_ = dflt
        share = dflt if self.pair_share == "auto" else float(self.pair_share)
        if use_loo and cand:
            P1, P2 = self._loo(X, yi, cand)
            _ok = getattr(self, "_loo_ok", None)
            idx = np.arange(n) if _ok is None else np.where(_ok)[0]
            if self.feat_weight == "loo":
                # ozellik j'nin LOO bilgi kazanci: log C - LOO log-loss_j  (>0: sanstan iyi)
                lj = -np.log(np.clip(self._F[idx, yi[idx], :], 1e-6, 1)).mean(0)
                gain = np.maximum(np.log(C) - lj, 0.0)
                if gain.max() > 0:
                    self.fmult_ = (gain / gain.max()) ** self.fw_power + 1e-3
                    P1 = np.einsum("ncd,d->nc", self._F, self.fmult_ / self.fmult_.sum())
            if self.pair_select == "loo":
                pl = -np.log(np.clip(P2[idx, yi[idx], :], 1e-6, 1)).mean(0)
                order = np.argsort(pl)[: self.n_pairs]
                pairs = [cand[t] for t in order]
                Pp = P2[:, :, order].mean(2)
            else:
                sel = rng.choice(len(cand), min(self.n_pairs, len(cand)), replace=False)
                pairs = [cand[t] for t in sel]
                Pp = P2[:, :, sel].mean(2)
            if len(pairs) == 0:
                share = 0.0
            elif self.pair_share == "auto":
                # 1-SE kuralı: varsayılana en yakın, en iyi LOO kaybından 1 SE içindeki s
                res = []
                for s in self.share_grid:
                    Q = (1 - s) * P1 + s * Pp
                    li = -np.log(np.clip(Q[idx, yi[idx]], 1e-6, 1))
                    res.append((li.mean(), li.std(ddof=1) / np.sqrt(len(idx)), s))
                bl, bse, bs = min(res)
                if self.one_se:
                    ok = [s for l, _, s in res if l <= bl + bse]
                    share = min(ok, key=lambda s: abs(s - dflt))
                else:
                    share = bs
        else:
            k = min(self.n_pairs, len(cand))
            pairs = [cand[t] for t in rng.choice(len(cand), k, replace=False)] if cand else []
        if len(pairs) == 0:
            share = 0.0
        self.pairs_, self.share_ = pairs, share

        # 3) çok-ölçekli alt-küme ensemble
        k_min = max(C + 1 if n > C + 1 else C, int(np.ceil(self.min_frac * n)), 2)
        levels = [n] if not self.subset_ensemble else subset_levels(n, k_min)
        self.levels_ = []
        for k in levels:
            if k == n:
                subs = [tuple(range(n))]
            elif comb(n, k) <= self.max_subsets_per_size:
                subs = list(combinations(range(n), k))
            else:
                subs = list({tuple(sorted(rng.choice(n, k, replace=False)))
                             for _ in range(4 * self.max_subsets_per_size)})[: self.max_subsets_per_size]
            subs = [s for s in subs if len(np.unique(yi[list(s)])) == C]
            cores = [c for s in subs for s2 in self.scale_list_
                     for c in self._cores(X[list(s)], yi[list(s)], s2)]
            if cores:
                self.levels_.append((k, cores))
        w = np.array([k ** self.alpha for k, _ in self.levels_], float)
        self.level_w_ = w / w.sum()
        return self

    # --------------------------------------------------------------- tahmin
    def _core_proba(self, c, X):
        P = c.pool1(X, self.pool, self.groups_)
        if self.pairs_ and self.share_ > 0:
            P = (1 - self.share_) * P + self.share_ * c.post2(X, self.pairs_).mean(2)
        return P

    def _rank(self, X):
        from scipy.stats import norm
        N = len(self.ref_)
        R = np.stack([(np.searchsorted(self.ref_[:, j], X[:, j], "left")
                       + np.searchsorted(self.ref_[:, j], X[:, j], "right")) / 2.0
                      for j in range(X.shape[1])], 1)
        return norm.ppf((R + 0.5) / (N + 1))

    def predict_proba(self, X):
        X = np.asarray(X, float)
        if self.ref_ is not None:
            X = self._rank(X)
        out = 0
        for w, (k, cores) in zip(self.level_w_, self.levels_):
            out = out + w * np.mean([self._core_proba(c, X) for c in cores], 0)
        return out

    def predict(self, X):
        return self.classes_[self.predict_proba(X).argmax(1)]

    def feature_importance(self):
        """Yorumlanabilirlik: tam-veri çekirdeklerinin ortalama özellik ağırlıkları w_j."""
        full = [c for k, cs in self.levels_ if k == max(k for k, _ in self.levels_) for c in cs]
        return np.mean([c.w for c in full], 0)
