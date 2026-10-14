"""
SMILES -> the three molecular views used in the manuscript.

Identical to scripts/01_features.py so that models fitted through `scope` and
results produced by the pipeline see the same numbers:
  desc  : 20 interpretable RDKit descriptors
  ecfp  : Morgan/ECFP4, radius 2, 2048 bits
  maccs : MACCS keys, 166 bits (bit 0 dropped)
"""
import numpy as np

DESCRIPTOR_NAMES = [
    "MolWt", "LogP", "TPSA", "HBD", "HBA", "RotBonds", "Rings", "AromRings",
    "AliphRings", "FracCSP3", "HeavyAtoms", "Heteroatoms", "NumN", "NumO",
    "NumHalogen", "MolMR", "LabuteASA", "QED", "StereoCenters", "Amides",
]


def _descriptor_functions():
    from rdkit import Chem
    from rdkit.Chem import Descriptors, Crippen, rdMolDescriptors, QED
    return {
        "MolWt": Descriptors.MolWt, "LogP": Crippen.MolLogP,
        "TPSA": rdMolDescriptors.CalcTPSA, "HBD": rdMolDescriptors.CalcNumHBD,
        "HBA": rdMolDescriptors.CalcNumHBA,
        "RotBonds": rdMolDescriptors.CalcNumRotatableBonds,
        "Rings": rdMolDescriptors.CalcNumRings,
        "AromRings": rdMolDescriptors.CalcNumAromaticRings,
        "AliphRings": rdMolDescriptors.CalcNumAliphaticRings,
        "FracCSP3": rdMolDescriptors.CalcFractionCSP3,
        "HeavyAtoms": lambda m: m.GetNumHeavyAtoms(),
        "Heteroatoms": rdMolDescriptors.CalcNumHeteroatoms,
        "NumN": lambda m: sum(a.GetSymbol() == "N" for a in m.GetAtoms()),
        "NumO": lambda m: sum(a.GetSymbol() == "O" for a in m.GetAtoms()),
        "NumHalogen": lambda m: sum(a.GetSymbol() in ("F", "Cl", "Br", "I")
                                    for a in m.GetAtoms()),
        "MolMR": Crippen.MolMR, "LabuteASA": rdMolDescriptors.CalcLabuteASA,
        "QED": QED.qed,
        "StereoCenters": lambda m: len(Chem.FindMolChiralCenters(m, includeUnassigned=True)),
        "Amides": rdMolDescriptors.CalcNumAmideBonds,
    }


def featurize_smiles(smiles, fp_size=2048, radius=2):
    """Return ({'desc','ecfp','maccs'}, keep_index).

    `keep_index` lists the positions of the SMILES RDKit could parse; unparsable
    entries are dropped rather than imputed.
    """
    try:
        from rdkit import Chem, RDLogger
        from rdkit.Chem import MACCSkeys, rdFingerprintGenerator
    except ImportError as e:                                   # pragma: no cover
        raise ImportError(
            "SCOPEMolecules / featurize_smiles need RDKit:\n"
            "    pip install rdkit\n"
            "Alternatively compute your own features and use SCOPE or "
            "SCOPEMultiView directly.") from e
    RDLogger.DisableLog("rdApp.*")
    funcs = _descriptor_functions()
    gen = rdFingerprintGenerator.GetMorganGenerator(radius=radius, fpSize=fp_size)

    keep, D, E, M = [], [], [], []
    for i, s in enumerate(smiles):
        m = Chem.MolFromSmiles(str(s))
        if m is None:
            continue
        keep.append(i)
        D.append([float(f(m)) for f in funcs.values()])
        E.append(gen.GetFingerprintAsNumPy(m).astype(np.uint8))
        a = np.zeros(167, np.uint8)
        a[list(MACCSkeys.GenMACCSKeys(m).GetOnBits())] = 1
        M.append(a[1:])
    if not keep:
        raise ValueError("RDKit could not parse any of the given SMILES.")
    return ({"desc": np.asarray(D, float),
             "ecfp": np.asarray(E, float),
             "maccs": np.asarray(M, float)},
            np.asarray(keep, int))
