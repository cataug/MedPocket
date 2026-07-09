#!/usr/bin/env python3
import json, csv, re, socket, subprocess
from pathlib import Path
from datetime import datetime

import pandas as pd

ROOT = Path("/home/tahiti/MedPocket")
RUNS = ROOT / "results/runs"
LOGS = ROOT / "logs"
OUT = ROOT / "results/master"
OUT.mkdir(parents=True, exist_ok=True)

def now():
    return datetime.now().isoformat(timespec="seconds")

def read_json(p):
    try:
        return json.loads(p.read_text())
    except Exception as e:
        return {"_read_error": str(e)}

def read_tail(p, n=120):
    try:
        lines = p.read_text(errors="replace").splitlines()
        return "\n".join(lines[-n:])
    except Exception:
        return ""

def find_log(run_name):
    pats = [
        LOGS / f"fill__{run_name}.log",
        LOGS / f"dynamic__{run_name}.log",
        LOGS / f"{run_name}.log",
    ]
    for p in pats:
        if p.exists():
            return p
    hits = sorted(LOGS.glob(f"*{run_name}*.log"), key=lambda x: x.stat().st_mtime, reverse=True)
    return hits[0] if hits else None

def classify_traceback(text):
    if not text:
        return ""
    if "DataLoader worker" in text and "Killed" in text:
        return "dataloader_worker_killed"
    if "CUDA out of memory" in text:
        return "cuda_oom"
    if "RuntimeError" in text:
        return "runtime_error"
    if "Traceback" in text:
        return "traceback"
    return ""

def get_git_hash():
    try:
        return subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=str(ROOT), text=True).strip()
    except Exception:
        return ""

def get_env():
    try:
        import torch, numpy as np
        return {
            "python": subprocess.check_output(["which", "python"], text=True).strip(),
            "torch": torch.__version__,
            "cuda_available": bool(torch.cuda.is_available()),
            "gpu": torch.cuda.get_device_name(0) if torch.cuda.is_available() else "",
            "numpy": np.__version__,
            "hostname": socket.gethostname(),
            "git_hash": get_git_hash(),
        }
    except Exception as e:
        return {"env_error": str(e), "hostname": socket.gethostname(), "git_hash": get_git_hash()}

rows = []

for run in sorted(RUNS.glob("*")):
    if not run.is_dir():
        continue

    run_name = run.name
    cfg_p = run / "config.json"
    res_p = run / "result.json"
    hist_p = run / "history.csv"
    done_p = run / "DONE"
    best_p = run / "best_model.pt"

    row = {
        "run_name": run_name,
        "run_dir": str(run),
        "status": "UNKNOWN",
        "finished": done_p.exists(),
        "has_result": res_p.exists(),
        "has_config": cfg_p.exists(),
        "has_history": hist_p.exists(),
        "has_best_model": best_p.exists(),
        "done_time": datetime.fromtimestamp(done_p.stat().st_mtime).isoformat(timespec="seconds") if done_p.exists() else "",
        "mtime": datetime.fromtimestamp(run.stat().st_mtime).isoformat(timespec="seconds"),
    }

    if cfg_p.exists():
        cfg = read_json(cfg_p)
        for k, v in cfg.items():
            row[f"cfg_{k}"] = v

    if res_p.exists():
        res = read_json(res_p)
        row.update(res)

    if hist_p.exists():
        try:
            h = pd.read_csv(hist_p)
            row["history_epochs"] = int(len(h))
            if len(h):
                row["last_epoch"] = int(h["epoch"].iloc[-1]) if "epoch" in h else len(h)
                for col in ["train_loss", "train_dice", "val_loss", "val_dice", "val_iou"]:
                    if col in h:
                        row[f"hist_last_{col}"] = float(h[col].iloc[-1])
                        row[f"hist_best_{col}"] = float(h[col].max() if "loss" not in col else h[col].min())
        except Exception as e:
            row["history_error"] = str(e)

    log_p = find_log(run_name)
    row["log_path"] = str(log_p) if log_p else ""
    tail = read_tail(log_p) if log_p else ""
    row["traceback_type"] = classify_traceback(tail)
    row["log_tail"] = tail[-4000:] if tail else ""

    if done_p.exists() and res_p.exists():
        row["status"] = "DONE"
    elif row["traceback_type"]:
        row["status"] = "FAILED"
    elif hist_p.exists() or best_p.exists() or res_p.exists():
        row["status"] = "PARTIAL"
    else:
        row["status"] = "EMPTY"

    rows.append(row)

