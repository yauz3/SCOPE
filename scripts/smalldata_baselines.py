"""Kucuk-veri icin TASARLANMIS referans modeller (hepsi yalnizca hedef gorevin destek setini kullanir).

  ProtoNet-T   : Tanimoto prototip agi — sinif merkezlerine benzerlik (Snell ve ark. 2017'nin
                 kimyasal karsiligi; few-shot molecular property prediction'da standart referans).
  GP-Tanimoto  : Gaussian process siniflandirici, onceden hesaplanmis Tanimoto cekirdegi
                 (FS-Mol'un "GP-ST" tek-gorev referansinin karsiligi).
  Shrinkage-LDA: Ledoit-Wolf buzulmeli dogrusal diskriminant — n << d rejimi icin klasik cozum.
  TabPFN       : kuruluysa otomatik eklenir (kucuk tablo verisi icin on-egitilmis transformer).
Hicbiri meta-egitim veya on-egitim kullanmaz (TabPFN haric; o ayri izde raporlanir).
"""
import numpy as np
from sklearn.base import BaseEstimator, ClassifierMixin
from sklearn.covariance import LedoitWolf
from sklearn.gaussian_process import GaussianProcessClassifier
from sklearn.gaussian_process.kernels import RBF, ConstantKernel
from agve import tanimoto_distance


class ProtoNetTanimoto(BaseEstimator, ClassifierMixin):
    """Sinif prototipi = sinifin destek molekullerine ortalama Tanimoto benzerligi; softmax ile olasilik."""
    def __init__(self, temperature=5.0):
        self.temperature = temperature

    def fit(self, X, y):
        self.classes_ = np.unique(y)
        self.X_ = (np.asarray(X, float) > 0).astype(float)
        self.y_ = np.searchsorted(self.classes_, y)
        return self

    def predict_proba(self, X):
        S = 1.0 - tanimoto_distance((np.asarray(X, float) > 0).astype(float), self.X_)
        M = np.stack([S[:, self.y_ == c].mean(1) for c in range(len(self.classes_))], 1)
        Z = np.exp(self.temperature * (M - M.max(1, keepdims=True)))
        return Z / Z.sum(1, keepdims=True)

    def predict(self, X):
        return self.classes_[self.predict_proba(X).argmax(1)]


class GPTanimoto(BaseEstimator, ClassifierMixin):
    """Tanimoto cekirdekli GP yaklasimi: cekirdek matrisi uzerinden Nystroem-benzeri ozellik haritasi
    kullanilarak sklearn GP'ye verilir (sklearn onceden hesaplanmis cekirdekle GPC desteklemez)."""
    def __init__(self, random_state=0):
        self.random_state = random_state

    def fit(self, X, y):
        self.classes_ = np.unique(y)
        self.X_ = (np.asarray(X, float) > 0).astype(float)
        K = 1.0 - tanimoto_distance(self.X_, self.X_)
        w, V = np.linalg.eigh(K + 1e-6 * np.eye(len(K)))
        w = np.clip(w, 1e-9, None)
        self.W_ = V / np.sqrt(w)                      # K^{-1/2}: egitim ozellik haritasi = K @ W_
        Z = K @ self.W_
        self.gp_ = GaussianProcessClassifier(ConstantKernel(1.0) * RBF(1.0),
                                             random_state=self.random_state).fit(Z, y)
        return self

    def predict_proba(self, X):
        K = 1.0 - tanimoto_distance((np.asarray(X, float) > 0).astype(float), self.X_)
        return self.gp_.predict_proba(K @ self.W_)

    def predict(self, X):
        return self.classes_[self.predict_proba(X).argmax(1)]


class ShrinkageLDA(BaseEstimator, ClassifierMixin):
    """Ledoit-Wolf buzulmeli LDA; n << d icin klasik kucuk-veri cozumu."""
    def fit(self, X, y):
        X = np.asarray(X, float); self.classes_ = np.unique(y)
        self.mu_ = np.stack([X[y == c].mean(0) for c in self.classes_])
        Xc = np.vstack([X[y == c] - self.mu_[i] for i, c in enumerate(self.classes_)])
        S = LedoitWolf(assume_centered=True).fit(Xc).covariance_
        self.P_ = np.linalg.pinv(S + 1e-8 * np.eye(S.shape[0]))
        self.prior_ = np.array([np.mean(y == c) for c in self.classes_])
        return self

    def predict_proba(self, X):
        X = np.asarray(X, float)
        d = np.stack([-0.5 * np.einsum("ij,jk,ik->i", X - m, self.P_, X - m) for m in self.mu_], 1)
        d = d + np.log(self.prior_ + 1e-9)
        d -= d.max(1, keepdims=True); E = np.exp(d)
        return E / E.sum(1, keepdims=True)

    def predict(self, X):
        return self.classes_[self.predict_proba(X).argmax(1)]


def tabpfn_factory():
    """Kuruluysa TabPFN fabrikasi, degilse None."""
    try:
        from tabpfn import TabPFNClassifier
        import inspect
        sig = inspect.signature(TabPFNClassifier.__init__).parameters
        if "N_ensemble_configurations" in sig:
            return lambda s: TabPFNClassifier(device="cpu", N_ensemble_configurations=16, seed=s)
        return lambda s: TabPFNClassifier(random_state=s)
    except Exception:
        return None
