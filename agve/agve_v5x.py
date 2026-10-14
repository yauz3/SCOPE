"""
AGVE-v5.x alt surumleri — "kopyala-buyut/kucult ve ust uste bindir" (zoom-overlap) fikri.

Ortak taban: v5.1 = 0.75 FW + 0.125 Full + 0.125 Stump (LOTO ile secilen agirliklar).

AGVE-v5.4  (Zoom-Overlap, egitim-zamani):
    Egitim verisinin sinif-merkezli buyutulmus (s=1.5) ve kucultulmus (s=0.5) kopyalari
    orijinallerin ustune bindirilir:  x' = mu_c + s (x - mu_c)
    s=1.5 -> sinif bolgesi genisler, kopyalar birbirine ve siniflar arasina tasar (overlap);
    s=0.5 -> kopyalar sinif prototipine yakinlasir (daha yogun, "detayli" cekirdek).
    Uc uzman birlesik (orijinal + kopya) kume uzerinde egitilir.
    Kalibrasyon sicakligi, sizinti olmamasi icin YALNIZCA orijinal veride LOO ile secilir.

AGVE-v5.5  (Multi-Zoom, gorunum ensemble'i):
    Egitim verisinin s olcekli kopyasiyla egitilen modelin ciktisi, olcek-degismez uzmanlar icin
    orijinal modelin sorgu noktasini c + (x - c)/s'ye tasiyarak BIREBIR elde edilir.
    P(x) = ortalama_{s in {0.5, 1, 1.5}} P_v5.1( c + (x - c)/s ),  c = egitim merkezi
    Yeniden egitim yok, sizinti yok; aciklama her olcekte ayni modelden okunur.
"""
import numpy as np
from sklearn.base import BaseEstimator, ClassifierMixin
from sklearn.utils.multiclass import unique_labels
from .agve_fw3 import AGVEFW3OOD
from .agve_v4 import FullVoronoi, META_CFG, FULL_DEFAULT
from .agve_v5_experts import SoftStump

W51 = (0.75, 0.125, 0.125)
STUMP_DEFAULT = dict(tau=0.1, feat_power=2.0)

# --- Asama A (OFAT) ile secilen ayarlar; ayrintili gerekce: agve/optimized.py -----------------
# Bos sozluk = varsayilan davranis (v5.3.1 ile birebir ayni).
from .optimized import OPT_FW, OPT_FULL, OPT_STUMP, OPT_WEIGHTS as OPT_W, AGGRESSIVE_FW
from .frozen import FROZEN_FW, FROZEN_FULL, FROZEN_STUMP, FROZEN_WEIGHTS


def class_scaled_copies(X, y, s):
    X = np.asarray(X, float); out = np.empty_like(X)
    for c in np.unique(y):
        m = y == c; mu = X[m].mean(0); out[m] = mu + s * (X[m] - mu)
    return out


# Sadelestirilmis ayarlar (Tur 13, "v5.1s"): 21 gorevde AUC esdeger (fark -0.0003, %95 GA [-0.0012, +0.0006],
# p=0.95), log-loss her senaryoda anlamli daha iyi (p < 1e-6). OOD kucultme kaldirildi; alt-kume ayarlari
# FW ve Full arasinda ortak.
SIMPLE_SHARED = dict(alpha=-1.0, min_frac=0.5, max_subsets_per_size=10)
FW_SIMPLE = {**META_CFG, **SIMPLE_SHARED, "ood_scale": 1e9}
FULL_SIMPLE = {**FULL_DEFAULT, **SIMPLE_SHARED}


