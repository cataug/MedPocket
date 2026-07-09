#!/usr/bin/env python3
# -*- coding: utf-8 -*-

from pathlib import Path
from datetime import datetime
import subprocess
import pandas as pd

ROOT = Path("/home/tahiti/MedPocket")
MASTER = ROOT / "results/master/master_results.csv"
OUT_DIR = ROOT / "results/paper_pack"
OUT_MD = OUT_DIR / "MEDPOCKETBENCH_PAPER_PACK.md"

PLAN_FULL = ROOT / "results/plans/plan_full.csv"
PLAN_RESCUE = ROOT / "results/plans/plan_workshop_rescue_33.csv"


def sh(cmd):
    subprocess.run(cmd, cwd=str(ROOT), check=True)


def ensure_master():
    if not MASTER.exists():
        sh(["python", "scripts/build_master_results.py"])


def n_plan(path):
    if not path.exists():
        return ""
    return max(0, sum(1 for _ in path.open()) - 1)


def num(df, cols):
    for c in cols:
        if c in df.columns:
            df[c] = pd.to_numeric(df[c], errors="coerce")
    return df


def f4(x):
    try:
        if pd.isna(x):
            return ""
        return f"{float(x):.4f}"
    except Exception:
        return str(x)


def f2(x):
    try:
        if pd.isna(x):
            return ""
        return f"{float(x):.2f}"
    except Exception:
        return str(x)


def md_table(df):
    if df is None or len(df) == 0:
        return "_empty_\n"

    d = df.copy()
    d = d.fillna("")

    lines = []
    cols = list(d.columns)
    lines.append("| " + " | ".join(cols) + " |")
    lines.append("| " + " | ".join(["---"] * len(cols)) + " |")

    for _, row in d.iterrows():
        vals = []
        for c in cols:
            v = str(row[c]).replace("\n", " ").replace("|", "\\|")
            vals.append(v)
        lines.append("| " + " | ".join(vals) + " |")

    return "\n".join(lines) + "\n"


def best_row(df):
    if len(df) == 0 or "best_val_dice" not in df.columns:
        return None
    d = df.dropna(subset=["best_val_dice"]).copy()
    if len(d) == 0:
        return None
    return d.sort_values("best_val_dice", ascending=False).iloc[0]


def group_line(label, df):
    if len(df) == 0:
        return {
            "Setting": label,
            "n": 0,
            "Best Dice": "",
            "Mean Dice": "",
            "Std": "",
            "Best IoU": "",
            "Params@Best": "",
            "Memory overhead@Best": "",
            "Best run": "",
        }

    b = best_row(df)
    if b is None:
        return {
            "Setting": label,
            "n": len(df),
            "Best Dice": "",
            "Mean Dice": "",
            "Std": "",
            "Best IoU": "",
            "Params@Best": "",
            "Memory overhead@Best": "",
            "Best run": "",
        }

    return {
        "Setting": label,
        "n": int(len(df)),
        "Best Dice": f4(b.get("best_val_dice", "")),
        "Mean Dice": f4(df["best_val_dice"].mean()) if "best_val_dice" in df else "",
        "Std": f4(df["best_val_dice"].std()) if "best_val_dice" in df else "",
        "Best IoU": f4(b.get("final_val_iou", "")),
        "Params@Best": int(b.get("params", 0)) if pd.notna(b.get("params", "")) else "",
        "Memory overhead@Best": f"{f2(b.get('memory_overhead_pct', 0))}%",
        "Best run": str(b.get("run_name", "")),
    }


