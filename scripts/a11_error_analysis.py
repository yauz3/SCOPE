"""
a11 — SORGU DUZEYI HATA ANALIZI.  Cikti: results_additional/error_analysis/

"Hatalarini nerede yapiyorlar?" sorusunun cevabi. MODEL KOSMAZ: a10'un kaydettigi sorgu
duzeyi tahminleri okur (ens_predictions_<veriseti>.csv.gz) ve her sey post-hoc hesaplanir.
Dolayisiyla dakikalar surer ve istenildigi kadar tekrar edilebilir.

Uyeler bilgi-eslesiktir (hepsi desc+ECFP+MACCS gorur): AGVE-MV, RF-MV, ET-MV, LR-MV.

BOLUMLER
  1. Hata profili — benzerlik ve iskele. Her uyenin hata orani, Tanimoto yenilik bantlarinda
     ve yeni/gorulmus iskelelerde. "Bilinmeyen molekullerde kim bozuluyor?"
  2. Hata turu ayrismasi. Yanlis pozitif / yanlis negatif dengesi, sinif basina hata orani,
     ortalama guven (|p-0.5|) dogru ve yanlis tahminlerde. Bir model yanlislarinda ne kadar
     emin? (= yorumlanabilirligin ve kalibrasyonun pratik degeri)
  3. Hata kumesi ortusmesi. Jaccard(hata_i, hata_j) ve munhasir hatalar. Kim kimin hatasini
     kurtariyor?
  4. TAMAMLAYICILIK HARITASI — bu betigin can alici bolumu. AGVE'nin dogru, butun klasiklerin
     yanlis oldugu sorgular (A-kurtarma) ile tersi (A-kayip) AYRI AYRI karakterize edilir:
     ortalama benzerlik, yeni iskele orani, sinif dagilimi, molekul basina destek yakinligi.
     Eger A-kurtarma kumesi sistematik olarak DAHA DUSUK benzerlikliyse, "farkli tumevarim
     onyargisi dagilim-disi sorgulari kurtariyor" iddiasi mekanistik destek kazanir.
  5. En zor molekuller. Molekul basina hata sikligi; yalnizca bir model ailesinin dogru
     bildigi molekuller. Makaleye ornek molekul tablosu cikar.
  6. Kalibrasyon katmanli. Bant basina ECE ve ortalama tahmin — dusuk benzerlikte modeller
     asiri mi guveniyor?
  7. Tekrarlar arasi karar kararliligi. Ayni molekul icin tekrarlar arasinda isaret
     degistirme orani (destek kumesi degisirken) = tahmin kirilganligi.

Istatistik: cikarim birimi GOREV. Oran farklari gorev duzeyinde ortalanir, sonra eslesik
Wilcoxon + Holm uygulanir.

Kullanim:
  python scripts/a11_error_analysis.py --dataset tox21
  python scripts/a11_error_analysis.py --dataset sider --source results_additional
"""
import argparse, os, sys, itertools
import numpy as np, pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from scipy.stats import wilcoxon
from common import (CFG, RESULTS, outdir, log, write_run_config, md, holm, cohen_dz,
                    NOVELTY_BANDS, ece, atomic_write_csv, read_predictions)

ap = argparse.ArgumentParser()
ap.add_argument("--dataset", required=True, choices=list(CFG["datasets"]))
ap.add_argument("--source", default=None,
                help="a10 ciktilarinin bulundugu kok (varsayilan: AGVE_RESULTS)")
ap.add_argument("--band-min", type=int, default=30)
ap.add_argument("--top-molecules", type=int, default=40)
a = ap.parse_args()

SRC = a.source or RESULTS
PRED = os.path.join(SRC, "ensemble_diversity", f"ens_predictions_{a.dataset}.csv.gz")
if not os.path.exists(PRED):
    raise SystemExit(f"[a11] {PRED} yok. Once a10'u kosun "
                     f"(--no-predictions BAYRAGI OLMADAN).")
RD = outdir("error_analysis")

MEMBERS = {"A": "AGVE-MV", "R": "RF-MV", "E": "ET-MV", "L": "LR-MV"}
KEYS = ("A", "R", "E", "L")
CLS = ("R", "E", "L")
BANDS = [(lo, hi, f"{lo:.1f}_{min(hi,1.0):.1f}") for lo, hi in NOVELTY_BANDS]

log(f"[a11] okunuyor: {PRED}")
D = read_predictions(PRED)
need = {"task", "n", "rep", "qidx", "y", "smax", "novel_scaffold"} | {f"p_{k}" for k in KEYS}
miss = need - set(D.columns)
if miss:
    raise SystemExit(f"[a11] tahmin dosyasinda eksik kolonlar: {sorted(miss)}")
