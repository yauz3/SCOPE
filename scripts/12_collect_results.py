"""
12_collect_results.py — tum sonuclari tek bir ozet halinde toplar (results/SUMMARY.md) ve
makale tablolari icin duz CSV'ler uretir (results/tables/).
  python scripts/12_collect_results.py [--datasets tox21,sider]
"""
import argparse, os, sys, json, glob
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import ROOT, RESULTS, outdir, log, md, HYP, environment

ap = argparse.ArgumentParser(); ap.add_argument("--datasets", default="tox21,sider")
ap.add_argument("--tasks", default="test", choices=["test", "all"],
                help="all: 39 gorevlik kosuyu okur (metrics_*_alltasks.csv, *_alltasks istatistikleri).")
a = ap.parse_args()
SUF = "" if a.tasks == "test" else "_alltasks"
TD = outdir("tables"); DS = a.datasets.split(",")
L = ["# AGVE kucuk-veri calismasi — sonuc ozeti\n",
     f"Uretildi: {pd.Timestamp.now():%Y-%m-%d %H:%M}. Ortam: "
     f"{json.dumps({k: v for k, v in environment().items() if v}, ensure_ascii=False)}\n",
     f"\nDondurulmus model: `{json.load(open(os.path.join(ROOT,'configs','frozen_config.json')))['selected_config_id']}` "
     "(kimyasal veriye bakilmadan secildi).\n",
     f"\nOnceden belirlenmis hipotezler:\n```\n{json.dumps(HYP['primary_hypotheses'], indent=2, ensure_ascii=False)}\n```\n"]


def add(title, path, reader=pd.read_csv, fmt=lambda x: md(x.round(4)), save=None, head=None):
    if not os.path.exists(path):
        L.append(f"\n## {title}\n(eksik: {os.path.relpath(path, ROOT)})\n"); return None
    df = reader(path)
    if head:
        df = df.head(head)
    if save:
        df.to_csv(os.path.join(TD, save), index=False)
    L.append(f"\n## {title}\n"); L.append(fmt(df))
    return df


# E1/E2
LCs = [pd.read_csv(os.path.join(RESULTS, "learning_curve", f"metrics_{d}{SUF}.csv"))
       for d in DS if os.path.exists(os.path.join(RESULTS, "learning_curve", f"metrics_{d}{SUF}.csv"))]
if LCs:
    D = pd.concat(LCs)
    T = D.pivot_table(index="model", columns="n", values="auc").round(4)
    T.to_csv(os.path.join(TD, "table1_learning_curve_auc.csv"))
    L += ["\n## Tablo 1 — Ogrenme egrisi (ortalama ROC-AUC)\n", md(T)]
    R = D.pivot_table(index="model", columns="n", values="seconds").round(2)
    R.to_csv(os.path.join(TD, "table7_runtime_seconds.csv"))
add("Tablo 2 — Birincil hipotez testleri (H1, H2)",
    os.path.join(RESULTS, "statistics", f"primary_tests{SUF}.csv"), save="table2_primary_tests.csv")
add("Tablo 3 — Her n icin eslestirilmis testler",
    os.path.join(RESULTS, "statistics", f"per_n_tests{SUF}.csv"),
    fmt=lambda x: md(x.pivot_table(index="comparator", columns="n", values="delta").round(4)),
    save="table3_per_n_delta.csv")
add("Etiket verimliligi (hedef AUC icin gereken n)",
    os.path.join(RESULTS, "statistics", f"label_efficiency{SUF}.csv"), save="table4_label_efficiency.csv")
add("Tablo 5 — Kimyasal yenilik (ΔAUC isi haritasi verisi)",
    os.path.join(RESULTS, "novelty", "heatmap_delta.csv"),
    reader=lambda p: pd.read_csv(p, index_col=0), fmt=lambda x: md(x.round(4)))
add("Yenilik — eslestirilmis testler", os.path.join(RESULTS, "novelty", "novelty_tests.csv"),
    fmt=lambda x: md(x[x.n_group == "n=2-10"].round(5).set_index(["band", "comparator"])
                     [["delta", "win", "loss", "p_holm", "dz"]]), save="table5_novelty_tests.csv")
for d in DS:
    add(f"Tablo 6 — Istifleme testleri ({d})",
        os.path.join(RESULTS, "stacking", f"stacking_tests_{d}.csv"), save=f"table6_stacking_{d}.csv")
add("Kalibrasyon ozeti", os.path.join(RESULTS, "calibration", "calibration_summary.csv"),
    fmt=lambda x: md(x.round(4).head(40)), save="table8_calibration.csv")
add("Parametre arama yoerungesi", os.path.join(RESULTS, "optimization", "trajectory.csv"),
    save="table9_optimization_trajectory.csv")
add("Parametre duyarliligi", os.path.join(RESULTS, "optimization", "sensitivity.csv"),
    fmt=lambda x: md(x.head(12).round(5)), save="table10_sensitivity.csv")
add("Temsil profili", os.path.join(RESULTS, "features", "representation_profile.csv"),
    save="table11_representation_profile.csv")
for d in DS:
    p = os.path.join(RESULTS, "interpretability", f"faithfulness_{d}.csv")
    if os.path.exists(p):
        F = pd.read_csv(p); F["ratio"] = F.aopc / F.aopc_rand.replace(0, np.nan)
        L += [f"\n## Yorumlanabilirlik ({d})\n",
              f"- kesin ayristirma hatasi: ortalama {F.recon_error.mean():.2e}, maks {F.recon_error.max():.2e}\n"
              f"- silme sadakati Spearman rho: {F.rho.mean():.3f}\n"
              f"- AOPC/rastgele: {F.ratio.mean():.2f} (rastgeleden iyi oran {(F.ratio>1).mean():.2f})\n"
              f"- toplamsal olmayan pay: {F.chi_share.mean():.3f}\n"]
figs = sorted(glob.glob(os.path.join(RESULTS, "figures", "*.png")))
L += ["\n## Figurler\n"] + [f"- `results/figures/{os.path.basename(f)}`" for f in figs]
L += ["\n## Uretilen dosyalar\n"]
for root, _, files in sorted(os.walk(RESULTS)):
    rel = os.path.relpath(root, ROOT)
    if files:
        L.append(f"- `{rel}/` : {len(files)} dosya")
open(os.path.join(RESULTS, "SUMMARY.md"), "w").write("\n".join(L) + "\n")
print("\n".join(L)[:2500]); log(f"[12] {os.path.join(RESULTS, 'SUMMARY.md')} ve {TD}/ hazir")
