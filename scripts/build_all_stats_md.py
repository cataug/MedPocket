#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import argparse
import json
import subprocess
from pathlib import Path
from datetime import datetime

import pandas as pd

ROOT = Path("/home/tahiti/MedPocket")
MASTER_DIR = ROOT / "results/master"
MASTER_CSV = MASTER_DIR / "master_results.csv"
OUT_MD = MASTER_DIR / "ALL_STATS.md"

PLAN_FILES = {
    "full": ROOT / "results/plans/plan_full.csv",
    "workshop_rescue_33": ROOT / "results/plans/plan_workshop_rescue_33.csv",
    "rescue_many": ROOT / "results/plans/plan_rescue_many_medpocket.csv",
    "rescue_big": ROOT / "results/plans/plan_rescue_big_medpocket.csv",
}


def run(cmd):
    subprocess.run(cmd, cwd=str(ROOT), check=True)


def rebuild_master():
    run(["python", "scripts/build_master_results.py"])


def read_csv(path):
    if not path.exists():
        return pd.DataFrame()
    try:
        return pd.read_csv(path)
    except Exception:
        return pd.DataFrame()


def num(df, cols):
    for c in cols:
        if c in df.columns:
            df[c] = pd.to_numeric(df[c], errors="coerce")
    return df


def fmt(x, nd=4):
    try:
        if pd.isna(x):
            return ""
        return f"{float(x):.{nd}f}"
    except Exception:
        return str(x)


def fmt_int(x):
    try:
        if pd.isna(x):
            return ""
        return str(int(float(x)))
    except Exception:
        return str(x)


def safe_cols(df, cols):
    return [c for c in cols if c in df.columns]


def md_table(df, cols=None, max_rows=None, float_cols=None, int_cols=None):
    if df is None or len(df) == 0:
        return "_empty_\n"

    d = df.copy()
    if cols is not None:
        cols = safe_cols(d, cols)
        d = d[cols]

    if max_rows is not None:
        d = d.head(max_rows)

    float_cols = set(float_cols or [])
    int_cols = set(int_cols or [])

    for c in d.columns:
        if c in float_cols:
            d[c] = d[c].map(lambda x: fmt(x, 4))
        elif c in int_cols:
            d[c] = d[c].map(fmt_int)
        else:
            d[c] = d[c].fillna("").astype(str)

    headers = list(d.columns)
    lines = []
    lines.append("| " + " | ".join(headers) + " |")
    lines.append("| " + " | ".join(["---"] * len(headers)) + " |")

    for _, row in d.iterrows():
        vals = []
        for c in headers:
            v = str(row[c]).replace("\n", " ").replace("|", "\\|")
            vals.append(v)
        lines.append("| " + " | ".join(vals) + " |")

    return "\n".join(lines) + "\n"


def plan_count(path):
    if not path.exists():
        return None
    try:
        return max(0, sum(1 for _ in path.open()) - 1)
    except Exception:
        return None


def plan_names(path):
    if not path.exists():
        return set()
    try:
        p = pd.read_csv(path)
        if "name" in p.columns:
            return set(p["name"].astype(str).tolist())
    except Exception:
        pass
    return set()


def add_basic_flags(df):
    df = df.copy()
    if "run_name" not in df.columns:
        df["run_name"] = ""

    df["is_workshop_rescue"] = df["run_name"].astype(str).str.contains("workshop_rescue", na=False)
    df["is_rescue"] = df["run_name"].astype(str).str.contains("rescue", na=False)
    df["is_full"] = df["run_name"].astype(str).str.startswith("full_", na=False)
    df["is_smoke"] = df["run_name"].astype(str).str.startswith("smoke_", na=False)
    return df


def best_row(df, query=None):
    d = df.copy()
    if query is not None:
        d = d.query(query)
    if len(d) == 0 or "best_val_dice" not in d.columns:
        return None
    d = d.dropna(subset=["best_val_dice"])
    if len(d) == 0:
        return None
    return d.sort_values("best_val_dice", ascending=False).iloc[0].to_dict()


def row_to_small_dict(r):
    if not r:
        return {}
    keys = [
        "run_name", "method", "block", "se", "conditioning", "memory_dim", "loss",
        "patch", "seed", "best_val_dice", "final_val_dice", "final_val_iou",
        "params", "memory_params", "memory_overhead_pct", "elapsed_sec",
        "peak_cuda_mem_gb"
    ]
    return {k: r.get(k, "") for k in keys if k in r}


def small_kv_table(d):
    if not d:
        return "_empty_\n"
    rows = []
    for k, v in d.items():
        if isinstance(v, float):
            if "dice" in k or "iou" in k or "overhead" in k or "gb" in k:
                v = fmt(v, 4)
            else:
                v = fmt(v, 2)
        rows.append({"field": k, "value": v})
    return md_table(pd.DataFrame(rows), ["field", "value"])


