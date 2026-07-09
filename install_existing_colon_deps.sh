#!/usr/bin/env bash
set -euo pipefail

cd /home/tahiti/MedPocket
source /home/tahiti/Forensics/.venv_forensics/bin/activate
export PYTHONNOUSERSITE=1

python - <<'PY'
import sys
print("python:", sys.executable)

import numpy as np
print("numpy:", np.__version__)

import torch
print("torch:", torch.__version__)
print("cuda:", torch.cuda.is_available())
if torch.cuda.is_available():
    print("gpu:", torch.cuda.get_device_name(0))

missing = []
for name, mod in [
    ("pandas", "pandas"),
    ("nibabel", "nibabel"),
    ("scipy", "scipy"),
    ("tqdm", "tqdm"),
    ("matplotlib", "matplotlib"),
    ("scikit-learn", "sklearn"),
]:
    try:
        __import__(mod)
        print(name, "OK")
    except Exception as e:
        print(name, "MISSING/BROKEN:", repr(e))
        missing.append(name)

if missing:
    raise SystemExit(
        "Missing packages: " + ", ".join(missing) +
        "\nInstall them with:\n"
        "python -m pip install pandas nibabel scipy tqdm matplotlib scikit-learn --no-deps"
    )

print("deps OK; no pip install here")
PY
