"""
SCOPE quickstart — fit on ten labelled points, predict, and read the explanation.

    python examples/quickstart.py
"""
import numpy as np
from sklearn.datasets import load_breast_cancer
from sklearn.metrics import roc_auc_score
from sklearn.ensemble import RandomForestClassifier
from scope import SCOPE

X, y = load_breast_cancer(return_X_y=True)
names = load_breast_cancer().feature_names.tolist()
rng = np.random.default_rng(0)

# a 10-point support set, balanced, exactly the regime SCOPE targets
pos = rng.choice(np.where(y == 1)[0], 5, replace=False)
neg = rng.choice(np.where(y == 0)[0], 5, replace=False)
sup = np.concatenate([pos, neg])
qry = np.setdiff1d(np.arange(len(y)), sup)

clf = SCOPE().fit(X[sup], y[sup], feature_names=names)
p = clf.predict_proba(X[qry])[:, 1]
rf = RandomForestClassifier(300, random_state=0).fit(X[sup], y[sup])

print(f"support n = {len(sup)}   queries = {len(qry)}")
print(f"SCOPE  ROC-AUC = {roc_auc_score(y[qry], p):.4f}")
print(f"RF     ROC-AUC = {roc_auc_score(y[qry], rf.predict_proba(X[qry])[:, 1]):.4f}")
print(f"\nadditive identity, max error = {clf.check_decomposition(X[qry][:50]):.2e}\n")
print(clf.explain_text(X[qry][0]))
