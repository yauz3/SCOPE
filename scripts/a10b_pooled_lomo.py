r"""
a10b — a10'un HAVUZLANMIS 39-GOREV ANALIZI + LEAVE-ONE-MODEL-OUT.  Model kosmaz.
Cikti: results_additional/ensemble_diversity/POOLED_*

a10 her veri setini ayri raporluyor. a9 -> a9b'de ogrendigimiz sey tam olarak buydu:
tox21 ve sider ters yone gidebiliyor ve ancak 39 goreve havuzlanmis test baglayici oluyor.
Bu betik a10'un epizot duzeyi ciktilarini (ens_perf / ens_shapley / ens_diversity /
ens_strata) okur, hepsini havuzlar ve a10'da OLMAYAN iki kiyasi ekler:

  LEAVE-ONE-MODEL-OUT (yeni).  E4 = {AGVE-MV, RF-MV, ET-MV, LR-MV}.
      Delta_X = AULC(E4) − AULC(E4 \ X)
  Her uyenin topluluktan CIKARILMASININ maliyeti. Sonra:
      Delta_AGVE  >  Delta_RF, Delta_ET, Delta_LR ?
  Bu, agirlik-eslesik dorduncu uye kontrolunden farkli ve ona tamamlayici bir sorudur:
  orada dorduncu slota kim konmali diye soruluyordu, burada kimin yoklugu daha cok
  aciyor diye soruluyor. Delta_AGVE = AULC(E4) − AULC(C3) oldugu icin a10'un ana
  kiyasiyla ayni sayidir; yeni olan onu Delta_RF/ET/LR ile ESLESIK karsilastirmak.

  HAVUZLANMIS Shapley, coesitlilik ve katman testleri (yeni).  a10 bunlari veri seti
  bazinda veriyor; burada 39 gorev uzerinde tekrar edilir ve heterojenlik test edilir.

Kullanim (a10 bittikten sonra):
  python scripts/a10b_pooled_lomo.py
  python scripts/a10b_pooled_lomo.py --datasets tox21,sider --nmax 10
"""
import argparse, os, sys
import numpy as np, pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from scipy.stats import wilcoxon, mannwhitneyu
from common import RESULTS, outdir, log, write_run_config, md, holm, cohen_dz, rank_biserial

ap = argparse.ArgumentParser()
ap.add_argument("--datasets", default="tox21,sider")
ap.add_argument("--source", default=None, help="a10 ciktilarinin koku (varsayilan: AGVE_RESULTS)")
ap.add_argument("--nmax", type=int, default=10)
a = ap.parse_args()

SRC = a.source or RESULTS
IN = os.path.join(SRC, "ensemble_diversity")
DS = [d.strip() for d in a.datasets.split(",") if d.strip()]
RD = outdir("ensemble_diversity")
TZ = np.trapezoid if hasattr(np, "trapezoid") else np.trapz

MEMBERS = {"A": "AGVE-MV", "R": "RF-MV", "E": "ET-MV", "L": "LR-MV"}
E4 = "A+R+E+L"
LOMO = {"A": "R+E+L", "R": "A+E+L", "E": "A+R+L", "L": "A+R+E"}   # E4 \ X


def aulc_of(s):
    s = s.sort_index()
    if len(s) < 2:
        return np.nan
    x = s.index.values.astype(float)
    return float(TZ(s.values, x) / (x[-1] - x[0]))


def read(name, req=True):
    fr = []
    for d in DS:
        f = os.path.join(IN, f"{name}_{d}.csv")
        if not os.path.exists(f):
            if req:
                raise SystemExit(f"[a10b] {f} yok. Once a10'u {d} icin bitirin.")
            log(f"[a10b] atlandi (yok): {os.path.basename(f)}")
            continue
        D = pd.read_csv(f)
        D["dataset"] = d
        fr.append(D)
    return pd.concat(fr, ignore_index=True) if fr else None


def task_aulc(D, key, value="auc"):
    g = D[D.n <= a.nmax].groupby(["dataset", "task", key, "n"])[value].mean().reset_index()
    A = (g.groupby(["dataset", "task", key])
         .apply(lambda x: aulc_of(x.set_index("n")[value]), include_groups=False)
         .rename("aulc").reset_index())
    A["tid"] = A.dataset + ":" + A.task.astype(str)
    return A.pivot_table(index=["dataset", "tid"], columns=key, values="aulc")


