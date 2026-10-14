#!/usr/bin/env bash
# Tek deney calistirmak icin kisayol:  bash run_experiment.sh <E1|E3|E4|E8|E13|E2|E5|E15|E10|FIG> [dataset]
set -euo pipefail
cd "$(dirname "$0")"
E=${1:?kullanim: run_experiment.sh E1 tox21}; D=${2:-tox21}; MODE=${MODE:-full}; JOBS=${JOBS:-4}
case "$E" in
  E1)  python scripts/02_learning_curve.py --dataset $D --mode $MODE --jobs $JOBS --resume ;;
  E3)  python scripts/03_published_protocols.py --protocol fsgcvtr --dataset $D --mode $MODE --jobs $JOBS --resume ;;
  E4)  python scripts/03_published_protocols.py --protocol metamol --dataset $D --mode $MODE --jobs $JOBS --resume ;;
  E8)  python scripts/04_stacking.py --dataset $D --mode $MODE --jobs $JOBS ;;
  E13) python scripts/08_interpretability.py --dataset $D ;;
  E2)  python scripts/05_statistics.py --datasets $D ;;
  E5)  python scripts/06_novelty.py --datasets $D ;;
  E15) python scripts/07_calibration.py --datasets $D ;;
  E10) python scripts/09_feature_report.py --datasets $D; python scripts/10_optimization_report.py ;;
  FIG) python scripts/11_figures.py --datasets $D ;;
  *) echo "bilinmeyen deney: $E"; exit 1 ;;
esac
