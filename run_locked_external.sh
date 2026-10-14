#!/usr/bin/env bash
# KILITLI DIS DOGRULAMA — TEK SEFER calistirilir. Sonuc gorulduktan sonra model, parametre veya
# hipotez DEGISTIRILMEZ (SCIENTIFIC_GUARDRAILS.md md.8).
#   bash run_locked_external.sh
# Veri: ToxCast (GLambard/Molecules_Dataset_Collection, sabit commit + SHA256). Her sinifta >=30
# molekul olan 538 gorevden sabit tohumla (20261001) 20 gorev secilir; son 10'u TEST gorevidir.
set -euo pipefail
cd "$(dirname "$0")"
MODE=${MODE:-full}; JOBS=${JOBS:-4}; D=toxcast
LOCK=results/locked_external/.RUN_ONCE
if [ -f "$LOCK" ]; then
  echo "BU DOGRULAMA ZATEN CALISTIRILDI ($(cat $LOCK))."
  echo "Tekrar calistirmak bilimsel olarak gecersizdir. Gercekten gerekiyorsa $LOCK dosyasini silin."
  exit 1
fi
python scripts/00_download_data.py --with-locked
python scripts/01_features.py
python scripts/02_learning_curve.py --dataset $D --mode $MODE --jobs $JOBS --resume
python scripts/04_stacking.py --dataset $D --mode $MODE --jobs $JOBS
python scripts/05_statistics.py --datasets $D
python scripts/06_novelty.py --datasets $D
python scripts/07_calibration.py --datasets $D
python scripts/08_interpretability.py --dataset $D
python scripts/11_figures.py --datasets $D
python scripts/12_collect_results.py --datasets $D
mkdir -p results/locked_external
date -u +"%Y-%m-%dT%H:%M:%SZ" > "$LOCK"
cp configs/frozen_config.json results/locked_external/frozen_config_used.json
echo "Bitti. Sonuc: results/SUMMARY.md — model artik DEGISTIRILMEZ."