def test(d, grup, a_, b_, kapsam):
    d = pd.Series(d).dropna()
    if len(d) < 2 or np.allclose(d, 0):
        return None
    return dict(grup=grup, a=a_, b=b_, kapsam=kapsam, delta=float(d.mean()),
                tasks=int(len(d)), win=int((d > 0).sum()), loss=int((d < 0).sum()),
                p=float(wilcoxon(d).pvalue), dz=float(cohen_dz(d)),
                rb=float(rank_biserial(d, np.zeros(len(d)))))


def both(S, grup, a_, b_, rows, het=None):
    """Havuzlanmis + veri seti bazinda test; istege gore heterojenlik."""
    r = test(S, grup, a_, b_, f"HAVUZ ({len(pd.Series(S).dropna())} gorev)")
    if r:
        rows.append(r)
    per = {}
    for d_ in DS:
        if d_ not in S.index.get_level_values(0):
            continue
        per[d_] = S.loc[d_].dropna()
        r = test(per[d_], grup, a_, b_, d_)
        if r:
            rows.append(r)
    if het is not None and len(per) == 2:
        u, v = (per[d_] for d_ in DS)
        if len(u) >= 3 and len(v) >= 3:
            het.append(dict(grup=grup, a=a_, b=b_,
                            **{f"delta_{d_}": float(per[d_].mean()) for d_ in DS},
                            isaret_tersi=bool(np.sign(u.mean()) != np.sign(v.mean())),
                            p_heterojenlik=float(mannwhitneyu(u, v).pvalue)))


# ---------------------------------------------------------------- 1. performans / topluluk
PERF = read("ens_perf")
P = task_aulc(PERF, "ens")
log(f"[a10b] {len(P)} gorev ({', '.join(f'{d}={len(P.loc[d])}' for d in DS)}) · "
    f"{P.shape[1]} topluluk anahtari")
write_run_config(RD, "a10b_pooled", dict(datasets=DS, source=SRC, nmax=a.nmax,
                                         pooled_tasks=int(len(P)),
                                         per_dataset={d: int(len(P.loc[d])) for d in DS},
                                         keys=list(P.columns)))
rows, het = [], []

# eslesik standalone
for x in ("R", "E", "L"):
    if "A" in P and x in P:
        both(P["A"] - P[x], "1: eslesik standalone", MEMBERS["A"], MEMBERS[x], rows, het)
# ana kiyas: C3+A vs C3
if E4 in P and LOMO["A"] in P:
    both(P[E4] - P[LOMO["A"]], "2: C3+A vs C3", "C3+A", "C3", rows, het)
# agirlik-eslesik dorduncu uye
MC = {x: f"C3+0.25*{MEMBERS[x]}" for x in MEMBERS}
for x in ("R", "E", "L"):
    if MC["A"] in P and MC[x] in P:
        both(P[MC["A"]] - P[MC[x]], "3: agirlik-eslesik dorduncu uye",
             MC["A"], MC[x], rows, het)
# topluluk vs en iyi tek uye
for x in MEMBERS:
    if E4 in P and x in P:
        both(P[E4] - P[x], "4: topluluk vs tek uye", "C3+A", MEMBERS[x], rows, het)

# ---------------------------------------------------------------- 2. LEAVE-ONE-MODEL-OUT
DEL, lomo_rows = {}, []
for x, comp in LOMO.items():
    if E4 in P and comp in P:
        DEL[x] = P[E4] - P[comp]
L4 = pd.DataFrame(DEL)
for x in L4.columns:
    s = L4[x].dropna()
    lomo_rows.append(dict(uye=MEMBERS[x], cikarilan=f"E4 \\ {MEMBERS[x]}",
                          delta=float(s.mean()), tasks=int(len(s)),
                          win=int((s > 0).sum()), p=float(wilcoxon(s).pvalue),
                          dz=float(cohen_dz(s)),
                          **{f"delta_{d_}": float(L4[x].loc[d_].mean()) for d_ in DS
                             if d_ in L4.index.get_level_values(0)}))
LT = pd.DataFrame(lomo_rows).set_index("uye").round(5)
for x in [c for c in L4.columns if c != "A"]:
    if "A" in L4.columns:
        both(L4["A"] - L4[x], "5: LOMO — marjinal katki karsilastirmasi",
             f"d_{MEMBERS['A']}", f"d_{MEMBERS[x]}", rows, het)

