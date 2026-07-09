#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import math
import textwrap
from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.patheffects as pe
from matplotlib.patches import FancyBboxPatch, Rectangle
from matplotlib.lines import Line2D


ROOT = Path("/home/tahiti/MedPocket")
MASTER = ROOT / "results/master/master_results.csv"
OUT = ROOT / "PLOTS_WOW"
OUT.mkdir(parents=True, exist_ok=True)

DPI = 300

plt.rcParams.update({
    "figure.dpi": DPI,
    "savefig.dpi": DPI,
    "font.size": 18,
    "axes.titlesize": 28,
    "axes.labelsize": 22,
    "xtick.labelsize": 17,
    "ytick.labelsize": 17,
    "legend.fontsize": 16,
    "figure.titlesize": 32,
    "font.family": "DejaVu Sans",
    "axes.linewidth": 1.4,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.grid": True,
    "grid.alpha": 0.18,
    "grid.linewidth": 1.0,
})

COL = {
    "baseline": "#334155",
    "medpocket": "#7c3aed",
    "accent": "#f97316",
    "good": "#059669",
    "warn": "#dc2626",
    "blue": "#2563eb",
    "cyan": "#0891b2",
    "pink": "#db2777",
    "light": "#f8fafc",
    "dark": "#111827",
    "muted": "#64748b",
    "gold": "#f59e0b",
    "green": "#10b981",
    "red": "#ef4444",
    "purple": "#8b5cf6",
}


def load_data():
    if not MASTER.exists():
        raise FileNotFoundError(f"Missing {MASTER}. Run scripts/build_master_results.py first.")

    df = pd.read_csv(MASTER)

    for c in [
        "best_val_dice", "final_val_dice", "final_val_iou",
        "params", "memory_params", "memory_overhead_pct",
        "elapsed_sec", "peak_cuda_mem_gb", "seed",
        "memory_dim", "se", "base"
    ]:
        if c in df.columns:
            df[c] = pd.to_numeric(df[c], errors="coerce")

    if "status" not in df.columns:
        df["status"] = "UNKNOWN"
    if "run_name" not in df.columns:
        df["run_name"] = ""

    df["is_done"] = df["status"].astype(str).eq("DONE")
    df["is_workshop_rescue"] = df["run_name"].astype(str).str.contains("workshop_rescue", na=False)
    df["is_rescue"] = df["run_name"].astype(str).str.contains("rescue", na=False)

    done = df[df["is_done"]].copy()
    return df, done


