#!/usr/bin/env bash
# TUM DENEY MATRISI. Model DONDURULMUSTUR; hicbir betik AGVE parametresi degistirmez.
#   MODE=quick JOBS=4 bash run_all.sh     # boru hatti testi (~30-45 dk)
#   JOBS=8 bash run_all.sh                # tam deney
#   DATASETS="tox21" bash run_all.sh      # tek veri seti
# Tum ciktilar results/ altina yazilir; veri data/ altinda kalir.
set -euo pipefail
cd "$(dirname "$0")"
MODE=${MODE:-full}; JOBS=${JOBS:-4}; DATASETS=${DATASETS:-"sider tox21"}
export MODE JOBS
echo "=== [0/8] Veri (GitHub, sabit commit + SHA256) ve ozellikler ==="
bash run_data.sh
for D in $DATASETS; do
  echo "=== [1/8] E1 Ogrenme egrisi n=2..30 — $D ==="
  python scripts/02_learning_curve.py --dataset $D --mode $MODE --jobs $JOBS --resume
  echo "=== [2/8] E3/E4 Yayimlanmis protokoller — $D ==="
  for P in fsgcvtr metamol; do
    python scripts/03_published_protocols.py --protocol $P --dataset $D --mode $MODE --jobs $JOBS --resume
  done
  echo "=== [3/8] E8/E9 Istifleme ve cesitlilik — $D ==="
  python scripts/04_stacking.py --dataset $D --mode $MODE --jobs $JOBS
  echo "=== [4/8] E13/E14 Yorumlanabilirlik — $D ==="
  python scripts/08_interpretability.py --dataset $D ${IREPS:+--reps $IREPS}
done
DS=$(echo $DATASETS | tr ' ' ',')
echo "=== [5/8] E2 Istatistik ==="    ; python scripts/05_statistics.py --datasets $DS
echo "=== [6/8] E5/E6 Yenilik ==="    ; python scripts/06_novelty.py --datasets $DS
echo "=== [7/8] E15 Kalibrasyon ==="  ; python scripts/07_calibration.py --datasets $DS
echo "=== [8/8] E10-E12 Ozellik + optimizasyon + figurler ==="
python scripts/09_feature_report.py --datasets $DS
python scripts/10_optimization_report.py
python scripts/11_figures.py --datasets $DS
python scripts/12_collect_results.py --datasets $DS
echo "Bitti. Tum sonuclar: results/   (ozet: results/SUMMARY.md, figurler: results/figures/)"
