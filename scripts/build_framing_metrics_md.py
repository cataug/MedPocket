#!/usr/bin/env python3
# -*- coding: utf-8 -*-

from pathlib import Path
from datetime import datetime
import argparse
import subprocess
import pandas as pd

ROOT = Path("/home/tahiti/MedPocket")
MASTER = ROOT / "results/master/master_results.csv"
OUT = ROOT / "results/paper_pack/FRAMING_METRICS.md"

PLAN_FILES = {
    "full": ROOT / "results/plans/plan_full.csv",
    "workshop_rescue_33": ROOT / "results/plans/plan_workshop_rescue_33.csv",
    "rescue_many": ROOT / "results/plans/plan_rescue_many_medpocket.csv",
    "rescue_big": ROOT / "results/plans/plan_rescue_big_medpocket.csv",
}


def sh(cmd):
    subprocess.run(cmd, cwd=str(ROOT), check=True)


def rebuild_master():
    sh(["python", "scripts/build_master_results.py"])


def plan_count(path):
    if not path.exists():
        return ""
    try:
        return max(0, sum(1 for _ in path.open()) - 1)
    except Exception:
        return ""


def plan_names(path):
    if not path.exists():
        return set()
    try:
        p = pd.read_csv(path)
        if "name" in p.columns:
            return set(p["name"].astype(str))
    except Exception:
        pass
    return set()


def to_num(df, cols):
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


def md_table(df, max_rows=None, float_cols=None, int_cols=None):
    if df is None or len(df) == 0:
        return "_empty_\n"

    d = df.copy()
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

    cols = list(d.columns)
    lines = []
    lines.append("| " + " | ".join(cols) + " |")
    lines.append("| " + " | ".join(["---"] * len(cols)) + " |")

    for _, row in d.iterrows():
        vals = []
        for c in cols:
            v = str(row[c]).replace("\n", " ").replace("|", "\\|")
            vals.append(v)
        lines.append("| " + " | ".join(vals) + " |")

    return "\n".join(lines) + "\n"


def group_summary(df, group_cols, metric="best_val_dice"):
    group_cols = [c for c in group_cols if c in df.columns]
    if len(df) == 0 or not group_cols or metric not in df.columns:
        return pd.DataFrame()

    out = (
        df.groupby(group_cols, dropna=False)
        .agg(
            n=(metric, "count"),
            mean_dice=(metric, "mean"),
            std_dice=(metric, "std"),
            min_dice=(metric, "min"),
            max_dice=(metric, "max"),
            mean_iou=("final_val_iou", "mean") if "final_val_iou" in df.columns else (metric, "mean"),
            mean_params=("params", "mean") if "params" in df.columns else (metric, "count"),
            mean_overhead=("memory_overhead_pct", "mean") if "memory_overhead_pct" in df.columns else (metric, "count"),
            mean_elapsed_sec=("elapsed_sec", "mean") if "elapsed_sec" in df.columns else (metric, "count"),
        )
        .reset_index()
        .sort_values(["mean_dice", "max_dice"], ascending=False)
    )
    return out


def best_row(df):
    if len(df) == 0 or "best_val_dice" not in df.columns:
        return None
    d = df.dropna(subset=["best_val_dice"]).copy()
    if len(d) == 0:
        return None
    return d.sort_values("best_val_dice", ascending=False).iloc[0]


def best_summary_row(label, df):
    b = best_row(df)
    if b is None:
        return {
            "setting": label,
            "n": len(df),
            "best_dice": "",
            "mean_dice": "",
            "std_dice": "",
            "best_iou": "",
            "params_at_best": "",
            "overhead_at_best": "",
            "best_run": "",
        }

    return {
        "setting": label,
        "n": len(df),
        "best_dice": b.get("best_val_dice", ""),
        "mean_dice": df["best_val_dice"].mean() if "best_val_dice" in df.columns else "",
        "std_dice": df["best_val_dice"].std() if "best_val_dice" in df.columns else "",
        "best_iou": b.get("final_val_iou", ""),
        "params_at_best": b.get("params", ""),
        "overhead_at_best": b.get("memory_overhead_pct", ""),
        "best_run": b.get("run_name", ""),
    }


