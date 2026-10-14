"""
a1 — DENETIM DUZELTMELERI. Yeni model kosusu YOK; yalnizca mevcut results/ icindeki
ham ciktilar yeniden analiz edilir. Cikti: results_additional/audit/

  A. H3'u ON KAYITLI birimle raporla (gorev duzeyi AULC).
     Mevcut 04_stacking.py testi task x n x rep satirlarinda Wilcoxon yapiyor; bu ayni
     gorevin tekrarlarini bagimsiz gozlem sayiyor (pseudo-replikasyon) ve p'yi suni
     kucultuyor. configs/hypotheses.json -> inference.unit = "gorev". Burada once gorev
     icinde tekrarlar ortalanir, sonra n uzerinde trapez AULC alinir, sonra gorevler
     uzerinde Wilcoxon kosulur.

  B. Yenilik bantlarina MINIMUM SORGU MASKESI.
     S_max in [0.7, 1] bandinda epizot basina ortalama sorgu sayisi 1-13 arasinda; bu
     banttaki +-0.05-0.07 AUC oynamalari yorumlanamaz. Esigin altindaki hucreler NA.

  C. KALIBRASYON cercevesi: oncelik duzeltmesi gercek sorgu prevalansini (pi_q) kullanir,
     yani ORACLE'dir ve dagitimda boyle kullanilamaz. Ham, oracle ve destekten kestirilen
     (dagitimda uygulanabilir) oncelik yan yana raporlanir.

  D. OPTIMIZASYON TRANSFERI: dondurulmus parametreler 29 kimyasal OLMAYAN veri setinde
     secildi (+0.0071). Ayni gorunum (desc) uzerinde kimyasal veride frozen vs default
     farki burada olculur — makalede kazanc iddia edilmeden once.

Kullanim:
  python scripts/a1_audit_fixes.py --source results --datasets tox21,sider
"""
import argparse, os, sys, json
import numpy as np, pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from scipy.stats import wilcoxon
from common import outdir, log, md, holm, cohen_dz, rank_biserial, HYP, ROOT, environment

ap = argparse.ArgumentParser()
ap.add_argument("--source", default="results", help="okunacak mevcut sonuc klasoru")
ap.add_argument("--datasets", default="tox21,sider")
ap.add_argument("--tasks", default="test", choices=["test", "all"],
                help="all: D bolumu 39 gorevlik ogrenme egrisini (metrics_*_alltasks.csv) okur.")
ap.add_argument("--min-queries", type=float, default=30.0,
                help="bir bandin raporlanmasi icin epizot basina gereken ortalama sorgu sayisi")
a = ap.parse_args()
SUF = "" if a.tasks == "test" else "_alltasks"

SRC = a.source if os.path.isabs(a.source) else os.path.join(ROOT, a.source)
DS = a.datasets.split(",")
RD = outdir("audit")
TZ = np.trapezoid if hasattr(np, "trapezoid") else np.trapz
L = ["# Denetim duzeltmeleri (a1)\n",
     f"Kaynak: `{a.source}/`. Yeni model kosusu yok; yalnizca yeniden analiz.\n",
     f"Ortam: {json.dumps(environment())}\n"]


def aulc(s):
    s = s.sort_index(); x = s.index.values.astype(float)
    return float(TZ(s.values, x) / (x[-1] - x[0]))


def task_level(df, value="auc"):
    """once (gorev, model, n) icinde tekrar ortalamasi, sonra n uzerinde AULC."""
    g = df.groupby(["dataset", "task", "model", "n"])[value].mean().reset_index()
    A = (g.groupby(["dataset", "task", "model"])
           .apply(lambda d: aulc(d.set_index("n")[value]), include_groups=False)
           .rename("aulc").reset_index())
    return A.pivot_table(index=["dataset", "task"], columns="model", values="aulc")


def paired(P, x, y):
    if x not in P or y not in P:
        return None
    d = (P[x] - P[y]).dropna()
    if len(d) < 2 or np.allclose(d, 0):
        return None
    return dict(a=x, b=y, delta=float(d.mean()), tasks=int(len(d)), win=int((d > 0).sum()),
                loss=int((d < 0).sum()), p=float(wilcoxon(d).pvalue),
                dz=float(cohen_dz(d)), rb=float(rank_biserial(d, np.zeros(len(d)))))


