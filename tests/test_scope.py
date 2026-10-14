"""Minimal correctness tests:  python -m pytest tests/ -q"""
import numpy as np, pytest
from scope import SCOPE, SCOPEMultiView, FROZEN_CONFIG


def _toy(n=10, d=6, seed=0):
    rng = np.random.default_rng(seed)
    return rng.normal(size=(n, d)), np.array([0, 1] * (n // 2))


def test_frozen_config_is_the_published_one():
    assert FROZEN_CONFIG["mixture_weights"] == (0.575, 0.125, 0.300)
    assert FROZEN_CONFIG["fingerprint_view"] == {"alpha": -2.0, "min_frac": 0.25}


def test_additive_identity_is_exact():
    X, y = _toy()
    clf = SCOPE().fit(X, y)
    assert clf.check_decomposition(X, tol=1e-10) < 1e-12


def test_probabilities_are_valid_and_paired():
    X, y = _toy()
    clf = SCOPE().fit(X, y)
    P = clf.predict_proba(X)
    assert P.shape == (len(X), 2)
    assert np.allclose(P.sum(1), 1)
    assert ((P >= 0) & (P <= 1)).all()


def test_n_equals_two_works():
    X, y = _toy(n=2)
    assert SCOPE().fit(X, y).predict_proba(X).shape == (2, 2)


def test_single_class_support_is_rejected():
    X, _ = _toy()
    with pytest.raises(ValueError):
        SCOPE().fit(X, np.zeros(len(X), int))


def test_multiview_matches_mean_of_views():
    X, y = _toy()
    rng = np.random.default_rng(1)
    Xv = {"desc": X, "ecfp": (rng.random((10, 32)) < .1).astype(float)}
    mv = SCOPEMultiView(views=("desc", "ecfp")).fit(Xv, y)
    per = mv.view_proba(Xv)
    assert np.allclose(mv.predict_proba(Xv)[:, 1],
                       np.mean([per[v] for v in ("desc", "ecfp")], axis=0))
