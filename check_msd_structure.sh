#!/usr/bin/env bash
set -euo pipefail

ROOT="/home/tahiti/MedPocket"
TASKS="$ROOT/data/msd/tasks"
OUT="$ROOT/reports"
LOG="$OUT/check_msd_structure_$(date +%Y%m%d_%H%M%S).log"

mkdir -p "$OUT"

exec > >(tee -a "$LOG") 2>&1

echo "============================================================"
echo "MedPocket MSD structure check"
echo "TIME : $(date)"
echo "ROOT : $ROOT"
echo "TASKS: $TASKS"
echo "LOG  : $LOG"
echo "============================================================"

echo
echo "[1] Basic folders:"
for p in \
  "$ROOT" \
  "$ROOT/data" \
  "$ROOT/data/msd" \
  "$ROOT/data/msd/tasks" \
  "$ROOT/data/msd/splits" \
  "$ROOT/reports" \
  "$ROOT/scripts"
do
  if [ -e "$p" ]; then
    echo "OK   $p"
  else
    echo "MISS $p"
  fi
done

echo
echo "[2] Disk usage:"
du -h --max-depth=3 "$ROOT" 2>/dev/null | sort -h || true

echo
echo "[3] Task folders:"
if [ ! -d "$TASKS" ]; then
  echo "ERROR: tasks folder not found: $TASKS"
  exit 1
fi

find "$TASKS" -maxdepth 1 -type l -o -type d | sort

echo
echo "[4] Per-task structure:"
printf "%-28s %8s %8s %8s %8s %8s\n" "TASK" "imgTr" "labTr" "imgTs" "json" "bad"

BAD_TOTAL=0

for task in "$TASKS"/Task*; do
  [ -e "$task" ] || continue

  name="$(basename "$task")"

  imgTr=0
  labTr=0
  imgTs=0
  hasJson=0
  bad=0

  [ -d "$task/imagesTr" ] && imgTr=$(find "$task/imagesTr" -maxdepth 1 -type f -name "*.nii.gz" | wc -l)
  [ -d "$task/labelsTr" ] && labTr=$(find "$task/labelsTr" -maxdepth 1 -type f -name "*.nii.gz" | wc -l)
  [ -d "$task/imagesTs" ] && imgTs=$(find "$task/imagesTs" -maxdepth 1 -type f -name "*.nii.gz" | wc -l)
  [ -f "$task/dataset.json" ] && hasJson=1

  if [ "$imgTr" -ne "$labTr" ]; then
    bad=1
    BAD_TOTAL=$((BAD_TOTAL + 1))
  fi

  printf "%-28s %8s %8s %8s %8s %8s\n" "$name" "$imgTr" "$labTr" "$imgTs" "$hasJson" "$bad"
done | tee "$OUT/msd_task_counts_table.txt"

echo
echo "[5] Missing expected subfolders:"
for task in "$TASKS"/Task*; do
  [ -e "$task" ] || continue
  name="$(basename "$task")"

  [ -d "$task/imagesTr" ] || echo "MISS $name/imagesTr"
  [ -d "$task/labelsTr" ] || echo "MISS $name/labelsTr"
  [ -f "$task/dataset.json" ] || echo "MISS $name/dataset.json"
done | tee "$OUT/msd_missing_structure.txt"

echo
echo "[6] Checking image-label filename pairs:"
PAIR_REPORT="$OUT/msd_pair_check.txt"
: > "$PAIR_REPORT"

for task in "$TASKS"/Task*; do
  [ -e "$task" ] || continue
  name="$(basename "$task")"

  if [ ! -d "$task/imagesTr" ] || [ ! -d "$task/labelsTr" ]; then
    echo "$name: skip pair check, missing imagesTr or labelsTr" | tee -a "$PAIR_REPORT"
    continue
  fi

  missing=0
  for img in "$task/imagesTr"/*.nii.gz; do
    [ -e "$img" ] || continue
    base="$(basename "$img")"
    if [ ! -f "$task/labelsTr/$base" ]; then
      echo "$name: missing label for $base" | tee -a "$PAIR_REPORT"
      missing=$((missing + 1))
    fi
  done

  if [ "$missing" -eq 0 ]; then
    echo "$name: OK pairs" | tee -a "$PAIR_REPORT"
  else
    echo "$name: BAD missing_labels=$missing" | tee -a "$PAIR_REPORT"
  fi
done

echo
echo "[7] Dataset.json preview:"
JSON_REPORT="$OUT/msd_dataset_json_preview.txt"
: > "$JSON_REPORT"

python3 - <<'PY' | tee -a "$JSON_REPORT"
from pathlib import Path
import json

tasks = Path("/home/tahiti/MedPocket/data/msd/tasks")

for td in sorted(tasks.glob("Task*")):
    js = td / "dataset.json"
    print("=" * 80)
    print(td.name)
    if not js.exists():
        print("NO dataset.json")
        continue
    try:
        data = json.loads(js.read_text())
        print("name:", data.get("name"))
        print("description:", data.get("description"))
        print("tensorImageSize:", data.get("tensorImageSize"))
        print("modality:", data.get("modality"))
        print("labels:", data.get("labels"))
        print("numTraining:", data.get("numTraining"))
        print("numTest:", data.get("numTest"))
    except Exception as e:
        print("ERROR:", repr(e))
PY

echo
echo "[8] Manifest existence:"
MANIFEST="$ROOT/data/msd/splits/msd_manifest.csv"
if [ -f "$MANIFEST" ]; then
  echo "OK manifest: $MANIFEST"
  echo "Rows:"
  wc -l "$MANIFEST"
  echo "Head:"
  head -20 "$MANIFEST"
else
  echo "MISS manifest: $MANIFEST"
fi

echo
echo "============================================================"
if [ "$BAD_TOTAL" -eq 0 ]; then
  echo "RESULT: OK, structure looks sane."
else
  echo "RESULT: WARN, $BAD_TOTAL task(s) have image/label count mismatch."
fi
echo "Reports:"
echo "  $LOG"
echo "  $OUT/msd_task_counts_table.txt"
echo "  $OUT/msd_missing_structure.txt"
echo "  $OUT/msd_pair_check.txt"
echo "  $OUT/msd_dataset_json_preview.txt"
echo "============================================================"
