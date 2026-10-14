"""
scikit-learn compatible wrappers around the reference implementation.

IMPORTANT (reproducibility).  The published results use one specific
configuration, which is NOT the default of the underlying classes:

    descriptor view : AGVE(optimized="frozen", weights=FROZEN_WEIGHTS)
    fingerprint view: TanimotoVoronoi(alpha=-2.0, min_frac=0.25)

`SCOPE` and `SCOPEMultiView` reproduce exactly that. Instantiating the
underlying classes with their own defaults gives a DIFFERENT model and will not
reproduce the paper.
"""
import numpy as np
from sklearn.base import BaseEstimator, ClassifierMixin
from sklearn.utils.multiclass import unique_labels

from agve import AGVE, TanimotoVoronoi, FROZEN_WEIGHTS

# The frozen configuration, as selected on 29 non-chemical datasets and used
# unchanged for every chemical result in the manuscript.
FROZEN_CONFIG = dict(
    config_id="stage_b:B0011",
    mixture_weights=tuple(float(w) for w in FROZEN_WEIGHTS),   # (FW, full, stump)
    fingerprint_view=dict(alpha=-2.0, min_frac=0.25),
)
_FP = FROZEN_CONFIG["fingerprint_view"]


def _render_en(e, classes=None):
    """English rendering of the additive explanation."""
    cls = (classes[1] if classes is not None else 1)
    lines = [f"Prediction: {e['predicted']}   P(class={cls}) = {e['p']:.3f}"
             f"   (baseline {e['baseline']:.2f})", "",
             "Feature contributions:"]
    for f in e.get("features", []):
        lines.append(f"  {f['feature']:>18} = {f['value']:<12.4g} {f['contribution']:+.4f}")
    if e.get("other_features"):
        lines.append(f"  {'other features':>18}   {'':<12} {e['other_features']:+.4f}")
    if e.get("pairs"):
        lines += ["", "Pairwise contributions:"]
        for q in e["pairs"]:
            pr = q.get("pair")
            nm = " x ".join(map(str, pr)) if isinstance(pr, (tuple, list)) else str(pr)
            lines.append(f"  {nm:>18}   {'':<12} {q['contribution']:+.4f}")
    elif e.get("pairs_total"):
        lines.append(f"  {'pairwise total':>18}   {'':<12} {e['pairs_total']:+.4f}")
    if e.get("calibration"):
        lines.append(f"  {'non-additive (chi)':>18}   {'':<12} {e['calibration']:+.4f}")
    if e.get("prototypes"):
        lines += ["", "Most influential support points:"]
        for q in e["prototypes"]:
            lines.append(f"  index {q['index']:<5} label {q['label']}   "
                         f"similarity {q['similarity']:.3f}")
    lines += ["", "Contributions are exact: they sum to the prediction "
                  "(see check_decomposition())."]
    return "\n".join(lines)


def _check_support(y, who):
    y = np.asarray(y)
    cls, cnt = np.unique(y, return_counts=True)
    if len(cls) < 2:
        raise ValueError(f"{who}: need both classes in the support set, got {cls.tolist()}.")
    if cnt.min() < 1:
        raise ValueError(f"{who}: every class needs at least one example.")
    if len(y) > 200:
        import warnings
        warnings.warn(
            f"{who}: {len(y)} support points. SCOPE is designed and validated for "
            "n = 2-30; cost grows steeply with n and a random forest is likely to be "
            "both faster and at least as accurate above ~50 labels.", stacklevel=3)
    return y


class SCOPE(BaseEstimator, ClassifierMixin):
    """Single-view SCOPE on a numeric feature matrix.

    Parameters
    ----------
    random_state : int
        Affects subset sampling only; predictions are stable across seeds up to
        that sampling.

    Examples
    --------
    >>> clf = SCOPE().fit(X, y, feature_names=["MolWt", "LogP"])
    >>> clf.predict_proba(X_test)[:, 1]
    >>> print(clf.explain_text(X_test[0]))
    """

    def __init__(self, random_state=0):
        self.random_state = random_state

    # -------------------------------------------------------------- fitting
    def fit(self, X, y, feature_names=None):
        X = np.asarray(X, float)
        y = _check_support(y, "SCOPE.fit")
        self.classes_ = unique_labels(y)
        if len(self.classes_) != 2:
            raise ValueError("SCOPE supports binary classification only.")
        self.n_features_in_ = X.shape[1]
        self.feature_names_ = (list(feature_names) if feature_names is not None
                               else [f"x{j}" for j in range(X.shape[1])])
        yb = (np.asarray(y) == self.classes_[1]).astype(int)
        self.model_ = AGVE(optimized="frozen", weights=FROZEN_CONFIG["mixture_weights"],
                           random_state=self.random_state).fit(X, yb,
                                                               feature_names=self.feature_names_)
        return self

    # ------------------------------------------------------------ predicting
    def predict_proba(self, X):
        P = self.model_.predict_proba(np.asarray(X, float))
        return np.asarray(P, float)

    def predict(self, X):
        return self.classes_[(self.predict_proba(X)[:, 1] > 0.5).astype(int)]

    # ---------------------------------------------------------- explanations
    def decompose(self, X):
        """Exact additive decomposition: p = 0.5 + sum_j phi_j + sum_ab psi_ab + chi."""
        return self.model_.decompose(np.asarray(X, float))

    def feature_attributions(self, X, pairs="split"):
        """(n, d) array of per-feature contributions phi_j."""
        return self.model_.feature_attributions(np.asarray(X, float), pairs=pairs)

    def explain(self, x, top=5):
        """Structured explanation of a single query."""
        return self.model_.explain(np.asarray(x, float), top=top)

    def explain_text(self, x, top=5, lang="en"):
        """Human-readable explanation of a single query.

        lang="en" (default) renders in English from `explain()`; lang="tr"
        returns the reference implementation's own Turkish rendering.
        """
        x = np.asarray(x, float)
        if lang == "tr":
            return self.model_.explain_text(x, top=top)
        return _render_en(self.model_.explain(x, top=top), self.classes_)

    def global_importance(self):
        return self.model_.global_importance()

    def shape_function(self, j, **kw):
        return self.model_.shape_function(j, **kw)

    def prototypes(self, x, k=3):
        """The k support points that most influence this prediction."""
        return self.model_.prototypes(np.asarray(x, float), k=k)

    def check_decomposition(self, X, tol=1e-10):
        """Verify the additive identity numerically. Returns the max abs error."""
        X = np.asarray(X, float)
        d = self.decompose(X)
        p = self.predict_proba(X)[:, 1]
        if not isinstance(d, dict) or "phi_cal" not in d:
            raise RuntimeError("decompose() returned an unexpected structure.")
        rec = 0.5 + d["phi_cal"].sum(1) + d["psi_cal"].sum(1) + d["chi_cal"]
        err = float(np.max(np.abs(rec - p)))
        if err > tol:
            raise AssertionError(f"additive identity violated: max error {err:.3g}")
        return err