class AGVEv51(BaseEstimator, ClassifierMixin):
    """v5.1: LOTO agirlikli v5. simple=True (varsayilan) -> sadelestirilmis v5.1s ayarlari;
    simple=False -> orijinal v5.1 ayarlari (tekrarlanabilirlik icin)."""
    def __init__(self, weights=W51, simple=True, optimized=False, random_state=0):
        self.weights = weights; self.simple = simple; self.optimized = optimized
        self.random_state = random_state

    def fit(self, X, y):
        X = np.asarray(X, float); self.classes_ = unique_labels(y)
        fw_cfg, full_cfg = (FW_SIMPLE, FULL_SIMPLE) if self.simple else (META_CFG, FULL_DEFAULT)
        stump_cfg = dict(STUMP_DEFAULT); w = np.asarray(self.weights, float)
        if self.optimized == "frozen":          # DONDURULMUS konfigurasyon (agve/frozen.py)
            fw_cfg = {**fw_cfg, **FROZEN_FW}; full_cfg = {**full_cfg, **FROZEN_FULL}
            stump_cfg = {**stump_cfg, **FROZEN_STUMP}
            if tuple(np.asarray(self.weights, float)) == tuple(np.asarray(W51, float)):
                w = np.asarray(FROZEN_WEIGHTS, float)
        elif self.optimized:                    # asama A (OFAT) ara konfigurasyonu
            fw_cfg = {**fw_cfg, **(AGGRESSIVE_FW if self.optimized == "aggressive" else OPT_FW)}
            full_cfg = {**full_cfg, **OPT_FULL}
            stump_cfg = {**stump_cfg, **OPT_STUMP}
            if OPT_W is not None and tuple(np.asarray(self.weights, float)) == tuple(np.asarray(W51, float)):
                w = np.asarray(OPT_W, float)
        self.w_ = w / w.sum()
        self.cfg_ = dict(fw=dict(fw_cfg), full=dict(full_cfg), stump=dict(stump_cfg), weights=tuple(self.w_))
        self.fw_ = AGVEFW3OOD(random_state=self.random_state, **fw_cfg).fit(X, y)
        self.full_ = FullVoronoi(random_state=self.random_state, **full_cfg).fit(X, y)
        self.stump_ = SoftStump(**stump_cfg).fit(X, y)
        self.center_ = X.mean(0)
        return self

    def predict_proba(self, X):
        X = np.asarray(X, float)
        return (self.w_[0] * self.fw_.predict_proba(X) + self.w_[1] * self.full_.predict_proba(X)
                + self.w_[2] * self.stump_.predict_proba(X))

    def predict(self, X):
        return self.classes_[self.predict_proba(X).argmax(1)]


class AGVEv54(BaseEstimator, ClassifierMixin):
    """Class-Zoom: her olcek s icin sinif-merkezli kopya uzayi x' = mu_c + s(x - mu_c) AYRI egitilir,
    tahminler orijinal uzaydaki sorguda alinir ve olcekler (0.5, 1, 1.5) ortalanir.
    Kopyalar ayri egitildigi icin LOO kalibrasyonunda sizinti yoktur.
    SONUC (21 gorev, Tur 12): v5.1'e gore AUC -0.0008 (p=0.84), LL kotu, 3.2x yavas -> REDDEDILDI."""
    def __init__(self, scales=(0.5, 1.0, 1.5), weights=W51, random_state=0):
        self.scales = scales; self.weights = weights; self.random_state = random_state

    def fit(self, X, y):
        X = np.asarray(X, float); y = np.asarray(y); self.classes_ = unique_labels(y)
        self.models_ = [AGVEv51(self.weights, False, self.random_state).fit(class_scaled_copies(X, y, s), y)
                        for s in self.scales]
        return self

    def predict_proba(self, X):
        return sum(m.predict_proba(X) for m in self.models_) / len(self.models_)

    def predict(self, X):
        return self.classes_[self.predict_proba(X).argmax(1)]


class AGVEv55(BaseEstimator, ClassifierMixin):
    """Multi-Zoom: tek v5.1 modeli, sorgu c + (x-c)/s olceklerinde okunur ve ortalanir.
    SONUC (21 gorev, Tur 12): v5.1'e gore AUC -0.0014 (6/15 gorev, p=0.076), LL kotu -> REDDEDILDI."""
    def __init__(self, scales=(0.5, 1.0, 1.5), weights=W51, random_state=0):
        self.scales = scales; self.weights = weights; self.random_state = random_state

    def fit(self, X, y):
        self.base_ = AGVEv51(self.weights, False, self.random_state).fit(X, y)
        self.classes_ = self.base_.classes_; return self

    def view_proba(self, X):
        X = np.asarray(X, float); c = self.base_.center_
        return {s: self.base_.predict_proba(c + (X - c) / s) for s in self.scales}

    def predict_proba(self, X):
        V = self.view_proba(X); return sum(V.values()) / len(V)

    def predict(self, X):
        return self.classes_[self.predict_proba(X).argmax(1)]
