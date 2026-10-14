r"""
a9b — a9'un HAVUZLANMIS 39-GOREV TESTI + VERI SETI HETEROJENLIGI.  Model kosmaz.
Cikti: results_additional/mechanistic_controls/POOLED_*

NEDEN GEREKLI.  a9 her veri setini ayri test ediyor: tox21 (12 gorev) ve sider (27 gorev).
Tam kosuda bu ikisi TERS yone isaret etti:

    AGVE-MV − RF-MV :  tox21  +0.0022 (10/12, p_holm 0.024)
                       sider  −0.0021 (10/27, p_holm 0.138)

On-kayitli cikarim birimi GOREVDIR (H1/H2 39 gorevle test edildi), dolayisiyla ayni
birimle havuzlanmis test de raporlanmak zorundadir. Ama iki veri setinin isareti farkliysa
havuzlanmis ortalama tek basina YANILTICIDIR. Bu yuzden betik ucunu birlikte verir:

  1. HAVUZLANMIS test — 39 gorev, eslesik Wilcoxon + Holm (H1/H2 ile ayni cerceve).
  2. VERI SETI BAZINDA test — a9'un ciktisinin dogrulanmasi, ayni koddan.
  3. HETEROJENLIK testi — gorev duzeyi delta dagilimi veri setine gore farkli mi
     (Mann-Whitney U). Anlamliysa dogru cumle 'havuzlanmis fark ~0' degil,
     *'etki veri setine bagli olarak isaret degistiriyor'* olur ve ikisi de raporlanir.

Kullanim:
  python scripts/a9b_pooled.py                                  # tox21 + sider
  python scripts/a9b_pooled.py --datasets tox21,sider --nmax 10
"""
import argparse, os, sys
import numpy as np, pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from scipy.stats import wilcoxon, mannwhitneyu
from common import RESULTS, outdir, log, write_run_config, md, holm, cohen_dz, rank_biserial

ap = argparse.ArgumentParser()
ap.add_argument("--datasets", default="tox21,sider")
ap.add_argument("--source", default=None, help="a9 ciktilarinin koku (varsayilan: AGVE_RESULTS)")
ap.add_argument("--nmax", type=int, default=10, help="AULC ust siniri (on-kayit: 10)")
a = ap.parse_args()

SRC = a.source or RESULTS
DS = [d.strip() for d in a.datasets.split(",") if d.strip()]
RD = outdir("mechanistic_controls")
TZ = np.trapezoid if hasattr(np, "trapezoid") else np.trapz

# a9'un rapor ettigi butun kiyaslar, ayni gruplarla
PAIRS = [("AGVE-MV", "Classical-MV", "A: ayni-bilgi cok-gorunum"),
         ("AGVE-MV", "RF-MV", "A: ayni-bilgi cok-gorunum"),
         ("AGVE-MV", "ET-MV", "A: ayni-bilgi cok-gorunum"),
         ("AGVE-MV", "LR-MV", "A: ayni-bilgi cok-gorunum"),
         ("AGVE-MV", "AGVE-Desc", "A: cok-gorunum kazanci (AGVE icinde)"),
         ("K+AGVE-Desc", "K", "B: topluluk kazanci"),
         ("K+RF-Desc", "K", "B: topluluk kazanci"),
         ("K+ET-Desc", "K", "B: topluluk kazanci"),
         ("K+LR-Desc", "K", "B: topluluk kazanci"),
         ("K+AGVE-MV", "K", "B: topluluk kazanci"),
         ("K+AGVE-Desc", "K+RF-Desc", "B: KRITIK — AGVE mi temsil mi"),
         ("K+AGVE-MV", "K+RF-Desc", "B: KRITIK — cok-gorunum uye vs klasik")]


def aulc_of(s):
    s = s.sort_index()
    if len(s) < 2:
        return np.nan
    x = s.index.values.astype(float)
    return float(TZ(s.values, x) / (x[-1] - x[0]))


frames = []
for d in DS:
    f = os.path.join(SRC, "mechanistic_controls", f"mechanistic_{d}.csv")
    if not os.path.exists(f):
        raise SystemExit(f"[a9b] {f} yok. Once a9'u {d} icin kosun.")
    D = pd.read_csv(f)
    D["dataset"] = d
    frames.append(D)
    log(f"[a9b] {d}: {len(D):,} satir · {D.task.nunique()} gorev · "
        f"n = {sorted(int(x) for x in D.n.unique())}")
D = pd.concat(frames, ignore_index=True)