log(f"[a11] {len(D):,} sorgu satiri · {D.task.nunique()} gorev · "
    f"n = {sorted(int(x) for x in D.n.unique())} · {D.rep.nunique()} tekrar")

# SMILES (varsa) — makaleye ornek molekul tablosu icin
SMI = None
try:
    from common import DATA
    Z = np.load(os.path.join(DATA, "features", f"{a.dataset}.npz"), allow_pickle=False)
    if "smiles" in Z.files:
        SMI = pd.Series(Z["smiles"].astype(str))
except Exception as e:
    log(f"[a11] SMILES okunamadi ({type(e).__name__}); molekul tablosu qidx ile verilecek")

for k in KEYS:
    D[f"w_{k}"] = ((D[f"p_{k}"] > 0.5).astype(int) != D.y).astype(np.int8)   # 1 = yanlis
D["band"] = pd.cut(D.smax, bins=[b[0] for b in BANDS] + [1.0001], right=False,
                   labels=[b[2] for b in BANDS])
D["cls_all_wrong"] = (D[[f"w_{k}" for k in CLS]].sum(1) == len(CLS)).astype(np.int8)
D["cls_all_right"] = (D[[f"w_{k}" for k in CLS]].sum(1) == 0).astype(np.int8)
D["A_rescue"] = ((D.w_A == 0) & (D.cls_all_wrong == 1)).astype(np.int8)
D["A_miss"] = ((D.w_A == 1) & (D.cls_all_right == 1)).astype(np.int8)

write_run_config(RD, f"a11_{a.dataset}", dict(dataset=a.dataset, source=SRC, rows=int(len(D)),
                                              tasks=int(D.task.nunique()),
                                              sizes=sorted(int(x) for x in D.n.unique()),
                                              reps=int(D.rep.nunique()),
                                              band_min=a.band_min, members=MEMBERS))


def task_test(piv, x, z, grup, extra=None):
    """Gorev duzeyi eslesik test (cikarim birimi = gorev)."""
    if x not in piv.columns or z not in piv.columns:
        return None
    d = (piv[x] - piv[z]).dropna()
    if len(d) < 2 or np.allclose(d, 0):
        return None
    r = dict(grup=grup, a=x, b=z, delta=float(d.mean()), tasks=int(len(d)),
             win=int((d > 0).sum()), loss=int((d < 0).sum()),
             p=float(wilcoxon(d).pvalue), dz=float(cohen_dz(d)))
    if extra:
        r.update(extra)
    return r


# ---------------------------------------------------------------- 1. hata profili
rows = []
for (band, g) in D.groupby("band", observed=True):
    if len(g) < a.band_min:
        continue
    rows.append(dict(katman=f"sim_{band}", n_query=len(g), pos_rate=float(g.y.mean()),
                     mean_smax=float(g.smax.mean()),
                     **{MEMBERS[k]: float(g[f"w_{k}"].mean()) for k in KEYS},
                     A_rescue=float(g.A_rescue.mean()), A_miss=float(g.A_miss.mean())))
for lab, m in [("iskele_YENI", D.novel_scaffold == 1), ("iskele_gorulmus", D.novel_scaffold == 0)]:
    g = D[m]
    if len(g) < a.band_min:
        continue
    rows.append(dict(katman=lab, n_query=len(g), pos_rate=float(g.y.mean()),
                     mean_smax=float(g.smax.mean()),
                     **{MEMBERS[k]: float(g[f"w_{k}"].mean()) for k in KEYS},
                     A_rescue=float(g.A_rescue.mean()), A_miss=float(g.A_miss.mean())))
PROF = pd.DataFrame(rows).set_index("katman").round(4)
atomic_write_csv(PROF.reset_index(), os.path.join(RD, f"err_profile_{a.dataset}.csv"))

# gorev duzeyi test: her bantta AGVE hata orani klasiklerden farkli mi
PT = []
for band, g in D.groupby("band", observed=True):
    if len(g) < a.band_min:
        continue
    piv = g.groupby("task")[[f"w_{k}" for k in KEYS]].mean()
    piv.columns = [MEMBERS[k] for k in KEYS]
    for c in CLS:
        r = task_test(piv, MEMBERS["A"], MEMBERS[c], f"1: hata orani — sim_{band}",
                      extra=dict(katman=f"sim_{band}"))
        if r:
            PT.append(r)
PT = pd.DataFrame(PT)
if len(PT):
    PT["p_holm"] = holm(PT.p)
    atomic_write_csv(PT.round(6), os.path.join(RD, f"err_profile_tests_{a.dataset}.csv"))

