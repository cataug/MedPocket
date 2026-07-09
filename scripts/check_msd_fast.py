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