# ---------------------------------------------------------------- A. H3 gorev duzeyi
log("[a1] A — H3, on kayitli birim (gorev duzeyi AULC)")
S = []
for d in DS:
    f = os.path.join(SRC, "stacking", f"stacking_{d}.csv")
    if os.path.exists(f):
        S.append(pd.read_csv(f))
if S:
    S = pd.concat(S, ignore_index=True)
    P = task_level(S)
    rows = []
    for x, y in [("Stack-KA", "Stack-K"), ("SoftVote-KA", "SoftVote-K"),
                 ("Stack-KA", "AGVE-MV"), ("Stack-K", "RF-ECFP")]:
        r = paired(P, x, y)
        if r:
            r["kapsam"] = "tum"; rows.append(r)
    for col in [c for c in P.columns if c.startswith("Stack-LOMO")]:
        r = paired(P, "Stack-KA", col)
        if r:
            r["kapsam"] = "tum"; rows.append(r)
    for d in DS:                                     # veri seti kirilimi (tanisal)
        if d not in P.index.get_level_values(0):
            continue
        Pd = P.loc[[d]]
        for x, y in [("Stack-KA", "Stack-K"), ("SoftVote-KA", "SoftVote-K")]:
            r = paired(Pd, x, y)
            if r:
                r["kapsam"] = d; rows.append(r)
    H3 = pd.DataFrame(rows)
    main = H3.kapsam == "tum"
    H3.loc[main, "p_holm"] = holm(H3.loc[main, "p"])
    H3.round(6).to_csv(os.path.join(RD, "h3_tasklevel.csv"), index=False)
    L += ["\n## A. H3 — gorev duzeyi AULC (ON KAYITLI birim, makalede bu raporlanir)\n",
          md(H3[main].round(5).set_index(["a", "b"]).drop(columns="kapsam")),
          "\n\n### Veri seti kirilimi (tanisal, guc dusuk)\n",
          md(H3[~main].round(5).set_index(["kapsam", "a", "b"]))]
    k = H3[(H3.a == "Stack-KA") & (H3.b == "Stack-K") & main]
    if len(k):
        r = k.iloc[0]
        L += [f"\n\n**H3 sonucu:** dAULC = {r.delta:+.5f}, {r.win}/{r.tasks} gorev, "
              f"p = {r.p:.6f} (iki yanli), d_z = {r.dz:.2f}, r_rb = {r.rb:.2f}.\n"]
else:
    L += ["\n## A. H3 — atlandi (stacking ciktisi yok)\n"]

# ---------------------------------------------------------------- B. bant maskesi
log("[a1] B — yenilik bantlarina minimum sorgu maskesi")
bs = os.path.join(SRC, "novelty", "band_sizes.csv")
bd = os.path.join(SRC, "novelty", "heatmap_delta.csv")
if os.path.exists(bs) and os.path.exists(bd):
    SZ = pd.read_csv(bs).set_index("n")
    DEL = pd.read_csv(bd).set_index("n")
    keep, drop = [], []
    M = DEL.copy()
    for c in DEL.columns:
        cnt = "n_" + c[4:] if c.startswith("auc_") else None
        if cnt and cnt in SZ.columns:
            bad = SZ[cnt] < a.min_queries
            M.loc[bad.reindex(M.index, fill_value=True), c] = np.nan
            (drop if bad.mean() > 0.5 else keep).append(f"{c} (ort. {SZ[cnt].mean():.0f} sorgu)")
    M.round(5).to_csv(os.path.join(RD, "novelty_masked.csv"))
    SZ.round(1).to_csv(os.path.join(RD, "novelty_band_sizes.csv"))
    L += [f"\n## B. Yenilik bantlari — minimum {a.min_queries:.0f} sorgu maskesi\n",
          f"**Raporlanabilir:** {', '.join(keep) if keep else '-'}\n\n",
          f"**Yetersiz ornek (NA yapildi):** {', '.join(drop) if drop else '-'}\n\n",
          md(M.round(4)),
          "\n\n*Esigin altindaki hucreler NA. Bu bantlardaki AUC oynamalari orneklem "
          "gurultusudur ve yorumlanmamalidir.*\n"]
