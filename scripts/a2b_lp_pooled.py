"""
a2b — LP kontrollerini IKI VERI SETI UZERINDE HAVUZLA.  Cikti: results_additional/lp_controls/

Neden gerekli: a2, her veri setini ayri test ediyor. SIDER'de 6 gorev var; gorev duzeyi
Wilcoxon'un 6 gorevle ulasabilecegi en kucuk p 2/2^6 = 0.03125'tir ve 4 karsilastirma
uzerinden Holm sonrasi 0.125 olur. Yani AGVE-LP 6/6 kazansa bile SIDER tek basina
anlamlilik URETEMEZ; bu bir guc tavanidir, sonuc degil.

Tox21 (3 gorev) + SIDER (6 gorev) = 9 gorev havuzlandiginda taban p 0.0039'a iner ve
Holm sonrasi 0.0156 olur — yani tutarli bir etki artik anlamlilik uretebilir. Cikarim
birimi degismiyor (gorev), yalnizca iki veri setinin gorevleri tek ailede birlestiriliyor;
bu, ana deneydeki H1/H3 ile ayni yaklasim.

Ek olarak: fark n ile buyuyor mu diye her n icin de ayrica raporlanir.

Kullanim (a2 bittikten sonra):
  python scripts/a2b_lp_pooled.py
"""
import argparse, os, sys
import numpy as np, pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from scipy.stats import wilcoxon
from common import outdir, log, md, holm, cohen_dz, rank_biserial, HYP, ROOT, atomic_write_csv

ap = argparse.ArgumentParser()
ap.add_argument("--datasets", default="tox21,sider")
ap.add_argument("--exclude", default="SVM-LP",
                help="dislanacak modeller (virgulle). SVM-LP kucuk n'de olasilik ciktisi "
                     "bozuldugu icin (AUC<0.5) varsayilan olarak dislanir.")
a = ap.parse_args()

RD = outdir("lp_controls")
TZ = np.trapezoid if hasattr(np, "trapezoid") else np.trapz
EXCL = [x for x in a.exclude.split(",") if x]

frames = []
for d in a.datasets.split(","):
    f = os.path.join(RD, f"lp_controls_{d}.csv")
    if os.path.exists(f):
        frames.append(pd.read_csv(f))
    else:
        log(f"  [uyari] bulunamadi, atlandi: {f}")
if not frames:
    raise SystemExit("Once scripts/a2_lp_controls.py calistirin")
D = pd.concat(frames, ignore_index=True)
D = D[~D.model.isin(EXCL)]
log(f"[a2b] {D.dataset.nunique()} veri seti, "
    f"{D.groupby(['dataset','task']).ngroups} gorev, modeller: {sorted(D.model.unique())}")


def aulc(s):
    s = s.sort_index(); x = s.index.values.astype(float)
    return float(TZ(s.values, x) / (x[-1] - x[0]))


U = [n for n in HYP["ultra_small"] if n in set(D.n)]
g = D[D.n.isin(U)].groupby(["dataset", "task", "model", "n"]).auc.mean().reset_index()
A = (g.groupby(["dataset", "task", "model"])
       .apply(lambda d: aulc(d.set_index("n").auc), include_groups=False)
       .rename("aulc").reset_index())
P = A.pivot_table(index=["dataset", "task"], columns="model", values="aulc")

rows = []
for c in [m for m in P.columns if m != "AGVE-LP"]:
    d = (P["AGVE-LP"] - P[c]).dropna()
    if len(d) < 2 or np.allclose(d, 0):
        continue
    r = dict(a="AGVE-LP", b=c, delta=float(d.mean()), tasks=int(len(d)),
             win=int((d > 0).sum()), loss=int((d < 0).sum()),
             p=float(wilcoxon(d).pvalue), dz=float(cohen_dz(d)),
             rb=float(rank_biserial(d, np.zeros(len(d)))))
    for ds in P.index.get_level_values(0).unique():
        r[ds] = float((P.loc[ds, "AGVE-LP"] - P.loc[ds, c]).mean())
    rows.append(r)
T = pd.DataFrame(rows)
if len(T):
    T["p_holm"] = holm(T.p)
    atomic_write_csv(T.round(6), os.path.join(RD, "lp_tests_pooled.csv"))

# her n icin fark (ozellik mi model mi sorusunun n'e gore seyri)
per = D.groupby(["model", "n"]).auc.mean().unstack()
if "AGVE-LP" in per.index:
    delta_n = (per.loc["AGVE-LP"] - per.drop(index="AGVE-LP")).round(4)
    atomic_write_csv(delta_n.reset_index(), os.path.join(RD, "lp_delta_by_n.csv"))

floor = wilcoxon(np.arange(1, len(P) + 1)).pvalue
L = ["# LP kontrolleri — iki veri seti havuzlanmis\n",
     f"Gorev sayisi = {len(P)}. Bu sayiyla Wilcoxon'un ulasabilecegi en kucuk p = {floor:.5f}; "
     f"{len(T)} karsilastirma uzerinden Holm sonrasi taban {min(1, floor*max(1,len(T))):.4f}.\n",
     f"Dislanan modeller: {', '.join(EXCL) if EXCL else '-'}\n",
     "\n## AGVE-LP, ayni LP gorunumundeki klasik modelleri geciyor mu?\n",
     md(T.round(5).set_index(["a", "b"])) if len(T) else "_(test uretilemedi)_",
     "\n\n## Ortalama ROC-AUC (havuzlanmis)\n",
     md(per.round(4)),
     "\n\n## AGVE-LP eksi digerleri, her n icin\n",
     md(delta_n) if "AGVE-LP" in per.index else "",
     "\n\n## Nasil yazilmali\n",
     "LP **ozelliginin** kendisi buyuk kazanci saglar (yapi track'inde ~0.57 olan AUC, LP ile "
     "~0.79'a cikar) ve bu kazanc **her modele** aciktir — AGVE'ye ozgu degildir. AGVE'nin "
     "LP gorunumu uzerindeki EK katkisi yukaridaki delta sutunudur. Makalede iki buyuklugu "
     "ayri ayri vermek gerekir; AGVE-LP'nin ham AUC'sunu tek basina AGVE lehine kanit olarak "
     "sunmak, ozelligin kazancini modele yazmak olur.\n"]
open(os.path.join(RD, "LP_POOLED_REPORT.md"), "w").write("\n".join(L) + "\n")
print("\n".join(L)[:3500])
log(f"[a2b] Kaydedildi: {RD}")
