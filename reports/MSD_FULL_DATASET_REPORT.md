# Medical Segmentation Decathlon Dataset Report

Generated: `2026-06-15 14:14:51`

Project root: `/home/tahiti/MedPocket`
Tasks root: `/home/tahiti/MedPocket/data/msd/tasks`
Nibabel available: `False`

## Overall Summary

Total task folders found: **1**

Total training images: **252**
Total training labels: **252**
Total test images: **128**

## Compact Task Table

| Task | Name | Modality | Labels | Train images | Train labels | Test images | Pair status |
|---|---|---|---|---:|---:|---:|---|
| Task10_Colon | Colon | 0: CT | 0: background; 1: colon cancer primaries | 252 | 252 | 128 | OK |

## Detailed Per-Task Description

### Task10_Colon — Colon

- Path: `/home/tahiti/MedPocket/data/msd/tasks/Task10_Colon`
- Real path: `/home/tahiti/ECCV_DATASETS/18_MedicalSegmentationDecathlon/extracted/Task10_Colon`
- Dataset JSON: `True`
- Description: Colon Cancer segmentation
- Tensor image size: `3D`
- Modality: `0: CT`
- Labels: `0: background; 1: colon cancer primaries`
- numTraining in dataset.json: `126`
- numTest in dataset.json: `64`
- Found training images: **252**
- Found training labels: **252**
- Found test images: **128**
- Image-label pair status: **OK**
- Missing label files: **0**
- Reference:  Memorial Sloan Kettering Cancer Center
- Licence: CC-BY-SA 4.0
- Release: 1.0 06/08/2018

#### Example files

- Example train image: `/home/tahiti/MedPocket/data/msd/tasks/Task10_Colon/imagesTr/._colon_001.nii.gz`
  - shape: `nibabel_not_installed`
  - spacing: `nibabel_not_installed`
- Example train label: `/home/tahiti/MedPocket/data/msd/tasks/Task10_Colon/labelsTr/._colon_001.nii.gz`
  - shape: `nibabel_not_installed`
  - spacing: `nibabel_not_installed`
- Example test image: `/home/tahiti/MedPocket/data/msd/tasks/Task10_Colon/imagesTs/._colon_003.nii.gz`
  - shape: `nibabel_not_installed`
  - spacing: `nibabel_not_installed`

## Recommended Use in MedPocket

This dataset can be used as a heterogeneous multi-task 3D medical segmentation benchmark.
Each MSD task corresponds to a different anatomical target, modality, or segmentation difficulty.

Recommended MedPocket formulation:

```text
3D volume + task/organ memory token -> shared encoder -> task-conditioned decoder -> segmentation mask
```

Recommended metrics:

- Dice score
- HD95
- parameter count
- VRAM
- inference time per volume
- task-memory overhead

Recommended ablations:

- shared model without task memory
- fixed task embeddings
- learnable organ memory
- memory dimensions 16, 32, 64, 128
- task-specific decoder vs shared decoder
