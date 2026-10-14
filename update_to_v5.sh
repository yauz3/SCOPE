#!/usr/bin/env bash
# v5: son deneyleri (a10 + a11) kuruluma ekler. results/ ve data/ klasorlerine DOKUNMAZ.
#
# KULLANIM
#   1) Indirdiginiz 3 dosyayi su klasore koyun (duz, alt klasor acmayin):
#        .../agve_smalldata_suite/
#          a10_ensemble_diversity.py
#          a11_error_analysis.py
#          run_final.sh
#   2) Ayni klasorde:  bash update_to_v5.sh
set -euo pipefail
cd "$(dirname "$0")"

STAMP=$(date +%Y%m%d_%H%M%S)
PYFILES=(a10_ensemble_diversity.py a11_error_analysis.py)
SHFILES=(run_final.sh)

echo "== Klasor: $(pwd)"
[ -d scripts ] || { echo "HATA: 'scripts/' yok. Betigi agve_smalldata_suite/ icinde calistirin." >&2; exit 1; }

MISSING=()
for f in "${PYFILES[@]}"; do [ -f "$f" ] || [ -f "scripts/$f" ] || MISSING+=("$f"); done
for f in "${SHFILES[@]}"; do [ -f "$f" ] || MISSING+=("$f"); done
if [ ${#MISSING[@]} -gt 0 ]; then
  echo "HATA: su dosyalar bulunamadi — hepsini bu klasore indirin:" >&2
  printf '   %s\n' "${MISSING[@]}" >&2; exit 1
fi

mkdir -p ".backup_$STAMP"
for f in "${PYFILES[@]}"; do [ -f "scripts/$f" ] && cp "scripts/$f" ".backup_$STAMP/$f"; done
echo "   yedek: .backup_$STAMP/"

MOVED=0
for f in "${PYFILES[@]}"; do
  if [ -f "$f" ]; then mv -f "$f" "scripts/$f"; MOVED=$((MOVED+1)); fi
done
echo "   scripts/ icine yerlestirildi: $MOVED dosya"

for f in scripts/a10_ensemble_diversity.py scripts/a11_error_analysis.py; do
  python -m py_compile "$f" || { echo "HATA: $f derlenmedi — yedek: .backup_$STAMP/" >&2; exit 1; }
done
chmod +x run_final.sh
echo "   derleme tamam"

# saglama: bagimliliklar yerinde mi
grep -q "AGVE_RESULTS" scripts/common.py   || echo "UYARI: common.py v4 degil (AGVE_RESULTS yok)" >&2
grep -q "class ShardWriter" scripts/common.py || { echo "HATA: common.py'de ShardWriter yok; once v4 guncellemesini uygulayin." >&2; exit 1; }
python - <<'EOF'
import sys; sys.path.insert(0, "scripts")
import importlib
for m in ("common", "agve"):
    importlib.import_module(m)
from common import tanimoto_distance, NOVELTY_BANDS, ShardWriter, read_predictions, ece
from agve import AGVE, TanimotoVoronoi, FROZEN_WEIGHTS
print("   bagimliliklar tamam · FROZEN_WEIGHTS =", tuple(FROZEN_WEIGHTS))
EOF

echo
echo "HAZIR. Sirayla:"
echo "  JOBS=\$(nproc) nohup bash run_final.sh > logs/final.log 2>&1 &"
echo "veya tek tek:"
echo "  AGVE_RESULTS=results_additional python scripts/a10_ensemble_diversity.py --dataset tox21 --tasks all --jobs \$(nproc)"
echo "  AGVE_RESULTS=results_additional python scripts/a11_error_analysis.py --dataset tox21"
