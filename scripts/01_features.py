"""
01_features.py — indirilen CSV'lerden ozellik gorunumleri uretir (yerel RDKit ile) ve kaydeder.
  desc  : 20 yorumlanabilir RDKit tanimlayicisi (BACE calismasiyla ayni set)
  ecfp  : Morgan/ECFP4, r=2, 2048 bit
  maccs : MACCS 166 bit
  labels: tum gorev etiketleri (NaN = etiketsiz)
RDKit'in okuyamadigi SMILES atilir ve raporlanir. Cikti: data/features/<dataset>.npz, data/features/features_manifest.json
  python scripts/01_features.py
"""
import os, json, hashlib
import numpy as np, pandas as pd
import rdkit
from rdkit import Chem, RDLogger
from rdkit.Chem import Descriptors, Crippen, rdMolDescriptors, QED, MACCSkeys, rdFingerprintGenerator
RDLogger.DisableLog("rdApp.*")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CFG = json.load(open(os.path.join(ROOT, "configs", "benchmarks.json")))
OUT = os.path.join(ROOT, "data", "features"); os.makedirs(OUT, exist_ok=True)
DESCRIPTORS = {
    "MolWt": Descriptors.MolWt, "LogP": Crippen.MolLogP, "TPSA": rdMolDescriptors.CalcTPSA,
    "HBD": rdMolDescriptors.CalcNumHBD, "HBA": rdMolDescriptors.CalcNumHBA,
    "RotBonds": rdMolDescriptors.CalcNumRotatableBonds, "Rings": rdMolDescriptors.CalcNumRings,
    "AromRings": rdMolDescriptors.CalcNumAromaticRings, "AliphRings": rdMolDescriptors.CalcNumAliphaticRings,
    "FracCSP3": rdMolDescriptors.CalcFractionCSP3, "HeavyAtoms": lambda m: m.GetNumHeavyAtoms(),
    "Heteroatoms": rdMolDescriptors.CalcNumHeteroatoms,
    "NumN": lambda m: sum(a.GetSymbol() == "N" for a in m.GetAtoms()),
    "NumO": lambda m: sum(a.GetSymbol() == "O" for a in m.GetAtoms()),
    "NumHalogen": lambda m: sum(a.GetSymbol() in ("F", "Cl", "Br", "I") for a in m.GetAtoms()),
    "MolMR": Crippen.MolMR, "LabuteASA": rdMolDescriptors.CalcLabuteASA, "QED": QED.qed,
    "StereoCenters": lambda m: len(Chem.FindMolChiralCenters(m, includeUnassigned=True)),
    "Amides": rdMolDescriptors.CalcNumAmideBonds,
}
gen = rdFingerprintGenerator.GetMorganGenerator(radius=2, fpSize=2048)
man = {"rdkit": rdkit.__version__, "datasets": {}}
for d, spec in CFG["datasets"].items():
    raw_csv = os.path.join(ROOT, "data", "raw", f"{d}.csv")
    if not os.path.exists(raw_csv):          # kilitli dis dogrulama henuz indirilmemis olabilir
        print(f"{d}: ham veri yok, atlandi (gerekiyorsa: 00_download_data.py --with-locked)")
        continue
    df = pd.read_csv(raw_csv)
    tasks = [c for c in df.columns if c not in (spec["smiles_col"], *spec["drop_cols"])]
    ok, D, E, M = [], [], [], []
    for i, s in enumerate(df[spec["smiles_col"]]):
        m = Chem.MolFromSmiles(str(s))
        if m is None:
            continue
        ok.append(i); D.append([float(f(m)) for f in DESCRIPTORS.values()])
        E.append(gen.GetFingerprintAsNumPy(m).astype(np.uint8))
        a = np.zeros(167, np.uint8); a[list(MACCSkeys.GenMACCSKeys(m).GetOnBits())] = 1; M.append(a[1:])
    Y = df.iloc[ok][tasks].to_numpy(float)
    from rdkit.Chem.Scaffolds import MurckoScaffold
    scaf = np.array([MurckoScaffold.MurckoScaffoldSmiles(mol=Chem.MolFromSmiles(str(s))) if
                     Chem.MolFromSmiles(str(s)) is not None else "" for s in df[spec["smiles_col"]].iloc[ok]])
    cid = np.array([f"{d}_{i:05d}" for i in ok])
    np.savez_compressed(os.path.join(OUT, f"{d}.npz"), desc=np.array(D), ecfp=np.array(E), maccs=np.array(M), Y=Y,
                        tasks=np.array(tasks), smiles=df[spec["smiles_col"]].iloc[ok].to_numpy().astype(str),
                        row=np.array(ok), desc_names=np.array(list(DESCRIPTORS)), scaffold=scaf, cid=cid)
    dropped = len(df) - len(ok)
    test = spec["test_tasks"]
    man["datasets"][d] = dict(n_rows=len(df), n_parsed=len(ok), dropped=dropped, tasks=tasks,
                              n_scaffolds=int(len(set(scaf))), test_tasks=[tasks[t] for t in test],
                              test_task_counts={tasks[t]: [int(np.nansum(Y[:, t] == 0)), int(np.nansum(Y[:, t] == 1))] for t in test})
    print(f"{d}: {len(ok)}/{len(df)} molekul islendi ({dropped} SMILES RDKit ile okunamadi, atildi); "
          f"test gorevleri: {[tasks[t] for t in test]}")
json.dump(man, open(os.path.join(OUT, "features_manifest.json"), "w"), indent=2)
print(f"RDKit {rdkit.__version__}; kaydedildi: data/features/")
