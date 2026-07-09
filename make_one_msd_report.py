from pathlib import Path
import json
import csv
import os
import sys
from datetime import datetime

ROOT = Path("/home/tahiti/MedPocket")
TASKS_ROOT = ROOT / "data" / "msd" / "tasks"
REPORT_DIR = ROOT / "reports"
REPORT_DIR.mkdir(parents=True, exist_ok=True)

OUT_MD = REPORT_DIR / "MSD_FULL_DATASET_REPORT.md"
OUT_CSV = REPORT_DIR / "MSD_FULL_DATASET_TABLE.csv"

try:
    import nibabel as nib
    HAS_NIB = True
except Exception:
    HAS_NIB = False


def read_json(path: Path):
    if not path.exists():
        return None
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        try:
            return json.loads(path.read_text())
        except Exception as e:
            return {"__error__": repr(e)}


def list_nii(folder: Path):
    if not folder.exists():
        return []
    return sorted(folder.glob("*.nii.gz"))


def get_nii_info(path: Path):
    if not HAS_NIB:
        return {
            "shape": "nibabel_not_installed",
            "spacing": "nibabel_not_installed",
        }

    try:
        img = nib.load(str(path))
        shape = tuple(int(x) for x in img.shape)
        spacing = tuple(round(float(x), 4) for x in img.header.get_zooms())
        return {
            "shape": str(shape),
            "spacing": str(spacing),
        }
    except Exception as e:
        return {
            "shape": f"read_error={repr(e)}",
            "spacing": f"read_error={repr(e)}",
        }


def md_escape(x):
    if x is None:
        return ""
    return str(x).replace("|", "\\|").replace("\n", " ")


def format_labels(labels):
    if labels is None:
        return "not specified"
    if isinstance(labels, dict):
        parts = []
        for k, v in labels.items():
            parts.append(f"{k}: {v}")
        return "; ".join(parts)
    return str(labels)


def format_modality(modality):
    if modality is None:
        return "not specified"
    if isinstance(modality, dict):
        parts = []
        for k, v in modality.items():
            parts.append(f"{k}: {v}")
        return "; ".join(parts)
    return str(modality)


def find_tasks():
    if not TASKS_ROOT.exists():
        return []
    return sorted([p for p in TASKS_ROOT.glob("Task*") if p.exists()])


