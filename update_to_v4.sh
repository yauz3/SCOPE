#!/usr/bin/env bash
# github3 kurulumunu YERINDE guncelle. results/ ve data/ klasorlerine DOKUNMAZ.
#
# KULLANIM
#   1) Indirdiginiz 10 dosyanin hepsini su klasore koyun:
#        .../cryptobench_gridfusion_suite_github_3/agve_smalldata_suite/
#      (hepsi duz, alt klasor acmaniza gerek yok — bu betik yerlestirir)
#   2) Ayni klasorde:  bash update_to_v4.sh
#
# Degisen her dosyanin yedegi .backup_<tarih>/ altina alinir.
set -euo pipefail
cd "$(dirname "$0")"

STAMP=$(date +%Y%m%d_%H%M%S)
PYFILES=(common.py 02_learning_curve.py 03_published_protocols.py 04_stacking.py
         05_statistics.py 07_calibration.py a1_audit_fixes.py a2_lp_controls.py)
SHFILES=(run_additional.sh)

echo "== Klasor: $(pwd)"
if [ ! -d scripts ]; then
  echo "HATA: 'scripts/' klasoru yok." >&2
  echo "      Bu betigi agve_smalldata_suite/ icinde calistirin." >&2
  exit 1
fi

# --- 1) eksik dosya kontrolu: ya kokte (yeni indirilmis) ya scripts/ icinde olmali
MISSING=()
for f in "${PYFILES[@]}"; do
  [ -f "$f" ] || [ -f "scripts/$f" ] || MISSING+=("$f")
done
for f in "${SHFILES[@]}"; do [ -f "$f" ] || MISSING+=("$f"); done
if [ ${#MISSING[@]} -gt 0 ]; then
  echo "HATA: su dosyalar bulunamadi — hepsini bu klasore indirin:" >&2
  printf '   %s\n' "${MISSING[@]}" >&2
  exit 1
fi

# --- 2) yedek al (yalnizca uzerine yazilacaklarin)
mkdir -p ".backup_$STAMP"
for f in "${PYFILES[@]}"; do
  [ -f "scripts/$f" ] && cp "scripts/$f" ".backup_$STAMP/$f"
done
echo "   yedek alindi: .backup_$STAMP/"

# --- 3) kokteki yeni dosyalari scripts/ icine tasi
MOVED=0
for f in "${PYFILES[@]}"; do
  if [ -f "$f" ]; then mv -f "$f" "scripts/$f"; MOVED=$((MOVED+1)); fi
done
echo "   scripts/ icine yerlestirildi: $MOVED dosya"

# --- 4) derleme kontrolu
for f in scripts/*.py; do
  python -m py_compile "$f" || { echo "HATA: $f derlenmedi — yedekten geri alin: .backup_$STAMP/" >&2; exit 1; }
done
chmod +x run_additional.sh 2>/dev/null || true
echo "   tum betikler derlendi"

# --- 5) saglama: yeni yetenekler gercekten var mi
grep -q "AGVE_RESULTS" scripts/common.py          || { echo "UYARI: common.py beklenen surum degil" >&2; }
grep -q '"--tasks"' scripts/02_learning_curve.py  || { echo "UYARI: 02 beklenen surum degil" >&2; }
grep -q "uye/katsayi" scripts/04_stacking.py      || { echo "UYARI: 04 beklenen surum degil" >&2; }

cat <<'EOF'

== Guncelleme tamam.

  common.py                 AGVE_RESULTS ortam degiskeni (cikti baska klasore yonlenir)
                            + atomik yazim: yarida kesilen kosu artik .csv.gz bozamaz
  02_learning_curve.py      --tasks all : 9 gorev yerine 39 (H1/H2 icin istatistiksel guc)
  05_statistics.py          --tasks all : ciktilar _alltasks sonekiyle ayri dosyaya
  04_stacking.py            LOMO katsayi ETIKETLEME hatasi duzeltildi
                            + H3 icin gorev duzeyi (on kayitli birim) test tablosu
  03 / 07                   atomik yazim, bozuk arsivde anlasilir hata mesaji

  YENI  a1_audit_fixes.py   denetim duzeltmeleri — yeniden analiz, YENI KOSU YOK
  YENI  a2_lp_controls.py   AGVE-LP'ye karsi RF/ET/LR/SVM-LP kontrolleri
  YENI  run_additional.sh   hepsini results_additional/ altina kosar

== Siradaki adim. Mevcut results/ klasorunuz oldugu gibi kalir:

  STEPS="a1" bash run_additional.sh     # once bunu: ~1 dakika, yeni model kosusu yok
  bash run_additional.sh                # a1 + a2 + a3 (a3 uzun surer)

EOF
