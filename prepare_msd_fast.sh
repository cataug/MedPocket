#!/usr/bin/env bash
set -euo pipefail

SRC="/home/tahiti/ECCV_DATASETS/18_MedicalSegmentationDecathlon"
DST="/home/tahiti/MedPocket"
LOG="$DST/prepare_msd_fast.log"

mkdir -p "$DST"/{data/msd/tasks,data/msd/raw,data/msd/splits,reports,scripts,logs,results}

exec > >(tee -a "$LOG") 2>&1

echo "============================================================"
echo "START: $(date)"
echo "SRC=$SRC"
echo "DST=$DST"
echo "LOG=$LOG"
echo "============================================================"

if [ ! -d "$SRC" ]; then
  echo "ERROR: source not found: $SRC"
  exit 1
fi

echo
echo "[1] Source size:"
du -h --max-depth=3 "$SRC" || true

echo
echo "[2] Source tree:"
find "$SRC" -maxdepth 3 -type d | sort

echo
echo "[3] Looking for Task folders..."

TASK_ROOT=""
if [ -d "$SRC/extracted" ]; then
  TASK_ROOT="$SRC/extracted"
else
  TASK_ROOT="$SRC"
fi

echo "TASK_ROOT=$TASK_ROOT"

TASKS=$(find "$TASK_ROOT" -maxdepth 2 -type d -name "Task*" | sort || true)

if [ -z "$TASKS" ]; then
  echo "ERROR: no Task* folders found."
  echo "Show source files:"
  find "$SRC" -maxdepth 4 | head -300
  exit 1
fi

echo "$TASKS" > "$DST/reports/msd_tasks_found.txt"
echo "Found tasks:"
cat "$DST/reports/msd_tasks_found.txt"

echo
echo "[4] Creating symlinks..."

while IFS= read -r task_dir; do
  task_name="$(basename "$task_dir")"
  target="$DST/data/msd/tasks/$task_name"

  echo "Task: $task_name"
  echo "  from: $task_dir"
  echo "  to  : $target"

  rm -rf "$target"
  ln -s "$task_dir" "$target"

done < "$DST/reports/msd_tasks_found.txt"

echo
echo "[5] Linking raw tar folder if exists..."

if [ -d "$SRC/tars" ]; then
  rm -rf "$DST/data/msd/raw/tars"
  ln -s "$SRC/tars" "$DST/data/msd/raw/tars"
  echo "Linked tars: $DST/data/msd/raw/tars"
else
  echo "No tars folder found. OK."
fi

echo
echo "[6] Building manifest with Python..."

cat > "$DST/scripts/check_msd_fast.py" <<'PY'
from pathlib import Path
import csv
import json

ROOT = Path("/home/tahiti/MedPocket")
TASKS_ROOT = ROOT / "data/msd/tasks"
OUT_DIR = ROOT / "reports"
SPLIT_DIR = ROOT / "data/msd/splits"
OUT_DIR.mkdir(parents=True, exist_ok=True)
SPLIT_DIR.mkdir(parents=True, exist_ok=True)

summary_path = OUT_DIR / "msd_summary.csv"
manifest_path = SPLIT_DIR / "msd_manifest.csv"

task_dirs = sorted([p for p in TASKS_ROOT.glob("Task*") if p.exists()])

print("=" * 80)
print("MedPocket MSD check")
print("TASKS_ROOT:", TASKS_ROOT)
print("Tasks:", len(task_dirs))
print("=" * 80)

summary_rows = []
manifest_rows = []

for td in task_dirs:
    name = td.name
    imagesTr = td / "imagesTr"
    labelsTr = td / "labelsTr"
    imagesTs = td / "imagesTs"
    js = td / "dataset.json"

    train_imgs = sorted(imagesTr.glob("*.nii.gz")) if imagesTr.exists() else []
    train_labs = sorted(labelsTr.glob("*.nii.gz")) if labelsTr.exists() else []
    test_imgs = sorted(imagesTs.glob("*.nii.gz")) if imagesTs.exists() else []

    task_title = name
    modality = ""
    labels = ""

    if js.exists():
        try:
            data = json.loads(js.read_text())
            task_title = data.get("name", name)
            modality = str(data.get("modality", ""))
            labels = str(data.get("labels", ""))
        except Exception as e:
            modality = "json_error=" + repr(e)

    print(f"{name:25s} train_img={len(train_imgs):4d} train_lab={len(train_labs):4d} test_img={len(test_imgs):4d} json={js.exists()}")

    summary_rows.append({
        "task_folder": name,
        "task_name": task_title,
        "imagesTr": len(train_imgs),
        "labelsTr": len(train_labs),
        "imagesTs": len(test_imgs),
        "has_dataset_json": js.exists(),
        "modality": modality,
        "labels": labels,
        "path": str(td),
        "real_path": str(td.resolve()),
    })

    lab_map = {p.name: p for p in train_labs}
    for img in train_imgs:
        label = lab_map.get(img.name)
        manifest_rows.append({
            "task_folder": name,
            "task_name": task_title,
            "split": "train",
            "case_id": img.name.replace(".nii.gz", ""),
            "image_path": str(img),
            "label_path": str(label) if label else "",
            "has_label": bool(label),
        })

    for img in test_imgs:
        manifest_rows.append({
            "task_folder": name,
            "task_name": task_title,
            "split": "test",
            "case_id": img.name.replace(".nii.gz", ""),
            "image_path": str(img),
            "label_path": "",
            "has_label": False,
        })

with summary_path.open("w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=[
        "task_folder", "task_name", "imagesTr", "labelsTr", "imagesTs",
        "has_dataset_json", "modality", "labels", "path", "real_path"
    ])
    w.writeheader()
    w.writerows(summary_rows)

with manifest_path.open("w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=[
        "task_folder", "task_name", "split", "case_id",
        "image_path", "label_path", "has_label"
    ])
    w.writeheader()
    w.writerows(manifest_rows)

print("=" * 80)
print("Saved summary :", summary_path)
print("Saved manifest:", manifest_path)
print("Manifest rows :", len(manifest_rows))
print("=" * 80)
PY

python3 "$DST/scripts/check_msd_fast.py" | tee "$DST/reports/check_msd_fast_output.txt"

echo
echo "[7] Final files:"
ls -lh "$DST/reports"
ls -lh "$DST/data/msd/splits"

echo
echo "[8] Final disk usage:"
du -h --max-depth=3 "$DST" | sort -h

echo
echo "DONE: $(date)"
echo "Manifest:"
echo "$DST/data/msd/splits/msd_manifest.csv"
echo "Summary:"
echo "$DST/reports/msd_summary.csv"
echo "Log:"
echo "$LOG"
