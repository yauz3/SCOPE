"""
11_figures.py — tum ana figurler (results/figures/). Her figur yalnizca mevcut sonuclardan uretilir;
eksik sonuc varsa o figur atlanir ve nedeni bildirilir.

  fig1_learning_curve.png       E1: AUC vs n (ust) ve delta AUC (alt), veri seti basina panel
  fig2_optimization.png         E10: yoerunge + duyarlilik + orman grafigi + kazanc vs n
  fig3_novelty_heatmap.png      E5/E6: n x Tanimoto bandi isi haritasi + iskele yeniligi
  fig4_complementarity.png      E8/E9: hata korelasyon matrisi + istifleme karsilastirmasi
  fig5_calibration.png          E15: guvenilirlik egrileri (ham vs duzeltilmis) + ECE vs n
  fig6_interpretability.png     E13: kesinlik, sadakat, kararlilik + yeni ligand katki dokumu
  fig7_published_protocols.png  E3/E4: yayimlanmis sonuclarla karsilastirma
  fig8_feature_space.png        E10: temsil geometrisi (uzaklik dagilimi, kontrast, korelasyon)
  python scripts/11_figures.py [--datasets tox21,sider]
"""
import argparse, os, sys, json
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import (HYP, ROOT, RESULTS, outdir, log, CLASSICAL, SMALLDATA, NOVELTY_BANDS, CFG)

ap = argparse.ArgumentParser(); ap.add_argument("--datasets", default="tox21,sider")
ap.add_argument("--ref", default=HYP["primary_model"])
ap.add_argument("--tasks", default="test", choices=["test", "all"],
                help="all: 39 gorevlik kosuyu (metrics_*_alltasks.csv) okur. Cikti zaten "
                     "AGVE_RESULTS ile ayrildigi icin cikti adlari degismez.")
a = ap.parse_args()
SUF = "" if a.tasks == "test" else "_alltasks"
FD = outdir("figures")
DS = a.datasets.split(",")
REF = a.ref
SHOW = [REF] + [m for m in CLASSICAL + SMALLDATA]
plt.rcParams.update({"figure.dpi": 140, "font.size": 9, "axes.grid": True, "grid.alpha": .3})


def have(p):
    return os.path.exists(p)


def skip(fig, why):
    log(f"  {fig} atlandi: {why}")


# ---------------------------------------------------------------- Fig 1
lc = {d: os.path.join(RESULTS, "learning_curve", f"metrics_{d}{SUF}.csv") for d in DS}
lc = {d: p for d, p in lc.items() if have(p)}
if lc:
    fig, axs = plt.subplots(2, len(lc), figsize=(6.2 * len(lc), 7.4), squeeze=False)
    for c, (d, p) in enumerate(lc.items()):
        D = pd.read_csv(p); G = D.groupby(["model", "n"]).auc.mean().unstack(0)
        ax = axs[0, c]
        for m in [x for x in SHOW if x in G]:
            s = D[D.model == m].groupby("n").auc
            mu, se = s.mean(), s.std() / np.sqrt(s.count())
            ax.errorbar(mu.index, mu.values, yerr=1.96 * se.values, marker="o", capsize=2, ms=3,
                        lw=2.6 if m == REF else 1.1, label=m)
        ax.axhline(.5, color="0.6", lw=.8); ax.set_xscale("log")
        ax.set_xticks(sorted(D.n.unique())); ax.set_xticklabels(sorted(D.n.unique()))
        ax.set_title(f"{d} — ogrenme egrisi (ort. ± %95 GA)"); ax.set_ylabel("ROC-AUC")
        if c == 0:
            ax.legend(fontsize=6.5, ncol=2)
        ax2 = axs[1, c]
        for m in [x for x in SHOW if x in G and x != REF]:
            ax2.plot(G.index, G[REF] - G[m], marker="o", ms=3, label=m)
        ax2.axhline(0, color="k", lw=.9); ax2.set_xscale("log")
        ax2.set_xticks(sorted(D.n.unique())); ax2.set_xticklabels(sorted(D.n.unique()))
        ax2.set_xlabel("toplam etiketli molekul (n)"); ax2.set_ylabel(f"ΔAUC ({REF} − rakip)")
        ax2.axvspan(min(HYP["ultra_small"]), max(HYP["ultra_small"]), color="gold", alpha=.12)
        if c == 0:
            ax2.legend(fontsize=6.5, ncol=2)
    fig.tight_layout(); fig.savefig(os.path.join(FD, "fig1_learning_curve.png")); plt.close(fig)
    log("  fig1 tamam")