# ---------------------------------------------------------------- 3. Shapley (havuzlanmis)
SHT = []
for lab, nm in (("phi_full", "ens_shapley_full"), ("phi_nonempty", "ens_shapley_nonempty")):
    SH = read(nm, req=False)
    if SH is None:
        continue
    SH["tid"] = SH.dataset + ":" + SH.task.astype(str)
    SH = SH.set_index(["dataset", "tid"])
    for x in ("RF-MV", "ET-MV", "LR-MV"):
        if "AGVE-MV" in SH.columns and x in SH.columns:
            both(SH["AGVE-MV"] - SH[x], f"6: Shapley ({lab})", "AGVE-MV", x, rows, het)
    SHT.append(pd.DataFrame({f"{lab}_ort": SH.mean(numeric_only=True),
                             f"{lab}_sd": SH.std(numeric_only=True)}).round(5))
SHS = pd.concat(SHT, axis=1) if SHT else pd.DataFrame()
if len(SHS):
    SHS = SHS.drop(index=[i for i in SHS.index if i == "task"], errors="ignore")

# ---------------------------------------------------------------- 4. coesitlilik (havuzlanmis)
DV = read("ens_diversity", req=False)
DVS, DVT = pd.DataFrame(), None
if DV is not None:
    DVS = DV.groupby(["kind", "pair"])[["err_corr", "disagree", "double_fault",
                                        "q_stat", "pred_corr"]].mean().round(4)
    kp = DV.copy()
    kp["tid"] = kp.dataset + ":" + kp.task.astype(str)
    kp = kp.groupby(["dataset", "tid", "kind"]).err_corr.mean().unstack()
    if {"AGVE-klasik", "klasik-klasik"} <= set(kp.columns):
        both(kp["klasik-klasik"] - kp["AGVE-klasik"], "7: hata korelasyonu",
             "klasik-klasik", "AGVE-klasik", rows, het)
        DVT = True

# ---------------------------------------------------------------- 5. katmanlar (havuzlanmis)
ST = read("ens_strata", req=False)
SB = []
if ST is not None:
    for sk, g in ST.groupby("stratum"):
        vv = [c for c in g.columns if c.startswith("auc__")]
        long = g.melt(id_vars=["dataset", "task", "n", "rep"], value_vars=vv,
                      var_name="ens", value_name="auc").dropna(subset=["auc"])
        long["ens"] = long.ens.str.replace("auc__", "", regex=False)
        if long.ens.nunique() < 2:
            continue
        Pb = task_aulc(long, "ens")
        for x, z, lab in [(E4, LOMO["A"], "C3+A vs C3"), ("A", "R", "AGVE-MV vs RF-MV")]:
            if x in Pb and z in Pb:
                r = test(Pb[x] - Pb[z], f"8: katman — {lab}", x, z,
                         f"HAVUZ · {sk}")
                if r:
                    r["stratum"] = sk; r["etiket"] = lab
                    SB.append(r)
SBT = pd.DataFrame(SB)
if len(SBT):
    for lab, g in SBT.groupby("etiket"):
        SBT.loc[g.index, "p_holm"] = holm(g.p)
    SBT.to_csv(os.path.join(RD, "POOLED_strata_tests.csv"), index=False)

# ---------------------------------------------------------------- yazim
T = pd.DataFrame(rows)
for k, gg in T.groupby(["kapsam", "grup"]):
    T.loc[gg.index, "p_holm"] = holm(gg.p)
T.to_csv(os.path.join(RD, "POOLED_ensemble_tests.csv"), index=False)
LT.to_csv(os.path.join(RD, "POOLED_lomo.csv"))
H = pd.DataFrame(het)
if len(H):
    H["p_holm"] = holm(H.p_heterojenlik)
    H.to_csv(os.path.join(RD, "POOLED_heterogeneity.csv"), index=False)

COLS = ["delta", "tasks", "win", "loss", "p", "p_holm", "dz", "rb"]
POOL = T[T.kapsam.str.startswith("HAVUZ")]
PERD = T[~T.kapsam.str.startswith("HAVUZ")]


def sec(grup, frame=None, keys=("grup", "a", "b")):
    f = (POOL if frame is None else frame)
    g = f[f.grup.str.startswith(grup)]
    return md(g.set_index(list(keys))[COLS].round(5)) if len(g) else "_(yok)_"


