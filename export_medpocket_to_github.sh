#!/usr/bin/env bash
set -euo pipefail

SRC="/home/tahiti/MedPocket"
DST="/home/tahiti/MedPocket_GITHUB_EXPORT"
REMOTE="git@github.com:cataug/MedPocket.git"

echo "=== check ssh ==="
ssh -T git@github.com || true

echo "=== prepare export repo ==="
if [ ! -d "$DST/.git" ]; then
  rm -rf "$DST"
  git clone "$REMOTE" "$DST"
fi

cd "$DST"
git config user.name "Ivan Ivan"
git config user.email "catauggie@gmail.com"

echo "=== sync selected project files ==="

# scripts / reports / plots / plans / summaries
rsync -av --delete \
  --exclude ".git/" \
  --exclude "__pycache__/" \
  --exclude "*.pyc" \
  "$SRC/scripts/" "$DST/scripts/"

# root-level useful text/config/code files
rsync -av \
  --include="*.md" \
  --include="*.txt" \
  --include="*.csv" \
  --include="*.json" \
  --include="*.yaml" \
  --include="*.yml" \
  --include="*.py" \
  --include="*.sh" \
  --exclude="*" \
  "$SRC/" "$DST/"

# plots and paper-ready outputs
for d in PLOTS_WOW PLOTS_QUALITIVE REPORTS reports; do
  if [ -d "$SRC/$d" ]; then
    mkdir -p "$DST/$d"
    rsync -av --delete \
      --exclude "__pycache__/" \
      --exclude "*.pt" \
      --exclude "*.pth" \
      --exclude "*.ckpt" \
      --exclude "*.nii" \
      --exclude "*.nii.gz" \
      --exclude "*.npz" \
      --exclude "*.npy" \
      --exclude "*.tar" \
      --exclude "*.tar.gz" \
      --exclude "*.zip" \
      --exclude "*.7z" \
      "$SRC/$d/" "$DST/$d/"
  fi
done

# copy selected results but not heavy run checkpoints/data caches
mkdir -p "$DST/results"

for d in master paper_pack plans tables figures logs; do
  if [ -d "$SRC/results/$d" ]; then
    mkdir -p "$DST/results/$d"
    rsync -av --delete \
      --exclude "*.pt" \
      --exclude "*.pth" \
      --exclude "*.ckpt" \
      --exclude "*.nii" \
      --exclude "*.nii.gz" \
      --exclude "*.npz" \
      --exclude "*.npy" \
      "$SRC/results/$d/" "$DST/results/$d/"
  fi
done

# from results/runs: only lightweight logs/metrics/configs, no checkpoints
if [ -d "$SRC/results/runs" ]; then
  mkdir -p "$DST/results/runs"
  rsync -av --delete \
    --include="*/" \
    --include="*.json" \
    --include="*.csv" \
    --include="*.txt" \
    --include="*.log" \
    --include="*.md" \
    --include="stdout*" \
    --include="stderr*" \
    --exclude="*.pt" \
    --exclude="*.pth" \
    --exclude="*.ckpt" \
    --exclude="*.nii" \
    --exclude="*.nii.gz" \
    --exclude="*.npz" \
    --exclude="*.npy" \
    --exclude="events.out.tfevents*" \
    --exclude="*" \
    "$SRC/results/runs/" "$DST/results/runs/"
fi

echo "=== write .gitignore ==="
cat > "$DST/.gitignore" <<'EOF'
# raw data / medical volumes
data/
datasets/
cache/
cache_npz/
*.nii
*.nii.gz
*.npz
*.npy
*.h5
*.hdf5
*.dcm

# model weights / checkpoints
*.pt
*.pth
*.ckpt
*.safetensors
checkpoints/
models/
weights/

# heavy archives
*.zip
*.tar
*.tar.gz
*.tgz
*.7z
*.rar

# python/system
__pycache__/
*.pyc
.ipynb_checkpoints/
.DS_Store

# experiment junk
wandb/
mlruns/
events.out.tfevents*
tmp/
temp/
EOF

echo "=== write export manifest ==="
{
  echo "# MedPocket export manifest"
  echo
  echo "- source: \`$SRC\`"
  echo "- exported_at: \`$(date -Iseconds)\`"
  echo "- excluded: raw data, cache_npz, NIfTI/NPZ/NPY, model checkpoints, heavy archives"
  echo
  echo "## Included"
  echo
  echo "- scripts/"
  echo "- reports/ and REPORTS/"
  echo "- results/master/"
  echo "- results/paper_pack/"
  echo "- results/plans/"
  echo "- lightweight results/runs logs/configs/metrics"
  echo "- PLOTS_WOW/"
  echo "- PLOTS_QUALITIVE/"
} > "$DST/EXPORT_MANIFEST.md"

echo "=== optional README if missing ==="
if [ ! -f "$DST/README.md" ]; then
cat > "$DST/README.md" <<'EOF'
# MedPocketBench

Controlled benchmark of compact memory conditioning for 3D colon tumor segmentation.

This repository contains scripts, reports, logs, aggregate statistics, and paper-ready figures.
Raw MSD data, cached medical volumes, and model checkpoints are intentionally excluded.

## Main artifacts

- `scripts/` — training, aggregation, plotting, and export utilities.
- `results/master/` — aggregate benchmark CSV/JSON/Markdown summaries.
- `results/paper_pack/` — paper-ready benchmark summaries.
- `PLOTS_WOW/` — quantitative benchmark figures.
- `PLOTS_QUALITIVE/` — qualitative CT/prediction panels.
- `results/runs/` — lightweight per-run logs/configs/metrics only.

## Framing

MedPocketBench is a diagnostic benchmark, not a universal SOTA claim. The benchmark studies how compact memory conditioning compares with strong residual/Tversky baselines under controlled choices of loss, patch size, memory dimension, conditioning operator, and seed.
EOF
fi

echo "=== size guard: files over 90 MB ==="
BIG_FILES="$(find "$DST" -type f -size +90M -not -path "$DST/.git/*" -print || true)"
if [ -n "$BIG_FILES" ]; then
  echo "ERROR: files over 90MB found. Remove before pushing:"
  echo "$BIG_FILES"
  exit 1
fi

echo "=== repo size summary ==="
du -sh "$DST"
echo
echo "Top 30 biggest files:"
find "$DST" -type f -not -path "$DST/.git/*" -printf "%s %p\n" | sort -nr | head -30 | awk '{printf "%.2f MB  %s\n", $1/1024/1024, $2}'

echo "=== git status ==="
cd "$DST"
git status --short

echo "=== commit ==="
git add .
if git diff --cached --quiet; then
  echo "Nothing to commit."
else
  git commit -m "Add MedPocketBench scripts reports logs and figures"
fi

echo "=== push ==="
BRANCH="$(git branch --show-current)"
if [ -z "$BRANCH" ]; then
  BRANCH="main"
  git checkout -B main
fi

git push -u origin "$BRANCH"

echo "=== DONE ==="
echo "$DST -> $REMOTE"
