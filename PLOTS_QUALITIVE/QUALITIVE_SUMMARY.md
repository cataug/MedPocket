# Qualitative plots summary

- output_dir: `/home/tahiti/MedPocket/PLOTS_QUALITIVE`
- device: `cuda`
- threshold: `0.5`

## Selected runs

| label | run_name |
|---|---|
| global_best_baseline | `full_base_48,48,48_res_se0_tversky_s42` |
| best_medpocket | `rescue_many_mp_res_se0_film_add_d16_tversky_s42` |
| rescue_best_baseline | `workshop_rescue_base_res_se0_tversky_s42` |
| rescue_best_medpocket | `workshop_rescue_mp_res_se0_film_add_d32_tversky_s42` |

## Selected cases

| case_id | split | fg_voxels | max_slice_area | shape |
|---|---:|---:|---:|---|
| `colon_129` |  | 148106 | 1847 | `(512, 512, 99)` |
| `colon_066` |  | 15824 | 435 | `(512, 512, 92)` |
| `colon_008` |  | 8744 | 259 | `(512, 512, 149)` |
| `colon_193` |  | 9079 | 146 | `(512, 512, 124)` |
| `colon_176` |  | 359 | 28 | `(512, 512, 113)` |

## Baseline vs MedPocket patch metrics

| case_id | baseline_dice | medpocket_dice | delta | baseline_iou | medpocket_iou |
|---|---:|---:|---:|---:|---:|
| `colon_129` | 0.4652 | 0.0412 | -0.4240 | 0.3031 | 0.0210 |
| `colon_066` | 0.2234 | 0.0156 | -0.2078 | 0.1257 | 0.0079 |
| `colon_008` | 0.1466 | 0.0460 | -0.1005 | 0.0791 | 0.0236 |
| `colon_193` | 0.0981 | 0.0108 | -0.0874 | 0.0516 | 0.0054 |
| `colon_176` | 0.0065 | 0.0111 | +0.0046 | 0.0033 | 0.0056 |

## Per-model patch metrics

| run_label | case_id | dice | iou | slice_z | fg_voxels_patch | pred_voxels_patch |
|---|---|---:|---:|---:|---:|---:|
| global_best_baseline | `colon_129` | 0.4652 | 0.3031 | 1 | 35401 | 88619 |
| global_best_baseline | `colon_066` | 0.2234 | 0.1257 | 24 | 13576 | 90988 |
| global_best_baseline | `colon_008` | 0.1466 | 0.0791 | 31 | 8475 | 90192 |
| global_best_baseline | `colon_193` | 0.0981 | 0.0516 | 1 | 5316 | 88732 |
| global_best_baseline | `colon_176` | 0.0065 | 0.0033 | 21 | 359 | 86392 |
| best_medpocket | `colon_129` | 0.0412 | 0.0210 | 1 | 35401 | 7381 |
| best_medpocket | `colon_066` | 0.0156 | 0.0079 | 24 | 13576 | 7470 |
| best_medpocket | `colon_008` | 0.0460 | 0.0236 | 31 | 8475 | 6858 |
| best_medpocket | `colon_193` | 0.0108 | 0.0054 | 1 | 5316 | 8076 |
| best_medpocket | `colon_176` | 0.0111 | 0.0056 | 21 | 359 | 10073 |
| rescue_best_baseline | `colon_129` | 0.4650 | 0.3030 | 1 | 35401 | 104844 |
| rescue_best_baseline | `colon_066` | 0.2137 | 0.1196 | 24 | 13576 | 104105 |
| rescue_best_baseline | `colon_008` | 0.1364 | 0.0732 | 31 | 8475 | 104251 |
| rescue_best_baseline | `colon_193` | 0.0919 | 0.0481 | 1 | 5316 | 103557 |
| rescue_best_baseline | `colon_176` | 0.0067 | 0.0034 | 21 | 359 | 103613 |
| rescue_best_medpocket | `colon_129` | 0.4888 | 0.3234 | 1 | 35401 | 105893 |
| rescue_best_medpocket | `colon_066` | 0.2252 | 0.1269 | 24 | 13576 | 105696 |
| rescue_best_medpocket | `colon_008` | 0.1468 | 0.0792 | 31 | 8475 | 105168 |
| rescue_best_medpocket | `colon_193` | 0.0928 | 0.0487 | 1 | 5316 | 105733 |
| rescue_best_medpocket | `colon_176` | 0.0069 | 0.0035 | 21 | 359 | 103570 |

## Files

- `/home/tahiti/MedPocket/PLOTS_QUALITIVE/00_baseline_vs_medpocket_qualitative.png`
- `/home/tahiti/MedPocket/PLOTS_QUALITIVE/01_panel_best_medpocket.png`
- `/home/tahiti/MedPocket/PLOTS_QUALITIVE/01_panel_global_best_baseline.png`
- `/home/tahiti/MedPocket/PLOTS_QUALITIVE/01_panel_rescue_best_baseline.png`
- `/home/tahiti/MedPocket/PLOTS_QUALITIVE/01_panel_rescue_best_medpocket.png`
- `/home/tahiti/MedPocket/PLOTS_QUALITIVE/02_medpocket_probability_showcase.png`
- `/home/tahiti/MedPocket/PLOTS_QUALITIVE/CONTACT_SHEET_QUALITIVE.png`