L = ["# a10 havuzlanmis sonuclar — 39 gorev, LOMO ve heterojenlik\n",
     f"Kaynak: `{IN}`. Veri setleri: {', '.join(DS)}. AULC(2–{a.nmax}), "
     f"cikarim birimi GOREV. Model kosulmadi.\n",
     f"\nHavuzlanmis gorev sayisi: **{len(P)}** "
     f"({', '.join(f'{d}={len(P.loc[d])}' for d in DS)}).\n",
     "\n## 1. Eslesik standalone (a9b ile ayni sayilari vermeli)\n", sec("1:"),
     "\n\n## 2. ANA KIYAS — C3+A vs C3\n", sec("2:"),
     "\n\n## 3. Agirlik-eslesik dorduncu uye (0.75·C3 + 0.25·X)\n", sec("3:"),
     "\n\n## 4. Topluluk vs tek uye\n", sec("4:"),
     "\n\n## 5. LEAVE-ONE-MODEL-OUT — her uyenin yoklugunun maliyeti\n",
     "`delta = AULC(E4) − AULC(E4 \\ X)`. Buyuk delta = o uye olmadan topluluk daha cok "
     "kaybediyor.\n\n", md(LT) if len(LT) else "_(yok)_",
     "\n\n### Eslesik karsilastirma — AGVE'nin marjinal katkisi klasiklerden buyuk mu?\n",
     sec("5:"),
     "\n\n## 6. Shapley (havuzlanmis)\n", md(SHS) if len(SHS) else "_(yok)_",
     "\n\n", sec("6:"),
     "\n\n## 7. Hata coesitliligi (cift duzeyi ortalamalar, iki veri seti birlikte)\n",
     md(DVS) if len(DVS) else "_(yok)_",
     "\n\n### klasik-klasik vs AGVE-klasik hata korelasyonu\n",
     sec("7:") if DVT else "_(yok)_",
     "\n\n## 8. Katmanlar — bilinmeyen molekuller (havuzlanmis)\n",
     md(SBT.set_index(["etiket", "stratum"])[COLS].round(5)) if len(SBT) else "_(yok)_",
     "\n\n## 9. Veri seti bazinda butun testler\n",
     md(PERD.set_index(["grup", "a", "b", "kapsam"])[COLS].round(5)) if len(PERD) else "_(yok)_",
     "\n\n## 10. Heterojenlik — hangi etki veri setine gore degisiyor?\n",
     md(H.set_index(["grup", "a", "b"]).round(5)) if len(H) else "_(yok)_",
     "\n\n## KARAR KURALLARI\n",
     "**Baglayici test havuzlanmis olandir** (Bolum 2, 3, 5). Veri seti bazinda sonuclar "
     "(Bolum 9) ancak heterojenlik anlamliysa ve her ikisi birlikte raporlanirsa anlam tasir; "
     "a9'da tox21 ve sider ters yone gitmis ve havuzlanmis etki tam olarak sifir cikmisti.\n\n"
     "**Iddia su UC kosul birlikte saglanirsa kurulabilir:**\n"
     "1. Bolum 2: `C3+A > C3` havuzlanmis olarak anlamli.\n"
     "2. Bolum 3 ve 5: bu kazanc `0.75·C3 + 0.25·RF/ET/LR` kontrollerinden ve "
     "`d_RF/d_ET/d_LR` marjinal katkilarindan BUYUK. Degilse kazanc 'dorduncu bir model "
     "eklendi' etkisidir.\n"
     "3. Bolum 7: AGVE-klasik hata korelasyonu klasik-klasikten DUSUK. Yoksa 'farkli "
     "tumevarim onyargisi' ifadesi kullanilamaz.\n\n"
     "**Bolum 2 anlamli ama 3/5 degilse** dogru cumle sudur: *dort uyeli topluluk uc uyeliden "
     "iyidir; bu AGVE'ye ozgu degildir, herhangi bir dorduncu uye ayni iyilesmeyi saglar.*\n\n"
     "**Bolum 8 tek basina yayimlanabilir bir sonuctur.** Kazanc yalnizca dusuk benzerlik "
     "bantlarinda veya yeni iskelelerde cikiyorsa, iddia 'genel topluluk kazanci' degil "
     "*'dagilim-disi sorgularda tamamlayicilik'* olarak dar ve dogru kurulur.\n\n"
     "Not: a9'un ciktisi sorgu duzeyi tahmin ICERMEZ, yalnizca epizot metrikleri icerir; "
     "bu yuzden topluluk yeniden hesaplari a9'dan yapilamaz. a10 tahminleri kaydeder, "
     "bu betik ve a11 onlarin uzerinde calisir.\n"]
open(os.path.join(RD, "POOLED_ENSEMBLE.md"), "w").write("\n".join(L) + "\n")
print("\n".join(L)[:4000])
log(f"[a10b] Kaydedildi: {RD}/POOLED_ENSEMBLE.md  (tamami icin: sed -n '/## 5/,$p' ...)")