def group_summary(df, group_cols, metric="best_val_dice"):
    group_cols = safe_cols(df, group_cols)
    if len(df) == 0 or not group_cols or metric not in df.columns:
        return pd.DataFrame()

    d = (
        df.groupby(group_cols, dropna=False)
        .agg(
            n=(metric, "count"),
            mean=(metric, "mean"),
            std=(metric, "std"),
            min=(metric, "min"),
            max=(metric, "max"),
        )
        .reset_index()
        .sort_values(["mean", "max"], ascending=False)
    )
    return d


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--refresh-master", action="store_true")
    ap.add_argument("--out", default=str(OUT_MD))
    args = ap.parse_args()

    if args.refresh_master or not MASTER_CSV.exists():
        rebuild_master()

    df = read_csv(MASTER_CSV)
    if len(df) == 0:
        raise SystemExit(f"empty or missing: {MASTER_CSV}")

    df = add_basic_flags(df)

    numeric_cols = [
        "best_val_dice", "final_val_dice", "final_val_iou",
        "params", "memory_params", "memory_overhead", "memory_overhead_pct",
        "elapsed_sec", "peak_cuda_mem_gb", "seed", "memory_dim", "se",
        "base", "epochs", "batch", "samples_per_epoch", "val_crops_per_case",
        "workers", "amp"
    ]
    df = num(df, numeric_cols)

    if "status" not in df.columns:
        df["status"] = "UNKNOWN"

    done = df[df["status"].astype(str).eq("DONE")].copy()
    failed = df[df["status"].astype(str).eq("FAILED")].copy()
    partial = df[~df["status"].astype(str).isin(["DONE", "FAILED"])].copy()
    rescue = df[df["is_workshop_rescue"]].copy()
    rescue_done = rescue[rescue["status"].astype(str).eq("DONE")].copy()

    lines = []
    lines.append("# ALL_STATS")
    lines.append("")
    lines.append(f"- generated_at: `{datetime.now().isoformat(timespec='seconds')}`")
    lines.append(f"- root: `{ROOT}`")
    lines.append(f"- source: `{MASTER_CSV}`")
    lines.append("")

    # Counts
    lines.append("## 1. Counts")
    lines.append("")
    counts = pd.DataFrame([
        {"metric": "run_dirs_total", "value": len(df)},
        {"metric": "done_total", "value": len(done)},
        {"metric": "failed_total", "value": len(failed)},
        {"metric": "partial_or_empty_total", "value": len(partial)},
        {"metric": "full_done", "value": int(((df["is_full"]) & (df["status"].astype(str).eq("DONE"))).sum())},
        {"metric": "rescue_done", "value": len(rescue_done)},
        {"metric": "workshop_rescue_found", "value": len(rescue)},
    ])
    lines.append(md_table(counts, ["metric", "value"]))
    lines.append("")

    # Plan progress
    lines.append("## 2. Plan progress")
    lines.append("")
    progress_rows = []
    for label, path in PLAN_FILES.items():
        n_plan = plan_count(path)
        names = plan_names(path)
        if names:
            found = df[df["run_name"].astype(str).isin(names)]
            done_n = int(found["status"].astype(str).eq("DONE").sum())
            failed_n = int(found["status"].astype(str).eq("FAILED").sum())
            partial_n = int(len(found) - done_n - failed_n)
            found_n = int(len(found))
        else:
            found_n = done_n = failed_n = partial_n = 0

        progress_rows.append({
            "plan": label,
            "plan_jobs": n_plan if n_plan is not None else "",
            "found_runs": found_n,
            "done": done_n,
            "failed": failed_n,
            "partial_or_empty": partial_n,
            "path": str(path) if path.exists() else "",
        })
    lines.append(md_table(pd.DataFrame(progress_rows), int_cols=["plan_jobs", "found_runs", "done", "failed", "partial_or_empty"]))
    lines.append("")

    # Best runs
    lines.append("## 3. Best runs")
    lines.append("")
    best_global = best_row(done)
    best_baseline = best_row(done, "method == 'baseline'") if "method" in done.columns else None
    best_mp = best_row(done, "method == 'medpocket'") if "method" in done.columns else None
    best_rescue = best_row(rescue_done)
    best_rescue_baseline = best_row(rescue_done, "method == 'baseline'") if "method" in rescue_done.columns else None
    best_rescue_mp = best_row(rescue_done, "method == 'medpocket'") if "method" in rescue_done.columns else None

    best_rows = []
    for label, r in [
        ("global_best", best_global),
        ("baseline_best", best_baseline),
        ("medpocket_best", best_mp),
        ("workshop_rescue_best", best_rescue),
        ("workshop_rescue_baseline_best", best_rescue_baseline),
        ("workshop_rescue_medpocket_best", best_rescue_mp),
    ]:
        rr = row_to_small_dict(r)
        rr = {"case": label, **rr}
        best_rows.append(rr)

    best_df = pd.DataFrame(best_rows)
    best_cols = [
        "case", "run_name", "method", "block", "se", "conditioning", "memory_dim",
        "loss", "patch", "seed", "best_val_dice", "final_val_iou",
        "params", "memory_params", "memory_overhead_pct", "elapsed_sec"
    ]
    lines.append(md_table(
        best_df,
        best_cols,
        float_cols=["best_val_dice", "final_val_iou", "memory_overhead_pct", "elapsed_sec"],
        int_cols=["params", "memory_params", "seed", "memory_dim", "se"]
    ))
    lines.append("")

    # Gaps
    lines.append("## 4. Best gaps")
    lines.append("")
    gap_rows = []

    def add_gap(label, a, b):
        if a and b and "best_val_dice" in a and "best_val_dice" in b:
            gap_rows.append({
                "gap": label,
                "left": a.get("run_name", ""),
                "right": b.get("run_name", ""),
                "left_dice": a.get("best_val_dice", ""),
                "right_dice": b.get("best_val_dice", ""),
                "left_minus_right": float(a.get("best_val_dice")) - float(b.get("best_val_dice")),
            })

    add_gap("best_medpocket_minus_best_baseline", best_mp, best_baseline)
    add_gap("best_rescue_medpocket_minus_best_rescue_baseline", best_rescue_mp, best_rescue_baseline)
    add_gap("best_rescue_minus_global_best", best_rescue, best_global)

    lines.append(md_table(
        pd.DataFrame(gap_rows),
        ["gap", "left", "right", "left_dice", "right_dice", "left_minus_right"],
        float_cols=["left_dice", "right_dice", "left_minus_right"]
    ))
    lines.append("")

    # Global top
    lines.append("## 5. Global top 30")
    lines.append("")
    top_cols = [
        "run_name", "method", "block", "se", "conditioning", "memory_dim", "loss",
        "patch", "seed", "best_val_dice", "final_val_dice", "final_val_iou",
        "params", "memory_params", "memory_overhead_pct", "elapsed_sec"
    ]
    global_top = done.sort_values("best_val_dice", ascending=False) if "best_val_dice" in done.columns else done
    lines.append(md_table(
        global_top,
        top_cols,
        max_rows=30,
        float_cols=["best_val_dice", "final_val_dice", "final_val_iou", "memory_overhead_pct", "elapsed_sec"],
        int_cols=["se", "memory_dim", "seed", "params", "memory_params"]
    ))
    lines.append("")

    # Rescue top
    lines.append("## 6. Workshop rescue top")
    lines.append("")
    rescue_top = rescue_done.sort_values("best_val_dice", ascending=False) if "best_val_dice" in rescue_done.columns else rescue_done
    lines.append(md_table(
        rescue_top,
        top_cols,
        max_rows=50,
        float_cols=["best_val_dice", "final_val_dice", "final_val_iou", "memory_overhead_pct", "elapsed_sec"],
        int_cols=["se", "memory_dim", "seed", "params", "memory_params"]
    ))
    lines.append("")

    # Method-level summary
    lines.append("## 7. Summary by method")
    lines.append("")
    s_method = group_summary(done, ["method"])
    lines.append(md_table(
        s_method,
        float_cols=["mean", "std", "min", "max"],
        int_cols=["n"]
    ))
    lines.append("")

    lines.append("## 8. Summary by method/loss")
    lines.append("")
    s_method_loss = group_summary(done, ["method", "loss"])
    lines.append(md_table(
        s_method_loss,
        float_cols=["mean", "std", "min", "max"],
        int_cols=["n"]
    ))
    lines.append("")

    lines.append("## 9. Summary by method/block/loss")
    lines.append("")
    s_method_block_loss = group_summary(done, ["method", "block", "loss"])
    lines.append(md_table(
        s_method_block_loss,
        float_cols=["mean", "std", "min", "max"],
        int_cols=["n"]
    ))
    lines.append("")

    # MedPocket summaries
    mp_done = done[done.get("method", pd.Series(index=done.index, dtype=str)).astype(str).eq("medpocket")].copy()
    lines.append("## 10. MedPocket summary by conditioning")
    lines.append("")
    s_mp_cond = group_summary(mp_done, ["conditioning"])
    lines.append(md_table(
        s_mp_cond,
        float_cols=["mean", "std", "min", "max"],
        int_cols=["n"]
    ))
    lines.append("")

    lines.append("## 11. MedPocket summary by conditioning/memory_dim")
    lines.append("")
    s_mp_cond_dim = group_summary(mp_done, ["conditioning", "memory_dim"])
    lines.append(md_table(
        s_mp_cond_dim,
        max_rows=100,
        float_cols=["mean", "std", "min", "max"],
        int_cols=["n", "memory_dim"]
    ))
    lines.append("")

    lines.append("## 12. MedPocket summary by loss/conditioning/memory_dim")
    lines.append("")
    s_mp_loss_cond_dim = group_summary(mp_done, ["loss", "conditioning", "memory_dim"])
    lines.append(md_table(
        s_mp_loss_cond_dim,
        max_rows=150,
        float_cols=["mean", "std", "min", "max"],
        int_cols=["n", "memory_dim"]
    ))
    lines.append("")

    # Rescue specific summaries
    lines.append("## 13. Workshop rescue summary by method")
    lines.append("")
    lines.append(md_table(
        group_summary(rescue_done, ["method"]),
        float_cols=["mean", "std", "min", "max"],
        int_cols=["n"]
    ))
    lines.append("")

    lines.append("## 14. Workshop rescue summary by method/conditioning/memory_dim")
    lines.append("")
    lines.append(md_table(
        group_summary(rescue_done, ["method", "conditioning", "memory_dim"]),
        max_rows=100,
        float_cols=["mean", "std", "min", "max"],
        int_cols=["n", "memory_dim"]
    ))
    lines.append("")

    # Seed stability
    lines.append("## 15. Seed statistics")
    lines.append("")
    seed_group_cols = ["method", "block", "se", "conditioning", "memory_dim", "loss", "patch"]
    seed_stats = group_summary(done, seed_group_cols)
    seed_stats = seed_stats[seed_stats["n"] >= 2].copy() if len(seed_stats) and "n" in seed_stats.columns else seed_stats
    lines.append(md_table(
        seed_stats,
        max_rows=150,
        float_cols=["mean", "std", "min", "max"],
        int_cols=["n", "se", "memory_dim"]
    ))
    lines.append("")

    # Efficiency
    lines.append("## 16. Efficiency top by Dice with overhead")
    lines.append("")
    eff = done.copy()
    if "best_val_dice" in eff.columns:
        eff = eff.sort_values(["best_val_dice"], ascending=False)
    eff_cols = [
        "run_name", "method", "conditioning", "memory_dim", "loss",
        "best_val_dice", "params", "memory_params", "memory_overhead_pct",
        "elapsed_sec", "peak_cuda_mem_gb"
    ]
    lines.append(md_table(
        eff,
        eff_cols,
        max_rows=40,
        float_cols=["best_val_dice", "memory_overhead_pct", "elapsed_sec", "peak_cuda_mem_gb"],
        int_cols=["memory_dim", "params", "memory_params"]
    ))
    lines.append("")

    # Failed and partial
    lines.append("## 17. Failed runs")
    lines.append("")
    failed_cols = ["run_name", "traceback_type", "method", "block", "conditioning", "memory_dim", "loss", "seed", "log_path"]
    lines.append(md_table(failed, failed_cols, max_rows=100))
    lines.append("")

    lines.append("## 18. Partial/empty runs")
    lines.append("")
    partial_cols = ["run_name", "status", "method", "block", "conditioning", "memory_dim", "loss", "seed", "run_dir", "log_path"]
    lines.append(md_table(partial, partial_cols, max_rows=100))
    lines.append("")

    # Output paths
    lines.append("## 19. Files")
    lines.append("")
    file_rows = [
        {"file": "master_results_csv", "path": str(MASTER_CSV)},
        {"file": "all_stats_md", "path": str(args.out)},
    ]
    for label, path in PLAN_FILES.items():
        if path.exists():
            file_rows.append({"file": f"plan_{label}", "path": str(path)})
    lines.append(md_table(pd.DataFrame(file_rows), ["file", "path"]))
    lines.append("")

    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("\n".join(lines), encoding="utf-8")

    print("saved:", out)
    print("runs:", len(df), "done:", len(done), "failed:", len(failed), "partial:", len(partial))
    print("rescue_done:", len(rescue_done))

    if best_global:
        print("global_best:", best_global.get("run_name"), best_global.get("best_val_dice"))
    if best_baseline:
        print("baseline_best:", best_baseline.get("run_name"), best_baseline.get("best_val_dice"))
    if best_mp:
        print("medpocket_best:", best_mp.get("run_name"), best_mp.get("best_val_dice"))


if __name__ == "__main__":
    main()
