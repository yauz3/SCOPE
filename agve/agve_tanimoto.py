"""
AGVE Tanimoto uzmani (v5.4 aday): ikili parmak izleri (ECFP/MACCS) icin soft-Voronoi.

  d_T(x, z) = 1 - |x ∧ z| / |x ∨ z|           (Tanimoto/Jaccard uzakligi)
  K(x, z)   = exp(-s * d_T / median(d_T))       s ∈ sharpness_grid, ortalama alinir
  P(c | x)  = alt-kume ensemble'i uzerinden sinif-ortalamali cekirdek payi (FullVoronoi ile ayni yapi),
              LOO sicaklik kalibrasyonu (kapali form).
Oklid yerine Tanimoto: BACE/MACCS deneyinde Oklid uzakligi tahminleri 0.5'e sikistirmisti.
Yorum: tahmin, destek setindeki molekullerin Tanimoto benzerligiyle agirlikli oylamasidir ->
en benzer destek molekulleri (prototipler) dogrudan aciklamadir.
"""
import numpy as np
from .agve_v4 import FullVoronoi


def tanimoto_distance(A, B):
    A = np.asarray(A, float); B = np.asarray(B, float)
    inter = A @ B.T
    na, nb = A.sum(1)[:, None], B.sum(1)[None, :]
    union = na + nb - inter
    sim = np.where(union > 0, inter / np.where(union > 0, union, 1.0), 1.0)
    return 1.0 - sim


class TanimotoVoronoi(FullVoronoi):
    def __init__(self, sharpness_grid=(1.0, 2.0, 4.0, 8.0), alpha=-1.0, min_frac=0.5,
                 max_subsets_per_size=10, calibrate=True, loo_min_n=4,
                 T_grid=(1.0, 0.8, 0.65, 0.5, 0.4, 0.3), random_state=0):
        super().__init__(sharpness_grid=sharpness_grid, sep_power=0.0, alpha=alpha, min_frac=min_frac,
                         max_subsets_per_size=max_subsets_per_size, calibrate=calibrate,
                         loo_min_n=loo_min_n, T_grid=T_grid, random_state=random_state)

    def _D2(self, A, B):                       # FullVoronoi bu fonksiyonu "uzaklik" olarak kullanir
        return tanimoto_distance(A, B)

    def fit(self, X, y):
        X = (np.asarray(X, float) > 0).astype(float)
        return super().fit(X, y)

    def predict_proba(self, X, calibrated=True):
        return super().predict_proba((np.asarray(X, float) > 0).astype(float), calibrated)

    def support_similarity(self, X):
        """Her sorgu icin destek setine en yuksek Tanimoto benzerligi (yenilik/OOD olcusu)."""
        return 1.0 - tanimoto_distance((np.asarray(X, float) > 0).astype(float), self.X_).min(1)

    def prototypes(self, x, k=3):
        s = 1.0 - tanimoto_distance((np.asarray(x, float)[None] > 0).astype(float), self.X_)[0]
        o = np.argsort(-s)[:k]
        return [dict(index=int(i), label=int(self.classes_[self.y_[i]]), similarity=float(s[i])) for i in o]