else:
    skip("fig1", "02_learning_curve.py calistirilmadi")

# ---------------------------------------------------------------- Fig 2
OD = os.path.join(RESULTS, "optimization")
if have(os.path.join(OD, "trajectory.csv")):
    T = pd.read_csv(os.path.join(OD, "trajectory.csv"))
    S = pd.read_csv(os.path.join(OD, "sensitivity.csv"))
    FO = pd.read_csv(os.path.join(OD, "forest_per_dataset.csv")).sort_values("delta")
    GV = pd.read_csv(os.path.join(OD, "gain_vs_n.csv"), index_col=0)
    fig = plt.figure(figsize=(14, 8))
    ax = fig.add_subplot(2, 2, 1)
    ax.bar(range(len(T)), T.delta, color=["0.6"] * (len(T) - 2) + ["tab:red", "tab:green"])
    ax.set_xticks(range(len(T))); ax.set_xticklabels(T.stage, rotation=20, ha="right", fontsize=6.5)
    ax.set_ylabel("Δ ROC-AUC (DEFAULT'a gore)"); ax.set_title("Parametre arama yoerungesi")
    ax = fig.add_subplot(2, 2, 2)
    s = S.head(14)[::-1]
    ax.barh(s.param, s.sensitivity, color=["tab:red" if x else "0.6" for x in s.significant])
    ax.set_xlabel("|en buyuk Δ AUC|"); ax.set_title("Parametre duyarliligi (kirmizi = anlamli)")
    ax.tick_params(axis="y", labelsize=6.5)
    ax = fig.add_subplot(2, 2, 3)
    ax.barh(range(len(FO)), FO.delta, color=["tab:green" if x > 0 else "tab:red" for x in FO.delta])
    ax.set_yticks(range(len(FO))); ax.set_yticklabels(FO.dataset, fontsize=5.5)
    ax.axvline(0, color="k", lw=.9); ax.set_xlabel("Δ AUC (dondurulmus − varsayilan)")
    ax.set_title("29 gelistirme veri seti (LODO)")
    ax = fig.add_subplot(2, 2, 4)
    for col in GV.columns:
        ax.plot(GV.index, GV[col], marker="o", label=col)
    ax.axhline(0, color="k", lw=.9); ax.set_xlabel("destek boyutu n"); ax.set_ylabel("Δ metrik")
    ax.set_title("Kazancin n'e gore degisimi"); ax.legend(fontsize=7)
    fig.tight_layout(); fig.savefig(os.path.join(FD, "fig2_optimization.png")); plt.close(fig)
    log("  fig2 tamam")
else:
    skip("fig2", "10_optimization_report.py calistirilmadi")

# ---------------------------------------------------------------- Fig 3
ND = os.path.join(RESULTS, "novelty")
if have(os.path.join(ND, "heatmap_delta.csv")):
    H = pd.read_csv(os.path.join(ND, "heatmap_delta.csv"), index_col=0)
    bands = [c for c in H.columns if c.startswith("auc_sim_")]
    scaf = [c for c in H.columns if c in ("auc_novel_scaffold", "auc_seen_scaffold")]
    G = pd.read_csv(os.path.join(ND, "band_auc_by_n.csv"))
    fig, axs = plt.subplots(1, 3, figsize=(15, 4.4),
                            gridspec_kw=dict(width_ratios=[1.25, 1, 1]))
    M = H[bands].values.T
    v = np.nanmax(np.abs(M)) or 1e-3
    im = axs[0].imshow(M, cmap="RdBu_r", vmin=-v, vmax=v, aspect="auto")
    axs[0].set_xticks(range(len(H))); axs[0].set_xticklabels(H.index)
    axs[0].set_yticks(range(len(bands)))
    axs[0].set_yticklabels([b.replace("auc_sim_", "").replace("_", "–") for b in bands])
    axs[0].set_xlabel("n"); axs[0].set_ylabel("destek setine max Tanimoto")
    axs[0].set_title(f"ΔAUC ({REF} − en iyi klasik)"); axs[0].grid(False)
    for i in range(M.shape[0]):
        for j in range(M.shape[1]):
            if np.isfinite(M[i, j]):
                axs[0].text(j, i, f"{M[i,j]:+.3f}", ha="center", va="center", fontsize=6)
    fig.colorbar(im, ax=axs[0], shrink=.85)
    sub = G[G.model.isin(SHOW)]
    for m, g in sub.groupby("model"):
        axs[1].plot(range(len(bands)), g[bands].mean().values, marker="o",
                    lw=2.4 if m == REF else 1.0, label=m)
    axs[1].set_xticks(range(len(bands)))
    axs[1].set_xticklabels([b.replace("auc_sim_", "").replace("_", "–") for b in bands], fontsize=7)
    axs[1].axhline(.5, color="0.6", lw=.8); axs[1].set_ylabel("ROC-AUC")
    axs[1].set_title("Kimyasal yenilik arttikca"); axs[1].legend(fontsize=6.5)
    if scaf:
        w = sub.groupby("model")[scaf].mean()
        x = np.arange(len(w))
        axs[2].bar(x - .2, w[scaf[0]], .4, label="yeni iskele")
        if len(scaf) > 1:
            axs[2].bar(x + .2, w[scaf[1]], .4, label="gorulmus iskele")
        axs[2].set_xticks(x); axs[2].set_xticklabels(w.index, rotation=35, ha="right", fontsize=6.5)
        axs[2].axhline(.5, color="0.6", lw=.8); axs[2].set_ylabel("ROC-AUC")
        axs[2].set_title("Bemis–Murcko iskele yeniligi"); axs[2].legend(fontsize=7)
    fig.tight_layout(); fig.savefig(os.path.join(FD, "fig3_novelty_heatmap.png")); plt.close(fig)
    log("  fig3 tamam")