# ---------------------------------------------------------------- 2. hata turu ayrismasi
rows = []
for k in KEYS:
    w = D[f"w_{k}"].astype(bool)
    conf = (D[f"p_{k}"] - 0.5).abs()
    pos, neg = D.y == 1, D.y == 0
    rows.append(dict(uye=MEMBERS[k],
                     hata_orani=float(w.mean()),
                     yanlis_negatif=float(w[pos].mean()),       # pozitifi kaciran
                     yanlis_pozitif=float(w[neg].mean()),
                     FN_pay=float((w & pos).sum() / max(1, w.sum())),
                     guven_dogru=float(conf[~w].mean()),
                     guven_yanlis=float(conf[w].mean()),
                     emin_yanlis=float((conf[w] > 0.3).mean()),  # yanlis ve cok emin
                     ort_tahmin=float(D[f"p_{k}"].mean())))
TYPE = pd.DataFrame(rows).set_index("uye").round(4)
atomic_write_csv(TYPE.reset_index(), os.path.join(RD, f"err_type_{a.dataset}.csv"))

# ---------------------------------------------------------------- 3. hata kumesi ortusmesi
rows = []
for x, z in itertools.combinations(KEYS, 2):
    wx, wz = D[f"w_{x}"].astype(bool), D[f"w_{z}"].astype(bool)
    inter, union = float((wx & wz).sum()), float((wx | wz).sum())
    rows.append(dict(cift=f"{MEMBERS[x]}|{MEMBERS[z]}",
                     tur=("AGVE-klasik" if "A" in (x, z) else "klasik-klasik"),
                     jaccard=(inter / union if union else np.nan),
                     cift_hata=float((wx & wz).mean()),
                     yalniz_a=float((wx & ~wz).mean()), yalniz_b=float((~wx & wz).mean()),
                     uyusmazlik=float((wx ^ wz).mean())))
OVL = pd.DataFrame(rows).set_index(["tur", "cift"]).round(4)
atomic_write_csv(OVL.reset_index(), os.path.join(RD, f"err_overlap_{a.dataset}.csv"))
# gorev duzeyi: AGVE-klasik Jaccard'i klasik-klasiktan dusuk mu
jt = []
for x, z in itertools.combinations(KEYS, 2):
    g = D.groupby("task").apply(
        lambda d: float((d[f"w_{x}"].astype(bool) & d[f"w_{z}"].astype(bool)).sum()
                        / max(1, (d[f"w_{x}"].astype(bool) | d[f"w_{z}"].astype(bool)).sum())),
        include_groups=False)
    jt.append(g.rename(f"{x}{z}"))
JT = pd.concat(jt, axis=1)
agve_cols = [c for c in JT.columns if "A" in c]
cls_cols = [c for c in JT.columns if "A" not in c]
d = (JT[cls_cols].mean(1) - JT[agve_cols].mean(1)).dropna()
JTEST = (dict(delta=float(d.mean()), tasks=int(len(d)), win=int((d > 0).sum()),
              p=float(wilcoxon(d).pvalue), dz=float(cohen_dz(d))) if len(d) >= 2 else None)

# ---------------------------------------------------------------- 4. tamamlayicilik haritasi
def describe(mask, lab):
    g = D[mask]
    if not len(g):
        return dict(kume=lab, n=0)
    return dict(kume=lab, n=int(len(g)), pay=float(len(g) / len(D)),
                mean_smax=float(g.smax.mean()), median_smax=float(g.smax.median()),
                dusuk_benzerlik_pay=float((g.smax < 0.4).mean()),
                yeni_iskele_pay=float(g.novel_scaffold.mean()),
                pozitif_pay=float(g.y.mean()),
                ort_n=float(g.n.mean()))
MAP = pd.DataFrame([
    describe(D.A_rescue == 1, "A-kurtarma (AGVE dogru, butun klasikler yanlis)"),
    describe(D.A_miss == 1, "A-kayip (AGVE yanlis, butun klasikler dogru)"),
    describe((D.w_A == 1) & (D.cls_all_wrong == 1), "hepsi yanlis"),
    describe((D.w_A == 0) & (D.cls_all_right == 1), "hepsi dogru"),
    describe(pd.Series(True, index=D.index), "TUM sorgular"),
]).set_index("kume").round(4)
atomic_write_csv(MAP.reset_index(), os.path.join(RD, f"complementarity_map_{a.dataset}.csv"))
# A-kurtarma kumesi TUM sorgulara gore daha mi dusuk benzerlikli (gorev duzeyi)?
piv = pd.DataFrame({
    "kurtarma_smax": D[D.A_rescue == 1].groupby("task").smax.mean(),
    "tum_smax": D.groupby("task").smax.mean(),
    "kayip_smax": D[D.A_miss == 1].groupby("task").smax.mean(),
})
MTEST = pd.DataFrame([r for r in [
    task_test(piv, "kurtarma_smax", "tum_smax", "4: A-kurtarma benzerligi vs genel"),
    task_test(piv, "kurtarma_smax", "kayip_smax", "4: A-kurtarma vs A-kayip benzerligi"),
] if r])
if len(MTEST):
    MTEST["p_holm"] = holm(MTEST.p)
    atomic_write_csv(MTEST.round(6), os.path.join(RD, f"complementarity_tests_{a.dataset}.csv"))