else:
    L += ["\n## B. Bant maskesi — atlandi (novelty ciktisi yok)\n"]

# ---------------------------------------------------------------- C. kalibrasyon cercevesi
log("[a1] C — kalibrasyon: ham / oracle / kestirilen oncelik")
cf = os.path.join(SRC, "calibration", "calibration_summary.csv")
if os.path.exists(cf):
    C = pd.read_csv(cf)
    piv = C.pivot_table(index=["model", "n"], columns="kind", values="ece")
    piv.columns = [f"ece_{c}" for c in piv.columns]
    piv = piv.reset_index()
    piv.round(5).to_csv(os.path.join(RD, "calibration_framing.csv"), index=False)
    prim = piv[piv.model == HYP["primary_model"]]
    L += ["\n## C. Kalibrasyon — cerceve uyarisi\n",
          "`prior_adjust` duzeltmesi **gercek sorgu prevalansini** (pi_q) kullanir. Bu bir "
          "**oracle** duzeltmesidir: dagitimda sorgu etiketleri bilinmedigi icin bu sayilar "
          "'AGVE iyi kalibre' iddiasini desteklemez.\n\n"
          "Yazilabilecek: *oracle prior adjustment, gozlenen miskalibrasyonun buyuk kisminin "
          "yapay 50:50 destek orneklemesi ile dogal sorgu prevalansi arasindaki farktan "
          "kaynaklandigini gosterir.* Yazilamayacak: *AGVE duzeltmeden sonra iyi kalibredir.*\n\n",
          md(prim.round(4).set_index("n").drop(columns="model")) if len(prim) else "",
          "\n\n*Ham ECE makalede mutlaka birlikte gosterilmeli.*\n"]
else:
    L += ["\n## C. Kalibrasyon — atlandi\n"]

# ---------------------------------------------------------------- D. optimizasyon transferi
log("[a1] D — parametre optimizasyonu kimyasal alana transfer ediyor mu")
frames = []
for d in DS:
    f = os.path.join(SRC, "learning_curve", f"metrics_{d}{SUF}.csv")
    if os.path.exists(f):
        frames.append(pd.read_csv(f))
if frames:
    M = pd.concat(frames, ignore_index=True)
    U = HYP["ultra_small"]
    P = task_level(M[M.n.isin(U)])
    rows = []
    for x, y, lbl in [("AGVE-Desc", "AGVEdef-Desc", "PARAMETRE (ayni gorunum: desc)"),
                      ("AGVE-MV", "AGVE-Desc", "COK-GORUNUM (ayni parametre)"),
                      ("AGVE-MV", "AGVEdef-Desc", "ikisi birlikte")]:
        r = paired(P, x, y)
        if r:
            r["katki"] = lbl
            for d in DS:
                if d in P.index.get_level_values(0):
                    r[d] = float((P.loc[d, x] - P.loc[d, y]).mean())
            rows.append(r)
    if rows:
        T = pd.DataFrame(rows)
        T.round(6).to_csv(os.path.join(RD, "optimization_transfer.csv"), index=False)
        L += ["\n## D. Optimizasyon kazanci kimyasal alana transfer ediyor mu?\n",
              md(T.round(5).set_index("katki")[["delta", "tasks", "win", "p", "dz"] + DS]),
              "\n\nDondurulmus konfigurasyon 29 kimyasal **olmayan** veri setinde secildi "
              "(+0.0071, p = 0.0048, LODO 29/29). Yukaridaki PARAMETRE satiri ayni "
              "karsilastirmanin kimyasal veri uzerindeki karsiligidir. Kazanc burada "
              "anlamli degilse makalede *'optimize edilmis varsayilanlar performansi "
              "artirdi'* **yazilamaz**; yazilabilecek olan, alan-disi secim protokolunun "
              "kendisi ve kazancin tasinmadigi gozlemidir.\n"]
else:
    L += ["\n## D. Optimizasyon transferi — atlandi\n"]

open(os.path.join(RD, "AUDIT_FIXES.md"), "w").write("\n".join(L) + "\n")
log(f"[a1] Kaydedildi: {RD}")
print("\n".join(L)[:4000])
