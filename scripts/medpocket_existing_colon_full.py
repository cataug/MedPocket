#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import argparse, os, sys, json, time, random, math, subprocess, signal
from pathlib import Path
from dataclasses import dataclass, asdict

ROOT = Path("/home/tahiti/MedPocket")
MANIFEST = ROOT / "data/msd/splits/existing_msd_clean_manifest.csv"
CACHE = ROOT / "data/msd/cache_npz"
RESULTS = ROOT / "results"
RUNS = RESULTS / "runs"
PLANS = RESULTS / "plans"
PLOTS = RESULTS / "plots"
REPORTS = ROOT / "reports"
LOGS = ROOT / "logs"

for p in [CACHE, RESULTS, RUNS, PLANS, PLOTS, REPORTS, LOGS]:
    p.mkdir(parents=True, exist_ok=True)

TASK_NAME = "Task10_Colon"


def req():
    import numpy, pandas, nibabel, scipy, tqdm, torch, matplotlib
    return True


def seed_all(seed):
    import numpy as np
    import torch
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    torch.cuda.manual_seed_all(seed)


def read_manifest():
    import pandas as pd
    if not MANIFEST.exists():
        raise FileNotFoundError(f"Manifest not found: {MANIFEST}")
    df = pd.read_csv(MANIFEST)
    df = df[df["task_folder"] == TASK_NAME].copy()
    df = df[~df["image_path"].astype(str).map(lambda x: Path(x).name.startswith("._"))].copy()
    if "label_path" in df.columns:
        df = df[(df["split"] == "test") | (~df["label_path"].astype(str).map(lambda x: Path(x).name.startswith("._")))].copy()
    return df.reset_index(drop=True)


def check():
    req()
    import pandas as pd
    import nibabel as nib

    df = read_manifest()
    print("=" * 100)
    print("MedPocket existing dataset check")
    print("manifest:", MANIFEST)
    print("rows:", len(df))
    print(df.groupby("split").size())
    print(df.head(20).to_string(index=False))

    rows = []
    for _, r in df[df["split"].isin(["train", "val"])].head(5).iterrows():
        ip = Path(r["image_path"])
        lp = Path(r["label_path"])
        row = {
            "case_id": r["case_id"],
            "image": str(ip),
            "label": str(lp),
            "image_exists": ip.exists(),
            "label_exists": lp.exists(),
            "image_shape": "",
            "label_shape": "",
        }
        try:
            row["image_shape"] = str(tuple(nib.load(str(ip)).shape))
            row["label_shape"] = str(tuple(nib.load(str(lp)).shape))
        except Exception as e:
            row["image_shape"] = "ERR " + repr(e)
        rows.append(row)

    out = REPORTS / "existing_colon_check.csv"
    pd.DataFrame(rows).to_csv(out, index=False)
    print("saved:", out)


def load_nii(path):
    import numpy as np
    import nibabel as nib
    return nib.load(str(path)).get_fdata(dtype=np.float32)


def norm_ct(x):
    import numpy as np
    x = x.astype("float32")
    ok = np.isfinite(x)
    if not ok.any():
        return np.zeros_like(x, dtype="float32")
    vals = x[ok]
    lo, hi = np.percentile(vals, [0.5, 99.5])
    x = np.clip(x, lo, hi)
    x = (x - x[ok].mean()) / (x[ok].std() + 1e-6)
    x[~ok] = 0
    return x.astype("float32")


def binlab(y):
    import numpy as np
    return (y > 0).astype("uint8")


def cache_path(case_id):
    return CACHE / f"{case_id}.npz"


def build_cache(overwrite=False):
    req()
    import numpy as np
    from tqdm import tqdm

    df = read_manifest()
    df = df[df["split"].isin(["train", "val"])].copy()

    print("building cache:", CACHE)
    print("cases:", len(df))

    ok = 0
    for _, r in tqdm(df.iterrows(), total=len(df)):
        out = cache_path(r["case_id"])
        if out.exists() and not overwrite:
            ok += 1
            continue
        x = norm_ct(load_nii(r["image_path"]))
        y = binlab(load_nii(r["label_path"]))
        np.savez_compressed(out, image=x.astype("float16"), label=y.astype("uint8"))
        ok += 1

    print("cache ok:", ok)
    subprocess.run(["du", "-h", "--max-depth=1", str(CACHE)], check=False)