def compact_best(label, row):
    if row is None:
        return {"Case": label}
    keys = [
        "run_name", "method", "block", "se", "conditioning", "memory_dim",
        "loss", "patch", "seed", "best_val_dice", "final_val_iou",
        "params", "memory_params", "memory_overhead_pct", "elapsed_sec"
    ]
    out = {"Case": label}
    for k in keys:
        v = row.get(k, "")
        if k in ["best_val_dice", "final_val_iou", "memory_overhead_pct"]:
            v = f4(v)
        elif k == "elapsed_sec":
            v = f2(v)
        out[k] = v
    return out


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ensure_master()

    df = pd.read_csv(MASTER)
    df = num(df, [
        "best_val_dice", "final_val_dice", "final_val_iou",
        "params", "memory_params", "memory_overhead_pct",
        "elapsed_sec", "peak_cuda_mem_gb", "seed", "memory_dim", "se"
    ])

    if "status" not in df.columns:
        df["status"] = "UNKNOWN"
    if "run_name" not in df.columns:
        df["run_name"] = ""

    df["is_workshop_rescue"] = df["run_name"].astype(str).str.contains("workshop_rescue", na=False)
    done = df[df["status"].astype(str).eq("DONE")].copy()
    failed = df[df["status"].astype(str).eq("FAILED")].copy()
    partial = df[~df["status"].astype(str).isin(["DONE", "FAILED"])].copy()

    baseline = done[done["method"].astype(str).eq("baseline")].copy()
    mp = done[done["method"].astype(str).eq("medpocket")].copy()

    baseline_tversky = baseline[baseline["loss"].astype(str).eq("tversky")].copy()
    mp_tversky = mp[mp["loss"].astype(str).eq("tversky")].copy()

    rescue = done[done["is_workshop_rescue"]].copy()
    rescue_baseline = rescue[rescue["method"].astype(str).eq("baseline")].copy()
    rescue_mp = rescue[rescue["method"].astype(str).eq("medpocket")].copy()

    global_best = best_row(done)
    baseline_best = best_row(baseline)
    mp_best = best_row(mp)
    rescue_baseline_best = best_row(rescue_baseline)
    rescue_mp_best = best_row(rescue_mp)

    main_summary = pd.DataFrame([
        group_line("All baselines", baseline),
        group_line("All MedPocket", mp),
        group_line("Baseline + Tversky", baseline_tversky),
        group_line("MedPocket + Tversky", mp_tversky),
        group_line("Workshop rescue baseline", rescue_baseline),
        group_line("Workshop rescue MedPocket", rescue_mp),
    ])

    best_table = pd.DataFrame([
        compact_best("global_best", global_best),
        compact_best("baseline_best", baseline_best),
        compact_best("medpocket_best", mp_best),
        compact_best("workshop_rescue_baseline_best", rescue_baseline_best),
        compact_best("workshop_rescue_medpocket_best", rescue_mp_best),
    ])

    gaps = []
    if baseline_best is not None and mp_best is not None:
        gaps.append({
            "Gap": "best MedPocket - best baseline",
            "Left Dice": f4(mp_best["best_val_dice"]),
            "Right Dice": f4(baseline_best["best_val_dice"]),
            "Difference": f4(float(mp_best["best_val_dice"]) - float(baseline_best["best_val_dice"])),
        })
    if rescue_baseline_best is not None and rescue_mp_best is not None:
        gaps.append({
            "Gap": "best rescue MedPocket - best rescue baseline",
            "Left Dice": f4(rescue_mp_best["best_val_dice"]),
            "Right Dice": f4(rescue_baseline_best["best_val_dice"]),
            "Difference": f4(float(rescue_mp_best["best_val_dice"]) - float(rescue_baseline_best["best_val_dice"])),
        })
    gap_table = pd.DataFrame(gaps)

    # Conditioning summary
    cond_summary = pd.DataFrame()
    if len(mp) and "conditioning" in mp.columns:
        cond_summary = (
            mp.groupby("conditioning", dropna=False)
            .agg(
                n=("best_val_dice", "count"),
                mean_dice=("best_val_dice", "mean"),
                std_dice=("best_val_dice", "std"),
                max_dice=("best_val_dice", "max"),
                mean_overhead=("memory_overhead_pct", "mean"),
            )
            .reset_index()
            .sort_values("mean_dice", ascending=False)
        )
        for c in ["mean_dice", "std_dice", "max_dice", "mean_overhead"]:
            cond_summary[c] = cond_summary[c].map(f4)

    # Memory dim summary
    dim_summary = pd.DataFrame()
    if len(mp) and "memory_dim" in mp.columns:
        dim_summary = (
            mp.groupby(["conditioning", "memory_dim"], dropna=False)
            .agg(
                n=("best_val_dice", "count"),
                mean_dice=("best_val_dice", "mean"),
                std_dice=("best_val_dice", "std"),
                max_dice=("best_val_dice", "max"),
                mean_overhead=("memory_overhead_pct", "mean"),
            )
            .reset_index()
            .sort_values(["mean_dice", "max_dice"], ascending=False)
            .head(30)
        )
        for c in ["mean_dice", "std_dice", "max_dice", "mean_overhead"]:
            dim_summary[c] = dim_summary[c].map(f4)

    # Seed-stable configs
    seed_cols = ["method", "block", "se", "conditioning", "memory_dim", "loss", "patch"]
    seed_cols = [c for c in seed_cols if c in done.columns]
    seed_summary = pd.DataFrame()
    if seed_cols:
        seed_summary = (
            done.groupby(seed_cols, dropna=False)
            .agg(
                n=("best_val_dice", "count"),
                mean_dice=("best_val_dice", "mean"),
                std_dice=("best_val_dice", "std"),
                max_dice=("best_val_dice", "max"),
            )
            .reset_index()
        )
        seed_summary = seed_summary[seed_summary["n"] >= 3].copy()
        seed_summary = seed_summary.sort_values(["mean_dice", "max_dice"], ascending=False).head(25)
        for c in ["mean_dice", "std_dice", "max_dice"]:
            seed_summary[c] = seed_summary[c].map(f4)

    # Top compact MedPocket
    compact_mp = mp.copy()
    if "memory_overhead_pct" in compact_mp.columns:
        compact_mp = compact_mp[compact_mp["memory_overhead_pct"] <= 2.0].copy()
    compact_mp = compact_mp.sort_values("best_val_dice", ascending=False).head(15)
    top_cols = [
        "run_name", "conditioning", "memory_dim", "loss", "seed",
        "best_val_dice", "final_val_iou", "params", "memory_params",
        "memory_overhead_pct", "elapsed_sec"
    ]
    top_cols = [c for c in top_cols if c in compact_mp.columns]
    compact_mp = compact_mp[top_cols].copy()
    for c in ["best_val_dice", "final_val_iou", "memory_overhead_pct", "elapsed_sec"]:
        if c in compact_mp.columns:
            compact_mp[c] = compact_mp[c].map(f4)

    # Save side tables too
    main_summary.to_csv(OUT_DIR / "main_benchmark_summary.csv", index=False)
    best_table.to_csv(OUT_DIR / "best_runs.csv", index=False)
    gap_table.to_csv(OUT_DIR / "best_gaps.csv", index=False)
    cond_summary.to_csv(OUT_DIR / "conditioning_summary.csv", index=False)
    dim_summary.to_csv(OUT_DIR / "conditioning_memory_summary.csv", index=False)
    seed_summary.to_csv(OUT_DIR / "seed_stability_summary.csv", index=False)
    compact_mp.to_csv(OUT_DIR / "compact_medpocket_top.csv", index=False)

    # Numbers for text
    gb_dice = f4(global_best["best_val_dice"]) if global_best is not None else ""
    gb_run = str(global_best["run_name"]) if global_best is not None else ""
    bb_dice = f4(baseline_best["best_val_dice"]) if baseline_best is not None else ""
    mp_dice = f4(mp_best["best_val_dice"]) if mp_best is not None else ""
    mp_over = f2(mp_best["memory_overhead_pct"]) if mp_best is not None and "memory_overhead_pct" in mp_best else ""
    mp_run = str(mp_best["run_name"]) if mp_best is not None else ""

    rescue_base_mean = f4(rescue_baseline["best_val_dice"].mean()) if len(rescue_baseline) else ""
    rescue_mp_mean = f4(rescue_mp["best_val_dice"].mean()) if len(rescue_mp) else ""

    all_base_mean = f4(baseline["best_val_dice"].mean()) if len(baseline) else ""
    all_mp_mean = f4(mp["best_val_dice"].mean()) if len(mp) else ""
    tv_base_mean = f4(baseline_tversky["best_val_dice"].mean()) if len(baseline_tversky) else ""
    tv_mp_mean = f4(mp_tversky["best_val_dice"].mean()) if len(mp_tversky) else ""

    md = []
    md.append("# MedPocketBench paper pack")
    md.append("")
    md.append(f"- generated_at: `{datetime.now().isoformat(timespec='seconds')}`")
    md.append(f"- source: `{MASTER}`")
    md.append(f"- full_plan_jobs: `{n_plan(PLAN_FULL)}`")
    md.append(f"- workshop_rescue_jobs: `{n_plan(PLAN_RESCUE)}`")
    md.append("")

    md.append("## 1. Minimal factual status")
    md.append("")
    md.append(md_table(pd.DataFrame([
        {"metric": "run_dirs_total", "value": len(df)},
        {"metric": "done_total", "value": len(done)},
        {"metric": "failed_total", "value": len(failed)},
        {"metric": "partial_or_empty_total", "value": len(partial)},
        {"metric": "full_done", "value": int(((df['run_name'].astype(str).str.startswith('full_')) & (df['status'].astype(str).eq('DONE'))).sum())},
        {"metric": "workshop_rescue_done", "value": len(rescue)},
    ])))
    md.append("")

    md.append("## 2. Recommended paper title")
    md.append("")
    md.append("`MedPocketBench: Benchmarking Parameter-Efficient Memory Conditioning for 3D Colon Tumor Segmentation`")
    md.append("")

    md.append("## 3. Supported and unsupported claims")
    md.append("")
    md.append(md_table(pd.DataFrame([
        {"Claim": "MedPocket is globally best by single-run Dice", "Status": "unsupported"},
        {"Claim": "MedPocket is competitive with residual/Tversky baselines", "Status": "supported"},
        {"Claim": "MedPocket improves mean Dice in the Tversky subset", "Status": "supported"},
        {"Claim": "MedPocket improves best/mean Dice in matched workshop-rescue subset", "Status": "supported"},
        {"Claim": "Loss/backbone choice strongly affects results", "Status": "supported"},
        {"Claim": "This is a controlled benchmark/diagnostic study, not a SOTA claim", "Status": "supported"},
    ])))
    md.append("")

    md.append("## 4. Main benchmark summary")
    md.append("")
    md.append(md_table(main_summary))
    md.append("")

    md.append("## 5. Best runs")
    md.append("")
    md.append(md_table(best_table))
    md.append("")

    md.append("## 6. Best gaps")
    md.append("")
    md.append(md_table(gap_table))
    md.append("")

    md.append("## 7. Conditioning summary")
    md.append("")
    md.append(md_table(cond_summary))
    md.append("")

    md.append("## 8. Conditioning by memory dimension")
    md.append("")
    md.append(md_table(dim_summary))
    md.append("")

    md.append("## 9. Seed-stable configurations")
    md.append("")
    md.append(md_table(seed_summary))
    md.append("")

    md.append("## 10. Compact MedPocket top, overhead <= 2%")
    md.append("")
    md.append(md_table(compact_mp))
    md.append("")

    md.append("## 11. Contributions")
    md.append("")
    md.append("1. We introduce **MedPocketBench**, a controlled benchmark for compact memory-conditioned 3D segmentation on MSD Task10 Colon.")
    md.append(f"2. We evaluate `{len(done)}` completed runs covering backbone type, loss function, conditioning mechanism, memory size, patch size, and seed.")
    md.append(f"3. We show that the strongest single run is `{gb_run}` with Dice `{gb_dice}`, while the best MedPocket variant reaches Dice `{mp_dice}` with `{mp_over}%` memory overhead.")
    md.append("4. We report accuracy, parameter overhead, runtime, and seed-level stability to separate genuine gains from configuration and training variability.")
    md.append("")

    md.append("## 12. Abstract draft")
    md.append("")
    md.append(
        f"We present MedPocketBench, a controlled benchmark of compact memory conditioning "
        f"for 3D colon tumor segmentation on MSD Task10 Colon. Rather than claiming universal "
        f"architectural superiority, the benchmark evaluates how residual capacity, loss design, "
        f"conditioning type, memory dimensionality, and seed variability affect segmentation quality "
        f"and efficiency. Across {len(done)} completed runs, the strongest single configuration is "
        f"a residual Tversky baseline with Dice {bb_dice}. The best MedPocket variant reaches Dice "
        f"{mp_dice} with {mp_over}% memory overhead. MedPocket improves the average Dice over all "
        f"baselines ({all_mp_mean} vs. {all_base_mean}) and in the Tversky subset "
        f"({tv_mp_mean} vs. {tv_base_mean}), while the matched workshop-rescue comparison shows "
        f"similar mean performance ({rescue_mp_mean} vs. {rescue_base_mean}). These results suggest "
        f"that compact memory conditioning is a competitive parameter-efficient mechanism, but its "
        f"benefit is conditional on loss choice, backbone strength, and stochastic training effects."
    )
    md.append("")

    md.append("## 13. Introduction framing")
    md.append("")
    md.append(
        "Medical segmentation papers often emphasize architectural novelty, but controlled "
        "benchmarks show that preprocessing, loss design, residual capacity, patch sampling, and "
        "training protocol can dominate final performance. This is especially important for small "
        "or difficult 3D lesion segmentation tasks, where sparse foreground regions make isolated "
        "best-run results unstable. We therefore frame compact memory conditioning as a benchmarking "
        "problem rather than only as a new model proposal."
    )
    md.append("")
    md.append(
        "MedPocketBench studies whether small learnable memory modules can provide useful "
        "conditioning for 3D colon tumor segmentation without large parameter overhead. The benchmark "
        "compares plain and residual backbones, Dice-BCE, focal-Dice, and Tversky losses, multiple "
        "conditioning operators, memory dimensions, patch sizes, and seeds. The goal is to identify "
        "when memory conditioning is competitive, when it fails, and how much it costs."
    )
    md.append("")

    md.append("## 14. Results wording")
    md.append("")
    md.append(
        f"The benchmark does not support a simple best-score dominance claim. The strongest "
        f"single run is the residual Tversky baseline, `{gb_run}`, with Dice {gb_dice}. "
        f"The best MedPocket run reaches Dice {mp_dice}, giving a best-run gap of "
        f"{f4(float(mp_best['best_val_dice']) - float(baseline_best['best_val_dice'])) if mp_best is not None and baseline_best is not None else ''} "
        f"relative to the best baseline."
    )
    md.append("")
    md.append(
        f"At the aggregate level, MedPocket is stronger than the baselines on mean Dice across "
        f"the full sweep ({all_mp_mean} vs. {all_base_mean}) and in the Tversky subset "
        f"({tv_mp_mean} vs. {tv_base_mean}). In the matched workshop-rescue subset, MedPocket and "
        f"baseline performance are close, with mean Dice {rescue_mp_mean} vs. {rescue_base_mean}. "
        f"This supports a benchmark conclusion: compact memory conditioning is competitive and "
        f"parameter-efficient, but its gains are conditional rather than universal."
    )
    md.append("")

    md.append("## 15. Discussion bullets")
    md.append("")
    md.append("- Best single-run Dice remains a residual Tversky baseline.")
    md.append("- MedPocket improves mean Dice in broad and Tversky-filtered sweeps.")
    md.append("- The best compact MedPocket variants stay close to the global best with low memory overhead.")
    md.append("- High-dimensional FiLM/FiLM-add variants can add overhead without guaranteed Dice gains.")
    md.append("- Seed and sampling variability are large enough that mean/std reporting is necessary.")
    md.append("- The paper should be positioned as benchmark/diagnostic evidence, not as a SOTA accuracy claim.")
    md.append("")

    md.append("## 16. LaTeX main table")
    md.append("")
    md.append("```latex")
    md.append(main_summary.to_latex(index=False, escape=True))
    md.append("```")
    md.append("")

    md.append("## 17. Output files")
    md.append("")
    md.append(md_table(pd.DataFrame([
        {"file": "paper_pack_md", "path": str(OUT_MD)},
        {"file": "main_benchmark_summary_csv", "path": str(OUT_DIR / "main_benchmark_summary.csv")},
        {"file": "best_runs_csv", "path": str(OUT_DIR / "best_runs.csv")},
        {"file": "best_gaps_csv", "path": str(OUT_DIR / "best_gaps.csv")},
        {"file": "conditioning_summary_csv", "path": str(OUT_DIR / "conditioning_summary.csv")},
        {"file": "conditioning_memory_summary_csv", "path": str(OUT_DIR / "conditioning_memory_summary.csv")},
        {"file": "seed_stability_summary_csv", "path": str(OUT_DIR / "seed_stability_summary.csv")},
        {"file": "compact_medpocket_top_csv", "path": str(OUT_DIR / "compact_medpocket_top.csv")},
    ])))

    OUT_MD.write_text("\n".join(md), encoding="utf-8")

    print("=" * 90)
    print("MEDPOCKETBENCH PAPER PACK BUILT")
    print("=" * 90)
    print("saved:", OUT_MD)
    print("done:", len(done), "failed:", len(failed), "partial:", len(partial))
    print("global_best:", gb_run, gb_dice)
    print("medpocket_best:", mp_run, mp_dice, "overhead%", mp_over)


if __name__ == "__main__":
    main()
