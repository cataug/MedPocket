#!/usr/bin/env bash
set -euo pipefail

cd /home/tahiti/MedPocket

MANIFEST="/home/tahiti/MedPocket/data/msd/splits/existing_msd_clean_manifest.csv"
BACKUP="/home/tahiti/MedPocket/data/msd/splits/existing_msd_clean_manifest.FULL_BACKUP.csv"
TINY="/home/tahiti/MedPocket/data/msd/splits/existing_msd_clean_manifest.TINY10.csv"

restore_manifest() {
  if [ -f "$BACKUP" ]; then
    cp "$BACKUP" "$MANIFEST"
    echo "[RESTORED] Full manifest restored: $MANIFEST"
  fi
}

trap restore_manifest EXIT

echo "============================================================"
echo "Tiny smoke on 10 train images + 3 val images"
echo "============================================================"

if [ ! -f "$MANIFEST" ]; then
  echo "ERROR: manifest not found: $MANIFEST"
  exit 1
fi

cp "$MANIFEST" "$BACKUP"

python3 - <<'PY'
from pathlib import Path
import pandas as pd

manifest = Path("/home/tahiti/MedPocket/data/msd/splits/existing_msd_clean_manifest.csv")
tiny = Path("/home/tahiti/MedPocket/data/msd/splits/existing_msd_clean_manifest.TINY10.csv")

df = pd.read_csv(manifest)

train = df[df["split"] == "train"].head(10)
val = df[df["split"] == "val"].head(3)

tiny_df = pd.concat([train, val], ignore_index=True)
tiny_df.to_csv(tiny, index=False)
tiny_df.to_csv(manifest, index=False)

print("Tiny manifest saved:", tiny)
print("Manifest temporarily replaced:", manifest)
print(tiny_df.groupby("split").size())
print(tiny_df[["split", "case_id", "image_path", "label_path"]].to_string(index=False))
PY

echo
echo "[1] Check tiny manifest"
python3 scripts/medpocket_existing_colon_full.py check

echo
echo "[2] Build cache only for tiny subset"
python3 scripts/medpocket_existing_colon_full.py build_cache

echo
echo "[3] Make tiny smoke plan"
python3 scripts/medpocket_existing_colon_full.py make_plan \
  --suite smoke \
  --epochs 1 \
  --batch 1 \
  --base 6 \
  --samples-per-epoch 10 \
  --val-crops 1 \
  --workers 1 \
  --seeds 42

echo
echo "[4] Run tiny smoke"
python3 scripts/medpocket_existing_colon_full.py schedule \
  --plan /home/tahiti/MedPocket/results/plans/plan_smoke.csv \
  --max-parallel "${MAX_PARALLEL:-1}" \
  --gpu "${GPU:-0}" \
  --skip-existing \
  --poll 10 \
  --launch-delay 2

echo
echo "[5] Aggregate"
python3 scripts/medpocket_existing_colon_full.py aggregate

echo
echo "Tiny smoke done."
echo "Results:"
echo "  /home/tahiti/MedPocket/results/all_results_existing_colon.csv"
