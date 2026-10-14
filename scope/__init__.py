"""
SCOPE — Small-Cohort Prediction Ensemble.

An interpretable classifier for very small labelled sets (total support n = 2-30)
whose prediction decomposes *exactly* into per-feature and pairwise contributions.
The configuration is frozen: nothing is tuned on your data.

    from scope import SCOPE

    clf = SCOPE().fit(X, y, feature_names=names)     # X: (n, d) floats, y: 0/1
    p   = clf.predict_proba(X_new)[:, 1]
    print(clf.explain_text(X_new[0]))                 # named, additive contributions

Molecules, straight from SMILES (needs RDKit):

    from scope import SCOPEMolecules

    clf = SCOPEMolecules().fit(train_smiles, y)       # descriptors + ECFP4 + MACCS
    p   = clf.predict_proba(test_smiles)[:, 1]

This package is a thin, faithful wrapper over the reference implementation in
`agve/`, which the manuscript and all result files use under its historical
name. Both names denote the same model and the same frozen configuration;
see README.md.
"""
from ._core import SCOPE, SCOPEMultiView, SCOPEMolecules, FROZEN_CONFIG
from .featurize import featurize_smiles, DESCRIPTOR_NAMES

__all__ = ["SCOPE", "SCOPEMultiView", "SCOPEMolecules",
           "featurize_smiles", "DESCRIPTOR_NAMES", "FROZEN_CONFIG"]
__version__ = "1.0.0"
