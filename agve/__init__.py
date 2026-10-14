"""AGVE v5 ailesi (5.4.0: TanimotoVoronoi ve AGVEMultiView eklendi; AGVE sinifi 5.3.1 ile ayni) — kucuk veri icin yorumlanabilir soft-Voronoi siniflandirici.

    from agve import AGVE     # AGVE-v5.3: v5.1-simple tahmin + v5.2 aciklama katmani + v5.3 cift-paylasimli atif
    m = AGVE(random_state=0).fit(X, y, feature_names=names)
    m.predict_proba(X); m.explain_text(x); m.plot_shapes("sekil.png"); m.feature_attributions(X)

Surum 5.3.1 (AGVE_zip_version_1 paketi) degisiklikleri — n <= 30 icin tahminler 5.3 ile BIREBIR aynidir:
  * Alt-kume takvimi: n <= 30 -> yogun {n, n-1, ..., n/2} (makale ayari); n > 30 -> kesirli {n, .85n, .67n, .5n}.
    (agve_fw2.DENSE_MAX_N, agve_fw2.SUBSET_FRACTIONS)
  * n > 30'da FW LOO'su 60 noktalik alt-ornek uzerinde (agve_fw3.LOO_MAX_POINTS).
  * shape_function() yalnizca istenen ozelligi hesaplar (sonuc ayni, ~d kat hizli).
"""
from .agve_v52 import AGVEv52 as AGVE
from .agve_v5x import AGVEv51
from .agve_tanimoto import TanimotoVoronoi, tanimoto_distance
from .agve_mv import AGVEMultiView
from . import optimized, frozen
from .frozen import FROZEN_FW, FROZEN_FULL, FROZEN_STUMP, FROZEN_WEIGHTS, FROZEN_TANIMOTO
__all__ = ["AGVE", "AGVEv51", "TanimotoVoronoi", "AGVEMultiView", "tanimoto_distance",
           "FROZEN_FW", "FROZEN_FULL", "FROZEN_STUMP", "FROZEN_WEIGHTS", "FROZEN_TANIMOTO"]
__version__ = "5.5.0-frozen"

# 5.4.1: AGVE(optimized=True) -> asama A (OFAT) ile secilen fw_min_frac=0.25, fw_alpha=-2.0.
# Secim 29 kimyasal OLMAYAN acik veri setinde yapildi; ayrintili gerekce agve/optimized.py icinde.
# optimized=False (varsayilan) v5.3.1 ile BIREBIR aynidir.
