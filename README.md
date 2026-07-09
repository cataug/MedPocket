# MedPocketBench

<p align="center">
  <b>A controlled diagnostic benchmark of compact memory conditioning for 3D colon tumor segmentation</b>
</p>

<p align="center">
  <img alt="Python" src="https://img.shields.io/badge/Python-3D%20medical%20segmentation-blue">
  <img alt="Task" src="https://img.shields.io/badge/Task-MSD%20Task10%20Colon-purple">
  <img alt="Runs" src="https://img.shields.io/badge/Completed%20runs-738-success">
  <img alt="Failed" src="https://img.shields.io/badge/Failed%20runs-0-success">
  <img alt="Claim" src="https://img.shields.io/badge/Claim-Diagnostic%20benchmark-orange">
</p>

---

## Overview

**MedPocketBench** is a controlled benchmark for studying whether small learnable memory-conditioning modules can improve 3D medical segmentation without substantially increasing model size.

The project evaluates compact **MedPocket** conditioning against strong 3D U-Net-style baselines on **MSD Task10 Colon**. The goal is not to claim universal state-of-the-art performance. Instead, the benchmark asks a more useful question:

> When does compact memory conditioning help, how much does it cost, and how large is its effect compared with loss, patch size, backbone, and seed variability?

The repository contains scripts, logs, aggregate reports, quantitative plots, and qualitative CT/prediction panels. Raw medical data, cached volumes, and trained checkpoints are intentionally excluded.

---

## Main result in one sentence

The strongest single run is a residual Tversky baseline with **Dice 0.5167**, while the best MedPocket variant reaches **Dice 0.5060** with only **1.17% memory-parameter overhead**; however, MedPocket is competitive on average and slightly improves the matched rescue subset.

---

## Why this repository exists

Many medical segmentation papers present a new block and compare only best scores. MedPocketBench instead shows the full diagnostic picture:

- **best run vs mean/std performance**
- **baseline vs MedPocket**
- **loss sensitivity**
- **patch-size sensitivity**
- **seed variability**
- **parameter overhead**
- **runtime**
- **qualitative error maps**

This makes the benchmark useful even when the new method does not dominate every leaderboard cell.

---

## Method: What is MedPocket?

MedPocket is a lightweight memory-conditioning module inserted into a 3D segmentation backbone.

At a high level:

