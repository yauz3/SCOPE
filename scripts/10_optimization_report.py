"""
10_optimization_report.py — E10/E11/E12: parametre gelistirme surecinin raporu ve figur verileri.

Kaynak: search_artifacts/ (parametre aramasindan gelen ozetler; arama bu pakette YENIDEN
calistirilmaz, cunku model DONDURULMUSTUR). Uretilenler:
  trajectory.csv           DEFAULT -> OFAT en iyi -> asama B en iyi -> 1-SE secilen (delta AUC)
  sensitivity.csv          30 parametrenin duyarlilik siralamasi (|en buyuk delta|)
  forest_per_dataset.csv   29 gelistirme veri setinde dondurulmus vs varsayilan delta (orman grafigi)
  gain_vs_n.csv            kazancin destek boyutuna gore degisimi (AUC/PR-AUC/log-loss/ECE)
  OPTIMIZATION_REPORT.md
  python scripts/10_optimization_report.py
"""
import os, sys, json
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import ROOT, outdir, log, md, write_run_config

SA = os.path.join(ROOT, "search_artifacts")
RD = outdir("optimization"); write_run_config(RD, "10", dict(source="search_artifacts"))
need = ["ofat_paired.csv", "selection_table.csv", "lodo_selection.csv",
        "stage_b_frozen_vs_default_by_dataset_n.csv"]
miss = [f for f in need if not os.path.exists(os.path.join(SA, f))]
if miss:
    raise SystemExit(f"search_artifacts/ eksik: {miss}")
O = pd.read_csv(os.path.join(SA, "ofat_paired.csv"))
S = pd.read_csv(os.path.join(SA, "selection_table.csv"))
L = pd.read_csv(os.path.join(SA, "lodo_selection.csv"))
GN = pd.read_csv(os.path.join(SA, "stage_b_frozen_vs_default_by_dataset_n.csv"))
FR = json.load(open(os.path.join(ROOT, "configs", "frozen_config.json")))
sel = FR["selected_config_id"]; info = FR["selection_info"]

sens = (O[O.param != "DEFAULT"].groupby("param").delta.apply(lambda s: float(np.max(np.abs(s))))
        .sort_values(ascending=False).rename("sensitivity").reset_index())
sens["best_delta"] = O[O.param != "DEFAULT"].groupby("param").delta.max().reindex(sens.param).values
sens["levels"] = O[O.param != "DEFAULT"].groupby("param").size().reindex(sens.param).values + 1
sens["significant"] = O[O.param != "DEFAULT"].groupby("param").apply(
    lambda g: bool(((g.lo > 0) & (g.p_wilcoxon < 0.05)).any())).reindex(sens.param).values
sens.round(5).to_csv(os.path.join(RD, "sensitivity.csv"), index=False)

traj = pd.DataFrame([
    dict(stage="0 DEFAULT (v5.3.1)", delta=0.0, note="arama oncesi"),
    dict(stage="1 OFAT en iyi tek parametre", delta=float(O[O.param != "DEFAULT"].delta.max()),
         note=str(O.loc[O[O.param != "DEFAULT"].delta.idxmax(), "param"])),
    dict(stage="2 Asama B en iyi", delta=float(info["best_delta"]), note=str(info["best"])),
    dict(stage="3 1-SE secilen (DONDURULMUS)", delta=float(info["picked_delta"]),
         note=f"{sel}; DEFAULT'tan {info['picked_distance']} parametre farki"),
    dict(stage="4 LODO (disarida birakilan)", delta=float(L.gain_on_held_out.mean()),
         note=f"{int((L.gain_on_held_out>0).sum())}/{len(L)} veri setinde pozitif"),
])
traj.round(5).to_csv(os.path.join(RD, "trajectory.csv"), index=False)
L.rename(columns={"held_out": "dataset", "gain_on_held_out": "delta"}).round(5)\
 .to_csv(os.path.join(RD, "forest_per_dataset.csv"), index=False)
GV = GN.groupby(["metric", "n"]).delta.mean().unstack(0).round(4)
GV.to_csv(os.path.join(RD, "gain_vs_n.csv"))

rep = ["# Parametre gelistirme — yoerunge, duyarlilik ve genelleme\n",
       f"Dondurulmus konfigurasyon: **{sel}**. Secim 29 kimyasal OLMAYAN gelistirme veri setinde "
       f"yapildi; Tox21/SIDER KULLANILMADI.\n",
       "\n## Yoerunge\n", md(traj.set_index("stage").round(5)),
       f"\n\n1-SE araligindaki esdeger konfigurasyon sayisi: **{info['n_equivalent']}**. En yuksek skorlu "
       f"konfigurasyon yerine DEFAULT'a en yakin olan secildi ({info['best_delta']:.5f} yerine "
       f"{info['picked_delta']:.5f}), yani {info['best_delta']-info['picked_delta']:.5f} AUC'den "
       f"vazgecilerek daha sade bir model alindi.\n",
       "\n## Parametre duyarliligi (ilk 15)\n", md(sens.head(15).set_index("param").round(5)),
       f"\n\n30 parametrenin **{int(sens.significant.sum())}** tanesi veri seti duzeyinde anlamli bir "
       f"iyilesme uretti; kalan **{int((~sens.significant).sum())}** parametre icin varsayilan korundu. "
       "Model bu eksenlerde duyarsizdir.\n",
       "\n## Gelistirme veri setlerinde dagilim (orman grafigi verisi)\n",
       md(L.rename(columns={"held_out": "dataset", "gain_on_held_out": "delta"})
          .sort_values("delta", ascending=False).head(10).round(5).set_index("dataset")[["delta"]]),
       f"\n\nOrtalama {L.gain_on_held_out.mean():+.5f}; medyan {L.gain_on_held_out.median():+.5f}; "
       f"{int((L.gain_on_held_out>0).sum())} veri setinde pozitif, "
       f"{int((L.gain_on_held_out<0).sum())} veri setinde negatif. "
       "Yani iyilesme 'her veri setinde' degil, ORTALAMA olarak genellenebilirdir.\n",
       "\n## Kazancin destek boyutuna gore degisimi\n", md(GV),
       "\n> **Onemli:** kazanc n ile buyur. n=4'te AUC farki ihmal edilebilir. Dolayisiyla "
       "'optimizasyon ozellikle ultra-kucuk n rejimini iyilestirdi' DENEMEZ. Ayrica arama hedefi "
       "ROC-AUC idi: n=10/20'de ECE ve log-loss bir miktar KOTULESIYOR (PR-AUC iyilesiyor). "
       "Kalibrasyon ayri degerlendirilir (07_calibration.py).\n"]
open(os.path.join(RD, "OPTIMIZATION_REPORT.md"), "w").write("\n".join(rep) + "\n")
print("\n".join(rep)[:3000]); log(f"[10] Kaydedildi: {RD}")