else:
    skip("fig3", "06_novelty.py calistirilmadi")

# ---------------------------------------------------------------- Fig 4
SD = os.path.join(RESULTS, "stacking")
sfiles = [d for d in DS if have(os.path.join(SD, f"stacking_{d}.csv"))]
if sfiles:
    fig, axs = plt.subplots(1, 2 + len(sfiles), figsize=(5.2 * (2 + len(sfiles)) - 2, 4.4))
    V = pd.concat([pd.read_csv(os.path.join(SD, f"diversity_{d}.csv")) for d in sfiles])
    piv = V.pivot_table(index="a", columns="b", values="err_corr")
    mods = sorted(set(piv.index) | set(piv.columns))
    M = np.full((len(mods), len(mods)), np.nan)
    for i, x in enumerate(mods):
        for j, y in enumerate(mods):
            if x in piv.index and y in piv.columns and np.isfinite(piv.loc[x, y]):
                M[i, j] = M[j, i] = piv.loc[x, y]
    im = axs[0].imshow(M, cmap="viridis", vmin=0, vmax=1)
    axs[0].set_xticks(range(len(mods))); axs[0].set_xticklabels(mods, rotation=40, ha="right", fontsize=6.5)
    axs[0].set_yticks(range(len(mods))); axs[0].set_yticklabels(mods, fontsize=6.5)
    axs[0].set_title("Hata korelasyonu (dusuk = tamamlayici)"); axs[0].grid(False)
    for i in range(len(mods)):
        for j in range(len(mods)):
            if np.isfinite(M[i, j]):
                axs[0].text(j, i, f"{M[i,j]:.2f}", ha="center", va="center", fontsize=6, color="w")
    fig.colorbar(im, ax=axs[0], shrink=.8)
    DF = V.pivot_table(index="a", columns="b", values="double_fault")
    axs[1].axis("off")
    axs[1].table(cellText=DF.round(3).fillna("").values, rowLabels=DF.index, colLabels=DF.columns,
                 loc="center", cellLoc="center").set_fontsize(6)
    axs[1].set_title("Cift-hata orani")
    for c, d in enumerate(sfiles):
        S = pd.read_csv(os.path.join(SD, f"stacking_{d}.csv"))
        keep = [m for m in ["Stack-KA", "Stack-K", "SoftVote-KA", "SoftVote-K", REF, "RF-ECFP"]
                if m in set(S.model)]
        ax = axs[2 + c]
        for m in keep:
            g = S[S.model == m].groupby("n").auc
            ax.errorbar(g.mean().index, g.mean().values,
                        yerr=1.96 * (g.std() / np.sqrt(g.count())).values, marker="o", capsize=2,
                        lw=2.4 if m.endswith("KA") else 1.1, label=m)
        ax.set_xlabel("n"); ax.set_ylabel("ROC-AUC"); ax.set_title(f"{d} — istifleme"); ax.legend(fontsize=6.5)
    fig.tight_layout(); fig.savefig(os.path.join(FD, "fig4_complementarity.png")); plt.close(fig)
    log("  fig4 tamam")
else:
    skip("fig4", "04_stacking.py calistirilmadi")

