#!/usr/bin/env bash
# Veriyi GitHub'dan sabit commit ile indirir ve ozellikleri uretir (data/ altina).
set -euo pipefail
cd "$(dirname "$0")"
[ -f data/raw/tox21.csv ] && [ "${REDOWNLOAD:-0}" != "1" ] && echo "ham veri hazir" || python scripts/00_download_data.py
[ -f data/features/tox21.npz ] && [ "${REFEATURE:-0}" != "1" ] && echo "ozellikler hazir" || python scripts/01_features.py
