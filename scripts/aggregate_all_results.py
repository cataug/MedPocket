#!/usr/bin/env python3

import json
import pandas as pd
from pathlib import Path
from datetime import datetime

ROOT = Path("/home/tahiti/MedPocket")
RUNS = ROOT / "results" / "runs"

rows = []

for run in sorted(RUNS.iterdir()):
    if not run.is_dir():
        continue

    row = {
        "run_name": run.name,
        "run_dir": str(run),
    }

    row["finished"] = (run / "DONE").exists()

    if (run / "DONE").exists():
        row["done_time"] = datetime.fromtimestamp(
            (run / "DONE").stat().st_mtime
        ).isoformat()
    else:
        row["done_time"] = None

    cfg = run / "config.json"
    if cfg.exists():
        try:
            row.update(json.loads(cfg.read_text()))
        except Exception as e:
            row["config_error"] = str(e)

    res = run / "result.json"
    if res.exists():
        try:
            row.update(json.loads(res.read_text()))
        except Exception as e:
            row["result_error"] = str(e)

    rows.append(row)

df = pd.DataFrame(rows)

results_dir = ROOT / "results"
results_dir.mkdir(exist_ok=True)

json_path = results_dir / "all_results.json"
csv_path = results_dir / "all_results.csv"
best_path = results_dir / "best_results.json"

df.to_json(
    json_path,
    orient="records",
    indent=2
)

df.to_csv(
    csv_path,
    index=False
)

if "best_val_dice" in df.columns:
    best = (
        df.sort_values("best_val_dice", ascending=False)
          .to_dict(orient="records")
    )
else:
    best = df.to_dict(orient="records")

with open(best_path, "w") as f:
    json.dump(best, f, indent=2)

print("="*80)
print("Aggregation finished")
print("="*80)
print("Runs found:", len(df))
print("Finished:", int(df["finished"].sum()) if "finished" in df else 0)

if "best_val_dice" in df.columns:
    print()
    print("Top 10")
    cols = [
        c for c in [
            "run_name",
            "method",
            "conditioning",
            "memory_dim",
            "best_val_dice",
            "final_val_iou",
            "elapsed_sec"
        ] if c in df.columns
    ]
    print(
        df.sort_values("best_val_dice", ascending=False)[cols]
          .head(10)
          .to_string(index=False)
    )

print()
print(json_path)
print(csv_path)
print(best_path)
