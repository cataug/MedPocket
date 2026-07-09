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
