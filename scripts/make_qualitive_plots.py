#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import os
import re
import json
import math
import textwrap
import inspect
import importlib.util
from pathlib import Path
from collections import defaultdict

import numpy as np
import pandas as pd

import torch
import torch.nn as nn
import torch.nn.functional as F

import matplotlib.pyplot as plt
import matplotlib.patheffects as pe
from matplotlib.patches import FancyBboxPatch
from matplotlib.lines import Line2D


ROOT = Path("/home/tahiti/MedPocket")
MASTER = ROOT / "results/master/master_results.csv"
RUNS = ROOT / "results/runs"
CACHE = ROOT / "data/msd/cache_npz"
MANIFEST = ROOT / "data/msd/splits/existing_msd_clean_manifest.csv"
MAIN_SCRIPT = ROOT / "scripts/medpocket_existing_colon_full.py"

OUT = ROOT / "PLOTS_QUALITIVE"
OUT.mkdir(parents=True, exist_ok=True)

DEVICE = "cuda" if torch.cuda.is_available() else "cpu"
DPI = 300

PATCH_DEFAULT = (48, 48, 48)
N_CASES = 5
THRESH = 0.50

COL = {
    "gt": "#22c55e",
    "pred": "#f97316",
    "tp": "#22c55e",
    "fp": "#ef4444",
    "fn": "#2563eb",
    "baseline": "#334155",
    "medpocket": "#7c3aed",
    "accent": "#f97316",
    "dark": "#111827",
    "muted": "#64748b",
    "panel": "#f8fafc",
    "white": "#ffffff",
    "yellow": "#f59e0b",
    "cyan": "#06b6d4",
}


plt.rcParams.update({
    "figure.dpi": DPI,
    "savefig.dpi": DPI,
    "font.family": "DejaVu Sans",
    "font.size": 16,
    "axes.titlesize": 22,
    "axes.labelsize": 18,
    "xtick.labelsize": 13,
    "ytick.labelsize": 13,
    "figure.titlesize": 30,
    "axes.linewidth": 1.2,
})


# ----------------------------
# Utility
# ----------------------------

def sanitize_name(s):
    return re.sub(r"[^a-zA-Z0-9_.-]+", "_", str(s))


def short(s, n=32):
    s = str(s)
    return s if len(s) <= n else s[:n-1] + "…"