g = D[D.n <= a.nmax].groupby(["dataset", "task", "model", "n"]).auc.mean().reset_index()
A = (g.groupby(["dataset", "task", "model"])
     .apply(lambda x: aulc_of(x.set_index("n").auc), include_groups=False)
     .rename("aulc").reset_index())
A["tid"] = A.dataset + ":" + A.task.astype(str)
P = A.pivot_table(index=["dataset", "tid"], columns="model", values="aulc")
log(f"[a9b] havuzlanmis gorev sayisi: {len(P)} ({', '.join(f'{d}={len(P.loc[d])}' for d in DS)})")

write_run_config(RD, "a9b_pooled", dict(datasets=DS, source=SRC, nmax=a.nmax,
                                        pooled_tasks=int(len(P)),
                                        per_dataset={d: int(len(P.loc[d])) for d in DS}))


def test(d, grup, a_, b_, kapsam):
    d = d.dropna()
    if len(d) < 2 or np.allclose(d, 0):
        return None
    return dict(grup=grup, a=a_, b=b_, kapsam=kapsam, delta=float(d.mean()),
                tasks=int(len(d)), win=int((d > 0).sum()), loss=int((d < 0).sum()),
                p=float(wilcoxon(d).pvalue), dz=float(cohen_dz(d)),
                rb=float(rank_biserial(d, np.zeros(len(d)))))


rows, het = [], []
for x, z, grup in PAIRS:
    if x not in P.columns or z not in P.columns:
        continue
    dd = (P[x] - P[z])
    r = test(dd, grup, x, z, f"HAVUZ ({len(dd.dropna())} gorev)")
    if r:
        rows.append(r)
    per = {}
    for d_ in DS:
        if d_ not in dd.index.get_level_values(0):
            continue
        s = dd.loc[d_].dropna()
        per[d_] = s
        r = test(s, grup, x, z, d_)
        if r:
            rows.append(r)
    if len(per) == 2:
        u, v = (per[d_] for d_ in DS)
        if len(u) >= 3 and len(v) >= 3:
            het.append(dict(a=x, b=z,
                            **{f"delta_{d_}": float(per[d_].mean()) for d_ in DS},
                            isaret_tersi=bool(np.sign(u.mean()) != np.sign(v.mean())),
                            p_heterojenlik=float(mannwhitneyu(u, v).pvalue)))

# --- 4. COK-GORUNUM KAZANCI AILEYE GORE (fark-farki)
# "Cok-gorunum birlestirmeden AGVE klasiklerden DAHA FAZLA mi yararlaniyor?"
#   Delta_F = (F-MV) - (F-Desc)  her gorev icin; sonra Delta_AGVE vs Delta_RF/ET/LR.
# Bu, 'cok-gorunum kazanci AGVE'ye mi ait yoksa herkese mi' sorusunun dogrudan testi.
FAM = {"AGVE": ("AGVE-MV", "AGVE-Desc"), "RF": ("RF-MV", "RF-Desc"),
       "ET": ("ET-MV", "ET-Desc"), "LR": ("LR-MV", "LR-Desc")}
MVG, mvrows = {}, []
for f, (mv, dv) in FAM.items():
    if mv in P.columns and dv in P.columns:
        MVG[f] = P[mv] - P[dv]
MV = pd.DataFrame(MVG)
for f in MV.columns:
    s = MV[f].dropna()
    mvrows.append(dict(aile=f, kazanc=float(s.mean()), tasks=int(len(s)),
                       win=int((s > 0).sum()), p=float(wilcoxon(s).pvalue),
                       dz=float(cohen_dz(s)),
                       **{f"kazanc_{d_}": float(MV[f].loc[d_].mean()) for d_ in DS
                          if d_ in MV.index.get_level_values(0)}))
MVS = pd.DataFrame(mvrows).set_index("aile").round(5)
for f in [c for c in MV.columns if c != "AGVE"]:
    if "AGVE" not in MV.columns:
        break
    r = test(MV["AGVE"] - MV[f], "4: cok-gorunum kazanci — aile karsilastirmasi",
             f"d({FAM['AGVE'][0]})", f"d({FAM[f][0]})", f"HAVUZ ({len(P)} gorev)")
    if r:
        rows.append(r)
    for d_ in DS:
        if d_ in MV.index.get_level_values(0):
            r = test((MV["AGVE"] - MV[f]).loc[d_],
                     "4: cok-gorunum kazanci — aile karsilastirmasi",
                     f"d({FAM['AGVE'][0]})", f"d({FAM[f][0]})", d_)
            if r:
                rows.append(r)