def main():
    lines = []
    table_rows = []

    lines.append("# Medical Segmentation Decathlon Dataset Report")
    lines.append("")
    lines.append(f"Generated: `{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}`")
    lines.append("")
    lines.append(f"Project root: `{ROOT}`")
    lines.append(f"Tasks root: `{TASKS_ROOT}`")
    lines.append(f"Nibabel available: `{HAS_NIB}`")
    lines.append("")

    if not TASKS_ROOT.exists():
        lines.append("## ERROR")
        lines.append("")
        lines.append(f"Tasks folder does not exist: `{TASKS_ROOT}`")
        OUT_MD.write_text("\n".join(lines), encoding="utf-8")
        print(f"ERROR: no tasks folder: {TASKS_ROOT}")
        print(f"Report saved: {OUT_MD}")
        sys.exit(1)

    tasks = find_tasks()

    lines.append("## Overall Summary")
    lines.append("")
    lines.append(f"Total task folders found: **{len(tasks)}**")
    lines.append("")

    total_train_img = 0
    total_train_lab = 0
    total_test_img = 0

    for task_dir in tasks:
        imagesTr = task_dir / "imagesTr"
        labelsTr = task_dir / "labelsTr"
        imagesTs = task_dir / "imagesTs"
        dataset_json = task_dir / "dataset.json"

        train_imgs = list_nii(imagesTr)
        train_labs = list_nii(labelsTr)
        test_imgs = list_nii(imagesTs)

        total_train_img += len(train_imgs)
        total_train_lab += len(train_labs)
        total_test_img += len(test_imgs)

    lines.append(f"Total training images: **{total_train_img}**")
    lines.append(f"Total training labels: **{total_train_lab}**")
    lines.append(f"Total test images: **{total_test_img}**")
    lines.append("")

    lines.append("## Compact Task Table")
    lines.append("")
    lines.append("| Task | Name | Modality | Labels | Train images | Train labels | Test images | Pair status |")
    lines.append("|---|---|---|---|---:|---:|---:|---|")

    for task_dir in tasks:
        task_folder = task_dir.name
        imagesTr = task_dir / "imagesTr"
        labelsTr = task_dir / "labelsTr"
        imagesTs = task_dir / "imagesTs"
        dataset_json = task_dir / "dataset.json"

        data = read_json(dataset_json) or {}

        task_name = data.get("name", task_folder) if isinstance(data, dict) else task_folder
        description = data.get("description", "") if isinstance(data, dict) else ""
        modality = data.get("modality", None) if isinstance(data, dict) else None
        labels = data.get("labels", None) if isinstance(data, dict) else None
        tensor_size = data.get("tensorImageSize", "") if isinstance(data, dict) else ""
        reference = data.get("reference", "") if isinstance(data, dict) else ""
        licence = data.get("licence", data.get("license", "")) if isinstance(data, dict) else ""
        release = data.get("release", "") if isinstance(data, dict) else ""
        num_training_json = data.get("numTraining", "") if isinstance(data, dict) else ""
        num_test_json = data.get("numTest", "") if isinstance(data, dict) else ""

        train_imgs = list_nii(imagesTr)
        train_labs = list_nii(labelsTr)
        test_imgs = list_nii(imagesTs)

        label_names = {p.name for p in train_labs}
        missing_labels = [p.name for p in train_imgs if p.name not in label_names]
        pair_status = "OK" if len(train_imgs) == len(train_labs) and not missing_labels else f"BAD: missing {len(missing_labels)}"

        modality_str = format_modality(modality)
        labels_str = format_labels(labels)

        lines.append(
            f"| {md_escape(task_folder)} | {md_escape(task_name)} | {md_escape(modality_str)} | "
            f"{md_escape(labels_str)} | {len(train_imgs)} | {len(train_labs)} | {len(test_imgs)} | {pair_status} |"
        )

        table_rows.append({
            "task_folder": task_folder,
            "task_name": task_name,
            "description": description,
            "modality": modality_str,
            "labels": labels_str,
            "tensorImageSize": tensor_size,
            "numTraining_json": num_training_json,
            "numTest_json": num_test_json,
            "train_images_found": len(train_imgs),
            "train_labels_found": len(train_labs),
            "test_images_found": len(test_imgs),
            "pair_status": pair_status,
            "missing_labels_count": len(missing_labels),
            "dataset_json_exists": dataset_json.exists(),
            "reference": reference,
            "licence": licence,
            "release": release,
            "task_path": str(task_dir),
            "real_task_path": str(task_dir.resolve()),
        })

    lines.append("")
    lines.append("## Detailed Per-Task Description")
    lines.append("")

    for task_dir in tasks:
        task_folder = task_dir.name
        imagesTr = task_dir / "imagesTr"
        labelsTr = task_dir / "labelsTr"
        imagesTs = task_dir / "imagesTs"
        dataset_json = task_dir / "dataset.json"

        data = read_json(dataset_json) or {}

        train_imgs = list_nii(imagesTr)
        train_labs = list_nii(labelsTr)
        test_imgs = list_nii(imagesTs)

        task_name = data.get("name", task_folder) if isinstance(data, dict) else task_folder
        description = data.get("description", "") if isinstance(data, dict) else ""
        modality = data.get("modality", None) if isinstance(data, dict) else None
        labels = data.get("labels", None) if isinstance(data, dict) else None
        tensor_size = data.get("tensorImageSize", "") if isinstance(data, dict) else ""
        reference = data.get("reference", "") if isinstance(data, dict) else ""
        licence = data.get("licence", data.get("license", "")) if isinstance(data, dict) else ""
        release = data.get("release", "") if isinstance(data, dict) else ""
        num_training_json = data.get("numTraining", "") if isinstance(data, dict) else ""
        num_test_json = data.get("numTest", "") if isinstance(data, dict) else ""

        label_names = {p.name for p in train_labs}
        missing_labels = [p.name for p in train_imgs if p.name not in label_names]

        lines.append(f"### {task_folder} — {task_name}")
        lines.append("")
        lines.append(f"- Path: `{task_dir}`")
        lines.append(f"- Real path: `{task_dir.resolve()}`")
        lines.append(f"- Dataset JSON: `{dataset_json.exists()}`")
        lines.append(f"- Description: {description if description else 'not specified'}")
        lines.append(f"- Tensor image size: `{tensor_size if tensor_size else 'not specified'}`")
        lines.append(f"- Modality: `{format_modality(modality)}`")
        lines.append(f"- Labels: `{format_labels(labels)}`")
        lines.append(f"- numTraining in dataset.json: `{num_training_json}`")
        lines.append(f"- numTest in dataset.json: `{num_test_json}`")
        lines.append(f"- Found training images: **{len(train_imgs)}**")
        lines.append(f"- Found training labels: **{len(train_labs)}**")
        lines.append(f"- Found test images: **{len(test_imgs)}**")
        lines.append(f"- Image-label pair status: **{'OK' if not missing_labels and len(train_imgs)==len(train_labs) else 'BAD'}**")
        lines.append(f"- Missing label files: **{len(missing_labels)}**")
        if reference:
            lines.append(f"- Reference: {reference}")
        if licence:
            lines.append(f"- Licence: {licence}")
        if release:
            lines.append(f"- Release: {release}")
        lines.append("")

        lines.append("#### Example files")
        lines.append("")
        if train_imgs:
            lines.append(f"- Example train image: `{train_imgs[0]}`")
            info = get_nii_info(train_imgs[0])
            lines.append(f"  - shape: `{info['shape']}`")
            lines.append(f"  - spacing: `{info['spacing']}`")
        else:
            lines.append("- Example train image: not found")

        if train_labs:
            lines.append(f"- Example train label: `{train_labs[0]}`")
            info = get_nii_info(train_labs[0])
            lines.append(f"  - shape: `{info['shape']}`")
            lines.append(f"  - spacing: `{info['spacing']}`")
        else:
            lines.append("- Example train label: not found")

        if test_imgs:
            lines.append(f"- Example test image: `{test_imgs[0]}`")
            info = get_nii_info(test_imgs[0])
            lines.append(f"  - shape: `{info['shape']}`")
            lines.append(f"  - spacing: `{info['spacing']}`")
        else:
            lines.append("- Example test image: not found")

        if missing_labels[:20]:
            lines.append("")
            lines.append("#### First missing labels")
            lines.append("")
            for m in missing_labels[:20]:
                lines.append(f"- `{m}`")

        lines.append("")

    lines.append("## Recommended Use in MedPocket")
    lines.append("")
    lines.append("This dataset can be used as a heterogeneous multi-task 3D medical segmentation benchmark.")
    lines.append("Each MSD task corresponds to a different anatomical target, modality, or segmentation difficulty.")
    lines.append("")
    lines.append("Recommended MedPocket formulation:")
    lines.append("")
    lines.append("```text")
    lines.append("3D volume + task/organ memory token -> shared encoder -> task-conditioned decoder -> segmentation mask")
    lines.append("```")
    lines.append("")
    lines.append("Recommended metrics:")
    lines.append("")
    lines.append("- Dice score")
    lines.append("- HD95")
    lines.append("- parameter count")
    lines.append("- VRAM")
    lines.append("- inference time per volume")
    lines.append("- task-memory overhead")
    lines.append("")
    lines.append("Recommended ablations:")
    lines.append("")
    lines.append("- shared model without task memory")
    lines.append("- fixed task embeddings")
    lines.append("- learnable organ memory")
    lines.append("- memory dimensions 16, 32, 64, 128")
    lines.append("- task-specific decoder vs shared decoder")
    lines.append("")

    with OUT_CSV.open("w", newline="", encoding="utf-8") as f:
        fieldnames = [
            "task_folder",
            "task_name",
            "description",
            "modality",
            "labels",
            "tensorImageSize",
            "numTraining_json",
            "numTest_json",
            "train_images_found",
            "train_labels_found",
            "test_images_found",
            "pair_status",
            "missing_labels_count",
            "dataset_json_exists",
            "reference",
            "licence",
            "release",
            "task_path",
            "real_task_path",
        ]
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(table_rows)

    OUT_MD.write_text("\n".join(lines), encoding="utf-8")

    print("=" * 100)
    print("DONE")
    print("Main report:")
    print(OUT_MD)
    print("CSV table:")
    print(OUT_CSV)
    print("=" * 100)

    print("\nCompact table preview:\n")
    for row in table_rows:
        print(
            f"{row['task_folder']:25s} "
            f"train={row['train_images_found']:4d} "
            f"labels={row['train_labels_found']:4d} "
            f"test={row['test_images_found']:4d} "
            f"modality={row['modality']} "
            f"labels={row['labels']}"
        )


if __name__ == "__main__":
    main()
