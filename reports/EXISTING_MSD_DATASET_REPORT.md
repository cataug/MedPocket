# Existing MSD Dataset Report

Generated: `2026-06-15 14:26:27`

This report uses only the dataset physically present in `/home/tahiti/MedPocket/data/msd/tasks`.
No additional MSD tasks were downloaded.

Total task folders: **1**
Total manifest rows: **190**

| Task | Name | Modality | Labels | ImagesTr | LabelsTr | Train | Val | Test | Missing labels |
|---|---|---|---|---:|---:|---:|---:|---:|---:|
| Task10_Colon | Colon | `{"0": "CT"}` | `{"0": "background", "1": "colon cancer primaries"}` | 126 | 126 | 101 | 25 | 64 | 0 |

## Files

- Manifest: `/home/tahiti/MedPocket/data/msd/splits/existing_msd_clean_manifest.csv`
- Summary CSV: `/home/tahiti/MedPocket/reports/existing_msd_clean_summary.csv`

## Notes

- Files starting with `._` were removed/ignored because they are macOS AppleDouble metadata files, not valid NIfTI volumes.
- The current experiment plan must use only the tasks listed above.