# ---------------------------------------------------------------- Fig 5
CD = os.path.join(RESULTS, "calibration")
if have(os.path.join(CD, "reliability_curves.csv")):
    R = pd.read_csv(os.path.join(CD, "reliability_curves.csv"))
    S = pd.read_csv(os.path.join(CD, "calibration_summary.csv"))
    fig, axs = plt.subplots(1, 3, figsize=(14, 4.3))
    for ax, kind in zip(axs[:2], ["ham", "duzeltilmis"]):
        for m in [x for x in SHOW if x in set(R.model)]:
            g = R[(R.model == m) & (R["kind"] == kind) & (R["count"] >= 20)]
            if len(g):
                ax.plot(g.p, g.obs, marker="o", ms=3, lw=2.2 if m == REF else 1.0, label=m)
        ax.plot([0, 1], [0, 1], "k--", lw=.8); ax.set_xlabel("tahmin P(aktif)")
        ax.set_ylabel("gozlenen oran"); ax.set_title(f"Guvenilirlik egrisi — {kind}")
    axs[0].legend(fontsize=6.5)
    for kind, ls in [("ham", "--"), ("duzeltilmis", "-")]:
        g = S[(S["kind"] == kind) & (S.model.isin(SHOW))].groupby("n").ece.mean()
        axs[2].plot(g.index, g.values, marker="o", ls=ls, label=f"ECE ({kind})")
    axs[2].set_xlabel("n"); axs[2].set_ylabel("ECE"); axs[2].legend(fontsize=7)
    axs[2].set_title("Oncelik duzeltmesinin etkisi")
    fig.tight_layout(); fig.savefig(os.path.join(FD, "fig5_calibration.png")); plt.close(fig)
    log("  fig5 tamam")
else:
    skip("fig5", "07_calibration.py calistirilmadi")

# ---------------------------------------------------------------- Fig 6
ID = os.path.join(RESULTS, "interpretability")
ifs = [d for d in DS if have(os.path.join(ID, f"faithfulness_{d}.csv"))]
if ifs:
    R = pd.concat([pd.read_csv(os.path.join(ID, f"faithfulness_{d}.csv")) for d in ifs])
    R["ratio"] = R.aopc / R.aopc_rand.replace(0, np.nan)
    fig, axs = plt.subplots(1, 4, figsize=(17, 4))
    axs[0].hist(np.log10(np.clip(R.recon_error, 1e-18, None)), bins=30, color="0.4")
    axs[0].set_xlabel("log10 |p − Σkatkilar|"); axs[0].set_title("Kesin ayristirma")
    axs[1].hist(R.rho.dropna(), bins=25, color="tab:blue")
    axs[1].axvline(R.rho.mean(), color="k"); axs[1].set_xlabel("Spearman ρ"); axs[1].set_title("Silme sadakati")
    axs[2].hist(np.log10(np.clip(R.ratio.dropna(), 1e-3, None)), bins=25, color="tab:green")
    axs[2].axvline(0, color="k"); axs[2].set_xlabel("log10 (AOPC / rastgele)")
    axs[2].set_title("Aciklama > rastgele")
    sf = [os.path.join(ID, f"stability_{d}.csv") for d in ifs if have(os.path.join(ID, f"stability_{d}.csv"))]
    if sf:
        ST = pd.concat([pd.read_csv(x) for x in sf])
        if "mean_rank_corr" in ST and len(ST):
            axs[3].hist(ST.mean_rank_corr.dropna(), bins=20, color="tab:orange")
            axs[3].set_xlabel("siralama korelasyonu"); axs[3].set_title("Aciklama kararliligi")
    fig.tight_layout(); fig.savefig(os.path.join(FD, "fig6_interpretability.png")); plt.close(fig)
    # yeni ligand katki dokumu
    nc = [os.path.join(ID, f"novel_ligand_cases_{d}.csv") for d in ifs
          if have(os.path.join(ID, f"novel_ligand_cases_{d}.csv"))]
    if nc:
        C = pd.concat([pd.read_csv(x) for x in nc])
        cids = C.cid.unique()[:3]
        if len(cids):
            fig, axs = plt.subplots(1, len(cids), figsize=(5.2 * len(cids), 4), squeeze=False)
            for i, cid in enumerate(cids):
                g = C[C.cid == cid].drop_duplicates("feature").head(8)
                ax = axs[0, i]
                ax.barh(range(len(g)), g.contribution,
                        color=["tab:red" if v > 0 else "tab:blue" for v in g.contribution])
                ax.set_yticks(range(len(g)))
                ax.set_yticklabels([f"{f}={v:.3g}" for f, v in zip(g.feature, g.value)], fontsize=6.5)
                ax.invert_yaxis(); ax.axvline(0, color="k", lw=.8)
                ax.set_title(f"{cid}\nP={g.p.iloc[0]:.2f}, S_max={g.smax.iloc[0]:.2f}", fontsize=8)
                ax.set_xlabel("katki (P(aktif))")
            fig.suptitle("Yeni ligandlar (S_max < 0.3) icin kesin katki dokumu", fontsize=10)
            fig.tight_layout(); fig.savefig(os.path.join(FD, "fig6b_novel_ligand_explanations.png"))
            plt.close(fig)
    log("  fig6 tamam")
