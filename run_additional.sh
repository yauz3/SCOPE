#!/usr/bin/env bash
# EK DENEYLER — mevcut results/ klasorune DOKUNMAZ.
# Butun yeni ciktilar results_additional/ altina yazilir.
#
#   bash run_additional.sh              # hepsi (A1 analiz + A2 LP + A3 39-gorev)
#   STEPS="a1" bash run_additional.sh   # yalnizca yeniden analiz (dakikalar)
#   STEPS="a1 a2" bash run_additional.sh
#   MODE=quick STEPS="a2 a3" bash run_additional.sh   # hizli boru hatti testi
#
# Adimlar:
#   a1  denetim duzeltmeleri (yeni kosu YOK, ~1 dk)   -> results_additional/audit/
#   a2  etiket profili kontrolleri (yeni kosu)        -> results_additional/lp_controls/
#   a3  39 gorevli yapi track'i + istatistik          -> results_additional/learning_curve|statistics/
#   a4  istifleme yeniden kosusu (LOMO katsayi duzeltmesi icin) -> results_additional/stacking/
set -euo pipefail
cd "$(dirname "$0")"

export AGVE_RESULTS=${AGVE_RESULTS:-results_additional}
MODE=${MODE:-full}
JOBS=${JOBS:-$( (command -v nproc >/dev/null && nproc) || echo 4 )}
DATASETS=${DATASETS:-"tox21 sider"}
STEPS=${STEPS:-"a1 a2 a3"}
SOURCE=${SOURCE:-results}
export MODE JOBS

if [ ! -d "$SOURCE" ]; then
  echo "HATA: '$SOURCE/' yok. Bu betigi ana kosunun yapildigi klasorde calistirin." >&2
  exit 1
fi
mkdir -p "$AGVE_RESULTS"
echo "Kaynak (salt okunur): $SOURCE/   |   Yeni ciktilar: $AGVE_RESULTS/   |   JOBS=$JOBS MODE=$MODE"

for S in $STEPS; do
case "$S" in

  a1)
    echo "=== [a1] Denetim duzeltmeleri — yeniden analiz, yeni kosu yok ==="
    python scripts/a1_audit_fixes.py --source "$SOURCE" \
           --datasets "$(echo $DATASETS | tr ' ' ',')"
    ;;

  a2)
    echo "=== [a2] Etiket profili (LP) kontrolleri — AGVE-LP vs RF/ET/LR/SVM-LP ==="
    for D in $DATASETS; do
      python scripts/a2_lp_controls.py --dataset "$D" --mode "$MODE" --jobs "$JOBS"
    done
    ;;

  a3)
    echo "=== [a3] 39 gorevli yapi track'i (H1/H2 gucu) ==="
    # Yapi track'i yalnizca hedef gorevin destek kumesini kullanir; meta-egitim bolmesine
    # ihtiyaci yoktur, bu yuzden veri setinin TUM gorevlerinde kosulabilir.
    # tox21: 3 -> 12 gorev, sider: 6 -> 27 gorev. Toplam 9 -> 39.
    for D in $DATASETS; do
      python scripts/02_learning_curve.py --dataset "$D" --tasks all \
             --mode "$MODE" --jobs "$JOBS" --resume
    done
    python scripts/05_statistics.py --datasets "$(echo $DATASETS | tr ' ' ',')" --tasks all
    ;;

  a4)
    echo "=== [a4] Istifleme yeniden kosusu (LOMO katsayi etiketleri duzeltildi) ==="
    for D in $DATASETS; do
      python scripts/04_stacking.py --dataset "$D" --mode "$MODE" --jobs "$JOBS"
    done
    ;;

  *) echo "bilinmeyen adim: $S" >&2; exit 1 ;;
esac
done

echo
echo "Bitti. Yeni sonuclar: $AGVE_RESULTS/"
echo "  $AGVE_RESULTS/audit/AUDIT_FIXES.md            — H3 gorev duzeyi, bant maskesi, kalibrasyon, optimizasyon transferi"
echo "  $AGVE_RESULTS/lp_controls/LP_CONTROL_REPORT_* — AGVE-LP gercekten AGVE'ye mi ait"
echo "  $AGVE_RESULTS/statistics/*_alltasks.*         — 39 gorevle H1/H2"