def savefig(fig, name):
    png = OUT / f"{name}.png"
    pdf = OUT / f"{name}.pdf"
    fig.savefig(png, bbox_inches="tight", facecolor="white")
    fig.savefig(pdf, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print("saved:", png)
    print("saved:", pdf)


def short(s, width=36):
    s = str(s)
    if len(s) <= width:
        return s
    return s[:width - 1] + "…"


def title_block(ax, title, subtitle=None):
    ax.set_title(title, loc="left", fontweight="bold", pad=22)
    if subtitle:
        ax.text(
            0.0, 1.015, subtitle,
            transform=ax.transAxes,
            ha="left", va="bottom",
            fontsize=16,
            color=COL["muted"]
        )


def badge(ax, x, y, text, color, fontsize=16, ha="center"):
    ax.text(
        x, y, text,
        ha=ha, va="center",
        fontsize=fontsize,
        fontweight="bold",
        color="white",
        bbox=dict(
            boxstyle="round,pad=0.35,rounding_size=0.18",
            fc=color,
            ec="white",
            lw=2,
            alpha=0.98,
        ),
        path_effects=[pe.withSimplePatchShadow(offset=(1.8, -1.8), alpha=0.25)],
        zorder=20,
    )


def value_box(ax, x, y, text, color=COL["dark"], fontsize=15, ha="center", va="center"):
    ax.text(
        x, y, text,
        ha=ha, va=va,
        fontsize=fontsize,
        fontweight="bold",
        color=color,
        bbox=dict(
            boxstyle="round,pad=0.25,rounding_size=0.15",
            fc="white",
            ec=color,
            lw=1.4,
            alpha=0.96,
        ),
        path_effects=[pe.withSimplePatchShadow(offset=(1.4, -1.4), alpha=0.20)],
        zorder=30,
    )


def soft_panel(ax, xy, width, height, color="#ffffff", alpha=0.82):
    patch = FancyBboxPatch(
        xy, width, height,
        boxstyle="round,pad=0.02,rounding_size=0.025",
        transform=ax.transAxes,
        fc=color, ec="#e5e7eb",
        lw=1.2,
        alpha=alpha,
        zorder=-5,
    )
    ax.add_patch(patch)


def wrap_labels(labels, width=22):
    return ["\n".join(textwrap.wrap(str(x), width=width)) for x in labels]


def repel_vertical_positions(y, min_gap=0.018, low=0.02, high=0.98):
    """Simple label y-position repulsion in axes fraction coordinates."""
    if len(y) == 0:
        return y
    y = np.array(y, dtype=float)
    order = np.argsort(y)
    ys = y[order].copy()

    for i in range(1, len(ys)):
        if ys[i] - ys[i - 1] < min_gap:
            ys[i] = ys[i - 1] + min_gap

    if ys[-1] > high:
        shift = ys[-1] - high
        ys -= shift

    for i in range(len(ys) - 2, -1, -1):
        if ys[i + 1] - ys[i] < min_gap:
            ys[i] = ys[i + 1] - min_gap

    if ys[0] < low:
        ys += low - ys[0]

    out = np.empty_like(ys)
    out[order] = ys
    return out


def get_best(df):
    d = df.dropna(subset=["best_val_dice"]).copy()
    if len(d) == 0:
        return None
    return d.sort_values("best_val_dice", ascending=False).iloc[0]


def plot_01_main_benchmark(done):
    baseline = done[done["method"].astype(str).eq("baseline")]
    mp = done[done["method"].astype(str).eq("medpocket")]
    baseline_tv = baseline[baseline["loss"].astype(str).eq("tversky")]
    mp_tv = mp[mp["loss"].astype(str).eq("tversky")]
    rescue = done[done["is_workshop_rescue"]]
    rescue_b = rescue[rescue["method"].astype(str).eq("baseline")]
    rescue_m = rescue[rescue["method"].astype(str).eq("medpocket")]

    rows = [
        ("All baselines", baseline, COL["baseline"]),
        ("All MedPocket", mp, COL["medpocket"]),
        ("Baseline + Tversky", baseline_tv, COL["blue"]),
        ("MedPocket + Tversky", mp_tv, COL["purple"]),
        ("Rescue baseline", rescue_b, COL["muted"]),
        ("Rescue MedPocket", rescue_m, COL["accent"]),
    ]

    data = []
    for label, d, color in rows:
        if len(d):
            data.append({
                "label": label,
                "n": len(d),
                "best": d["best_val_dice"].max(),
                "mean": d["best_val_dice"].mean(),
                "std": d["best_val_dice"].std(),
                "color": color,
            })

    fig, ax = plt.subplots(figsize=(17, 10))
    title_block(
        ax,
        "MedPocketBench main scorecard",
        "Best Dice vs mean Dice across global and matched benchmark subsets"
    )

    y = np.arange(len(data))
    mean = [x["mean"] for x in data]
    best = [x["best"] for x in data]
    std = [x["std"] for x in data]
    labels = [x["label"] for x in data]
    colors = [x["color"] for x in data]

    ax.barh(y, mean, xerr=std, color=colors, alpha=0.78, height=0.62, capsize=7, edgecolor="white", lw=2)
    ax.scatter(best, y, s=240, color="white", edgecolor=colors, lw=3, zorder=10)

    for i, row in enumerate(data):
        value_box(ax, row["mean"] + 0.006, i - 0.18, f"mean {row['mean']:.3f}", color=row["color"], fontsize=13, ha="left")
        value_box(ax, row["best"] + 0.006, i + 0.18, f"best {row['best']:.3f}", color=row["color"], fontsize=13, ha="left")
        ax.text(0.17, i, f"n={row['n']}", ha="center", va="center", fontsize=13, color="white",
                bbox=dict(boxstyle="round,pad=0.25", fc=row["color"], ec="white", lw=1.5))

    ax.set_yticks(y)
    ax.set_yticklabels(wrap_labels(labels, 22), fontweight="bold")
    ax.set_xlabel("Dice")
    ax.set_xlim(0.36, 0.54)
    ax.invert_yaxis()
    ax.axvline(0.50, color=COL["warn"], lw=2.2, ls="--", alpha=0.7)
    badge(ax, 0.504, -0.7, "0.50 Dice reference", COL["warn"], fontsize=13, ha="left")

    ax.text(
        0.995, 0.03,
        "Circle = best run   Bar = mean ± std",
        transform=ax.transAxes,
        ha="right", va="bottom",
        fontsize=14,
        color=COL["muted"],
        bbox=dict(boxstyle="round,pad=0.35", fc="white", ec="#e5e7eb", alpha=0.95),
    )

    savefig(fig, "01_main_benchmark_scorecard")


def plot_02_protocol_sensitivity(done):
    factors = []
    for factor in ["patch", "loss", "memory_dim", "conditioning", "se", "method", "block"]:
        if factor not in done.columns:
            continue
        g = done.groupby(factor, dropna=False)["best_val_dice"].agg(["count", "mean"]).reset_index()
        if len(g) < 2:
            continue
        best = g.sort_values("mean", ascending=False).iloc[0]
        worst = g.sort_values("mean", ascending=True).iloc[0]
        factors.append({
            "factor": factor,
            "range": float(best["mean"] - worst["mean"]),
            "best": str(best[factor]),
            "worst": str(worst[factor]),
            "best_mean": float(best["mean"]),
            "worst_mean": float(worst["mean"]),
        })

    d = pd.DataFrame(factors).sort_values("range", ascending=True)

    fig, ax = plt.subplots(figsize=(16, 9))
    title_block(
        ax,
        "Protocol sensitivity dominates the story",
        "Range of mean Dice across levels of each experimental factor"
    )

    y = np.arange(len(d))
    colors = [COL["accent"] if f in ["patch", "loss"] else COL["purple"] for f in d["factor"]]
    ax.barh(y, d["range"], color=colors, alpha=0.88, edgecolor="white", lw=2, height=0.65)

    for i, r in enumerate(d.itertuples()):
        value_box(
            ax,
            r.range + 0.002,
            i,
            f"{r.range:.3f}",
            color=colors[i],
            fontsize=14,
            ha="left"
        )
        ax.text(
            0.001, i + 0.27,
            f"best: {short(r.best, 18)} ({r.best_mean:.3f})   worst: {short(r.worst, 18)} ({r.worst_mean:.3f})",
            ha="left", va="center",
            fontsize=12.5,
            color=COL["muted"]
        )

    ax.set_yticks(y)
    ax.set_yticklabels([x.upper() for x in d["factor"]], fontweight="bold")
    ax.set_xlabel("Range of mean Dice")
    ax.set_xlim(0, max(d["range"]) * 1.35)
    ax.axvline(0.01, color=COL["muted"], ls="--", lw=1.8, alpha=0.65)
    badge(ax, max(d["range"]) * 0.76, len(d) - 0.3, "larger = more protocol-sensitive", COL["dark"], fontsize=13)

    savefig(fig, "02_protocol_sensitivity_lollipop")


def plot_03_loss_backbone_matrix(done):
    g = (
        done.groupby(["method", "block", "loss"], dropna=False)
        .agg(
            n=("best_val_dice", "count"),
            mean=("best_val_dice", "mean"),
            std=("best_val_dice", "std"),
            maxv=("best_val_dice", "max"),
        )
        .reset_index()
    )

    g["combo"] = g["method"].astype(str) + " / " + g["block"].astype(str) + " / " + g["loss"].astype(str)
    g = g.sort_values("mean", ascending=False).head(12).iloc[::-1]

    fig, ax = plt.subplots(figsize=(18, 11))
    title_block(
        ax,
        "Loss–backbone regimes reveal the usable operating zone",
        "Top configurations by mean Dice; labels show mean ± std and best run"
    )

    y = np.arange(len(g))
    colors = [COL["medpocket"] if "medpocket" in x else COL["baseline"] for x in g["combo"]]
    ax.barh(y, g["mean"], xerr=g["std"], color=colors, alpha=0.82, edgecolor="white", lw=2, capsize=6)

    for i, r in enumerate(g.itertuples()):
        value_box(ax, r.mean + 0.006, i, f"{r.mean:.3f} ± {0 if math.isnan(r.std) else r.std:.3f}", color=colors[i], fontsize=13, ha="left")
        ax.scatter(r.maxv, i, s=160, color="white", edgecolor=colors[i], lw=2.5, zorder=10)
        ax.text(r.maxv + 0.006, i - 0.23, f"best {r.maxv:.3f}", fontsize=12, color=colors[i], fontweight="bold")

    ax.set_yticks(y)
    ax.set_yticklabels(wrap_labels(g["combo"], 30), fontweight="bold")
    ax.set_xlabel("Dice")
    ax.set_xlim(0.34, 0.52)
    ax.text(
        0.99, 0.02,
        "Bars = mean Dice, whiskers = std, circles = best run",
        transform=ax.transAxes,
        ha="right", va="bottom",
        fontsize=14,
        color=COL["muted"],
        bbox=dict(boxstyle="round,pad=0.35", fc="white", ec="#e5e7eb", alpha=0.95),
    )

    savefig(fig, "03_loss_backbone_regimes")


def plot_04_matched_rescue(done):
    rescue = done[done["is_workshop_rescue"]].copy()
    if len(rescue) == 0:
        return

    rows = []
    for label, d, color in [
        ("Rescue baseline", rescue[rescue["method"].astype(str).eq("baseline")], COL["baseline"]),
        ("Rescue MedPocket", rescue[rescue["method"].astype(str).eq("medpocket")], COL["medpocket"]),
    ]:
        if len(d):
            rows.append({
                "label": label,
                "n": len(d),
                "mean": d["best_val_dice"].mean(),
                "std": d["best_val_dice"].std(),
                "best": d["best_val_dice"].max(),
                "color": color,
            })

    fig, ax = plt.subplots(figsize=(13, 9))
    title_block(
        ax,
        "Matched rescue comparison",
        "MedPocket is slightly higher in the rescue subset, but the gain is small"
    )

    x = np.arange(len(rows))
    means = [r["mean"] for r in rows]
    stds = [r["std"] for r in rows]
    colors = [r["color"] for r in rows]

    ax.bar(x, means, yerr=stds, color=colors, alpha=0.82, edgecolor="white", lw=2.5, capsize=8, width=0.58)
    ax.scatter(x, [r["best"] for r in rows], s=260, color="white", edgecolor=colors, lw=3, zorder=10)

    for i, r in enumerate(rows):
        value_box(ax, i, r["mean"] + r["std"] + 0.012, f"mean {r['mean']:.4f}", color=r["color"], fontsize=15)
        value_box(ax, i, r["best"] + 0.022, f"best {r['best']:.4f}", color=r["color"], fontsize=15)
        badge(ax, i, 0.415, f"n={r['n']}", r["color"], fontsize=14)

    if len(rows) == 2:
        gap = rows[1]["mean"] - rows[0]["mean"]
        ax.annotate(
            f"mean gap +{gap:.4f}",
            xy=(0.5, max(means) + max(stds) + 0.035),
            xytext=(0.5, max(means) + max(stds) + 0.07),
            ha="center",
            fontsize=18,
            fontweight="bold",
            color=COL["good"] if gap >= 0 else COL["warn"],
            arrowprops=dict(arrowstyle="-|>", lw=2.5, color=COL["good"] if gap >= 0 else COL["warn"]),
            bbox=dict(boxstyle="round,pad=0.35", fc="white", ec=COL["good"] if gap >= 0 else COL["warn"], lw=2),
        )

    ax.set_xticks(x)
    ax.set_xticklabels([r["label"] for r in rows], fontweight="bold")
    ax.set_ylabel("Dice")
    ax.set_ylim(0.40, 0.53)

    savefig(fig, "04_matched_rescue_comparison")


def plot_05_accuracy_overhead(done):
    d = done.dropna(subset=["best_val_dice", "memory_overhead_pct"]).copy()
    d = d[d["method"].astype(str).isin(["baseline", "medpocket"])]

    fig, ax = plt.subplots(figsize=(17, 11))
    title_block(
        ax,
        "Accuracy–overhead landscape",
        "Each dot is a completed run; annotated points are top compact or global-best configurations"
    )

    for method, color, marker in [
        ("baseline", COL["baseline"], "o"),
        ("medpocket", COL["medpocket"], "o"),
    ]:
        dd = d[d["method"].astype(str).eq(method)]
        ax.scatter(
            dd["memory_overhead_pct"],
            dd["best_val_dice"],
            s=45 if method == "medpocket" else 70,
            alpha=0.38 if method == "medpocket" else 0.55,
            color=color,
            edgecolor="white",
            linewidth=0.7,
            marker=marker,
            label=f"{method} (n={len(dd)})"
        )

    top = pd.concat([
        d.sort_values("best_val_dice", ascending=False).head(5),
        d[d["method"].astype(str).eq("medpocket")].sort_values("best_val_dice", ascending=False).head(8),
        d[(d["method"].astype(str).eq("medpocket")) & (d["memory_overhead_pct"] <= 2)]
          .sort_values("best_val_dice", ascending=False).head(8),
    ]).drop_duplicates(subset=["run_name"]).head(14)

    y_frac = []
    for _, r in top.iterrows():
        y_frac.append((r["best_val_dice"] - ax.get_ylim()[0]) / (ax.get_ylim()[1] - ax.get_ylim()[0]) if ax.get_ylim()[1] != ax.get_ylim()[0] else 0.5)

    # set limits before label placement
    ax.set_xlim(-0.4, max(10, d["memory_overhead_pct"].quantile(0.995) + 0.8))
    ax.set_ylim(max(0.15, d["best_val_dice"].min() - 0.025), min(0.54, d["best_val_dice"].max() + 0.035))

    y_min, y_max = ax.get_ylim()
    y_label = []
    for _, r in top.iterrows():
        y_label.append((r["best_val_dice"] - y_min) / (y_max - y_min))
    y_label = repel_vertical_positions(y_label, min_gap=0.045, low=0.08, high=0.92)
    y_data_label = y_min + y_label * (y_max - y_min)

    for (_, r), yy in zip(top.iterrows(), y_data_label):
        color = COL["medpocket"] if r["method"] == "medpocket" else COL["baseline"]
        ax.scatter(r["memory_overhead_pct"], r["best_val_dice"], s=180, color="white", edgecolor=color, lw=3, zorder=15)
        label = f"{short(r['run_name'], 28)}\nDice {r['best_val_dice']:.3f}, OH {r['memory_overhead_pct']:.2f}%"
        x_text = min(r["memory_overhead_pct"] + 0.35, ax.get_xlim()[1] - 2.0)
        ax.annotate(
            label,
            xy=(r["memory_overhead_pct"], r["best_val_dice"]),
            xytext=(x_text, yy),
            textcoords="data",
            fontsize=11.5,
            fontweight="bold",
            color=color,
            arrowprops=dict(arrowstyle="-", color=color, lw=1.6, alpha=0.8),
            bbox=dict(boxstyle="round,pad=0.28", fc="white", ec=color, lw=1.5, alpha=0.96),
            zorder=20
        )

    ax.set_xlabel("Memory overhead (%)")
    ax.set_ylabel("Best validation Dice")
    ax.legend(loc="lower right", frameon=True, fancybox=True, framealpha=0.96)

    ax.axhline(0.50, color=COL["warn"], ls="--", lw=2, alpha=0.65)
    badge(ax, ax.get_xlim()[1] * 0.78, 0.505, "0.50 Dice", COL["warn"], fontsize=13)

    savefig(fig, "05_accuracy_overhead_landscape")


def plot_06_compact_top(done):
    d = done.copy()
    d = d[(d["method"].astype(str).eq("medpocket")) & (d["memory_overhead_pct"] <= 2.0)]
    d = d.dropna(subset=["best_val_dice"]).sort_values("best_val_dice", ascending=False).head(18)
    if len(d) == 0:
        return

    fig, ax = plt.subplots(figsize=(18, 11))
    title_block(
        ax,
        "Top compact MedPocket configurations",
        "Only variants with memory overhead ≤ 2%; labels show Dice and overhead"
    )

    d = d.iloc[::-1].copy()
    y = np.arange(len(d))
    colors = []
    for cond in d["conditioning"].astype(str):
        if cond == "add":
            colors.append(COL["green"])
        elif cond == "film":
            colors.append(COL["blue"])
        else:
            colors.append(COL["purple"])

    labels = [
        f"{r.conditioning} d{int(r.memory_dim)} / {r.loss} / s{int(r.seed)}"
        for r in d.itertuples()
    ]

    ax.barh(y, d["best_val_dice"], color=colors, alpha=0.85, edgecolor="white", lw=2, height=0.68)

    for i, r in enumerate(d.itertuples()):
        value_box(
            ax,
            r.best_val_dice + 0.003,
            i,
            f"{r.best_val_dice:.3f} | {r.memory_overhead_pct:.2f}%",
            color=colors[i],
            fontsize=12.5,
            ha="left"
        )

    ax.set_yticks(y)
    ax.set_yticklabels(wrap_labels(labels, 28), fontweight="bold")
    ax.set_xlabel("Best validation Dice")
    ax.set_xlim(0.46, max(0.515, d["best_val_dice"].max() + 0.025))

    custom = [
        Line2D([0], [0], marker="s", color="w", label="add", markerfacecolor=COL["green"], markersize=14),
        Line2D([0], [0], marker="s", color="w", label="film", markerfacecolor=COL["blue"], markersize=14),
        Line2D([0], [0], marker="s", color="w", label="film_add", markerfacecolor=COL["purple"], markersize=14),
    ]
    ax.legend(handles=custom, loc="lower right", frameon=True, fancybox=True, framealpha=0.96)

    savefig(fig, "06_top_compact_medpocket")


def plot_07_seed_stability(done):
    seed_cols = ["method", "block", "se", "conditioning", "memory_dim", "loss", "patch"]
    seed_cols = [c for c in seed_cols if c in done.columns]
    if not seed_cols:
        return

    g = (
        done.groupby(seed_cols, dropna=False)
        .agg(
            n=("best_val_dice", "count"),
            mean=("best_val_dice", "mean"),
            std=("best_val_dice", "std"),
            minv=("best_val_dice", "min"),
            maxv=("best_val_dice", "max"),
        )
        .reset_index()
    )
    g = g[g["n"] >= 3].copy()
    g = g.sort_values(["mean", "maxv"], ascending=False).head(16).iloc[::-1]
    if len(g) == 0:
        return

    def row_label(r):
        cond = "" if str(r.conditioning) == "none" else f" / {r.conditioning} d{int(r.memory_dim)}"
        return f"{r.method} / {r.block}{cond} / {r.loss} / p{r.patch}"

    labels = [row_label(r) for r in g.itertuples()]
    colors = [COL["medpocket"] if r.method == "medpocket" else COL["baseline"] for r in g.itertuples()]

    fig, ax = plt.subplots(figsize=(19, 12))
    title_block(
        ax,
        "Seed-stable operating points",
        "Top configurations with at least three completed seed-level runs"
    )

    y = np.arange(len(g))
    for i, r in enumerate(g.itertuples()):
        ax.plot([r.minv, r.maxv], [i, i], color=colors[i], lw=5, alpha=0.55, solid_capstyle="round")
        ax.scatter(r.mean, i, s=230, color="white", edgecolor=colors[i], lw=3, zorder=10)
        value_box(ax, r.mean + 0.004, i + 0.18, f"{r.mean:.3f} ± {r.std:.3f}", color=colors[i], fontsize=12.5, ha="left")
        ax.text(r.minv - 0.002, i - 0.23, f"{r.minv:.3f}", ha="right", va="center", fontsize=11, color=COL["muted"])
        ax.text(r.maxv + 0.002, i - 0.23, f"{r.maxv:.3f}", ha="left", va="center", fontsize=11, color=COL["muted"])

    ax.set_yticks(y)
    ax.set_yticklabels(wrap_labels(labels, 38), fontweight="bold")
    ax.set_xlabel("Dice")
    ax.set_xlim(0.44, 0.525)

    ax.text(
        0.99, 0.02,
        "Line = min–max over seeds/config repeats   Circle = mean",
        transform=ax.transAxes,
        ha="right", va="bottom",
        fontsize=14,
        color=COL["muted"],
        bbox=dict(boxstyle="round,pad=0.35", fc="white", ec="#e5e7eb", alpha=0.95),
    )

    savefig(fig, "07_seed_stability_minmax")


def plot_08_coverage_dashboard(done, all_df):
    metrics = {
        "Completed": int(len(done)),
        "Failed": int((all_df["status"].astype(str) == "FAILED").sum()),
        "Methods": int(done["method"].dropna().nunique()) if "method" in done.columns else 0,
        "Blocks": int(done["block"].dropna().nunique()) if "block" in done.columns else 0,
        "Losses": int(done["loss"].dropna().nunique()) if "loss" in done.columns else 0,
        "Conditioning": int(done["conditioning"].dropna().nunique()) if "conditioning" in done.columns else 0,
        "Memory dims": int(done["memory_dim"].dropna().nunique()) if "memory_dim" in done.columns else 0,
        "Patches": int(done["patch"].dropna().nunique()) if "patch" in done.columns else 0,
        "Seeds": int(done["seed"].dropna().nunique()) if "seed" in done.columns else 0,
    }

    fig, ax = plt.subplots(figsize=(17, 10))
    ax.axis("off")
    title_block(ax, "Benchmark coverage dashboard", "Completed sweep axes for MedPocketBench")

    positions = [
        (0.05, 0.66), (0.37, 0.66), (0.69, 0.66),
        (0.05, 0.38), (0.37, 0.38), (0.69, 0.38),
        (0.05, 0.10), (0.37, 0.10), (0.69, 0.10),
    ]
    colors = [
        COL["good"], COL["warn"], COL["blue"],
        COL["purple"], COL["accent"], COL["pink"],
        COL["cyan"], COL["gold"], COL["dark"],
    ]

    for (name, value), (x, y), color in zip(metrics.items(), positions, colors):
        card = FancyBboxPatch(
            (x, y), 0.26, 0.20,
            boxstyle="round,pad=0.025,rounding_size=0.03",
            transform=ax.transAxes,
            fc="white", ec=color, lw=2.8,
            path_effects=[pe.withSimplePatchShadow(offset=(3, -3), alpha=0.17)],
        )
        ax.add_patch(card)
        ax.text(x + 0.13, y + 0.125, f"{value}", transform=ax.transAxes,
                ha="center", va="center", fontsize=40, fontweight="heavy", color=color)
        ax.text(x + 0.13, y + 0.055, name, transform=ax.transAxes,
                ha="center", va="center", fontsize=16, fontweight="bold", color=COL["dark"])

    ax.text(
        0.5, 0.005,
        "Benchmark framing = coverage + matched subsets + mean/std/gap reporting",
        transform=ax.transAxes,
        ha="center", va="bottom",
        fontsize=16,
        color=COL["muted"],
        bbox=dict(boxstyle="round,pad=0.4", fc="#f8fafc", ec="#e5e7eb", lw=1.5),
    )

    savefig(fig, "08_benchmark_coverage_dashboard")


def plot_09_loss_distribution(done):
    fig, ax = plt.subplots(figsize=(17, 10))
    title_block(
        ax,
        "Dice distribution by loss",
        "Tversky is the strongest and most stable loss family in the benchmark"
    )

    losses = ["dice_bce", "focal_dice", "tversky"]
    data = [done[done["loss"].astype(str).eq(l)]["best_val_dice"].dropna().values for l in losses]
    colors = [COL["muted"], COL["blue"], COL["accent"]]

    parts = ax.violinplot(data, showmeans=False, showmedians=False, widths=0.72)
    for i, pc in enumerate(parts["bodies"]):
        pc.set_facecolor(colors[i])
        pc.set_edgecolor("white")
        pc.set_alpha(0.55)
        pc.set_linewidth(2)

    for i, vals in enumerate(data, start=1):
        if len(vals) == 0:
            continue
        rng = np.random.default_rng(100 + i)
        jitter = rng.normal(0, 0.035, size=len(vals))
        ax.scatter(np.full(len(vals), i) + jitter, vals, s=30, color=colors[i-1], alpha=0.28, edgecolor="none")
        mean = np.mean(vals)
        med = np.median(vals)
        best = np.max(vals)
        ax.scatter(i, mean, s=260, color="white", edgecolor=colors[i-1], lw=3, zorder=10)
        value_box(ax, i + 0.18, mean, f"mean {mean:.3f}", color=colors[i-1], fontsize=13, ha="left")
        value_box(ax, i + 0.18, best + 0.01, f"best {best:.3f}", color=colors[i-1], fontsize=13, ha="left")
        ax.hlines(med, i - 0.28, i + 0.28, color=colors[i-1], lw=4, zorder=9)

    ax.set_xticks(range(1, len(losses) + 1))
    ax.set_xticklabels(losses, fontweight="bold")
    ax.set_ylabel("Best validation Dice")
    ax.set_ylim(max(0.15, done["best_val_dice"].min() - 0.02), min(0.54, done["best_val_dice"].max() + 0.03))

    savefig(fig, "09_loss_distribution_violin")


def plot_10_method_gap_story(done):
    baseline = done[done["method"].astype(str).eq("baseline")]
    mp = done[done["method"].astype(str).eq("medpocket")]
    baseline_tv = baseline[baseline["loss"].astype(str).eq("tversky")]
    mp_tv = mp[mp["loss"].astype(str).eq("tversky")]
    rescue = done[done["is_workshop_rescue"]]
    rescue_b = rescue[rescue["method"].astype(str).eq("baseline")]
    rescue_m = rescue[rescue["method"].astype(str).eq("medpocket")]

    comparisons = [
        ("Best run", mp["best_val_dice"].max() - baseline["best_val_dice"].max()),
        ("Mean all", mp["best_val_dice"].mean() - baseline["best_val_dice"].mean()),
        ("Mean Tversky", mp_tv["best_val_dice"].mean() - baseline_tv["best_val_dice"].mean()),
        ("Mean rescue", rescue_m["best_val_dice"].mean() - rescue_b["best_val_dice"].mean()),
        ("Best rescue", rescue_m["best_val_dice"].max() - rescue_b["best_val_dice"].max()),
    ]

    fig, ax = plt.subplots(figsize=(15, 8.5))
    title_block(
        ax,
        "Where MedPocket wins and where it does not",
        "Positive values favor MedPocket; negative values favor baseline"
    )

    labels = [x[0] for x in comparisons]
    vals = np.array([x[1] for x in comparisons])
    x = np.arange(len(vals))
    colors = [COL["good"] if v >= 0 else COL["warn"] for v in vals]

    ax.bar(x, vals, color=colors, alpha=0.86, edgecolor="white", lw=2.5, width=0.62)
    ax.axhline(0, color=COL["dark"], lw=2.4)

    for i, v in enumerate(vals):
        y = v + (0.003 if v >= 0 else -0.003)
        va = "bottom" if v >= 0 else "top"
        value_box(ax, i, y, f"{v:+.4f}", color=colors[i], fontsize=16, va=va)

    ax.set_xticks(x)
    ax.set_xticklabels(wrap_labels(labels, 12), fontweight="bold")
    ax.set_ylabel("Dice difference")
    ax.set_ylim(min(vals.min() - 0.018, -0.02), max(vals.max() + 0.018, 0.04))

    savefig(fig, "10_gap_story_medpocket_vs_baseline")


def make_contact_sheet():
    files = sorted(OUT.glob("*.png"))
    files = [p for p in files if not p.name.startswith("00_contact_sheet")]
    if not files:
        return

    try:
        from PIL import Image, ImageOps, ImageDraw
    except Exception:
        print("PIL not available; skip contact sheet")
        return

    thumbs = []
    for p in files:
        im = Image.open(p).convert("RGB")
        im.thumbnail((620, 420))
        canvas = Image.new("RGB", (660, 500), "white")
        canvas.paste(im, ((660 - im.width) // 2, 20))
        draw = ImageDraw.Draw(canvas)
        draw.text((24, 450), p.stem, fill=(20, 20, 20))
        thumbs.append(canvas)

    cols = 2
    rows = math.ceil(len(thumbs) / cols)
    sheet = Image.new("RGB", (cols * 660, rows * 500), (245, 247, 250))

    for i, im in enumerate(thumbs):
        x = (i % cols) * 660
        y = (i // cols) * 500
        sheet.paste(im, (x, y))

    out = OUT / "00_contact_sheet.png"
    sheet.save(out)
    print("saved:", out)


def main():
    all_df, done = load_data()

    print("Loaded:", MASTER)
    print("DONE:", len(done))
    print("OUT:", OUT)

    plot_01_main_benchmark(done)
    plot_02_protocol_sensitivity(done)
    plot_03_loss_backbone_matrix(done)
    plot_04_matched_rescue(done)
    plot_05_accuracy_overhead(done)
    plot_06_compact_top(done)
    plot_07_seed_stability(done)
    plot_08_coverage_dashboard(done, all_df)
    plot_09_loss_distribution(done)
    plot_10_method_gap_story(done)
    make_contact_sheet()

    print("=" * 90)
    print("WOW PLOTS DONE")
    print("=" * 90)
    print("Folder:", OUT)
    print("PNG:", len(list(OUT.glob("*.png"))))
    print("PDF:", len(list(OUT.glob("*.pdf"))))


if __name__ == "__main__":
    main()
