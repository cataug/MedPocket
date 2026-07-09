#!/usr/bin/env bash
set -euo pipefail

cd /home/tahiti/MedPocket
source /home/tahiti/Forensics/.venv_forensics/bin/activate
export PYTHONNOUSERSITE=1

bash install_existing_colon_deps.sh

python scripts/medpocket_existing_colon_full.py check
python scripts/medpocket_existing_colon_full.py build_cache

python scripts/medpocket_existing_colon_full.py make_plan \
  --suite main \
  --epochs "${EPOCHS:-20}" \
  --batch "${BATCH:-1}" \
  --base "${BASE:-12}" \
  --samples-per-epoch "${SAMPLES_PER_EPOCH:-250}" \
  --val-crops "${VAL_CROPS:-4}" \
  --workers "${WORKERS:-2}" \
  --seeds "${SEEDS:-42,43,44}"

python scripts/medpocket_existing_colon_full.py schedule \
  --plan /home/tahiti/MedPocket/results/plans/plan_main.csv \
  --max-parallel "${MAX_PARALLEL:-2}" \
  --gpu "${GPU:-0}" \
  --skip-existing \
  --poll 30 \
  --launch-delay 8

python scripts/medpocket_existing_colon_full.py aggregate
