from pathlib import Path
import json
import csv
import random
from datetime import datetime

ROOT = Path("/home/tahiti/MedPocket")
TASKS = ROOT / "data/msd/tasks"
SPLITS = ROOT / "data/msd/splits"
REPORTS = ROOT / "reports"
SPLITS.mkdir(parents=True, exist_ok=True)
REPORTS.mkdir(parents=True, exist_ok=True)

MANIFEST = SPLITS / "existing_msd_clean_manifest.csv"
SUMMARY = REPORTS / "existing_msd_clean_summary.csv"
MD = REPORTS / "EXISTING_MSD_DATASET_REPORT.md"

VAL_FRAC = 0.2
SEED = 42
rng = random.Random(SEED)

def valid_nii(p: Path) -> bool:
    return p.name.endswith(".nii.gz") and not p.name.startswith("._")

def read_json(p: Path):
    if not p.exists():
        return {}
    try:
        return json.loads(p.read_text(encoding="utf-8"))
    except Exception as e:
        return {"json_error": repr(e)}

task_dirs = sorted([p for p in TASKS.glob("Task*") if p.is_dir() and not p.is_symlink()])

rows = []
summary = []

for task_id, td in enumerate(task_dirs):
    js = read_json(td / "dataset.json")
    task_name = js.get("name", td.name)
    modality = js.get("modality", {})
    labels = js.get("labels", {})

    imagesTr = td / "imagesTr"
    labelsTr = td / "labelsTr"
    imagesTs = td / "imagesTs"

    imgs = sorted([p for p in imagesTr.glob("*.nii.gz") if valid_nii(p)]) if imagesTr.exists() else []
    labs = sorted([p for p in labelsTr.glob("*.nii.gz") if valid_nii(p)]) if labelsTr.exists() else []
    tests = sorted([p for p in imagesTs.glob("*.nii.gz") if valid_nii(p)]) if imagesTs.exists() else []

    lab_map = {p.name: p for p in labs}
    pairs = []
    missing = []

    for img in imgs:
        lab = lab_map.get(img.name)
        if lab is None:
            missing.append(img.name)
        else:
            pairs.append((img, lab))

    rng.shuffle(pairs)
    n_val = max(1, int(len(pairs) * VAL_FRAC)) if len(pairs) >= 5 else 0
    val_pairs = pairs[:n_val]
    train_pairs = pairs[n_val:]

    for split, pp in [("train", train_pairs), ("val", val_pairs)]:
        for img, lab in pp:
            rows.append({
                "task_id": task_id,
                "task_folder": td.name,
                "task_name": task_name,
                "split": split,
                "case_id": img.name.replace(".nii.gz", ""),
                "image_path": str(img),
                "label_path": str(lab),
                "has_label": True,
                "modality": json.dumps(modality, ensure_ascii=False),
                "labels": json.dumps(labels, ensure_ascii=False),
            })

    for img in tests:
        rows.append({
            "task_id": task_id,
            "task_folder": td.name,
            "task_name": task_name,
            "split": "test",
            "case_id": img.name.replace(".nii.gz", ""),
            "image_path": str(img),
            "label_path": "",
            "has_label": False,
            "modality": json.dumps(modality, ensure_ascii=False),
            "labels": json.dumps(labels, ensure_ascii=False),
        })

    summary.append({
        "task_id": task_id,
        "task_folder": td.name,
        "task_name": task_name,
        "modality": json.dumps(modality, ensure_ascii=False),
        "labels": json.dumps(labels, ensure_ascii=False),
        "imagesTr": len(imgs),
        "labelsTr": len(labs),
        "paired": len(pairs),
        "train_split": len(train_pairs),
        "val_split": len(val_pairs),
        "imagesTs": len(tests),
        "missing_labels": len(missing),
        "path": str(td),
    })

with MANIFEST.open("w", newline="", encoding="utf-8") as f:
    fieldnames = [
        "task_id", "task_folder", "task_name", "split", "case_id",
        "image_path", "label_path", "has_label", "modality", "labels"
    ]
    w = csv.DictWriter(f, fieldnames=fieldnames)
    w.writeheader()
    w.writerows(rows)

with SUMMARY.open("w", newline="", encoding="utf-8") as f:
    fieldnames = [
        "task_id", "task_folder", "task_name", "modality", "labels",
        "imagesTr", "labelsTr", "paired", "train_split", "val_split",
        "imagesTs", "missing_labels", "path"
    ]
    w = csv.DictWriter(f, fieldnames=fieldnames)
    w.writeheader()
    w.writerows(summary)

lines = []
lines.append("# Existing MSD Dataset Report")
lines.append("")
lines.append(f"Generated: `{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}`")
lines.append("")
lines.append("This report uses only the dataset physically present in `/home/tahiti/MedPocket/data/msd/tasks`.")
lines.append("No additional MSD tasks were downloaded.")
lines.append("")
lines.append(f"Total task folders: **{len(summary)}**")
lines.append(f"Total manifest rows: **{len(rows)}**")
lines.append("")
lines.append("| Task | Name | Modality | Labels | ImagesTr | LabelsTr | Train | Val | Test | Missing labels |")
lines.append("|---|---|---|---|---:|---:|---:|---:|---:|---:|")

for s in summary:
    lines.append(
        f"| {s['task_folder']} | {s['task_name']} | `{s['modality']}` | `{s['labels']}` | "
        f"{s['imagesTr']} | {s['labelsTr']} | {s['train_split']} | {s['val_split']} | "
        f"{s['imagesTs']} | {s['missing_labels']} |"
    )

lines.append("")
lines.append("## Files")
lines.append("")
lines.append(f"- Manifest: `{MANIFEST}`")
lines.append(f"- Summary CSV: `{SUMMARY}`")
lines.append("")
lines.append("## Notes")
lines.append("")
lines.append("- Files starting with `._` were removed/ignored because they are macOS AppleDouble metadata files, not valid NIfTI volumes.")
lines.append("- The current experiment plan must use only the tasks listed above.")

MD.write_text("\n".join(lines), encoding="utf-8")

print("=" * 100)
print("DONE")
print("Tasks:", len(summary))
print("Manifest rows:", len(rows))
print("Manifest:", MANIFEST)
print("Summary:", SUMMARY)
print("Report:", MD)
print("=" * 100)
for s in summary:
    print(
        f"{s['task_folder']:25s} "
        f"imagesTr={s['imagesTr']:4d} labelsTr={s['labelsTr']:4d} "
        f"train={s['train_split']:4d} val={s['val_split']:4d} test={s['imagesTs']:4d} "
        f"labels={s['labels']}"
    )