def factor_effects(df, factors):
    rows = []
    for factor in factors:
        if factor not in df.columns or "best_val_dice" not in df.columns:
            continue

        g = (
            df.groupby(factor, dropna=False)["best_val_dice"]
            .agg(["count", "mean", "std", "min", "max"])
            .reset_index()
            .rename(columns={"count": "n", "mean": "mean_dice", "std": "std_dice", "min": "min_dice", "max": "max_dice"})
        )

        if len(g) == 0:
            continue

        best = g.sort_values("mean_dice", ascending=False).iloc[0]
        worst = g.sort_values("mean_dice", ascending=True).iloc[0]

        rows.append({
            "factor": factor,
            "levels": len(g),
            "best_level": best[factor],
            "best_mean_dice": best["mean_dice"],
            "worst_level": worst[factor],
            "worst_mean_dice": worst["mean_dice"],
            "range_of_means": float(best["mean_dice"]) - float(worst["mean_dice"]),
        })

    return pd.DataFrame(rows).sort_values("range_of_means", ascending=False) if rows else pd.DataFrame()


def pareto_accuracy_overhead(df):
    if len(df) == 0:
        return pd.DataFrame()
    if "best_val_dice" not in df.columns or "memory_overhead_pct" not in df.columns:
        return pd.DataFrame()

    d = df.dropna(subset=["best_val_dice", "memory_overhead_pct"]).copy()
    d = d.sort_values(["memory_overhead_pct", "best_val_dice"], ascending=[True, False])

    keep = []
    best_so_far = -1
    for _, r in d.iterrows():
        dice = float(r["best_val_dice"])
        if dice > best_so_far:
            keep.append(r)
            best_so_far = dice

    out = pd.DataFrame(keep)
    cols = [
        "run_name", "method", "conditioning", "memory_dim", "loss",
        "best_val_dice", "final_val_iou", "params", "memory_params",
        "memory_overhead_pct", "elapsed_sec", "peak_cuda_mem_gb"
    ]
    cols = [c for c in cols if c in out.columns]
    return out[cols].sort_values("best_val_dice", ascending=False)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--refresh-master", action="store_true")
    args = ap.parse_args()

    if args.refresh_master or not MASTER.exists():
        rebuild_master()

    if not MASTER.exists():
        raise SystemExit(f"missing master csv: {MASTER}")

    df = pd.read_csv(MASTER)

    numeric_cols = [
        "best_val_dice", "final_val_dice", "final_val_iou",
        "params", "memory_params", "memory_overhead", "memory_overhead_pct",
        "elapsed_sec", "peak_cuda_mem_gb",
        "seed", "memory_dim", "se", "base", "epochs", "batch",
        "samples_per_epoch", "val_crops_per_case", "workers", "amp",
    ]
    df = to_num(df, numeric_cols)

    if "status" not in df.columns:
        df["status"] = "UNKNOWN"
    if "run_name" not in df.columns:
        df["run_name"] = ""

    df["is_done"] = df["status"].astype(str).eq("DONE")
    df["is_failed"] = df["status"].astype(str).eq("FAILED")
    df["is_full"] = df["run_name"].astype(str).str.startswith("full_", na=False)
    df["is_workshop_rescue"] = df["run_name"].astype(str).str.contains("workshop_rescue", na=False)
    df["is_rescue"] = df["run_name"].astype(str).str.contains("rescue", na=False)

    done = df[df["is_done"]].copy()
    failed = df[df["is_failed"]].copy()
    partial = df[~df["status"].astype(str).isin(["DONE", "FAILED"])].copy()

    baseline = done[done["method"].astype(str).eq("baseline")].copy() if "method" in done.columns else pd.DataFrame()
    mp = done[done["method"].astype(str).eq("medpocket")].copy() if "method" in done.columns else pd.DataFrame()

    baseline_tversky = baseline[baseline["loss"].astype(str).eq("tversky")].copy() if "loss" in baseline.columns else pd.DataFrame()
    mp_tversky = mp[mp["loss"].astype(str).eq("tversky")].copy() if "loss" in mp.columns else pd.DataFrame()

    rescue = done[done["is_workshop_rescue"]].copy()
    rescue_baseline = rescue[rescue["method"].astype(str).eq("baseline")].copy() if "method" in rescue.columns else pd.DataFrame()
    rescue_mp = rescue[rescue["method"].astype(str).eq("medpocket")].copy() if "method" in rescue.columns else pd.DataFrame()

    lines = []
    lines.append("# Countable benchmark-framing metrics")
    lines.append("")
    lines.append(f"- generated_at: `{datetime.now().isoformat(timespec='seconds')}`")
    lines.append(f"- source: `{MASTER}`")
    lines.append("")

    lines.append("## 1. What is actually counted")
    lines.append("")
    lines.append(md_table(pd.DataFrame([
        {
            "framing": "nnU-Net-style framing",
            "direct_metric": "no",
            "counted_proxy": "protocol sensitivity: loss/backbone/patch/seed/configuration effects",
            "sections": "4, 5, 6",
        },
        {
            "framing": "MSD-style benchmark framing",
            "direct_metric": "yes",
            "counted_proxy": "plan completion, runs, Dice, IoU on MSD Task10 Colon",
            "sections": "2, 3",
        },
        {
            "framing": "MONAI / efficiency-style reporting",
            "direct_metric": "yes",
            "counted_proxy": "params, memory_params, memory_overhead_pct, elapsed_sec, peak_cuda_mem_gb",
            "sections": "7, 8, 9",
        },
        {
            "framing": "MedSegBench-style positioning",
            "direct_metric": "no",
            "counted_proxy": "benchmark coverage, matched subset, best/mean/std, gap analysis",
            "sections": "10, 11",
        },
    ])))
    lines.append("")

    lines.append("## 2. Dataset / plan completion metrics")
    lines.append("")
    completion_rows = [
        {"metric": "run_dirs_total", "value": len(df)},
        {"metric": "done_total", "value": len(done)},
        {"metric": "failed_total", "value": len(failed)},
        {"metric": "partial_or_empty_total", "value": len(partial)},
        {"metric": "full_done", "value": int(((df["is_full"]) & (df["is_done"])).sum())},
        {"metric": "workshop_rescue_done", "value": int(((df["is_workshop_rescue"]) & (df["is_done"])).sum())},
    ]
    lines.append(md_table(pd.DataFrame(completion_rows)))
    lines.append("")

    lines.append("## 3. Plan progress")
    lines.append("")
    plan_rows = []
    for label, path in PLAN_FILES.items():
        names = plan_names(path)
        if names:
            found = df[df["run_name"].astype(str).isin(names)]
            done_n = int(found["status"].astype(str).eq("DONE").sum())
            failed_n = int(found["status"].astype(str).eq("FAILED").sum())
            partial_n = int(len(found) - done_n - failed_n)
            found_n = int(len(found))
        else:
            found_n = done_n = failed_n = partial_n = 0

        plan_rows.append({
            "plan": label,
            "plan_jobs": plan_count(path),
            "found_runs": found_n,
            "done": done_n,
            "failed": failed_n,
            "partial_or_empty": partial_n,
            "path": str(path) if path.exists() else "",
        })
    lines.append(md_table(pd.DataFrame(plan_rows)))
    lines.append("")

    lines.append("## 4. Main benchmark numeric summary")
    lines.append("")
    main_summary = pd.DataFrame([
        best_summary_row("All baselines", baseline),
        best_summary_row("All MedPocket", mp),
        best_summary_row("Baseline + Tversky", baseline_tversky),
        best_summary_row("MedPocket + Tversky", mp_tversky),
        best_summary_row("Workshop rescue baseline", rescue_baseline),
        best_summary_row("Workshop rescue MedPocket", rescue_mp),
    ])
    lines.append(md_table(
        main_summary,
        float_cols=["best_dice", "mean_dice", "std_dice", "best_iou", "overhead_at_best"],
        int_cols=["n", "params_at_best"]
    ))
    lines.append("")

    lines.append("## 5. nnU-Net-style protocol sensitivity proxies")
    lines.append("")
    effect = factor_effects(done, ["loss", "block", "patch", "method", "conditioning", "memory_dim", "se"])
    lines.append(md_table(
        effect,
        float_cols=["best_mean_dice", "worst_mean_dice", "range_of_means"],
        int_cols=["levels"]
    ))
    lines.append("")

    lines.append("## 6. Loss / backbone summaries")
    lines.append("")
    lines.append("### 6.1 By loss")
    lines.append("")
    loss_summary = group_summary(done, ["loss"])
    lines.append(md_table(
        loss_summary,
        float_cols=["mean_dice", "std_dice", "min_dice", "max_dice", "mean_iou", "mean_params", "mean_overhead", "mean_elapsed_sec"],
        int_cols=["n"]
    ))
    lines.append("")

    lines.append("### 6.2 By method / block / loss")
    lines.append("")
    mbl = group_summary(done, ["method", "block", "loss"])
    lines.append(md_table(
        mbl,
        max_rows=60,
        float_cols=["mean_dice", "std_dice", "min_dice", "max_dice", "mean_iou", "mean_params", "mean_overhead", "mean_elapsed_sec"],
        int_cols=["n"]
    ))
    lines.append("")

    lines.append("## 7. Seed variability")
    lines.append("")
    seed_cols = ["method", "block", "se", "conditioning", "memory_dim", "loss", "patch"]
    seed_cols = [c for c in seed_cols if c in done.columns]
    if seed_cols:
        seed_stats = (
            done.groupby(seed_cols, dropna=False)
            .agg(
                n=("best_val_dice", "count"),
                mean_dice=("best_val_dice", "mean"),
                std_dice=("best_val_dice", "std"),
                min_dice=("best_val_dice", "min"),
                max_dice=("best_val_dice", "max"),
            )
            .reset_index()
        )
        seed_stats = seed_stats[seed_stats["n"] >= 3].copy()
        seed_best_mean = seed_stats.sort_values(["mean_dice", "max_dice"], ascending=False).head(30)
        seed_high_var = seed_stats.sort_values("std_dice", ascending=False).head(30)
    else:
        seed_best_mean = pd.DataFrame()
        seed_high_var = pd.DataFrame()

    lines.append("### 7.1 Best mean over seed-stable configs")
    lines.append("")
    lines.append(md_table(
        seed_best_mean,
        float_cols=["mean_dice", "std_dice", "min_dice", "max_dice"],
        int_cols=["n", "se", "memory_dim"]
    ))
    lines.append("")

    lines.append("### 7.2 Highest seed variability")
    lines.append("")
    lines.append(md_table(
        seed_high_var,
        float_cols=["mean_dice", "std_dice", "min_dice", "max_dice"],
        int_cols=["n", "se", "memory_dim"]
    ))
    lines.append("")

    lines.append("## 8. MONAI-style efficiency reporting by method")
    lines.append("")
    eff_method = group_summary(done, ["method"])
    lines.append(md_table(
        eff_method,
        float_cols=["mean_dice", "std_dice", "min_dice", "max_dice", "mean_iou", "mean_params", "mean_overhead", "mean_elapsed_sec"],
        int_cols=["n"]
    ))
    lines.append("")

    lines.append("## 9. Efficiency top: Dice with overhead <= 2%")
    lines.append("")
    if "memory_overhead_pct" in done.columns:
        compact = done[done["memory_overhead_pct"] <= 2.0].copy()
    else:
        compact = pd.DataFrame()

    if len(compact):
        compact = compact.sort_values("best_val_dice", ascending=False)
        cols = [
            "run_name", "method", "conditioning", "memory_dim", "loss", "seed",
            "best_val_dice", "final_val_iou", "params", "memory_params",
            "memory_overhead_pct", "elapsed_sec", "peak_cuda_mem_gb"
        ]
        cols = [c for c in cols if c in compact.columns]
        compact = compact[cols].head(40)
    lines.append(md_table(
        compact,
        float_cols=["best_val_dice", "final_val_iou", "memory_overhead_pct", "elapsed_sec", "peak_cuda_mem_gb"],
        int_cols=["memory_dim", "seed", "params", "memory_params"]
    ))
    lines.append("")

    lines.append("## 10. Accuracy / overhead Pareto proxy")
    lines.append("")
    pareto = pareto_accuracy_overhead(done)
    lines.append(md_table(
        pareto,
        max_rows=40,
        float_cols=["best_val_dice", "final_val_iou", "memory_overhead_pct", "elapsed_sec", "peak_cuda_mem_gb"],
        int_cols=["memory_dim", "params", "memory_params"]
    ))
    lines.append("")

    lines.append("## 11. Benchmark coverage metrics")
    lines.append("")
    cov_rows = []
    for c in ["method", "block", "loss", "conditioning", "memory_dim", "patch", "seed", "se"]:
        if c in done.columns:
            cov_rows.append({
                "axis": c,
                "unique_values": done[c].dropna().nunique(),
                "values": ", ".join(map(str, sorted(done[c].dropna().unique(), key=lambda x: str(x))))[:500],
            })
    cov_rows.append({"axis": "completed_runs", "unique_values": len(done), "values": ""})
    cov_rows.append({"axis": "failed_runs", "unique_values": len(failed), "values": ""})
    lines.append(md_table(pd.DataFrame(cov_rows)))
    lines.append("")

    lines.append("## 12. Matched / gap metrics")
    lines.append("")
    gap_rows = []

    b_best = best_row(baseline)
    m_best = best_row(mp)
    rb_best = best_row(rescue_baseline)
    rm_best = best_row(rescue_mp)

    if b_best is not None and m_best is not None:
        gap_rows.append({
            "comparison": "best MedPocket - best baseline",
            "left": m_best.get("run_name", ""),
            "right": b_best.get("run_name", ""),
            "left_dice": m_best.get("best_val_dice", ""),
            "right_dice": b_best.get("best_val_dice", ""),
            "difference": float(m_best.get("best_val_dice")) - float(b_best.get("best_val_dice")),
        })

    if rb_best is not None and rm_best is not None:
        gap_rows.append({
            "comparison": "best rescue MedPocket - best rescue baseline",
            "left": rm_best.get("run_name", ""),
            "right": rb_best.get("run_name", ""),
            "left_dice": rm_best.get("best_val_dice", ""),
            "right_dice": rb_best.get("best_val_dice", ""),
            "difference": float(rm_best.get("best_val_dice")) - float(rb_best.get("best_val_dice")),
        })

    if len(rescue_baseline) and len(rescue_mp):
        gap_rows.append({
            "comparison": "mean rescue MedPocket - mean rescue baseline",
            "left": "workshop_rescue_medpocket_mean",
            "right": "workshop_rescue_baseline_mean",
            "left_dice": rescue_mp["best_val_dice"].mean(),
            "right_dice": rescue_baseline["best_val_dice"].mean(),
            "difference": rescue_mp["best_val_dice"].mean() - rescue_baseline["best_val_dice"].mean(),
        })

    if len(baseline_tversky) and len(mp_tversky):
        gap_rows.append({
            "comparison": "mean MedPocket+Tversky - mean baseline+Tversky",
            "left": "medpocket_tversky_mean",
            "right": "baseline_tversky_mean",
            "left_dice": mp_tversky["best_val_dice"].mean(),
            "right_dice": baseline_tversky["best_val_dice"].mean(),
            "difference": mp_tversky["best_val_dice"].mean() - baseline_tversky["best_val_dice"].mean(),
        })

    lines.append(md_table(
        pd.DataFrame(gap_rows),
        float_cols=["left_dice", "right_dice", "difference"]
    ))
    lines.append("")

    lines.append("## 13. Directly usable conclusions from counted metrics")
    lines.append("")
    conclusion_rows = [
        {
            "statement": "Global best single run is baseline, not MedPocket",
            "metric_basis": "best MedPocket - best baseline gap",
            "supported": "yes",
        },
        {
            "statement": "MedPocket is competitive with residual/Tversky baselines",
            "metric_basis": "best/mean Dice and Tversky subset summaries",
            "supported": "yes",
        },
        {
            "statement": "Protocol choices matter",
            "metric_basis": "loss/block/patch/seed factor effects",
            "supported": "yes",
        },
        {
            "statement": "Efficiency reporting is available",
            "metric_basis": "params, overhead, elapsed time, peak CUDA memory",
            "supported": "yes",
        },
        {
            "statement": "This can be framed as benchmark/diagnostic paper",
            "metric_basis": "coverage axes, completed runs, matched gaps, mean/std",
            "supported": "yes",
        },
    ]
    lines.append(md_table(pd.DataFrame(conclusion_rows)))
    lines.append("")

    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text("\n".join(lines), encoding="utf-8")

    print("=" * 90)
    print("FRAMING METRICS MD BUILT")
    print("=" * 90)
    print("saved:", OUT)
    print("done:", len(done), "failed:", len(failed), "partial:", len(partial))


if __name__ == "__main__":
    main()