```text
3D segmentation backbone
        +
small learnable memory vector
        +
conditioning operator
        ↓
conditioned feature representation
        ↓
segmentation mask
````

The benchmark evaluates three conditioning mechanisms:

| Conditioning | Idea                                                |
| ------------ | --------------------------------------------------- |
| `add`        | Adds a memory-derived bias to internal feature maps |
| `film`       | Applies FiLM-style feature modulation               |
| `film_add`   | Combines additive and FiLM-style conditioning       |

The memory module is intentionally small. The best MedPocket run uses **1.17% memory overhead**, making it a parameter-efficient alternative to simply scaling the backbone.

---

## Benchmark design

The benchmark covers the following axes:

| Axis             | Values                              |
| ---------------- | ----------------------------------- |
| Method           | `baseline`, `medpocket`             |
| Backbone block   | `plain`, `res`                      |
| Loss             | `dice_bce`, `focal_dice`, `tversky` |
| Conditioning     | `none`, `add`, `film`, `film_add`   |
| Memory dimension | `8`, `16`, `32`, `64`, `128`        |
| Patch size       | `48³`, `64³`, `80³`                 |
| Seeds            | `42`, `43`, `44`                    |
| SE block         | `0`, `1`                            |

Completed benchmark status:

| Metric                    |     Value |
| ------------------------- | --------: |
| Run directories           |       739 |
| Completed runs            |       738 |
| Failed runs               |         0 |
| Full plan completed       | 678 / 678 |
| Workshop rescue completed |   33 / 33 |

---

## Key quantitative results

| Setting                   |   n | Best Dice | Mean Dice |    Std | Best IoU | Best run                                              |
| ------------------------- | --: | --------: | --------: | -----: | -------: | ----------------------------------------------------- |
| All baselines             | 131 |    0.5167 |    0.4272 | 0.0489 |   0.3885 | `full_base_48,48,48_res_se0_tversky_s42`              |
| All MedPocket             | 607 |    0.5060 |    0.4375 | 0.0345 |   0.3787 | `rescue_many_mp_res_se0_film_add_d16_tversky_s42`     |
| Baseline + Tversky        |  39 |    0.5167 |    0.4488 | 0.0278 |   0.3885 | `full_base_48,48,48_res_se0_tversky_s42`              |
| MedPocket + Tversky       |  50 |    0.5060 |    0.4806 | 0.0141 |   0.3787 | `rescue_many_mp_res_se0_film_add_d16_tversky_s42`     |
| Workshop rescue baseline  |   6 |    0.4873 |    0.4756 | 0.0130 |   0.3556 | `workshop_rescue_base_res_se0_tversky_s42`            |
| Workshop rescue MedPocket |  27 |    0.4952 |    0.4778 | 0.0131 |   0.3375 | `workshop_rescue_mp_res_se0_film_add_d32_tversky_s42` |

### Best-run gaps

| Comparison                                     |   Difference |
| ---------------------------------------------- | -----------: |
| Best MedPocket - best baseline                 | -0.0107 Dice |
| Best rescue MedPocket - best rescue baseline   | +0.0078 Dice |
| Mean rescue MedPocket - mean rescue baseline   | +0.0022 Dice |
| Mean MedPocket+Tversky - mean baseline+Tversky | +0.0318 Dice |

---

## Main finding

MedPocketBench does **not** support the claim that MedPocket universally beats every baseline.

It supports a more honest and useful conclusion:

> Compact memory conditioning is competitive, often stable in Tversky regimes, and can slightly improve matched rescue settings, but its gains are conditional. Loss choice and patch size can matter more than the method label alone.

Measured protocol sensitivity:

| Factor            | Range of mean Dice |
| ----------------- | -----------------: |
| Patch size        |             0.0604 |
| Loss              |             0.0357 |
| Memory dimension  |             0.0151 |
| Conditioning type |             0.0122 |
| SE block          |             0.0115 |
| Method label      |             0.0104 |
| Backbone block    |             0.0024 |

This is the central diagnostic message of the benchmark.

---

## Repository structure

```text
MedPocket/
├── scripts/
│   ├── medpocket_existing_colon_full.py
│   ├── build_master_results.py
│   ├── build_all_stats_md.py
│   ├── build_benchmark_paper_pack_md.py
│   ├── build_framing_metrics_md.py
│   ├── make_wow_plots.py
│   ├── make_qualitive_plots.py
│   └── ...
│
├── results/
│   ├── master/
│   │   ├── master_results.csv
│   │   └── ALL_STATS.md
│   ├── paper_pack/
│   │   ├── MEDPOCKETBENCH_PAPER_PACK.md
│   │   └── FRAMING_METRICS.md
│   ├── plans/
│   └── runs/
│
├── PLOTS_WOW/
│   ├── 01_main_benchmark_scorecard.png
│   ├── 02_protocol_sensitivity_lollipop.png
│   ├── 03_loss_backbone_regimes.png
│   ├── 04_matched_rescue_comparison.png
│   ├── 05_accuracy_overhead_landscape.png
│   ├── 06_top_compact_medpocket.png
│   ├── 07_seed_stability_minmax.png
│   ├── 08_benchmark_coverage_dashboard.png
│   ├── 09_loss_distribution_violin.png
│   └── 10_gap_story_medpocket_vs_baseline.png
│
├── PLOTS_QUALITIVE/
│   ├── 00_baseline_vs_medpocket_qualitative.png
│   ├── 01_panel_global_best_baseline.png
│   ├── 01_panel_best_medpocket.png
│   ├── 02_medpocket_probability_showcase.png
│   └── QUALITIVE_SUMMARY.md
│
├── reports/
├── EXPORT_MANIFEST.md
└── README.md
```

Note: the folder name `PLOTS_QUALITIVE` is preserved as exported from the experiment directory.

---

## Figures

### Quantitative benchmark plots

The `PLOTS_WOW/` folder contains paper-ready quantitative figures:

| Figure                               | Purpose                                             |
| ------------------------------------ | --------------------------------------------------- |
| `01_main_benchmark_scorecard`        | Best vs mean Dice across global and matched subsets |
| `02_protocol_sensitivity_lollipop`   | Which protocol factors move Dice the most           |
| `03_loss_backbone_regimes`           | Best loss/backbone/method regimes                   |
| `04_matched_rescue_comparison`       | Matched rescue subset comparison                    |
| `05_accuracy_overhead_landscape`     | Dice vs memory overhead                             |
| `06_top_compact_medpocket`           | Best MedPocket variants under low overhead          |
| `07_seed_stability_minmax`           | Seed-stable operating points                        |
| `08_benchmark_coverage_dashboard`    | Benchmark coverage summary                          |
| `09_loss_distribution_violin`        | Dice distributions by loss                          |
| `10_gap_story_medpocket_vs_baseline` | Where MedPocket wins and where it does not          |

### Qualitative CT panels

The `PLOTS_QUALITIVE/` folder contains visual panels with:

* CT crop
* ground-truth tumor mask
* baseline prediction
* MedPocket prediction
* error map
* probability heatmap

Error map convention:

| Color | Meaning        |
| ----- | -------------- |
| Green | true positive  |
| Red   | false positive |
| Blue  | false negative |

These panels are intended to show not only whether Dice changes, but how the segmentation errors look.

---

## Reproducing the reports

The raw MSD data and cached `.npz` volumes are not included in this repository. After placing MSD Task10 Colon data in the expected local path, the main scripts can be used as follows.

### Build aggregate results

```bash
cd /home/tahiti/MedPocket
python scripts/build_master_results.py
python scripts/build_all_stats_md.py --refresh-master
```

### Build benchmark paper pack

```bash
python scripts/build_benchmark_paper_pack_md.py
```

Output:

```text
results/paper_pack/MEDPOCKETBENCH_PAPER_PACK.md
```

### Build framing metrics

```bash
python scripts/build_framing_metrics_md.py --refresh-master
```

Output:

```text
results/paper_pack/FRAMING_METRICS.md
```

### Generate quantitative plots

```bash
python scripts/make_wow_plots.py
```

Output:

```text
PLOTS_WOW/
```

### Generate qualitative panels

```bash
python scripts/make_qualitive_plots.py
```

Output:

```text
PLOTS_QUALITIVE/
```

---

## Data policy

This repository intentionally excludes:

* raw MSD data
* cached medical volumes
* NIfTI files
* NumPy cache files
* trained model checkpoints
* large archives
* tensorboard event dumps

Excluded file types include:

```text
*.nii
*.nii.gz
*.npz
*.npy
*.pt
*.pth
*.ckpt
*.safetensors
*.zip
*.tar
*.tar.gz
```

Only lightweight scripts, logs, CSV/Markdown summaries, and paper-ready figures are included.

---

## Interpretation guide

Use the results carefully.

### Supported claims

* MedPocket is competitive with strong residual/Tversky baselines.
* MedPocket can improve mean performance in the Tversky subset.
* MedPocket slightly improves the matched rescue subset.
* Compact memory conditioning can work with low parameter overhead.
* Loss and patch size are major drivers of performance.
* Benchmark-style reporting is necessary for this problem.

### Unsupported claims

* MedPocket is universally better than all baselines.
* MedPocket is a state-of-the-art replacement for nnU-Net.
* Memory conditioning matters more than loss or patch size.
* A single best-run result is sufficient to evaluate this family of methods.

---

## Suggested paper framing

A safe and honest title:

> **MedPocketBench: Benchmarking Parameter-Efficient Memory Conditioning for 3D Colon Tumor Segmentation**

Suggested contribution statement:

1. We introduce **MedPocketBench**, a controlled benchmark for compact memory-conditioned 3D segmentation on MSD Task10 Colon.
2. We evaluate 738 completed runs across backbone, loss, patch size, conditioning mechanism, memory dimension, SE setting, and seed.
3. We show that the strongest single run remains a residual Tversky baseline, while the best MedPocket variant reaches near-best performance with 1.17% memory overhead.
4. We provide benchmark diagnostics showing that patch size and loss can affect performance more strongly than the memory-conditioning method itself.