class SCOPEMultiView(BaseEstimator, ClassifierMixin):
    """Multi-view SCOPE: equal-weight mean over several representations.

    This is the configuration evaluated in the manuscript (SCOPE-MV): the
    descriptor view uses the frozen mixture, fingerprint views use a Tanimoto
    soft-Voronoi predictor.

    Examples
    --------
    >>> Xv = {"desc": D, "ecfp": E, "maccs": M}
    >>> clf = SCOPEMultiView().fit(Xv, y)
    >>> clf.predict_proba({"desc": D2, "ecfp": E2, "maccs": M2})[:, 1]
    """

    #: views treated with the descriptor (numeric) model rather than Tanimoto
    NUMERIC_VIEWS = ("desc", "descriptors", "numeric")

    def __init__(self, views=("desc", "ecfp", "maccs"), random_state=0):
        self.views = views
        self.random_state = random_state

    def fit(self, Xviews, y, feature_names=None):
        missing = [v for v in self.views if v not in Xviews]
        if missing:
            raise KeyError(f"SCOPEMultiView.fit: missing views {missing}; got {list(Xviews)}")
        y = _check_support(y, "SCOPEMultiView.fit")
        self.classes_ = unique_labels(y)
        yb = (np.asarray(y) == self.classes_[1]).astype(int)
        self.models_ = {}
        for v in self.views:
            Xv = np.asarray(Xviews[v], float)
            if v in self.NUMERIC_VIEWS:
                self.models_[v] = AGVE(optimized="frozen",
                                       weights=FROZEN_CONFIG["mixture_weights"],
                                       random_state=self.random_state
                                       ).fit(Xv, yb, feature_names=feature_names)
            else:
                self.models_[v] = TanimotoVoronoi(random_state=self.random_state,
                                                  **_FP).fit(Xv, yb)
        return self

    def view_proba(self, Xviews):
        """Per-view positive-class probabilities, for inspecting disagreement."""
        return {v: np.asarray(self.models_[v].predict_proba(
            np.asarray(Xviews[v], float)))[:, 1] for v in self.views}

    def predict_proba(self, Xviews):
        P = self.view_proba(Xviews)
        p = np.mean([P[v] for v in self.views], axis=0)
        return np.column_stack([1 - p, p])

    def predict(self, Xviews):
        return self.classes_[(self.predict_proba(Xviews)[:, 1] > 0.5).astype(int)]

    def explain_text(self, xviews, top=5):
        """Explanation from the descriptor view (the interpretable one)."""
        num = [v for v in self.views if v in self.NUMERIC_VIEWS]
        if not num:
            raise ValueError("no numeric view to explain; add a 'desc' view.")
        v = num[0]
        return self.models_[v].explain_text(np.asarray(xviews[v], float), top=top)


class SCOPEMolecules(SCOPEMultiView):
    """SCOPE for molecules, taking SMILES directly. Requires RDKit.

    Computes the three views used in the manuscript (20 interpretable RDKit
    descriptors, ECFP4 2048 bits, MACCS 166 bits) and fits SCOPEMultiView.

    Examples
    --------
    >>> clf = SCOPEMolecules().fit(["CCO", "c1ccccc1O", ...], [0, 1, ...])
    >>> clf.predict_proba(["CCN", ...])[:, 1]
    >>> print(clf.explain_text("CCN"))
    """

    def fit(self, smiles, y, **kw):
        from .featurize import featurize_smiles, DESCRIPTOR_NAMES
        Xv, keep = featurize_smiles(smiles)
        y = np.asarray(y)
        if len(keep) != len(y):
            y = y[keep]
        return super().fit(Xv, y, feature_names=DESCRIPTOR_NAMES)

    def _views(self, smiles):
        from .featurize import featurize_smiles
        Xv, keep = featurize_smiles(smiles)
        if len(keep) != len(smiles):
            raise ValueError(
                f"RDKit could not parse {len(smiles) - len(keep)} of {len(smiles)} SMILES; "
                "clean the input or call featurize_smiles() yourself to see which.")
        return Xv

    def predict_proba(self, smiles):
        return super().predict_proba(self._views(smiles))

    def predict(self, smiles):
        return super().predict(self._views(smiles))

    def view_proba(self, smiles):
        return super().view_proba(self._views(smiles))

    def explain_text(self, smile, top=5):
        Xv = self._views([smile] if isinstance(smile, str) else smile)
        return super().explain_text({k: v[0] for k, v in Xv.items()}, top=top)