def pad(x, y, patch):
    import numpy as np
    H, W, D = x.shape
    ph, pw, pd = patch
    pads = ((0, max(0, ph-H)), (0, max(0, pw-W)), (0, max(0, pd-D)))
    if any(b > 0 for _, b in pads):
        x = np.pad(x, pads, mode="constant")
        y = np.pad(y, pads, mode="constant")
    return x, y


def crop_center(x, y, patch, center):
    x, y = pad(x, y, patch)
    H, W, D = x.shape
    ph, pw, pd = patch
    ch, cw, cd = map(int, center)
    sh = max(0, min(H-ph, ch-ph//2))
    sw = max(0, min(W-pw, cw-pw//2))
    sd = max(0, min(D-pd, cd-pd//2))
    return x[sh:sh+ph, sw:sw+pw, sd:sd+pd], y[sh:sh+ph, sw:sw+pw, sd:sd+pd]


def rand_crop(x, y, patch):
    import numpy as np
    x, y = pad(x, y, patch)
    H, W, D = x.shape
    ph, pw, pd = patch
    if random.random() < 0.75 and y.sum() > 0:
        pts = np.argwhere(y > 0)
        c = pts[random.randrange(len(pts))]
    else:
        c = [random.randint(0, H-1), random.randint(0, W-1), random.randint(0, D-1)]
    return crop_center(x, y, patch, c)


class ColonDS:
    def __init__(self, split, patch=(64,64,64), samples=200, low=1.0, seed=42, mode="train", val_crops=4):
        import pandas as pd
        self.df = read_manifest()
        self.df = self.df[self.df["split"] == split].copy()
        self.df = self.df[self.df["has_label"].astype(str).isin(["True", "true", "1"])].reset_index(drop=True)
        self.patch = tuple(patch)
        self.samples = samples
        self.mode = mode
        self.val_crops = val_crops

        if split == "train" and low < 1:
            rng = random.Random(seed)
            idx = list(range(len(self.df)))
            rng.shuffle(idx)
            k = max(1, int(len(idx) * low))
            self.df = self.df.iloc[sorted(idx[:k])].reset_index(drop=True)

        if len(self.df) == 0:
            raise RuntimeError(f"No data for split={split}")

    def __len__(self):
        return max(self.samples, len(self.df)) if self.mode == "train" else len(self.df) * self.val_crops

    def load_case(self, r):
        import numpy as np
        cp = cache_path(r["case_id"])
        if cp.exists():
            d = np.load(cp)
            return d["image"].astype("float32"), d["label"].astype("uint8")
        return norm_ct(load_nii(r["image_path"])), binlab(load_nii(r["label_path"]))

    def __getitem__(self, idx):
        import numpy as np
        import torch

        if self.mode == "train":
            r = self.df.iloc[random.randrange(len(self.df))]
        else:
            r = self.df.iloc[(idx // self.val_crops) % len(self.df)]

        x, y = self.load_case(r)

        if self.mode == "train":
            x, y = rand_crop(x, y, self.patch)
            if random.random() < 0.3:
                x = x + np.random.normal(0, 0.05, x.shape).astype("float32")
            if random.random() < 0.25:
                ax = random.choice([0, 1])
                x = np.flip(x, ax).copy()
                y = np.flip(y, ax).copy()
        else:
            if y.sum() > 0:
                pts = np.argwhere(y > 0)
                c = pts[(idx % self.val_crops) * len(pts) // max(1, self.val_crops)]
            else:
                c = [x.shape[0]//2, x.shape[1]//2, x.shape[2]//2]
            x, y = crop_center(x, y, self.patch, c)

        return {
            "image": torch.from_numpy(x[None].astype("float32")),
            "label": torch.from_numpy(y[None].astype("float32")),
            "task_id": torch.tensor(0).long(),
        }


def loader(ds, batch, shuffle, workers):
    import torch
    return torch.utils.data.DataLoader(
        ds, batch_size=batch, shuffle=shuffle, num_workers=workers,
        pin_memory=torch.cuda.is_available(), drop_last=False
    )


def model_classes():
    import torch
    import torch.nn as nn
    import torch.nn.functional as F

    class SE(nn.Module):
        def __init__(self, c):
            super().__init__()
            h = max(1, c // 8)
            self.a = nn.Conv3d(c, h, 1)
            self.b = nn.Conv3d(h, c, 1)
        def forward(self, x):
            w = F.adaptive_avg_pool3d(x, 1)
            w = F.relu(self.a(w), inplace=True)
            w = torch.sigmoid(self.b(w))
            return x * w

    class Block(nn.Module):
        def __init__(self, ci, co, res=False, se=False):
            super().__init__()
            self.res = res
            self.c1 = nn.Conv3d(ci, co, 3, padding=1, bias=False)
            self.n1 = nn.InstanceNorm3d(co, affine=True)
            self.c2 = nn.Conv3d(co, co, 3, padding=1, bias=False)
            self.n2 = nn.InstanceNorm3d(co, affine=True)
            self.act = nn.LeakyReLU(0.1, inplace=True)
            self.skip = nn.Conv3d(ci, co, 1, bias=False) if res and ci != co else nn.Identity()
            self.se = SE(co) if se else nn.Identity()
        def forward(self, x):
            y = self.act(self.n1(self.c1(x)))
            y = self.n2(self.c2(y))
            if self.res:
                y = y + self.skip(x)
            y = self.act(y)
            return self.se(y)

    class Down(nn.Module):
        def __init__(self, ci, co, res=False, se=False):
            super().__init__()
            self.p = nn.MaxPool3d(2)
            self.b = Block(ci, co, res, se)
        def forward(self, x):
            return self.b(self.p(x))

    class Up(nn.Module):
        def __init__(self, ci, skip, co, res=False, se=False):
            super().__init__()
            self.u = nn.ConvTranspose3d(ci, co, 2, stride=2)
            self.b = Block(co + skip, co, res, se)
        def forward(self, x, s):
            x = self.u(x)
            dd, dh, dw = s.shape[2]-x.shape[2], s.shape[3]-x.shape[3], s.shape[4]-x.shape[4]
            if dd or dh or dw:
                x = F.pad(x, [0, dw, 0, dh, 0, dd])
            return self.b(torch.cat([x, s], 1))

    class Film(nn.Module):
        def __init__(self, d, c):
            super().__init__()
            self.c = c
            self.p = nn.Sequential(nn.Linear(d, max(d, c)), nn.ReLU(inplace=True), nn.Linear(max(d, c), c*2))
        def forward(self, x, z):
            g, b = self.p(z).chunk(2, 1)
            g = g.view(z.shape[0], self.c, 1, 1, 1)
            b = b.view(z.shape[0], self.c, 1, 1, 1)
            return x * (1 + g) + b

    class Net(nn.Module):
        def __init__(self, base=12, block="plain", se=0, method="baseline", memory_dim=64, conditioning="none", dropout=0.0):
            super().__init__()
            res = block == "res"
            se = bool(se)
            self.method = method
            self.conditioning = conditioning
            self.e1 = Block(1, base, res, se)
            self.e2 = Down(base, base*2, res, se)
            self.e3 = Down(base*2, base*4, res, se)
            self.bn = Down(base*4, base*8, res, se)
            self.drop = nn.Dropout3d(dropout) if dropout else nn.Identity()
            self.u3 = Up(base*8, base*4, base*4, res, se)
            self.u2 = Up(base*4, base*2, base*2, res, se)
            self.u1 = Up(base*2, base, base, res, se)
            self.head = nn.Conv3d(base, 1, 1)

            if method == "medpocket":
                self.mem = nn.Parameter(torch.randn(1, memory_dim) * 0.02)
                self.add = nn.Linear(memory_dim, base*8) if conditioning in ["add", "film_add"] else None
                self.f3 = Film(memory_dim, base*4) if conditioning in ["film", "film_add"] else None
                self.f2 = Film(memory_dim, base*2) if conditioning in ["film", "film_add"] else None
                self.f1 = Film(memory_dim, base) if conditioning in ["film", "film_add"] else None

        def z(self, n, dev):
            return self.mem.expand(n, -1).to(dev) if self.method == "medpocket" else None

        def forward(self, x, task_id=None):
            z = self.z(x.shape[0], x.device)
            e1 = self.e1(x); e2 = self.e2(e1); e3 = self.e3(e2)
            b = self.drop(self.bn(e3))
            if z is not None and self.add is not None:
                b = b + self.add(z).view(z.shape[0], -1, 1, 1, 1)
            d3 = self.u3(b, e3)
            if z is not None and self.f3 is not None: d3 = self.f3(d3, z)
            d2 = self.u2(d3, e2)
            if z is not None and self.f2 is not None: d2 = self.f2(d2, z)
            d1 = self.u1(d2, e1)
            if z is not None and self.f1 is not None: d1 = self.f1(d1, z)
            return self.head(d1)

    return Net


def params(model):
    return sum(p.numel() for p in model.parameters() if p.requires_grad)


def mem_params(model):
    return sum(p.numel() for n, p in model.named_parameters() if any(k in n for k in ["mem", "add", "f1", "f2", "f3"]))


def dice_loss(logits, y):
    import torch
    p = torch.sigmoid(logits)
    dims = tuple(range(1, p.ndim))
    inter = (p*y).sum(dims)
    den = p.sum(dims) + y.sum(dims)
    return 1 - ((2*inter + 1e-6) / (den + 1e-6)).mean()


def loss_fn(logits, y, name):
    import torch
    import torch.nn.functional as F
    if name == "dice_bce":
        return 0.5 * F.binary_cross_entropy_with_logits(logits, y) + 0.5 * dice_loss(logits, y)
    if name == "focal_dice":
        p = torch.sigmoid(logits)
        bce = F.binary_cross_entropy_with_logits(logits, y, reduction="none")
        pt = p*y + (1-p)*(1-y)
        focal = ((1-pt)**2 * bce).mean()
        return 0.5 * focal + 0.5 * dice_loss(logits, y)
    if name == "tversky":
        p = torch.sigmoid(logits)
        dims = tuple(range(1, p.ndim))
        tp = (p*y).sum(dims)
        fp = (p*(1-y)).sum(dims)
        fn = ((1-p)*y).sum(dims)
        return 1 - ((tp+1e-6)/(tp+0.3*fp+0.7*fn+1e-6)).mean()
    raise ValueError(name)


def metrics(logits, y):
    import torch
    p = (torch.sigmoid(logits) > 0.5).float()
    y = (y > 0.5).float()
    dims = tuple(range(1, p.ndim))
    tp = (p*y).sum(dims); fp = (p*(1-y)).sum(dims); fn = ((1-p)*y).sum(dims)
    dice = ((2*tp+1e-6)/(2*tp+fp+fn+1e-6)).mean().item()
    iou = ((tp+1e-6)/(tp+fp+fn+1e-6)).mean().item()
    return {"dice": dice, "iou": iou}


def evaluate(model, dl, device, loss_name):
    import numpy as np
    import torch
    model.eval()
    losses, dices, ious = [], [], []
    with torch.no_grad():
        for b in dl:
            x = b["image"].to(device)
            y = b["label"].to(device)
            t = b["task_id"].to(device)
            o = model(x, t)
            losses.append(loss_fn(o, y, loss_name).item())
            m = metrics(o, y)
            dices.append(m["dice"]); ious.append(m["iou"])
    return {"loss": float(np.mean(losses)), "dice": float(np.mean(dices)), "iou": float(np.mean(ious))}


@dataclass
class Job:
    name: str
    method: str = "baseline"
    block: str = "plain"
    se: int = 0
    conditioning: str = "none"
    memory_dim: int = 0
    loss: str = "dice_bce"
    low_data: float = 1.0
    patch: str = "64,64,64"
    base: int = 12
    seed: int = 42
    epochs: int = 20
    batch: int = 1
    lr: float = 1e-3
    samples_per_epoch: int = 250
    val_crops_per_case: int = 4
    workers: int = 2
    amp: int = 1


def job_from_dict(d):
    import math

    fields = set(Job.__dataclass_fields__.keys())

    int_fields = {
        "se", "memory_dim", "base", "seed", "epochs", "batch",
        "samples_per_epoch", "val_crops_per_case", "workers", "amp"
    }
    float_fields = {"low_data", "lr"}
    str_fields = {"name", "method", "block", "conditioning", "loss", "patch"}

    out = {}

    for k, v in d.items():
        if k not in fields:
            continue

        # unwrap numpy scalars
        if hasattr(v, "item"):
            try:
                v = v.item()
            except Exception:
                pass

        # handle NaN/None
        if v is None:
            continue
        if isinstance(v, float) and math.isnan(v):
            continue

        if k in int_fields:
            out[k] = int(float(v))
        elif k in float_fields:
            out[k] = float(v)
        elif k in str_fields:
            out[k] = str(v)
        else:
            out[k] = v

    return Job(**out)


def make_plan(args):
    import pandas as pd

    jobs = []
    seeds = [int(x) for x in args.seeds.split(",") if x.strip()]

    def add(name, **kw):
        defaults = dict(
            name=name,
            epochs=args.epochs,
            batch=args.batch,
            base=args.base,
            samples_per_epoch=args.samples_per_epoch,
            val_crops_per_case=args.val_crops,
            workers=args.workers,
            amp=0 if args.no_amp else 1,
        )
        defaults.update(kw)
        j = Job(**defaults)
        jobs.append(j)

    if args.suite == "smoke":
        for s in [seeds[0]]:
            add(f"smoke_unet_seed{s}", method="baseline", block="plain", patch="48,48,48", base=args.base, seed=s, epochs=2, samples_per_epoch=40)
            add(f"smoke_resunet_seed{s}", method="baseline", block="res", patch="48,48,48", base=args.base, seed=s, epochs=2, samples_per_epoch=40)
            add(f"smoke_medpocket_film_seed{s}", method="medpocket", block="plain", conditioning="film", memory_dim=32, patch="48,48,48", base=args.base, seed=s, epochs=2, samples_per_epoch=40)
            add(f"smoke_medpocket_filmadd_seed{s}", method="medpocket", block="res", se=1, conditioning="film_add", memory_dim=64, patch="48,48,48", base=args.base, seed=s, epochs=2, samples_per_epoch=40)

    elif args.suite == "main":
        for s in seeds:
            add(f"unet_seed{s}", method="baseline", block="plain", seed=s)
            add(f"resunet_seed{s}", method="baseline", block="res", seed=s)
            add(f"seunet_seed{s}", method="baseline", block="plain", se=1, seed=s)
            add(f"resseunet_seed{s}", method="baseline", block="res", se=1, seed=s)
            add(f"medpocket_add_d64_seed{s}", method="medpocket", conditioning="add", memory_dim=64, seed=s)
            add(f"medpocket_film_d64_seed{s}", method="medpocket", conditioning="film", memory_dim=64, seed=s)
            add(f"medpocket_filmadd_d64_seed{s}", method="medpocket", block="res", se=1, conditioning="film_add", memory_dim=64, seed=s)
        for d in [8, 16, 32, 64, 128]:
            add(f"abl_mem_d{d}", method="medpocket", conditioning="film", memory_dim=d, seed=seeds[0])
        for loss in ["dice_bce", "focal_dice", "tversky"]:
            add(f"abl_loss_base_{loss}", method="baseline", block="res", se=1, loss=loss, seed=seeds[0])
            add(f"abl_loss_mp_{loss}", method="medpocket", block="res", se=1, conditioning="film", memory_dim=64, loss=loss, seed=seeds[0])
        for low in [0.1, 0.25, 0.5, 0.75]:
            add(f"low_base_{low}", method="baseline", block="res", se=1, low_data=low, seed=seeds[0])
            add(f"low_mp_{low}", method="medpocket", block="res", se=1, conditioning="film", memory_dim=64, low_data=low, seed=seeds[0])

    else:
        for s in seeds:
            for patch in ["48,48,48", "64,64,64", "80,80,80"]:
                for block in ["plain", "res"]:
                    for se in [0, 1]:
                        for loss in ["dice_bce", "focal_dice", "tversky"]:
                            add(f"full_base_{patch}_{block}_se{se}_{loss}_s{s}", method="baseline", block=block, se=se, loss=loss, patch=patch, seed=s)
                        for cond in ["add", "film", "film_add"]:
                            for d in [8, 16, 32, 64, 128]:
                                add(f"full_mp_{patch}_{block}_se{se}_{cond}_d{d}_s{s}", method="medpocket", block=block, se=se, conditioning=cond, memory_dim=d, patch=patch, seed=s)
            for low in [1.0, 0.75, 0.5, 0.25, 0.1]:
                add(f"full_low_base_{low}_s{s}", method="baseline", block="res", se=1, low_data=low, seed=s)
                add(f"full_low_mp_{low}_s{s}", method="medpocket", block="res", se=1, conditioning="film", memory_dim=64, low_data=low, seed=s)

    out = PLANS / f"plan_{args.suite}.csv"
    pd.DataFrame([asdict(j) for j in jobs]).to_csv(out, index=False)
    print("plan:", out)
    print("jobs:", len(jobs))


def train_job(cfg):
    req()
    import numpy as np
    import pandas as pd
    import torch
    from tqdm import tqdm

    seed_all(cfg.seed)
    torch.backends.cudnn.benchmark = True

    patch = tuple(map(int, cfg.patch.split(",")))
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    outdir = RUNS / cfg.name
    outdir.mkdir(parents=True, exist_ok=True)

    done = outdir / "DONE"
    if done.exists() and (outdir / "result.json").exists():
        print("[skip]", cfg.name)
        return

    print("JOB", cfg.name, "device", device, "patch", patch)

    tr = ColonDS("train", patch=patch, samples=cfg.samples_per_epoch, low=cfg.low_data, seed=cfg.seed, mode="train", val_crops=cfg.val_crops_per_case)
    va = ColonDS("val", patch=patch, samples=cfg.samples_per_epoch, low=1.0, seed=cfg.seed, mode="val", val_crops=cfg.val_crops_per_case)
    trl = loader(tr, cfg.batch, True, cfg.workers)
    val = loader(va, cfg.batch, False, max(0, min(2, cfg.workers)))

    Net = model_classes()
    model = Net(base=cfg.base, block=cfg.block, se=cfg.se, method=cfg.method, memory_dim=max(1, cfg.memory_dim), conditioning=cfg.conditioning).to(device)
    opt = torch.optim.AdamW(model.parameters(), lr=cfg.lr, weight_decay=1e-4)
    scaler = torch.cuda.amp.GradScaler(enabled=bool(cfg.amp) and device.type == "cuda")

    hist, best = [], -1
    t0 = time.time()

    for ep in range(1, cfg.epochs + 1):
        model.train()
        losses, dices = [], []
        for b in tqdm(trl, desc=f"{cfg.name} {ep}/{cfg.epochs}", leave=False):
            x = b["image"].to(device)
            y = b["label"].to(device)
            t = b["task_id"].to(device)
            opt.zero_grad(set_to_none=True)
            with torch.cuda.amp.autocast(enabled=bool(cfg.amp) and device.type == "cuda"):
                o = model(x, t)
                l = loss_fn(o, y, cfg.loss)
            scaler.scale(l).backward()
            scaler.unscale_(opt)
            torch.nn.utils.clip_grad_norm_(model.parameters(), 3.0)
            scaler.step(opt)
            scaler.update()
            losses.append(l.item())
            dices.append(metrics(o.detach(), y)["dice"])

        vm = evaluate(model, val, device, cfg.loss)
        row = {
            "epoch": ep,
            "train_loss": float(np.mean(losses)),
            "train_dice": float(np.mean(dices)),
            "val_loss": vm["loss"],
            "val_dice": vm["dice"],
            "val_iou": vm["iou"],
        }
        hist.append(row)
        pd.DataFrame(hist).to_csv(outdir / "history.csv", index=False)
        print(json.dumps({"job": cfg.name, **row}, indent=2))

        if vm["dice"] > best:
            best = vm["dice"]
            torch.save({"model": model.state_dict(), "config": asdict(cfg), "best": best}, outdir / "best_model.pt")

    final = evaluate(model, val, device, cfg.loss)
    total_params = params(model)
    memory_params = mem_params(model)
    peak = torch.cuda.max_memory_allocated() / 1024**3 if device.type == "cuda" else 0

    res = {
        **asdict(cfg),
        "best_val_dice": best,
        "final_val_dice": final["dice"],
        "final_val_iou": final["iou"],
        "params": total_params,
        "memory_params": memory_params,
        "memory_overhead": memory_params / max(1, total_params),
        "elapsed_sec": time.time() - t0,
        "peak_cuda_mem_gb": peak,
        "result_dir": str(outdir),
    }
    (outdir / "result.json").write_text(json.dumps(res, indent=2))
    pd.DataFrame([res]).to_csv(outdir / "result.csv", index=False)
    done.write_text(time.ctime())
    print("[DONE]", cfg.name, best)


def run_job(config):
    cfg = job_from_dict(json.loads(Path(config).read_text()))
    train_job(cfg)


def schedule(args):
    import pandas as pd
    df = pd.read_csv(args.plan)
    jobs = [job_from_dict(r.to_dict()) for _, r in df.iterrows()]

    active = []
    idx = 0

    def launch(j):
        cfgp = LOGS / f"{j.name}.json"
        cfgp.write_text(json.dumps(asdict(j), indent=2))
        logp = LOGS / f"{j.name}.log"
        env = os.environ.copy()
        env["CUDA_VISIBLE_DEVICES"] = str(args.gpu)
        env["PYTHONUNBUFFERED"] = "1"
        env["OMP_NUM_THREADS"] = "2"
        f = open(logp, "a", buffering=1)
        cmd = [sys.executable, __file__, "run_job", "--config", str(cfgp)]
        p = subprocess.Popen(cmd, stdout=f, stderr=subprocess.STDOUT, env=env, preexec_fn=os.setsid)
        return {"p": p, "f": f, "j": j, "log": logp}

    while idx < len(jobs) or active:
        alive = []
        for a in active:
            r = a["p"].poll()
            if r is None:
                alive.append(a)
            else:
                a["f"].write(f"\nFINISHED exit={r}\n")
                a["f"].close()
                print("[finished]", a["j"].name, "exit", r, "log", a["log"])
        active = alive

        while idx < len(jobs) and len(active) < args.max_parallel:
            j = jobs[idx]
            if args.skip_existing and (RUNS / j.name / "DONE").exists():
                print("[skip]", j.name)
                idx += 1
                continue
            a = launch(j)
            active.append(a)
            idx += 1
            print("[launch]", idx, "/", len(jobs), j.name, "pid", a["p"].pid, "log", a["log"])
            time.sleep(args.launch_delay)

        print("[status] active", len(active), "remaining", len(jobs)-idx)
        time.sleep(args.poll)


def aggregate():
    import pandas as pd
    rows = []
    for p in RUNS.glob("*/result.json"):
        try:
            rows.append(json.loads(p.read_text()))
        except Exception as e:
            print("bad", p, e)
    if not rows:
        print("no results")
        return
    df = pd.DataFrame(rows)
    out = RESULTS / "all_results_existing_colon.csv"
    df.to_csv(out, index=False)
    print("saved:", out)
    print(df.sort_values("best_val_dice", ascending=False).head(30).to_string(index=False))
    plots(out)


def plots(csvp):
    import pandas as pd
    import matplotlib.pyplot as plt
    df = pd.read_csv(csvp)
    if "best_val_dice" not in df:
        return
    d = df.sort_values("best_val_dice")
    plt.figure(figsize=(12, max(5, 0.35 * len(d))))
    plt.barh(d["name"], d["best_val_dice"])
    plt.xlabel("Best val Dice")
    plt.tight_layout()
    out = PLOTS / "best_val_dice_bar.png"
    plt.savefig(out, dpi=200)
    plt.close()

    plt.figure(figsize=(8, 6))
    plt.scatter(df["params"] / 1e6, df["best_val_dice"])
    plt.xlabel("Params, M")
    plt.ylabel("Best val Dice")
    plt.tight_layout()
    out2 = PLOTS / "accuracy_efficiency.png"
    plt.savefig(out2, dpi=200)
    plt.close()
    print("plots:", out, out2)


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)

    sub.add_parser("check")

    pc = sub.add_parser("build_cache")
    pc.add_argument("--overwrite", action="store_true")

    pp = sub.add_parser("make_plan")
    pp.add_argument("--suite", choices=["smoke", "main", "full"], default="main")
    pp.add_argument("--epochs", type=int, default=20)
    pp.add_argument("--batch", type=int, default=1)
    pp.add_argument("--base", type=int, default=12)
    pp.add_argument("--samples-per-epoch", type=int, default=250)
    pp.add_argument("--val-crops", type=int, default=4)
    pp.add_argument("--workers", type=int, default=2)
    pp.add_argument("--seeds", default="42,43,44")
    pp.add_argument("--no-amp", action="store_true")
    pp.add_argument("--lr", type=float, default=1e-3)

    pr = sub.add_parser("run_job")
    pr.add_argument("--config", required=True)

    ps = sub.add_parser("schedule")
    ps.add_argument("--plan", required=True)
    ps.add_argument("--max-parallel", type=int, default=2)
    ps.add_argument("--gpu", type=int, default=0)
    ps.add_argument("--poll", type=int, default=30)
    ps.add_argument("--launch-delay", type=int, default=5)
    ps.add_argument("--skip-existing", action="store_true")

    sub.add_parser("aggregate")

    args = ap.parse_args()

    if args.cmd == "check":
        check()
    elif args.cmd == "build_cache":
        build_cache(args.overwrite)
    elif args.cmd == "make_plan":
        make_plan(args)
    elif args.cmd == "run_job":
        run_job(args.config)
    elif args.cmd == "schedule":
        schedule(args)
    elif args.cmd == "aggregate":
        aggregate()


if __name__ == "__main__":
    main()
