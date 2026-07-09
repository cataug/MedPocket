#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import json
import subprocess
from pathlib import Path
from datetime import datetime

import pandas as pd

ROOT = Path("/home/tahiti/MedPocket")
MASTER_DIR = ROOT / "results/master"
MASTER_CSV = MASTER_DIR / "master_results.csv"
MASTER_JSON = MASTER_DIR / "master_results.json"

OUT_DIR = MASTER_DIR / "workshop_rescue"
OUT_DIR.mkdir(parents=True, exist_ok=True)

PLAN = ROOT / "results/plans/plan_workshop_rescue_33.csv"


def run(cmd):
    print("+", " ".join(cmd))
    subprocess.run(cmd, cwd=str(ROOT), check=True)


def safe_num(df, cols):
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


def load_master(refresh=False):
    if refresh or not MASTER_CSV.exists():
        print("master_results.csv not found or refresh requested; rebuilding master...")
        run(["python", "scripts/build_master_results.py"])

    if not MASTER_CSV.exists():
        raise FileNotFoundError(f"Missing {MASTER_CSV}")

    df = pd.read_csv(MASTER_CSV)
    return df


def get_plan_names():
    if not PLAN.exists():
        return set()
    try:
        p = pd.read_csv(PLAN)
        return set(p["name"].astype(str).tolist())
    except Exception:
        return set()


def compact_cols(df):
    cols = [
        "run_name",
        "status",
        "method",
        "block",
        "se",
        "conditioning",
        "memory_dim",
        "loss",
        "low_data",
        "patch",
        "base",
        "seed",
        "epochs",
        "batch",
        "samples_per_epoch",
        "workers",
        "best_val_dice",
        "final_val_dice",
        "final_val_iou",
        "params",
        "memory_params",
        "memory_overhead",
        "memory_overhead_pct",
        "elapsed_sec",
        "peak_cuda_mem_gb",
        "run_dir",
        "log_path",
        "traceback_type",
    ]
    return [c for c in cols if c in df.columns]


def write_json(path, obj):
    path.write_text(json.dumps(obj, indent=2, ensure_ascii=False), encoding="utf-8")


