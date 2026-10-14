#!/usr/bin/env bash
# SON DENEYLER (a10 + a11) — results/ klasorune DOKUNMAZ.
#
#   bash run_final.sh                       # a10 (model kosusu) + a11 (analiz)
#   STEPS=a11 bash run_final.sh             # yalnizca hata analizi (dakikalar, model kosmaz)
#   DATASETS=tox21 bash run_final.sh        # tek veri seti
#   MODE=quick bash run_final.sh            # boru hatti testi (n=2,4 / 3 tekrar)
#
# a10  bilgi-eslesik topluluk katkisi + coesitlilik  -> results_additional/ensemble_diversity/
#      Butun uyeler ayni uc gorunumu gorur (desc+ECFP+MACCS). 15 alt kume, agirlik-eslesik
#      dorduncu uye kontrolleri, tam Shapley, Tanimoto/iskele katmanlari. Sorgu duzeyi
#      tahminleri de kaydeder.
# a11  sorgu duzeyi hata analizi                     -> results_additional/error_analysis/
#      a10'un tahminlerini okur, MODEL KOSMAZ. Istenildigi kadar tekrarlanabilir.
set -euo pipefail
cd "$(dirname "$0")"

export AGVE_RESULTS=${AGVE_RESULTS:-results_additional}
JOBS=${JOBS:-$( (command -v nproc >/dev/null && nproc) || echo 4 )}
DATASETS=${DATASETS:-"tox21 sider"}
STEPS=${STEPS:-"a10 a11"}
MODE=${MODE:-full}
TASKS=${TASKS:-all}
if [ "$MODE" = "quick" ]; then
  SIZES=${SIZES:-2,4}; REPS=${REPS:-3}; PRED_SIZES=${PRED_SIZES:-4}; PRED_REPS=${PRED_REPS:-3}
else
  SIZES=${SIZES:-2,4,6,10,20}; REPS=${REPS:-20}; PRED_SIZES=${PRED_SIZES:-4,10}; PRED_REPS=${PRED_REPS:-5}
fi

mkdir -p "$AGVE_RESULTS"
echo "Cikti: $AGVE_RESULTS/  |  JOBS=$JOBS MODE=$MODE TASKS=$TASKS SIZES=$SIZES REPS=$REPS"

for S in $STEPS; do
case "$S" in

  a10)
    echo "=== [a10] Bilgi-eslesik topluluk katkisi ve coesitlilik ==="
    for D in $DATASETS; do
      python scripts/a10_ensemble_diversity.py --dataset "$D" --tasks "$TASKS" \
             --sizes "$SIZES" --reps "$REPS" \
             --pred-sizes "$PRED_SIZES" --pred-reps "$PRED_REPS" --jobs "$JOBS"
    done
    ;;

  a11)
    echo "=== [a11] Sorgu duzeyi hata analizi (model kosulmaz) ==="
    for D in $DATASETS; do
      python scripts/a11_error_analysis.py --dataset "$D"
    done
    ;;

  *) echo "bilinmeyen adim: $S" >&2; exit 1 ;;
esac
done

echo
echo "Bitti."
echo "  $AGVE_RESULTS/ensemble_diversity/ENSEMBLE_DIVERSITY_*.md  — C3+A vs C3, agirlik-eslesik kontroller, Shapley, bantlar"
echo "  $AGVE_RESULTS/error_analysis/ERROR_ANALYSIS_*.md          — hatalar nerede, tamamlayicilik haritasi, en zor molekuller"
