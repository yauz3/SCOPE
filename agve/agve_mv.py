"""
AGVE-MV (v5.4 aday): cok-gorunumlu AGVE — her temsil kendi dogal geometrisiyle.
  P(aktif | x) = mean_v  P_v(aktif | x_v)
    v = desc  : AGVE-v5.3 (fizikokimyasal tanimlayicilar; soft-Voronoi + alt-kume ensemble)
    v = ecfp  : TanimotoVoronoi (ECFP4 2048 bit, Tanimoto uzakligi)
    v = maccs : TanimotoVoronoi (MACCS 166 bit, Tanimoto uzakligi)
Esit agirlik, meta-EGITIM gorevlerinde (Tox21 0-8, SIDER 0-20) secildi; test gorevleri kullanilmadi.
Yorum: her gorunumun katkisi ayrica raporlanir (desc: sekil egrileri; ecfp/maccs: en benzer destek molekulleri).
"""
import numpy as np
from sklearn.base import BaseEstimator, ClassifierMixin
from sklearn.utils.multiclass import unique_labels
from .agve_v52 import AGVEv52
from .agve_tanimoto import TanimotoVoronoi


class AGVEMultiView(BaseEstimator, ClassifierMixin):
    def __init__(self, views=("desc", "ecfp", "maccs"), weights=None, optimized=False, random_state=0):
        self.views = views
        self.weights = weights
        self.optimized = optimized
        self.random_state = random_state

    def fit(self, Xviews, y, feature_names=None):
        """Xviews: dict {'desc': X, 'ecfp': X, 'maccs': X}"""
        self.classes_ = unique_labels(y)
        self.models_ = {}
        for v in self.views:
            if v == "desc":
                self.models_[v] = AGVEv52(optimized=self.optimized, random_state=self.random_state).fit(Xviews[v], y, feature_names=feature_names)
            else:
                cfg = dict(alpha=-2.0, min_frac=0.25) if self.optimized else {}
                self.models_[v] = TanimotoVoronoi(random_state=self.random_state, **cfg).fit(Xviews[v], y)
        w = np.ones(len(self.views)) if self.weights is None else np.asarray(self.weights, float)
        self.w_ = w / w.sum()
        return self

    def view_proba(self, Xviews):
        return {v: self.models_[v].predict_proba(Xviews[v])[:, 1] for v in self.views}

    def predict_proba(self, Xviews):
        P = self.view_proba(Xviews)
        p = sum(w * P[v] for w, v in zip(self.w_, self.views))
        return np.column_stack([1 - p, p])

    def predict(self, Xviews):
        return self.classes_[(self.predict_proba(Xviews)[:, 1] > 0.5).astype(int)]