def main():
    import argparse

    ap = argparse.ArgumentParser()
    ap.add_argument("--refresh-master", action="store_true")
    args = ap.parse_args()

    df = load_master(refresh=args.refresh_master)

    numeric_cols = [
        "best_val_dice",
        "final_val_dice",
        "final_val_iou",
        "params",
        "memory_params",
        "memory_overhead",
        "memory_overhead_pct",
        "elapsed_sec",
        "peak_cuda_mem_gb",
        "seed",
        "memory_dim",
        "se",
        "base",
    ]
    df = safe_num(df, numeric_cols)

    plan_names = get_plan_names()

    # Prefer exact plan names; fallback to run_name contains workshop_rescue.
    if plan_names:
        rescue = df[df["run_name"].astype(str).isin(plan_names)].copy()
    else:
        rescue = df[df["run_name"].astype(str).str.contains("workshop_rescue", na=False)].copy()

    # Include any matching run names even if plan was incomplete.
    rescue2 = df[df["run_name"].astype(str).str.contains("workshop_rescue", na=False)].copy()
    rescue = pd.concat([rescue, rescue2], ignore_index=True).drop_duplicates(subset=["run_name"])

    if len(rescue) == 0:
        print("No workshop_rescue runs found yet.")
        print("Expected plan:", PLAN)
        return

    done = rescue[rescue["status"].astype(str).eq("DONE")].copy()
    failed = rescue[rescue["status"].astype(str).eq("FAILED")].copy()
    partial = rescue[~rescue["status"].astype(str).eq("DONE") & ~rescue["status"].astype(str).eq("FAILED")].copy()

    # Save all rescue rows.
    rescue_compact = rescue[compact_cols(rescue)].copy()
    rescue_compact.to_csv(OUT_DIR / "workshop_rescue_all.csv", index=False)
    rescue_compact.to_json(OUT_DIR / "workshop_rescue_all.json", orient="records", indent=2, force_ascii=False)

    # Top table.
    if len(done) and "best_val_dice" in done.columns:
        top = done.sort_values("best_val_dice", ascending=False).copy()
    else:
        top = done.copy()

    top_compact = top[compact_cols(top)].copy() if len(top) else top
    top_compact.to_csv(OUT_DIR / "workshop_rescue_top.csv", index=False)
    top_compact.to_json(OUT_DIR / "workshop_rescue_top.json", orient="records", indent=2, force_ascii=False)

    # Summary by key groups.
    group_cols = [
        "method",
        "block",
        "se",
        "conditioning",
        "memory_dim",
        "loss",
        "patch",
        "base",
    ]
    group_cols = [c for c in group_cols if c in done.columns]

    metric_cols = [
        "best_val_dice",
        "final_val_dice",
        "final_val_iou",
        "params",
        "memory_params",
        "memory_overhead_pct",
        "elapsed_sec",
        "peak_cuda_mem_gb",
    ]
    metric_cols = [c for c in metric_cols if c in done.columns]

    if len(done) and group_cols and metric_cols:
        summary = (
            done.groupby(group_cols, dropna=False)[metric_cols]
            .agg(["mean", "std", "min", "max", "count"])
            .reset_index()
        )

        # Flatten multiindex columns.
        summary.columns = [
            "_".join([str(x) for x in col if str(x) != ""]).strip("_")
            if isinstance(col, tuple)
            else col
            for col in summary.columns
        ]

        sort_col = "best_val_dice_mean"
        if sort_col in summary.columns:
            summary = summary.sort_values(sort_col, ascending=False)

        summary.to_csv(OUT_DIR / "workshop_rescue_summary_by_config.csv", index=False)
        summary.to_json(OUT_DIR / "workshop_rescue_summary_by_config.json", orient="records", indent=2, force_ascii=False)
    else:
        summary = pd.DataFrame()

    # Baseline vs MedPocket high-level summary.
    high_group_cols = ["method", "loss"]
    high_group_cols = [c for c in high_group_cols if c in done.columns]

    if len(done) and high_group_cols:
        high = (
            done.groupby(high_group_cols, dropna=False)
            .agg(
                n=("best_val_dice", "count"),
                best_val_dice_mean=("best_val_dice", "mean"),
                best_val_dice_std=("best_val_dice", "std"),
                best_val_dice_max=("best_val_dice", "max"),
                final_val_iou_mean=("final_val_iou", "mean"),
                params_mean=("params", "mean"),
                memory_params_mean=("memory_params", "mean"),
                memory_overhead_pct_mean=("memory_overhead_pct", "mean"),
                elapsed_sec_mean=("elapsed_sec", "mean"),
            )
            .reset_index()
            .sort_values("best_val_dice_mean", ascending=False)
        )
    else:
        high = pd.DataFrame()

    high.to_csv(OUT_DIR / "workshop_rescue_baseline_vs_medpocket.csv", index=False)
    high.to_json(OUT_DIR / "workshop_rescue_baseline_vs_medpocket.json", orient="records", indent=2, force_ascii=False)

    # Best baseline and best MedPocket.
    best_baseline = None
    best_mp = None
    gap = None

    if len(done) and "method" in done.columns and "best_val_dice" in done.columns:
        bdf = done[done["method"].astype(str).eq("baseline")].sort_values("best_val_dice", ascending=False)
        mdf = done[done["method"].astype(str).eq("medpocket")].sort_values("best_val_dice", ascending=False)

        if len(bdf):
            best_baseline = bdf.iloc[0].to_dict()
        if len(mdf):
            best_mp = mdf.iloc[0].to_dict()
        if best_baseline and best_mp:
            gap = float(best_mp["best_val_dice"]) - float(best_baseline["best_val_dice"])

    # One master rescue JSON.
    payload = {
        "generated_at": datetime.now().isoformat(timespec="seconds"),
        "root": str(ROOT),
        "plan": str(PLAN),
        "counts": {
            "planned_jobs": len(plan_names) if plan_names else None,
            "found_rescue_runs": int(len(rescue)),
            "done": int(len(done)),
            "failed": int(len(failed)),
            "partial_or_empty": int(len(partial)),
        },
        "best_baseline": best_baseline,
        "best_medpocket": best_mp,
        "medpocket_minus_baseline_best_dice": gap,
        "baseline_vs_medpocket_summary": high.to_dict(orient="records") if len(high) else [],
        "top_runs": top_compact.head(50).to_dict(orient="records") if len(top_compact) else [],
    }
    write_json(OUT_DIR / "workshop_rescue_master_summary.json", payload)

    # Markdown report.
    md = []
    md.append("# Workshop Rescue Summary")
    md.append("")
    md.append(f"Generated: `{payload['generated_at']}`")
    md.append("")
    md.append("## Counts")
    md.append("")
    md.append(f"- Planned jobs: `{payload['counts']['planned_jobs']}`")
    md.append(f"- Found rescue runs: `{payload['counts']['found_rescue_runs']}`")
    md.append(f"- Done: `{payload['counts']['done']}`")
    md.append(f"- Failed: `{payload['counts']['failed']}`")
    md.append(f"- Partial/empty: `{payload['counts']['partial_or_empty']}`")
    md.append("")

    md.append("## Best baseline")
    md.append("")
    if best_baseline:
        md.append(f"- Run: `{best_baseline.get('run_name', '')}`")
        md.append(f"- Dice: `{fmt(best_baseline.get('best_val_dice'))}`")
        md.append(f"- IoU: `{fmt(best_baseline.get('final_val_iou'))}`")
        md.append(f"- Params: `{best_baseline.get('params', '')}`")
    else:
        md.append("- Not available yet.")
    md.append("")

    md.append("## Best MedPocket")
    md.append("")
    if best_mp:
        md.append(f"- Run: `{best_mp.get('run_name', '')}`")
        md.append(f"- Dice: `{fmt(best_mp.get('best_val_dice'))}`")
        md.append(f"- IoU: `{fmt(best_mp.get('final_val_iou'))}`")
        md.append(f"- Params: `{best_mp.get('params', '')}`")
        md.append(f"- Memory params: `{best_mp.get('memory_params', '')}`")
        md.append(f"- Memory overhead: `{fmt(best_mp.get('memory_overhead_pct'), 2)}%`")
    else:
        md.append("- Not available yet.")
    md.append("")

    if gap is not None:
        md.append("## Best Dice gap")
        md.append("")
        md.append(f"`MedPocket - baseline = {gap:.4f}`")
        md.append("")

    md.append("## Top 15")
    md.append("")
    if len(top_compact):
        show_cols = [c for c in [
            "run_name",
            "method",
            "conditioning",
            "memory_dim",
            "loss",
            "seed",
            "best_val_dice",
            "final_val_iou",
            "memory_overhead_pct",
        ] if c in top_compact.columns]
        md.append(top_compact[show_cols].head(15).to_markdown(index=False))
    else:
        md.append("No completed rescue runs yet.")
    md.append("")

    (OUT_DIR / "workshop_rescue_report.md").write_text("\n".join(md), encoding="utf-8")

    # LaTeX top table.
    if len(top_compact):
        latex_cols = [c for c in [
            "run_name",
            "method",
            "conditioning",
            "memory_dim",
            "loss",
            "seed",
            "best_val_dice",
            "final_val_iou",
            "memory_overhead_pct",
        ] if c in top_compact.columns]
        tex_df = top_compact[latex_cols].head(12).copy()
        for c in ["best_val_dice", "final_val_iou", "memory_overhead_pct"]:
            if c in tex_df.columns:
                tex_df[c] = tex_df[c].map(lambda x: fmt(x, 3 if c != "memory_overhead_pct" else 2))
        tex = tex_df.to_latex(index=False, escape=True)
        (OUT_DIR / "workshop_rescue_top_table.tex").write_text(tex, encoding="utf-8")

    print("=" * 90)
    print("WORKSHOP RESCUE SUMMARY BUILT")
    print("=" * 90)
    print("found:", len(rescue), "done:", len(done), "failed:", len(failed), "partial:", len(partial))
    print("saved:")
    for p in [
        OUT_DIR / "workshop_rescue_master_summary.json",
        OUT_DIR / "workshop_rescue_all.csv",
        OUT_DIR / "workshop_rescue_top.csv",
        OUT_DIR / "workshop_rescue_summary_by_config.csv",
        OUT_DIR / "workshop_rescue_baseline_vs_medpocket.csv",
        OUT_DIR / "workshop_rescue_report.md",
        OUT_DIR / "workshop_rescue_top_table.tex",
    ]:
        print(" ", p)

    if best_baseline:
        print()
        print("BEST BASELINE:")
        print(" ", best_baseline.get("run_name"))
        print("  dice:", fmt(best_baseline.get("best_val_dice")))
        print("  iou :", fmt(best_baseline.get("final_val_iou")))

    if best_mp:
        print()
        print("BEST MEDPOCKET:")
        print(" ", best_mp.get("run_name"))
        print("  dice:", fmt(best_mp.get("best_val_dice")))
        print("  iou :", fmt(best_mp.get("final_val_iou")))
        print("  overhead:", fmt(best_mp.get("memory_overhead_pct"), 2), "%")

    if gap is not None:
        print()
        print("GAP MedPocket - baseline:", f"{gap:.4f}")

    if len(top_compact):
        print()
        print("TOP 20:")
        show_cols = [c for c in [
            "run_name",
            "method",
            "conditioning",
            "memory_dim",
            "loss",
            "seed",
            "best_val_dice",
            "final_val_iou",
            "memory_overhead_pct",
        ] if c in top_compact.columns]
        print(top_compact[show_cols].head(20).to_string(index=False))


if __name__ == "__main__":
    main()