T = pd.DataFrame(rows)
# Holm: aile = (kapsam, bolum) — Bolum 4 ayri bir aile, Bolum 1-2'yi sismezlik icin
T["_b4"] = T.grup.str.startswith("4:")
for k, gg in T.groupby(["kapsam", "_b4"]):
    T.loc[gg.index, "p_holm"] = holm(gg.p)
T = T.drop(columns="_b4")
T.to_csv(os.path.join(RD, "POOLED_mechanistic_tests.csv"), index=False)
H = pd.DataFrame(het)
if len(H):
    H["p_holm"] = holm(H.p_heterojenlik)
    H.to_csv(os.path.join(RD, "POOLED_heterogeneity.csv"), index=False)

COLS = ["delta", "tasks", "win", "loss", "p", "p_holm", "dz", "rb"]
B4 = T.grup.str.startswith("4:")
pool = T[T.kapsam.str.startswith("HAVUZ") & ~B4].set_index(["grup", "a", "b"])[COLS].round(5)
perds = T[~T.kapsam.str.startswith("HAVUZ") & ~B4].set_index(
    ["grup", "a", "b", "kapsam"])[COLS].round(5)

L = ["# a9 havuzlanmis sonuclar — 39 gorev + veri seti heterojenligi\n",
     f"Kaynak: `{SRC}/mechanistic_controls/`. Veri setleri: {', '.join(DS)}. "
     f"AULC(2–{a.nmax}), cikarim birimi GOREV. Model kosulmadi.\n",
     f"\nHavuzlanmis gorev sayisi: **{len(P)}** "
     f"({', '.join(f'{d}={len(P.loc[d])}' for d in DS)}).\n",
     "\n## 1. HAVUZLANMIS testler (H1/H2 ile ayni cerceve)\n", md(pool),
     "\n\n## 2. Veri seti bazinda (a9 ciktisinin dogrulanmasi)\n", md(perds),
     "\n\n## 3. Heterojenlik — etki veri setine gore degisiyor mu?\n",
     md(H.round(5).set_index(["a", "b"])) if len(H) else "_(yok)_",
     "\n\n## 4. Cok-gorunum kazanci aileye gore (F-MV − F-Desc)\n",
     "Cok-gorunum birlestirmeden hangi aile daha fazla yararlaniyor? Kazanc AGVE'de "
     "belirgin sekilde buyukse, birlestirme mimariye ait bir avantaj olur; esitse "
     "cok-gorunum kazanci HERKESE aittir ve AGVE'ye atfedilemez.\n\n",
     md(MVS) if len(MVS) else "_(yok)_",
     "\n\n### Aile karsilastirmasi (eslesik, fark-farki)\n",
     md(T[B4].set_index(["a", "b", "kapsam"])[COLS].round(5)) if B4.any() else "_(yok)_",
     "\n\n## NASIL RAPORLANMALI\n",
     "- `isaret_tersi = True` olan bir kiyasta **havuzlanmis ortalama tek basina "
     "raporlanamaz**. Dogru cumle: *etki veri setine bagli olarak isaret degistiriyor*; "
     "her iki veri seti ayri ayri verilmeli ve heterojenlik p degeri belirtilmeli.\n"
     "- Havuzlanmis test anlamsiz, veri setlerinden biri anlamli ise: bu bir **kosullu** "
     "sonuctur. Hangi veri setinde hangi yonde oldugu ve veri setlerinin rejimi "
     "(or. sider'da butun modeller 0.52–0.57 AUC bandinda, yani ayrim gucu zayif) "
     "aciklanmali. Zayif ayrim rejiminde 0.002 AULC farki pratik olarak anlamsizdir.\n"
     "- Etki buyuklugu H1 ile kiyaslanmali: H1'de AGVE-MV vs RF farki +0.0120 idi. "
     "Burada bulunan ±0.002–0.01 bandindaki farklar ANA iddiadan kucuktur; makalede "
     "ikincil kontrol olarak sunulmalidir, yeni bir performans iddiasi olarak degil.\n"
     "- `B: KRITIK` satiri H3'un MEKANIZMASINI belirler: `K+AGVE-Desc < K+RF-Desc` ise "
     "H3 ampirik olarak gecerli kalir (butun `K+X > K` satirlari anlamli) ama tamamlayicilik "
     "AGVE mimarisine atfedilemez.\n"]
open(os.path.join(RD, "POOLED_MECHANISTIC.md"), "w").write("\n".join(L) + "\n")
print("\n".join(L)[:4000])
log(f"[a9b] Kaydedildi: {RD}/POOLED_MECHANISTIC.md")