def savefig(fig, name):
    png = OUT / f"{name}.png"
    pdf = OUT / f"{name}.pdf"
    fig.savefig(png, bbox_inches="tight", facecolor="white")
    fig.savefig(pdf, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print("saved:", png)
    print("saved:", pdf)


def label_box(ax, x, y, text, color=COL["dark"], fontsize=13, ha="left", va="top", transform=None):
    if transform is None:
        transform = ax.transAxes
    ax.text(
        x, y, text,
        transform=transform,
        ha=ha, va=va,
        fontsize=fontsize,
        color=color,
        fontweight="bold",
        bbox=dict(
            boxstyle="round,pad=0.28,rounding_size=0.15",
            fc="white",
            ec=color,
            lw=1.7,
            alpha=0.96,
        ),
        path_effects=[pe.withSimplePatchShadow(offset=(1.5, -1.5), alpha=0.22)],
        zorder=30,
    )


def title_left(fig, title, subtitle=None):
    fig.text(0.015, 0.985, title, ha="left", va="top", fontsize=28, fontweight="heavy", color=COL["dark"])
    if subtitle:
        fig.text(0.015, 0.952, subtitle, ha="left", va="top", fontsize=15, color=COL["muted"])


def dice_iou(pred, gt, eps=1e-6):
    pred = pred.astype(bool)
    gt = gt.astype(bool)
    inter = np.logical_and(pred, gt).sum()
    ps = pred.sum()
    gs = gt.sum()
    union = np.logical_or(pred, gt).sum()
    dice = (2 * inter + eps) / (ps + gs + eps)
    iou = (inter + eps) / (union + eps)
    return float(dice), float(iou)


def robust_norm(x):
    x = np.asarray(x, dtype=np.float32)
    finite = np.isfinite(x)
    if not finite.any():
        return np.zeros_like(x, dtype=np.float32)
    lo, hi = np.percentile(x[finite], [1, 99])
    if hi <= lo:
        lo, hi = float(np.min(x[finite])), float(np.max(x[finite]))
    if hi <= lo:
        return np.zeros_like(x, dtype=np.float32)
    y = (x - lo) / (hi - lo)
    return np.clip(y, 0, 1).astype(np.float32)


def ensure_dhw(arr):
    arr = np.asarray(arr)
    arr = np.squeeze(arr)

    if arr.ndim == 2:
        arr = arr[None, :, :]
    elif arr.ndim == 3:
        pass
    elif arr.ndim == 4:
        # try remove channel dim
        if arr.shape[0] in [1, 2, 3]:
            arr = arr[0]
        elif arr.shape[-1] in [1, 2, 3]:
            arr = arr[..., 0]
        else:
            arr = np.squeeze(arr)
            if arr.ndim != 3:
                raise ValueError(f"Cannot convert 4D array to DHW: {arr.shape}")
    else:
        raise ValueError(f"Unsupported array ndim={arr.ndim}, shape={arr.shape}")

    return arr.astype(np.float32)


def get_npz_key(npz, candidates):
    keys = list(npz.keys())
    lower = {k.lower(): k for k in keys}

    for c in candidates:
        if c in keys:
            return c
        if c.lower() in lower:
            return lower[c.lower()]

    for k in keys:
        lk = k.lower()
        for c in candidates:
            if c.lower() in lk:
                return k

    return None


def pad_or_crop_3d(vol, center, patch):
    d, h, w = vol.shape
    pd, ph, pw = patch
    cz, cy, cx = center

    z0 = int(round(cz - pd / 2))
    y0 = int(round(cy - ph / 2))
    x0 = int(round(cx - pw / 2))

    z1 = z0 + pd
    y1 = y0 + ph
    x1 = x0 + pw

    src_z0, src_z1 = max(z0, 0), min(z1, d)
    src_y0, src_y1 = max(y0, 0), min(y1, h)
    src_x0, src_x1 = max(x0, 0), min(x1, w)

    dst_z0, dst_y0, dst_x0 = src_z0 - z0, src_y0 - y0, src_x0 - x0
    out = np.zeros((pd, ph, pw), dtype=vol.dtype)

    out[
        dst_z0:dst_z0 + (src_z1 - src_z0),
        dst_y0:dst_y0 + (src_y1 - src_y0),
        dst_x0:dst_x0 + (src_x1 - src_x0),
    ] = vol[src_z0:src_z1, src_y0:src_y1, src_x0:src_x1]

    return out


def positive_center(mask):
    mask = mask > 0
    if mask.any():
        zz, yy, xx = np.where(mask)
        return int(np.median(zz)), int(np.median(yy)), int(np.median(xx))

    d, h, w = mask.shape
    return d // 2, h // 2, w // 2


def best_slice(mask, prob=None):
    mask = mask > 0
    if mask.any():
        areas = mask.reshape(mask.shape[0], -1).sum(axis=1)
        return int(np.argmax(areas))
    if prob is not None:
        areas = prob.reshape(prob.shape[0], -1).sum(axis=1)
        return int(np.argmax(areas))
    return mask.shape[0] // 2


def parse_patch(s):
    if s is None:
        return PATCH_DEFAULT
    if isinstance(s, (list, tuple)) and len(s) == 3:
        return tuple(map(int, s))
    nums = re.findall(r"\d+", str(s))
    if len(nums) >= 3:
        return tuple(map(int, nums[:3]))
    return PATCH_DEFAULT


# ----------------------------
# Data loading
# ----------------------------

def list_npz_cases():
    paths = sorted(CACHE.glob("*.npz"))
    if not paths:
        raise FileNotFoundError(f"No npz files found in {CACHE}")

    manifest = None
    if MANIFEST.exists():
        try:
            manifest = pd.read_csv(MANIFEST)
        except Exception:
            manifest = None

    rows = []
    for p in paths:
        rows.append({
            "case_id": p.stem,
            "path": str(p),
            "split": "",
        })

    if manifest is not None and len(manifest):
        # try attach split and cache path if manifest has them
        for col in manifest.columns:
            if "cache" in col.lower() or "npz" in col.lower():
                cache_col = col
                break
        else:
            cache_col = None

        if cache_col:
            m = manifest.copy()
            m["_stem"] = m[cache_col].astype(str).map(lambda x: Path(x).stem)
            split_col = next((c for c in m.columns if c.lower() == "split"), None)
            split_map = dict(zip(m["_stem"], m[split_col].astype(str))) if split_col else {}
            for r in rows:
                if r["case_id"] in split_map:
                    r["split"] = split_map[r["case_id"]]

    return rows


def load_case(path):
    path = Path(path)
    npz = np.load(path, allow_pickle=True)

    image_key = get_npz_key(npz, ["image", "img", "vol", "volume", "ct", "x", "arr_0"])
    label_key = get_npz_key(npz, ["label", "mask", "seg", "target", "y", "arr_1"])

    if image_key is None:
        raise KeyError(f"No image-like key in {path}; keys={list(npz.keys())}")
    if label_key is None:
        raise KeyError(f"No label-like key in {path}; keys={list(npz.keys())}")

    image = ensure_dhw(npz[image_key])
    label = ensure_dhw(npz[label_key])
    label = (label > 0).astype(np.uint8)

    if image.shape != label.shape:
        # Try common transpose repair, otherwise fail clearly.
        if image.shape[::-1] == label.shape:
            image = image.transpose(2, 1, 0)
        else:
            raise ValueError(f"Image/label shape mismatch: image={image.shape}, label={label.shape}, path={path}")

    return image, label


def pick_qual_cases(n=N_CASES):
    rows = list_npz_cases()

    scored = []
    for r in rows:
        try:
            img, lab = load_case(r["path"])
            fg = int((lab > 0).sum())
            z_area = int((lab > 0).reshape(lab.shape[0], -1).sum(axis=1).max()) if fg else 0
            scored.append({**r, "fg_voxels": fg, "max_slice_area": z_area, "shape": str(lab.shape)})
        except Exception as e:
            print("[case-skip]", r["path"], e)

    if not scored:
        raise RuntimeError("No loadable cases with image+label found.")

    df = pd.DataFrame(scored)
    pos = df[df["fg_voxels"] > 0].copy()
    if len(pos) == 0:
        pos = df.copy()

    # Prefer validation/test-like cases if split exists, but do not require it.
    if "split" in pos.columns:
        vt = pos[pos["split"].astype(str).str.lower().isin(["val", "valid", "validation", "test"])]
        if len(vt) >= n:
            pos = vt

    # Choose diverse lesion sizes: large / medium / small.
    pos = pos.sort_values("max_slice_area", ascending=False).reset_index(drop=True)
    if len(pos) <= n:
        chosen = pos
    else:
        idx = np.linspace(0, len(pos) - 1, n).round().astype(int)
        chosen = pos.iloc[idx].copy()

    chosen.to_csv(OUT / "selected_qual_cases.csv", index=False)
    return chosen.to_dict("records")


# ----------------------------
# Model import / fallback
# ----------------------------

_MAIN_MODULE = None


def import_main_module():
    global _MAIN_MODULE
    if _MAIN_MODULE is not None:
        return _MAIN_MODULE

    if not MAIN_SCRIPT.exists():
        return None

    spec = importlib.util.spec_from_file_location("medpocket_existing_colon_full", str(MAIN_SCRIPT))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    _MAIN_MODULE = mod
    return mod


class ConvBlock3D(nn.Module):
    def __init__(self, cin, cout, block="plain", se=0):
        super().__init__()
        self.block = block
        self.conv1 = nn.Conv3d(cin, cout, 3, padding=1)
        self.bn1 = nn.InstanceNorm3d(cout, affine=True)
        self.conv2 = nn.Conv3d(cout, cout, 3, padding=1)
        self.bn2 = nn.InstanceNorm3d(cout, affine=True)
        self.proj = nn.Conv3d(cin, cout, 1) if cin != cout else nn.Identity()
        self.use_se = bool(int(se))
        if self.use_se:
            mid = max(4, cout // 4)
            self.se = nn.Sequential(
                nn.AdaptiveAvgPool3d(1),
                nn.Conv3d(cout, mid, 1),
                nn.ReLU(inplace=True),
                nn.Conv3d(mid, cout, 1),
                nn.Sigmoid(),
            )
        else:
            self.se = None

    def forward(self, x):
        y = F.relu(self.bn1(self.conv1(x)), inplace=True)
        y = self.bn2(self.conv2(y))
        if self.block == "res":
            y = y + self.proj(x)
        y = F.relu(y, inplace=True)
        if self.se is not None:
            y = y * self.se(y)
        return y


class FallbackMedPocketUNet3D(nn.Module):
    """
    Fallback only. The script first tries to use the original project builder.
    """
    def __init__(self, method="baseline", block="plain", se=0, conditioning="none", memory_dim=0, base=12):
        super().__init__()
        self.method = str(method)
        self.conditioning = str(conditioning)
        self.memory_dim = int(memory_dim or 0)
        self.base = int(base or 12)

        b = self.base
        self.e1 = ConvBlock3D(1, b, block, se)
        self.e2 = ConvBlock3D(b, b * 2, block, se)
        self.e3 = ConvBlock3D(b * 2, b * 4, block, se)
        self.pool = nn.MaxPool3d(2)

        self.bott = ConvBlock3D(b * 4, b * 8, block, se)

        if self.method == "medpocket" and self.memory_dim > 0 and self.conditioning != "none":
            self.memory = nn.Parameter(torch.zeros(self.memory_dim))
            if self.conditioning == "add":
                self.mem_add = nn.Linear(self.memory_dim, b * 8)
            elif self.conditioning == "film":
                self.mem_film = nn.Linear(self.memory_dim, b * 16)
            elif self.conditioning == "film_add":
                self.mem_add = nn.Linear(self.memory_dim, b * 8)
                self.mem_film = nn.Linear(self.memory_dim, b * 16)

        self.u3 = nn.ConvTranspose3d(b * 8, b * 4, 2, stride=2)
        self.d3 = ConvBlock3D(b * 8, b * 4, block, se)
        self.u2 = nn.ConvTranspose3d(b * 4, b * 2, 2, stride=2)
        self.d2 = ConvBlock3D(b * 4, b * 2, block, se)
        self.u1 = nn.ConvTranspose3d(b * 2, b, 2, stride=2)
        self.d1 = ConvBlock3D(b * 2, b, block, se)
        self.out = nn.Conv3d(b, 1, 1)

    def apply_memory(self, x):
        if not (self.method == "medpocket" and self.memory_dim > 0 and self.conditioning != "none"):
            return x
        m = self.memory.unsqueeze(0)
        if hasattr(self, "mem_add"):
            add = self.mem_add(m).view(1, -1, 1, 1, 1)
            x = x + add
        if hasattr(self, "mem_film"):
            film = self.mem_film(m)
            gamma, beta = film.chunk(2, dim=1)
            gamma = gamma.view(1, -1, 1, 1, 1)
            beta = beta.view(1, -1, 1, 1, 1)
            x = x * (1 + gamma) + beta
        return x

    def forward(self, x):
        e1 = self.e1(x)
        e2 = self.e2(self.pool(e1))
        e3 = self.e3(self.pool(e2))
        b = self.bott(self.pool(e3))
        b = self.apply_memory(b)

        x = self.u3(b)
        if x.shape[-3:] != e3.shape[-3:]:
            x = F.interpolate(x, size=e3.shape[-3:], mode="trilinear", align_corners=False)
        x = self.d3(torch.cat([x, e3], dim=1))

        x = self.u2(x)
        if x.shape[-3:] != e2.shape[-3:]:
            x = F.interpolate(x, size=e2.shape[-3:], mode="trilinear", align_corners=False)
        x = self.d2(torch.cat([x, e2], dim=1))

        x = self.u1(x)
        if x.shape[-3:] != e1.shape[-3:]:
            x = F.interpolate(x, size=e1.shape[-3:], mode="trilinear", align_corners=False)
        x = self.d1(torch.cat([x, e1], dim=1))
        return self.out(x)


def cfg_from_run(run_name, row=None):
    run_dir = RUNS / run_name
    cfg_path = run_dir / "config.json"
    cfg = {}
    if cfg_path.exists():
        try:
            cfg.update(json.loads(cfg_path.read_text()))
        except Exception:
            pass

    if row is not None:
        for k, v in row.items():
            if k.startswith("cfg_"):
                cfg[k[4:]] = v
            elif k in [
                "name", "method", "block", "se", "conditioning", "memory_dim", "loss",
                "low_data", "patch", "base", "seed", "epochs", "batch", "lr",
                "samples_per_epoch", "val_crops_per_case", "workers", "amp"
            ]:
                if pd.notna(v):
                    cfg[k] = v

    cfg["name"] = cfg.get("name", run_name)
    return cfg


def build_with_original_module(cfg):
    mod = import_main_module()
    if mod is None:
        return None

    job = None
    if hasattr(mod, "job_from_dict"):
        try:
            job = mod.job_from_dict(cfg)
        except Exception:
            job = None

    if job is None and hasattr(mod, "Job"):
        try:
            fields = set(getattr(mod.Job, "__dataclass_fields__", {}).keys())
            kwargs = {k: v for k, v in cfg.items() if k in fields}
            job = mod.Job(**kwargs)
        except Exception:
            job = None

    candidates = [
        "build_model", "make_model", "create_model", "get_model",
        "build_net", "make_net", "create_net", "get_net",
    ]

    for name in candidates:
        if not hasattr(mod, name):
            continue
        fn = getattr(mod, name)
        if not callable(fn):
            continue

        for arg in [job, cfg]:
            if arg is None:
                continue
            try:
                model = fn(arg)
                if isinstance(model, nn.Module):
                    print(f"[model] built via original {name}({type(arg).__name__})")
                    return model
            except Exception:
                pass

        try:
            sig = inspect.signature(fn)
            kwargs = {}
            for p in sig.parameters:
                if p in cfg:
                    kwargs[p] = cfg[p]
            if kwargs:
                model = fn(**kwargs)
                if isinstance(model, nn.Module):
                    print(f"[model] built via original {name}(**cfg)")
                    return model
        except Exception:
            pass

    return None


def build_fallback(cfg):
    return FallbackMedPocketUNet3D(
        method=cfg.get("method", "baseline"),
        block=cfg.get("block", "plain"),
        se=int(float(cfg.get("se", 0))),
        conditioning=cfg.get("conditioning", "none"),
        memory_dim=int(float(cfg.get("memory_dim", 0))),
        base=int(float(cfg.get("base", 12))),
    )


def find_checkpoint(run_name):
    run_dir = RUNS / run_name
    names = [
        "best_model.pt", "best.pt", "model_best.pt", "checkpoint_best.pt",
        "last_model.pt", "last.pt", "checkpoint.pt", "model.pt"
    ]
    for n in names:
        p = run_dir / n
        if p.exists():
            return p

    hits = []
    for ext in ["*.pt", "*.pth", "*.ckpt"]:
        hits.extend(run_dir.glob(ext))
    if hits:
        hits = sorted(hits, key=lambda x: x.stat().st_mtime, reverse=True)
        return hits[0]

    return None


def extract_state_dict(ckpt):
    obj = torch.load(ckpt, map_location="cpu")
    if isinstance(obj, dict):
        for k in ["model", "state_dict", "model_state_dict", "net", "network", "weights"]:
            if k in obj and isinstance(obj[k], dict):
                return obj[k]
        if all(torch.is_tensor(v) for v in obj.values()):
            return obj
    raise ValueError(f"Cannot extract state_dict from {ckpt}")


def clean_state_dict(sd):
    out = {}
    for k, v in sd.items():
        kk = str(k)
        for prefix in ["module.", "model.", "net.", "network."]:
            if kk.startswith(prefix):
                kk = kk[len(prefix):]
        out[kk] = v
    return out


def load_model_for_run(run_name, row=None):
    cfg = cfg_from_run(run_name, row=row)
    model = build_with_original_module(cfg)
    used_fallback = False

    if model is None:
        print(f"[warn] original model builder not found for {run_name}; using fallback architecture")
        model = build_fallback(cfg)
        used_fallback = True

    ckpt = find_checkpoint(run_name)
    if ckpt is None:
        raise FileNotFoundError(f"No checkpoint found for {run_name}")

    sd = clean_state_dict(extract_state_dict(ckpt))
    missing, unexpected = model.load_state_dict(sd, strict=False)

    loaded_keys = len(sd) - len(unexpected)
    total_keys = len(model.state_dict())
    ratio = loaded_keys / max(1, total_keys)

    print(f"[load] {run_name}")
    print(f"       ckpt={ckpt.name}")
    print(f"       loaded_keys={loaded_keys}/{total_keys} ratio={ratio:.2f} missing={len(missing)} unexpected={len(unexpected)} fallback={used_fallback}")

    if ratio < 0.50:
        print("[warn] low key-load ratio; qualitative predictions may be invalid")

    model.to(DEVICE)
    model.eval()
    return model, cfg, ckpt, used_fallback, ratio


# ----------------------------
# Run selection
# ----------------------------

def load_master():
    if not MASTER.exists():
        raise FileNotFoundError(f"Missing {MASTER}. Run scripts/build_master_results.py first.")
    df = pd.read_csv(MASTER)
    for c in ["best_val_dice", "final_val_iou", "memory_overhead_pct", "seed", "memory_dim"]:
        if c in df.columns:
            df[c] = pd.to_numeric(df[c], errors="coerce")
    df = df[df["status"].astype(str).eq("DONE")].copy()
    return df


def select_runs(df):
    selected = []

    def add(label, q):
        d = q.dropna(subset=["best_val_dice"]).copy()
        if len(d) == 0:
            return
        r = d.sort_values("best_val_dice", ascending=False).iloc[0]
        selected.append((label, r))

    add("global_best_baseline", df[df["method"].astype(str).eq("baseline")])
    add("best_medpocket", df[df["method"].astype(str).eq("medpocket")])

    rescue = df[df["run_name"].astype(str).str.contains("workshop_rescue", na=False)]
    add("rescue_best_baseline", rescue[rescue["method"].astype(str).eq("baseline")])
    add("rescue_best_medpocket", rescue[rescue["method"].astype(str).eq("medpocket")])

    compact_mp = df[
        (df["method"].astype(str).eq("medpocket")) &
        (df["memory_overhead_pct"].fillna(999) <= 1.2)
    ]
    add("best_compact_medpocket_oh_le_1p2", compact_mp)

    # Deduplicate by run_name, keep order.
    out = []
    seen = set()
    for label, row in selected:
        rn = str(row["run_name"])
        if rn not in seen:
            out.append((label, row))
            seen.add(rn)

    pd.DataFrame([
        {"label": label, **row.to_dict()}
        for label, row in out
    ]).to_csv(OUT / "selected_qual_runs.csv", index=False)

    return out


# ----------------------------
# Prediction
# ----------------------------

@torch.no_grad()
def predict_patch(model, image_patch):
    x = torch.from_numpy(image_patch[None, None].astype(np.float32)).to(DEVICE)
    y = model(x)

    if isinstance(y, (list, tuple)):
        y = y[0]

    if y.ndim == 5 and y.shape[1] > 1:
        prob = torch.softmax(y, dim=1)[:, 1]
    elif y.ndim == 5:
        prob = torch.sigmoid(y[:, 0])
    elif y.ndim == 4:
        prob = torch.sigmoid(y)
    else:
        raise ValueError(f"Unsupported model output shape: {tuple(y.shape)}")

    return prob.detach().cpu().numpy()[0].astype(np.float32)


def prepare_case_patch(case, patch):
    img, lab = load_case(case["path"])
    img_n = robust_norm(img)
    center = positive_center(lab)

    img_p = pad_or_crop_3d(img_n, center, patch)
    lab_p = pad_or_crop_3d(lab.astype(np.uint8), center, patch).astype(np.uint8)

    return img_p, lab_p, center, img.shape


def overlay_mask(ax, img2d, mask2d, color, alpha=0.34):
    ax.imshow(img2d, cmap="gray", vmin=0, vmax=1)
    rgba = np.zeros((*mask2d.shape, 4), dtype=np.float32)

    # hex color to rgb
    color = color.lstrip("#")
    rgb = tuple(int(color[i:i+2], 16) / 255.0 for i in (0, 2, 4))
    rgba[..., 0] = rgb[0]
    rgba[..., 1] = rgb[1]
    rgba[..., 2] = rgb[2]
    rgba[..., 3] = mask2d.astype(float) * alpha

    ax.imshow(rgba)
    if mask2d.any():
        ax.contour(mask2d.astype(float), levels=[0.5], colors=["white"], linewidths=1.5)


def error_rgb(img2d, pred2d, gt2d):
    img = np.stack([img2d, img2d, img2d], axis=-1)
    pred = pred2d.astype(bool)
    gt = gt2d.astype(bool)

    tp = pred & gt
    fp = pred & ~gt
    fn = ~pred & gt

    out = img * 0.72
    out[tp] = [0.10, 0.78, 0.34]
    out[fp] = [0.94, 0.19, 0.19]
    out[fn] = [0.13, 0.40, 0.92]
    return np.clip(out, 0, 1)


def no_axes(ax):
    ax.set_xticks([])
    ax.set_yticks([])
    for sp in ax.spines.values():
        sp.set_visible(False)


# ----------------------------
# Plot panels
# ----------------------------

def plot_model_case_grid(run_label, run_name, model, cfg, cases):
    patch = parse_patch(cfg.get("patch", PATCH_DEFAULT))
    rows = []

    for case in cases:
        try:
            img_p, lab_p, center, orig_shape = prepare_case_patch(case, patch)
            prob = predict_patch(model, img_p)
            pred = (prob >= THRESH).astype(np.uint8)
            z = best_slice(lab_p, prob)
            dsc, iou = dice_iou(pred, lab_p)

            rows.append({
                "case": case,
                "img": img_p,
                "gt": lab_p,
                "prob": prob,
                "pred": pred,
                "z": z,
                "dice": dsc,
                "iou": iou,
                "center": center,
                "orig_shape": orig_shape,
            })
        except Exception as e:
            print(f"[case-fail] {run_name} {case.get('case_id')} {e}")

    if not rows:
        return []

    n = len(rows)
    fig, axes = plt.subplots(n, 5, figsize=(22, 4.2 * n))
    if n == 1:
        axes = np.asarray([axes])

    title_left(
        fig,
        f"Qualitative panel: {run_label}",
        f"{run_name} | patch={patch} | threshold={THRESH}"
    )

    col_titles = ["CT crop", "GT overlay", "Prediction", "Error map", "Probability"]
    for j, t in enumerate(col_titles):
        axes[0, j].set_title(t, fontweight="bold", color=COL["dark"], pad=10)

    per_case = []
    for i, r in enumerate(rows):
        img2d = r["img"][r["z"]]
        gt2d = r["gt"][r["z"]] > 0
        pr2d = r["pred"][r["z"]] > 0
        pb2d = r["prob"][r["z"]]

        axes[i, 0].imshow(img2d, cmap="gray", vmin=0, vmax=1)
        label_box(
            axes[i, 0], 0.03, 0.97,
            f"{short(r['case']['case_id'], 24)}\nz={r['z']} | fg={int(r['gt'].sum())}",
            color=COL["dark"], fontsize=11
        )

        overlay_mask(axes[i, 1], img2d, gt2d, COL["gt"], alpha=0.38)
        label_box(axes[i, 1], 0.03, 0.97, "GT", color=COL["gt"], fontsize=12)

        overlay_mask(axes[i, 2], img2d, pr2d, COL["pred"], alpha=0.38)
        label_box(axes[i, 2], 0.03, 0.97, f"Pred\nDice {r['dice']:.3f}\nIoU {r['iou']:.3f}", color=COL["pred"], fontsize=11)

        axes[i, 3].imshow(error_rgb(img2d, pr2d, gt2d))
        label_box(axes[i, 3], 0.03, 0.97, "TP green\nFP red\nFN blue", color=COL["dark"], fontsize=10.5)

        axes[i, 4].imshow(img2d, cmap="gray", vmin=0, vmax=1)
        hm = axes[i, 4].imshow(pb2d, cmap="magma", vmin=0, vmax=1, alpha=0.72)
        label_box(axes[i, 4], 0.03, 0.97, f"p max {pb2d.max():.2f}\np mean {pb2d.mean():.2f}", color=COL["accent"], fontsize=11)

        for j in range(5):
            no_axes(axes[i, j])

        per_case.append({
            "run_label": run_label,
            "run_name": run_name,
            "case_id": r["case"]["case_id"],
            "dice_patch": r["dice"],
            "iou_patch": r["iou"],
            "slice_z": r["z"],
            "fg_voxels_patch": int(r["gt"].sum()),
            "pred_voxels_patch": int(r["pred"].sum()),
        })

    fig.subplots_adjust(top=0.90, wspace=0.04, hspace=0.08)
    name = f"01_panel_{sanitize_name(run_label)}"
    savefig(fig, name)

    return per_case


def plot_baseline_vs_medpocket_pair(models, cases):
    # Need one baseline and one MedPocket.
    baseline_item = None
    mp_item = None

    for item in models:
        label, run_name, model, cfg = item
        if "baseline" in str(label):
            baseline_item = item
            break

    for item in models:
        label, run_name, model, cfg = item
        if "medpocket" in str(label):
            mp_item = item
            break

    if baseline_item is None or mp_item is None:
        return []

    b_label, b_run, b_model, b_cfg = baseline_item
    m_label, m_run, m_model, m_cfg = mp_item

    patch = parse_patch(m_cfg.get("patch", b_cfg.get("patch", PATCH_DEFAULT)))

    rows = []
    for case in cases:
        try:
            img_p, lab_p, center, orig_shape = prepare_case_patch(case, patch)

            b_prob = predict_patch(b_model, img_p)
            m_prob = predict_patch(m_model, img_p)

            b_pred = (b_prob >= THRESH).astype(np.uint8)
            m_pred = (m_prob >= THRESH).astype(np.uint8)

            z = best_slice(lab_p, np.maximum(b_prob, m_prob))
            b_dice, b_iou = dice_iou(b_pred, lab_p)
            m_dice, m_iou = dice_iou(m_pred, lab_p)

            rows.append({
                "case": case,
                "img": img_p,
                "gt": lab_p,
                "b_prob": b_prob,
                "m_prob": m_prob,
                "b_pred": b_pred,
                "m_pred": m_pred,
                "z": z,
                "b_dice": b_dice,
                "b_iou": b_iou,
                "m_dice": m_dice,
                "m_iou": m_iou,
            })
        except Exception as e:
            print(f"[pair-fail] {case.get('case_id')} {e}")

    if not rows:
        return []

    n = len(rows)
    fig, axes = plt.subplots(n, 6, figsize=(25, 4.2 * n))
    if n == 1:
        axes = np.asarray([axes])

    title_left(
        fig,
        "Baseline vs MedPocket qualitative comparison",
        f"Baseline: {short(b_run, 52)}   |   MedPocket: {short(m_run, 52)}"
    )

    col_titles = ["CT", "GT", "Baseline pred", "MedPocket pred", "Baseline error", "MedPocket error"]
    for j, t in enumerate(col_titles):
        axes[0, j].set_title(t, fontweight="bold", color=COL["dark"], pad=10)

    summary = []
    for i, r in enumerate(rows):
        z = r["z"]
        img2d = r["img"][z]
        gt2d = r["gt"][z] > 0
        bp2d = r["b_pred"][z] > 0
        mp2d = r["m_pred"][z] > 0

        axes[i, 0].imshow(img2d, cmap="gray", vmin=0, vmax=1)
        label_box(axes[i, 0], 0.03, 0.97, f"{short(r['case']['case_id'], 20)}\nz={z}", color=COL["dark"], fontsize=11)

        overlay_mask(axes[i, 1], img2d, gt2d, COL["gt"], alpha=0.38)
        label_box(axes[i, 1], 0.03, 0.97, "GT", color=COL["gt"], fontsize=12)

        overlay_mask(axes[i, 2], img2d, bp2d, COL["baseline"], alpha=0.42)
        label_box(axes[i, 2], 0.03, 0.97, f"Baseline\nD {r['b_dice']:.3f}\nI {r['b_iou']:.3f}", color=COL["baseline"], fontsize=11)

        overlay_mask(axes[i, 3], img2d, mp2d, COL["medpocket"], alpha=0.42)
        delta = r["m_dice"] - r["b_dice"]
        dc = COL["gt"] if delta >= 0 else "#ef4444"
        label_box(axes[i, 3], 0.03, 0.97, f"MedPocket\nD {r['m_dice']:.3f}\nΔ {delta:+.3f}", color=dc, fontsize=11)

        axes[i, 4].imshow(error_rgb(img2d, bp2d, gt2d))
        label_box(axes[i, 4], 0.03, 0.97, "baseline\nTP/FP/FN", color=COL["baseline"], fontsize=10.5)

        axes[i, 5].imshow(error_rgb(img2d, mp2d, gt2d))
        label_box(axes[i, 5], 0.03, 0.97, "MedPocket\nTP/FP/FN", color=COL["medpocket"], fontsize=10.5)

        for j in range(6):
            no_axes(axes[i, j])

        summary.append({
            "case_id": r["case"]["case_id"],
            "slice_z": z,
            "baseline_run": b_run,
            "medpocket_run": m_run,
            "baseline_dice_patch": r["b_dice"],
            "medpocket_dice_patch": r["m_dice"],
            "delta_medpocket_minus_baseline": delta,
            "baseline_iou_patch": r["b_iou"],
            "medpocket_iou_patch": r["m_iou"],
        })

    fig.subplots_adjust(top=0.90, wspace=0.035, hspace=0.08)
    savefig(fig, "00_baseline_vs_medpocket_qualitative")

    return summary


def plot_probability_showcase(models, cases):
    # Pick best MedPocket-like model.
    mp_items = [x for x in models if "medpocket" in str(x[0])]
    if not mp_items:
        return
    label, run_name, model, cfg = mp_items[0]
    patch = parse_patch(cfg.get("patch", PATCH_DEFAULT))

    rows = []
    for case in cases[:min(6, len(cases))]:
        try:
            img_p, lab_p, center, orig_shape = prepare_case_patch(case, patch)
            prob = predict_patch(model, img_p)
            pred = (prob >= THRESH).astype(np.uint8)
            z = best_slice(lab_p, prob)
            dsc, iou = dice_iou(pred, lab_p)
            rows.append((case, img_p, lab_p, prob, pred, z, dsc, iou))
        except Exception as e:
            print("[prob-fail]", case.get("case_id"), e)

    if not rows:
        return

    n = len(rows)
    fig, axes = plt.subplots(n, 4, figsize=(18, 4.0 * n))
    if n == 1:
        axes = np.asarray([axes])

    title_left(
        fig,
        "MedPocket probability showcase",
        f"{run_name} | probability heatmaps and contour overlays"
    )

    for j, t in enumerate(["CT", "GT contour", "Probability", "Thresholded prediction"]):
        axes[0, j].set_title(t, fontweight="bold", color=COL["dark"], pad=10)

    for i, (case, img_p, lab_p, prob, pred, z, dsc, iou) in enumerate(rows):
        img2d = img_p[z]
        gt2d = lab_p[z] > 0
        prob2d = prob[z]
        pred2d = pred[z] > 0

        axes[i, 0].imshow(img2d, cmap="gray", vmin=0, vmax=1)
        label_box(axes[i, 0], 0.03, 0.97, f"{short(case['case_id'], 22)}\nz={z}", color=COL["dark"], fontsize=11)

        axes[i, 1].imshow(img2d, cmap="gray", vmin=0, vmax=1)
        if gt2d.any():
            axes[i, 1].contour(gt2d.astype(float), levels=[0.5], colors=[COL["gt"]], linewidths=2.5)
        label_box(axes[i, 1], 0.03, 0.97, "GT contour", color=COL["gt"], fontsize=11)

        axes[i, 2].imshow(img2d, cmap="gray", vmin=0, vmax=1)
        axes[i, 2].imshow(prob2d, cmap="magma", vmin=0, vmax=1, alpha=0.74)
        label_box(axes[i, 2], 0.03, 0.97, f"max p={prob2d.max():.2f}", color=COL["accent"], fontsize=11)

        overlay_mask(axes[i, 3], img2d, pred2d, COL["medpocket"], alpha=0.42)
        label_box(axes[i, 3], 0.03, 0.97, f"Dice {dsc:.3f}\nIoU {iou:.3f}", color=COL["medpocket"], fontsize=11)

        for j in range(4):
            no_axes(axes[i, j])

    fig.subplots_adjust(top=0.90, wspace=0.04, hspace=0.08)
    savefig(fig, "02_medpocket_probability_showcase")


def make_contact_sheet():
    files = sorted(OUT.glob("*.png"))
    files = [p for p in files if not p.name.startswith("CONTACT_SHEET")]
    if not files:
        return

    try:
        from PIL import Image, ImageDraw
    except Exception:
        print("[warn] PIL unavailable, skip contact sheet")
        return

    thumbs = []
    for p in files:
        im = Image.open(p).convert("RGB")
        im.thumbnail((720, 440))
        canvas = Image.new("RGB", (760, 520), "white")
        canvas.paste(im, ((760 - im.width) // 2, 20))
        draw = ImageDraw.Draw(canvas)
        draw.text((24, 472), p.stem, fill=(20, 20, 20))
        thumbs.append(canvas)

    cols = 2
    rows = math.ceil(len(thumbs) / cols)
    sheet = Image.new("RGB", (cols * 760, rows * 520), (245, 247, 250))

    for i, im in enumerate(thumbs):
        sheet.paste(im, ((i % cols) * 760, (i // cols) * 520))

    out = OUT / "CONTACT_SHEET_QUALITIVE.png"
    sheet.save(out)
    print("saved:", out)


def write_summary_md(selected_runs, selected_cases, pair_summary, model_case_summary):
    p = OUT / "QUALITIVE_SUMMARY.md"

    lines = []
    lines.append("# Qualitative plots summary")
    lines.append("")
    lines.append(f"- output_dir: `{OUT}`")
    lines.append(f"- device: `{DEVICE}`")
    lines.append(f"- threshold: `{THRESH}`")
    lines.append("")

    lines.append("## Selected runs")
    lines.append("")
    lines.append("| label | run_name |")
    lines.append("|---|---|")
    for label, row in selected_runs:
        lines.append(f"| {label} | `{row['run_name']}` |")
    lines.append("")

    lines.append("## Selected cases")
    lines.append("")
    lines.append("| case_id | split | fg_voxels | max_slice_area | shape |")
    lines.append("|---|---:|---:|---:|---|")
    for c in selected_cases:
        lines.append(f"| `{c.get('case_id','')}` | {c.get('split','')} | {c.get('fg_voxels','')} | {c.get('max_slice_area','')} | `{c.get('shape','')}` |")
    lines.append("")

    if pair_summary:
        lines.append("## Baseline vs MedPocket patch metrics")
        lines.append("")
        lines.append("| case_id | baseline_dice | medpocket_dice | delta | baseline_iou | medpocket_iou |")
        lines.append("|---|---:|---:|---:|---:|---:|")
        for r in pair_summary:
            lines.append(
                f"| `{r['case_id']}` | {r['baseline_dice_patch']:.4f} | {r['medpocket_dice_patch']:.4f} | "
                f"{r['delta_medpocket_minus_baseline']:+.4f} | {r['baseline_iou_patch']:.4f} | {r['medpocket_iou_patch']:.4f} |"
            )
        lines.append("")

    if model_case_summary:
        lines.append("## Per-model patch metrics")
        lines.append("")
        lines.append("| run_label | case_id | dice | iou | slice_z | fg_voxels_patch | pred_voxels_patch |")
        lines.append("|---|---|---:|---:|---:|---:|---:|")
        for r in model_case_summary:
            lines.append(
                f"| {r['run_label']} | `{r['case_id']}` | {r['dice_patch']:.4f} | {r['iou_patch']:.4f} | "
                f"{r['slice_z']} | {r['fg_voxels_patch']} | {r['pred_voxels_patch']} |"
            )
        lines.append("")

    lines.append("## Files")
    lines.append("")
    for f in sorted(OUT.glob("*.png")):
        lines.append(f"- `{f}`")
    lines.append("")

    p.write_text("\n".join(lines), encoding="utf-8")
    print("saved:", p)


def main():
    print("DEVICE:", DEVICE)
    print("OUT:", OUT)

    df = load_master()
    selected_runs = select_runs(df)
    selected_cases = pick_qual_cases(N_CASES)

    print("Selected runs:")
    for label, row in selected_runs:
        print(" ", label, row["run_name"])

    print("Selected cases:")
    for c in selected_cases:
        print(" ", c["case_id"], "fg=", c.get("fg_voxels"), "max_slice_area=", c.get("max_slice_area"))

    loaded_models = []
    for label, row in selected_runs:
        run_name = str(row["run_name"])
        try:
            model, cfg, ckpt, used_fallback, load_ratio = load_model_for_run(run_name, row=row.to_dict())
            loaded_models.append((label, run_name, model, cfg))
        except Exception as e:
            print(f"[model-fail] {label} {run_name}: {e}")

    if not loaded_models:
        raise RuntimeError("No models loaded. Check checkpoints and model builder.")

    pair_summary = plot_baseline_vs_medpocket_pair(loaded_models, selected_cases)

    model_case_summary = []
    for label, run_name, model, cfg in loaded_models[:4]:
        model_case_summary.extend(plot_model_case_grid(label, run_name, model, cfg, selected_cases))

    plot_probability_showcase(loaded_models, selected_cases)

    pd.DataFrame(pair_summary).to_csv(OUT / "baseline_vs_medpocket_patch_metrics.csv", index=False)
    pd.DataFrame(model_case_summary).to_csv(OUT / "per_model_patch_metrics.csv", index=False)

    make_contact_sheet()
    write_summary_md(selected_runs, selected_cases, pair_summary, model_case_summary)

    print("=" * 90)
    print("QUALITIVE PLOTS DONE")
    print("=" * 90)
    print("Folder:", OUT)
    print("PNG:", len(list(OUT.glob("*.png"))))
    print("PDF:", len(list(OUT.glob("*.pdf"))))


if __name__ == "__main__":
    main()