# kurtarma orani bantlara gore
RB = (D.groupby("band", observed=True)[["A_rescue", "A_miss"]].mean().round(4)
      .join(D.groupby("band", observed=True).size().rename("n_query")))

# ---------------------------------------------------------------- 5. en zor molekuller
MOL = D.groupby("qidx").agg(
    gorulme=("y", "size"), y=("y", "first"), mean_smax=("smax", "mean"),
    yeni_iskele=("novel_scaffold", "mean"),
    **{MEMBERS[k]: (f"w_{k}", "mean") for k in KEYS})
MOL["ort_hata"] = MOL[[MEMBERS[k] for k in KEYS]].mean(1)
MOL["AGVE_avantaji"] = MOL[[MEMBERS[c] for c in CLS]].mean(1) - MOL[MEMBERS["A"]]
MOL = MOL[MOL.gorulme >= 3]
if SMI is not None:
    MOL.insert(0, "smiles", SMI.reindex(MOL.index).values)
atomic_write_csv(MOL.reset_index().round(4), os.path.join(RD, f"molecule_errors_{a.dataset}.csv"))
SHOW = ([] if SMI is None else ["smiles"]) + ["gorulme", "y", "mean_smax", "yeni_iskele"] \
    + [MEMBERS[k] for k in KEYS] + ["ort_hata", "AGVE_avantaji"]
HARD = MOL.sort_values("ort_hata", ascending=False).head(a.top_molecules)[SHOW].round(3)
AGVE_ONLY = MOL.sort_values("AGVE_avantaji", ascending=False).head(15)[SHOW].round(3)
CLS_ONLY = MOL.sort_values("AGVE_avantaji").head(15)[SHOW].round(3)

# ---------------------------------------------------------------- 6. katmanli kalibrasyon
rows = []
for band, g in D.groupby("band", observed=True):
    if len(g) < a.band_min or not (0 < g.y.sum() < len(g)):
        continue
    r = dict(katman=f"sim_{band}", n_query=len(g), pos_rate=float(g.y.mean()))
    for k in KEYS:
        r[f"ece__{MEMBERS[k]}"] = float(ece(g.y.values, g[f"p_{k}"].values))
        r[f"ort_p__{MEMBERS[k]}"] = float(g[f"p_{k}"].mean())
    rows.append(r)
CAL = pd.DataFrame(rows).set_index("katman").round(4)
atomic_write_csv(CAL.reset_index(), os.path.join(RD, f"calibration_strata_{a.dataset}.csv"))

# ---------------------------------------------------------------- 7. karar kararliligi
rows = []
for k in KEYS:
    s = D.groupby(["task", "n", "qidx"])[f"p_{k}"].apply(lambda x: float((x > 0.5).mean()))
    rows.append(dict(uye=MEMBERS[k],
                     isaret_degisim=float((2 * np.minimum(s, 1 - s)).mean()),
                     p_std=float(D.groupby(["task", "n", "qidx"])[f"p_{k}"].std().mean())))
STAB = pd.DataFrame(rows).set_index("uye").round(4)
atomic_write_csv(STAB.reset_index(), os.path.join(RD, f"decision_stability_{a.dataset}.csv"))

