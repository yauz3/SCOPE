"""
SCOPE on molecules, straight from SMILES (needs RDKit: pip install rdkit).

    python examples/molecules.py
"""
from scope import SCOPEMolecules

train = ["CCO", "CCCCO", "c1ccccc1O", "CC(=O)Oc1ccccc1C(=O)O",
         "CCN(CC)CC", "CN1C=NC2=C1C(=O)N(C)C(=O)N2C",
         "CC(C)Cc1ccc(cc1)C(C)C(=O)O", "OC(=O)c1ccccc1O"]
y = [0, 0, 1, 1, 0, 1, 1, 1]

clf = SCOPEMolecules().fit(train, y)
test = ["CCCO", "c1ccc2ccccc2c1O"]
print("P(active):", clf.predict_proba(test)[:, 1].round(3))
print("per view :", {k: v.round(3).tolist() for k, v in clf.view_proba(test).items()})
print()
print(clf.explain_text(test[1]))