df = pd.DataFrame(rows)

# normalized useful columns
for c in ["best_val_dice", "final_val_dice", "final_val_iou", "params", "memory_params", "elapsed_sec", "peak_cuda_mem_gb"]:
    if c in df.columns:
        df[c] = pd.to_numeric(df[c], errors="coerce")

if "memory_overhead" in df.columns:
    df["memory_overhead_pct"] = pd.to_numeric(df["memory_overhead"], errors="coerce") * 100

env = get_env()

master = {
    "generated_at": now(),
    "root": str(ROOT),
    "runs_dir": str(RUNS),
    "environment": env,
    "counts": {
        "total_run_dirs": int(len(df)),
        "done": int((df["status"] == "DONE").sum()) if len(df) else 0,
        "failed": int((df["status"] == "FAILED").sum()) if len(df) else 0,
        "partial": int((df["status"] == "PARTIAL").sum()) if len(df) else 0,
        "empty": int((df["status"] == "EMPTY").sum()) if len(df) else 0,
    },
    "runs": df.to_dict(orient="records"),
}

(OUT / "master_results.json").write_text(json.dumps(master, indent=2, ensure_ascii=False))
df.to_csv(OUT / "master_results.csv", index=False)

# done-only tables
done = df[df["status"] == "DONE"].copy()
if len(done) and "best_val_dice" in done:
    best = done.sort_values("best_val_dice", ascending=False)
    best.to_json(OUT / "best_results.json", orient="records", indent=2, force_ascii=False)
    best.to_csv(OUT / "best_results.csv", index=False)

    key_cols = [c for c in [
        "run_name", "method", "block", "se", "conditioning", "memory_dim", "loss",
        "low_data", "patch", "base", "seed", "best_val_dice", "final_val_dice",
        "final_val_iou", "params", "memory_params", "memory_overhead_pct",
        "elapsed_sec", "peak_cuda_mem_gb"
    ] if c in best.columns]
    best[key_cols].head(50).to_csv(OUT / "paper_top50.csv", index=False)

    group_cols = [c for c in ["method", "block", "se", "conditioning", "memory_dim", "loss", "low_data", "patch", "base"] if c in done.columns]
    metric_cols = [c for c in ["best_val_dice", "final_val_dice", "final_val_iou", "params", "memory_params", "elapsed_sec", "peak_cuda_mem_gb"] if c in done.columns]
    if group_cols and metric_cols:
        summary = done.groupby(group_cols, dropna=False)[metric_cols].agg(["mean", "std", "count"]).reset_index()
        summary.to_csv(OUT / "summary_by_config.csv", index=False)

# failed table
failed = df[df["status"] == "FAILED"].copy()
if len(failed):
    cols = [c for c in ["run_name", "traceback_type", "log_path", "mtime", "log_tail"] if c in failed.columns]
    failed[cols].to_csv(OUT / "failed_runs.csv", index=False)
    failed[cols].to_json(OUT / "failed_runs.json", orient="records", indent=2, force_ascii=False)

print("=" * 90)
print("MASTER RESULTS BUILT")
print("=" * 90)
print("total:", len(df))
print(master["counts"])
print("saved:")
print(" ", OUT / "master_results.json")
print(" ", OUT / "master_results.csv")
print(" ", OUT / "best_results.json")
print(" ", OUT / "paper_top50.csv")
print(" ", OUT / "summary_by_config.csv")
print(" ", OUT / "failed_runs.csv")

if len(done) and "best_val_dice" in done:
    show_cols = [c for c in ["run_name", "best_val_dice", "final_val_dice", "final_val_iou", "params", "memory_params", "elapsed_sec"] if c in done.columns]
    print("\nTOP 20:")
    print(done.sort_values("best_val_dice", ascending=False)[show_cols].head(20).to_string(index=False))
