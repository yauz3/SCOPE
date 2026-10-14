<!-- README.md'de "## What this repository contains" bolumunun HEMEN ONUNE eklenecek -->

## Install and use

```bash
git clone https://github.com/yauz3/SCOPE.git && cd SCOPE
pip install -e .            # add [molecules] for the SMILES interface
```

Any numeric feature matrix:

```python
from scope import SCOPE

clf = SCOPE().fit(X, y, feature_names=names)   # X: (n, d), y: 0/1, n as small as 2
p   = clf.predict_proba(X_test)[:, 1]
print(clf.explain_text(X_test[0]))             # named, additive contributions
clf.check_decomposition(X_test)                # ~1e-16: the identity is exact
```

Molecules, straight from SMILES (needs RDKit):

```python
from scope import SCOPEMolecules

clf = SCOPEMolecules().fit(train_smiles, y)    # descriptors + ECFP4 + MACCS
p   = clf.predict_proba(test_smiles)[:, 1]
```

Ten labelled points on a standard benchmark (`examples/quickstart.py`):

```
support n = 10   queries = 559
SCOPE  ROC-AUC = 0.9803
RF     ROC-AUC = 0.9774
additive identity, max error = 4.44e-16
```

Nothing is tuned on your data: the configuration was selected once on 29
non-chemical datasets and frozen. `SCOPE` and `SCOPEMultiView` instantiate
exactly the configuration evaluated in the manuscript — the underlying classes'
own defaults are a different model and will not reproduce it.

Scope and limits: designed and validated for total support sizes n = 2-30;
binary classification; cost grows steeply with n (at n = 30 the multi-view model
is ~61x a random forest). Above ~50 labels a random forest is likely to be both
faster and at least as accurate.