else:
    skip("fig6", "08_interpretability.py calistirilmadi")

# ---------------------------------------------------------------- Fig 7
PD = os.path.join(RESULTS, "published_protocols")
pubs = [(p, d) for p in ("fsgcvtr", "metamol") for d in DS if have(os.path.join(PD, f"{p}_{d}.csv"))]
if pubs:
    PUB_FS = (pd.read_csv(os.path.join(ROOT, "data", "published", "fsgcvtr_published.csv"))
              if have(os.path.join(ROOT, "data", "published", "fsgcvtr_published.csv")) else None)
    PUB_MM = pd.read_csv(os.path.join(ROOT, "configs", "metamol_published.csv"))
    fig, axs = plt.subplots(1, len(pubs), figsize=(5.4 * len(pubs), 4.4), squeeze=False)
    for i, (proto, d) in enumerate(pubs):
        R = pd.read_csv(os.path.join(PD, f"{proto}_{d}.csv")); ax = axs[0, i]
        for m in [x for x in SHOW if x in set(R.model)]:
            g = R[R.model == m].groupby("k").auc
            ax.errorbar(g.mean().index, g.mean().values,
                        yerr=1.96 * (g.std() / np.sqrt(g.count())).values, marker="o", capsize=2,
                        lw=2.4 if m == REF else 1.0, label=m)
        if proto == "fsgcvtr" and PUB_FS is not None:
            for pm, g in PUB_FS[PUB_FS.dataset == d].groupby("model"):
                ax.plot(g.groupby("shot").roc_auc.mean().index,
                        g.groupby("shot").roc_auc.mean().values, marker="s", ls=":", label=f"[yayim] {pm}")
        if proto == "metamol":
            sel = PUB_MM[(PUB_MM.dataset == d) & PUB_MM.model.isin(
                ["Meta-Mol", "Pre-PAR", "MAML", "ProtoNet", "RF (single-task)"])]
            for pm, g in sel.groupby("model"):
                ax.plot(g.shot, g.roc_auc / 100, marker="s", ls=":", label=f"[yayim] {pm}")
        ax.axhline(.5, color="0.6", lw=.8); ax.set_xlabel("k (sinif basina destek)")
        ax.set_ylabel("ROC-AUC"); ax.set_title(f"{proto} — {d}"); ax.legend(fontsize=6, ncol=2)
    fig.tight_layout(); fig.savefig(os.path.join(FD, "fig7_published_protocols.png")); plt.close(fig)
    log("  fig7 tamam")
else:
    skip("fig7", "03_published_protocols.py calistirilmadi")

# ---------------------------------------------------------------- Fig 8
FF = os.path.join(RESULTS, "features", "representation_profile.csv")
if have(FF):
    P = pd.read_csv(FF)
    C = pd.read_csv(os.path.join(RESULTS, "features", "representation_distance_correlation.csv"))
    fig, axs = plt.subplots(1, 3, figsize=(14, 4.2))
    for d, g in P.groupby("dataset"):
        axs[0].plot(g.view, g.rel_contrast, marker="o", label=d)
        axs[1].plot(g.view, g.nn_label_agreement, marker="o", label=d)
    axs[0].set_ylabel("goreli kontrast (sd/ort)"); axs[0].set_title("Uzaklik yogunlasmasi")
    axs[1].set_ylabel("en yakin komsu etiket uyumu"); axs[1].set_title("Yerel etiket tutarliligi")
    for ax in axs[:2]:
        ax.tick_params(axis="x", rotation=25); ax.legend(fontsize=7)
    lab = C.view_a + "–" + C.view_b
    axs[2].barh(lab, C.dist_rank_corr, color="0.45")
    axs[2].set_xlabel("uzaklik sirasi korelasyonu"); axs[2].tick_params(axis="y", labelsize=6.5)
    axs[2].set_title("Temsiller arasi ortusme (dusuk = tamamlayici)")
    fig.tight_layout(); fig.savefig(os.path.join(FD, "fig8_feature_space.png")); plt.close(fig)
    log("  fig8 tamam")
else:
    skip("fig8", "09_feature_report.py calistirilmadi")

log(f"[11] Figurler: results/figures/ ({len(os.listdir(FD))} dosya)")