# ---------------------------------------------------------------- rapor
L = [f"# Sorgu duzeyi hata analizi — {a.dataset}\n",
     f"{len(D):,} sorgu tahmini · {D.task.nunique()} gorev · "
     f"n = {sorted(int(x) for x in D.n.unique())} · "
     f"{D.rep.nunique()} tekrar. Kaynak: `{os.path.relpath(PRED, SRC)}`. Model kosulmadi.\n",
     "\n## 1. Hata profili — benzerlik ve iskele (dusuk = iyi)\n", md(PROF),
     "\n\n### Gorev duzeyi testler (AGVE-MV − klasik hata orani; negatif = AGVE daha az hata)\n",
     md(PT.round(5).set_index(["katman", "a", "b"])[["delta", "tasks", "win", "loss", "p",
                                                     "p_holm", "dz"]]) if len(PT) else "_(yok)_",
     "\n\n## 2. Hata turu ayrismasi\n", md(TYPE),
     "\n\n`emin_yanlis` = yanlis VE |p−0.5| > 0.3 olan sorgularin orani. Yuksekse model "
     "yanlisinda emin; kucuk veriyle en tehlikeli davranis budur.\n",
     "\n## 3. Hata kumesi ortusmesi\n", md(OVL),
     (f"\n\nGorev duzeyi: ort(klasik-klasik Jaccard) − ort(AGVE-klasik Jaccard) = "
      f"**{JTEST['delta']:+.4f}** · {JTEST['win']}/{JTEST['tasks']} gorev · "
      f"p = {JTEST['p']:.4g} · d_z = {JTEST['dz']:.2f}\n" if JTEST else "\n"),
     "\n## 4. Tamamlayicilik haritasi\n", md(MAP),
     "\n\n### Kurtarma/kayip orani benzerlik bantlarina gore\n", md(RB),
     "\n\n### Gorev duzeyi testler\n",
     md(MTEST.round(5).set_index(["grup", "a", "b"])[["delta", "tasks", "win", "loss", "p",
                                                      "p_holm", "dz"]]) if len(MTEST) else "_(yok)_",
     "\n\n## 5. En zor molekuller\n",
     f"Molekul basina hata sikligi (en az 3 epizotta gorulen {len(MOL):,} molekul).\n\n",
     "### En zor " + str(a.top_molecules) + "\n", md(HARD),
     "\n\n### Yalnizca AGVE'nin bildigi molekuller (AGVE_avantaji en yuksek)\n", md(AGVE_ONLY),
     "\n\n### Yalnizca klasiklerin bildigi molekuller\n", md(CLS_ONLY),
     "\n\n## 6. Katmanli kalibrasyon (ECE)\n", md(CAL),
     "\n\n## 7. Karar kararliligi (destek kumesi degisirken)\n", md(STAB),
     "\n\n`isaret_degisim` = 0 ise model ayni molekule her tekrarda ayni etiketi verir; "
     "1'e yaklastikca karar destek secimine bagimli hale gelir.\n",
     "\n## NASIL OKUNMALI\n",
     "- **Bolum 1 + 4 birlikte**, makalenin 'bilinmeyen molekul' iddiasini belirler. AGVE'nin "
     "hata orani dusuk benzerlik bantlarinda klasiklerden anlamli olcude dusukse VE A-kurtarma "
     "kumesi genel sorgu havuzundan dusuk benzerlikliyse (Bolum 4 testi), iddia sudur: "
     "*tamamlayicilik dagilim-disi sorgularda yogunlasiyor.* Bu, a10'un topluluk kazanci ile "
     "ayni yonu gostermek zorundadir; gostermiyorsa iki sonuc birbirini yalanlar ve ikisi de "
     "raporlanmalidir.\n"
     "- **Bolum 2**, standalone performans esit oldugunda bile anlamli bir fark uretebilir: "
     "ayni AUC'ye sahip iki model hatalarini farkli SINIFTA yapabilir. Yanlis negatif agirlikli "
     "bir model, toksisite taramasinda yanlis pozitif agirlikli bir modelden kotudur; bu, "
     "AUC'nin gizledigi uygulamali bir ayrimdir.\n"
     "- **Bolum 3**, a10 Bolum 2'nin bagimsiz dogrulamasidir (farkli metrik: korelasyon yerine "
     "kume ortusmesi). Ikisi ayni yone isaret etmiyorsa coesitlilik iddiasi zayiftir.\n"
     "- **Bolum 5**, makaleye somut ornek verir: AGVE'nin kurtardigi molekullerin yapisal olarak "
     "ne oldugu, 08_interpretability ciktisindaki ayrismayla birlikte sunulabilir — tam toplanabilir "
     "ayrisma zaten bu molekuller icin 'neden' sorusunu cevaplayabiliyor.\n"
     "- **Bolum 7**, kucuk-veri rejiminin asil riskidir: yuksek isaret degisimi, iyi ortalama "
     "AUC'ye ragmen tek bir epizotta modele guvenilemeyecegi anlamina gelir. Aileler arasinda "
     "fark varsa bu, yorumlanabilirlik iddiasini dogrudan etkiler.\n"]
open(os.path.join(RD, f"ERROR_ANALYSIS_{a.dataset}.md"), "w").write("\n".join(L) + "\n")
print("\n".join(L)[:4000])
log(f"[a11] Kaydedildi: {RD}")
