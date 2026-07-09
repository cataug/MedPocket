#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import argparse
import csv
import json
import os
import signal
import subprocess
import sys
import time
from pathlib import Path
from typing import Dict, List, Optional

ROOT = Path("/home/tahiti/MedPocket")
RUN_SCRIPT = ROOT / "scripts/medpocket_existing_colon_full.py"
RUNS_DIR = ROOT / "results/runs"
LOG_DIR = ROOT / "logs"
SCHED_DIR = ROOT / "logs/fill_gpu_scheduler"
CFG_DIR = SCHED_DIR / "configs"
STATE_CSV = SCHED_DIR / "state.csv"
FAILED_CSV = SCHED_DIR / "failed.csv"

for p in [LOG_DIR, SCHED_DIR, CFG_DIR]:
    p.mkdir(parents=True, exist_ok=True)


def ts() -> str:
    return time.strftime("%Y-%m-%d %H:%M:%S")


def sanitize(s: str) -> str:
    ok = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_-.,"
    return "".join(c if c in ok else "_" for c in str(s))


def run_out(cmd: List[str]) -> str:
    try:
        return subprocess.check_output(cmd, text=True, stderr=subprocess.STDOUT).strip()
    except Exception:
        return ""


def gpu_info(gpu: int) -> Dict[str, float]:
    out = run_out([
        "nvidia-smi",
        f"--id={gpu}",
        "--query-gpu=utilization.gpu,utilization.memory,memory.used,memory.total,power.draw,temperature.gpu",
        "--format=csv,noheader,nounits",
    ])
    if not out:
        return dict(gpu_util=0.0, mem_util=0.0, mem_used=0.0, mem_total=40960.0, mem_free=40960.0, power=0.0, temp=0.0)
    vals = [float(x.strip()) for x in out.split(",")[:6]]
    gpu_util, mem_util, mem_used, mem_total, power, temp = vals
    return dict(
        gpu_util=gpu_util,
        mem_util=mem_util,
        mem_used=mem_used,
        mem_total=mem_total,
        mem_free=mem_total - mem_used,
        power=power,
        temp=temp,
    )


def ram_info() -> Dict[str, float]:
    d = {}
    try:
        for line in Path("/proc/meminfo").read_text().splitlines():
            k, v = line.split(":", 1)
            d[k] = float(v.strip().split()[0]) / 1024.0  # MiB
    except Exception:
        pass
    total = d.get("MemTotal", 1.0)
    avail = d.get("MemAvailable", 0.0)
    swap_total = d.get("SwapTotal", 0.0)
    swap_free = d.get("SwapFree", 0.0)
    return dict(
        ram_total=total,
        ram_avail=avail,
        ram_used=total - avail,
        swap_total=swap_total,
        swap_used=swap_total - swap_free,
    )


def load_avg() -> float:
    try:
        return os.getloadavg()[0]
    except Exception:
        return 0.0


def done_names() -> set:
    if not RUNS_DIR.exists():
        return set()
    return {p.parent.name for p in RUNS_DIR.glob("*/DONE")}

def external_active_names() -> set:
    """
    Detect run_job processes already running outside this scheduler instance.
    Prevents duplicate jobs after scheduler restart.
    """
    import re
    names = set()
    try:
        out = subprocess.check_output(["ps", "-eo", "args"], text=True)
    except Exception:
        return names

    for line in out.splitlines():
        if "medpocket_existing_colon_full.py run_job" not in line:
            continue
        if "--config" not in line:
            continue
        m = re.search(r"--config\s+(\S+)", line)
        if not m:
            continue
        cfg = Path(m.group(1))
        name = cfg.stem
        try:
            if cfg.exists():
                d = json.loads(cfg.read_text())
                name = d.get("name", name)
        except Exception:
            pass
        names.add(sanitize(name))
    return names


def read_plan(path: Path) -> List[Dict[str, str]]:
    rows = []
    with path.open("r", newline="", encoding="utf-8") as f:
        r = csv.DictReader(f)
        for row in r:
            rows.append(dict(row))
    return rows


def cast_and_force_job(row: Dict[str, str], force_workers: int, force_batch: Optional[int]) -> Dict:
    int_fields = {
        "se", "memory_dim", "base", "seed", "epochs", "batch",
        "samples_per_epoch", "val_crops_per_case", "workers", "amp"
    }
    float_fields = {"low_data", "lr"}

    out = {}
    for k, v in row.items():
        if v is None or v == "":
            continue
        if k in int_fields:
            out[k] = int(float(v))
        elif k in float_fields:
            out[k] = float(v)
        else:
            out[k] = str(v)

    # Critical: no subprocess DataLoader workers. This prevents RAM/process explosion.
    out["workers"] = int(force_workers)

    if force_batch is not None:
        out["batch"] = int(force_batch)

    return out


class Proc:
    def __init__(self, name: str, popen: subprocess.Popen, log_fh, log_path: Path):
        self.name = name
        self.popen = popen
        self.log_fh = log_fh
        self.log_path = log_path
        self.start_time = time.time()


def launch_job(job: Dict, gpu: int, omp_threads: int) -> Proc:
    name = sanitize(job["name"])
    cfg_path = CFG_DIR / f"{name}.json"
    log_path = LOG_DIR / f"fill__{name}.log"

    cfg_path.write_text(json.dumps(job, indent=2, ensure_ascii=False), encoding="utf-8")

    env = os.environ.copy()
    env["CUDA_VISIBLE_DEVICES"] = str(gpu)
    env["PYTHONUNBUFFERED"] = "1"
    env["OMP_NUM_THREADS"] = str(omp_threads)
    env["MKL_NUM_THREADS"] = str(omp_threads)
    env["OPENBLAS_NUM_THREADS"] = str(omp_threads)
    env["NUMEXPR_NUM_THREADS"] = str(omp_threads)

    cmd = [
        sys.executable,
        str(RUN_SCRIPT),
        "run_job",
        "--config",
        str(cfg_path),
    ]

    lf = open(log_path, "a", buffering=1)
    lf.write("\n" + "=" * 120 + "\n")
    lf.write(f"LAUNCH {ts()}\n")
    lf.write("JOB: " + name + "\n")
    lf.write("CMD: " + " ".join(cmd) + "\n")
    lf.write("CFG: " + str(cfg_path) + "\n")
    lf.write("=" * 120 + "\n")
    lf.flush()

    p = subprocess.Popen(
        cmd,
        stdout=lf,
        stderr=subprocess.STDOUT,
        env=env,
        preexec_fn=os.setsid,
    )
    return Proc(name=name, popen=p, log_fh=lf, log_path=log_path)


def append_csv(path: Path, row: Dict):
    exists = path.exists()
    with path.open("a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(row.keys()))
        if not exists:
            w.writeheader()
        w.writerow(row)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--plan", required=True)
    ap.add_argument("--gpu", type=int, default=0)

    # Fill strategy
    ap.add_argument("--start-parallel", type=int, default=8)
    ap.add_argument("--max-parallel", type=int, default=28)
    ap.add_argument("--add-per-step", type=int, default=2)
    ap.add_argument("--poll", type=int, default=20)
    ap.add_argument("--launch-gap", type=int, default=5)

    # GPU/RAM guards
    ap.add_argument("--target-gpu-mem-frac", type=float, default=0.78)
    ap.add_argument("--max-gpu-mem-frac", type=float, default=0.90)
    ap.add_argument("--min-free-gpu-mib", type=float, default=3500)
    ap.add_argument("--min-free-ram-mib", type=float, default=20000)
    ap.add_argument("--max-load", type=float, default=96.0)

    # Stability
    ap.add_argument("--force-workers", type=int, default=0)
    ap.add_argument("--force-batch", type=int, default=None)
    ap.add_argument("--omp-threads", type=int, default=1)
    ap.add_argument("--max-retries", type=int, default=1)

    args = ap.parse_args()

    plan = read_plan(Path(args.plan))
    all_jobs = [cast_and_force_job(r, args.force_workers, args.force_batch) for r in plan]
    all_jobs = [j for j in all_jobs if "name" in j]
    jobs_by_name = {sanitize(j["name"]): j for j in all_jobs}

    retry_count: Dict[str, int] = {}
    active: List[Proc] = []
    launched = 0
    failures = 0

    print("=" * 120, flush=True)
    print("FILL GPU SCHEDULER", flush=True)
    print("time:", ts(), flush=True)
    print("python:", sys.executable, flush=True)
    print("plan jobs:", len(all_jobs), flush=True)
    print("gpu:", args.gpu, flush=True)
    print("start_parallel:", args.start_parallel, flush=True)
    print("max_parallel:", args.max_parallel, flush=True)
    print("target_gpu_mem_frac:", args.target_gpu_mem_frac, flush=True)
    print("force_workers:", args.force_workers, flush=True)
    print("force_batch:", args.force_batch, flush=True)
    print("min_free_ram_mib:", args.min_free_ram_mib, flush=True)
    print("=" * 120, flush=True)

    def cleanup():
        nonlocal active, failures
        new_active = []
        for pr in active:
            ret = pr.popen.poll()
            if ret is None:
                new_active.append(pr)
                continue

            try:
                pr.log_fh.write(f"\nFINISHED {ts()} exit={ret}\n")
                pr.log_fh.close()
            except Exception:
                pass

            if ret == 0:
                print(f"[FINISHED OK] {pr.name}", flush=True)
            else:
                failures += 1
                retry_count[pr.name] = retry_count.get(pr.name, 0) + 1
                append_csv(FAILED_CSV, {
                    "time": ts(),
                    "job": pr.name,
                    "exit": ret,
                    "retry_count": retry_count[pr.name],
                    "log": str(pr.log_path),
                })
                print(f"[FAILED] {pr.name} exit={ret} retry={retry_count[pr.name]} log={pr.log_path}", flush=True)

                # Requeue is implicit: if no DONE and retries <= max, it will become eligible again.
                # If retries exceeded, it remains skipped by failed_retry filter below.

        active = new_active

    def eligible_jobs() -> List[Dict]:
        done = done_names()
        active_names = {p.name for p in active} | external_active_names()
        out = []
        for name, job in jobs_by_name.items():
            if name in done:
                continue
            if name in active_names:
                continue
            if retry_count.get(name, 0) > args.max_retries:
                continue
            out.append(job)
        return out

    try:
        last_launch = 0.0

        while True:
            cleanup()

            gi = gpu_info(args.gpu)
            ri = ram_info()
            ld = load_avg()
            done = done_names()
            ext_active = external_active_names()
            remaining = eligible_jobs()

            gpu_mem_frac = gi["mem_used"] / max(gi["mem_total"], 1.0)
            ram_ok = ri["ram_avail"] >= args.min_free_ram_mib
            gpu_ok = (
                gpu_mem_frac < args.max_gpu_mem_frac
                and gi["mem_free"] >= args.min_free_gpu_mib
            )
            load_ok = ld <= args.max_load

            if not remaining and not active:
                print(f"[ALL DONE] {ts()} done={len(done)} failures={failures}", flush=True)
                break

            # Determine desired parallel count.
            if len(active) < args.start_parallel:
                desired = args.start_parallel
                reason = "fill_start_parallel"
            elif gpu_mem_frac < args.target_gpu_mem_frac and gpu_ok and ram_ok and load_ok:
                desired = min(args.max_parallel, len(active) + args.add_per_step)
                reason = "fill_gpu_memory"
            else:
                desired = len(active)
                reason = "hold"

            if not ram_ok:
                reason = f"hold_low_ram_avail_{ri['ram_avail']:.0f}MiB"
            elif not gpu_ok:
                reason = f"hold_gpu_mem_{gi['mem_used']:.0f}MiB"
            elif not load_ok:
                reason = f"hold_high_load_{ld:.1f}"

            can_launch = max(0, desired - len(active))
            launched_this_round = 0

            while (
                can_launch > 0
                and remaining
                and time.time() - last_launch >= args.launch_gap
                and ram_ok
                and gpu_ok
                and load_ok
            ):
                job = remaining.pop(0)
                name = sanitize(job["name"])

                pr = launch_job(job, args.gpu, args.omp_threads)
                active.append(pr)
                launched += 1
                launched_this_round += 1
                can_launch -= 1
                last_launch = time.time()

                print(f"[LAUNCHED] {name} pid={pr.popen.pid} log={pr.log_path}", flush=True)

                # refresh guards after every launch
                time.sleep(args.launch_gap)
                gi = gpu_info(args.gpu)
                ri = ram_info()
                ld = load_avg()
                gpu_mem_frac = gi["mem_used"] / max(gi["mem_total"], 1.0)
                ram_ok = ri["ram_avail"] >= args.min_free_ram_mib
                gpu_ok = (
                    gpu_mem_frac < args.max_gpu_mem_frac
                    and gi["mem_free"] >= args.min_free_gpu_mib
                )
                load_ok = ld <= args.max_load

            state = {
                "time": ts(),
                "gpu_util": round(gi["gpu_util"], 2),
                "gpu_mem_used_mib": round(gi["mem_used"], 2),
                "gpu_mem_total_mib": round(gi["mem_total"], 2),
                "gpu_mem_frac": round(gpu_mem_frac, 4),
                "gpu_power_w": round(gi["power"], 2),
                "ram_avail_mib": round(ri["ram_avail"], 2),
                "ram_used_mib": round(ri["ram_used"], 2),
                "swap_used_mib": round(ri["swap_used"], 2),
                "load1": round(ld, 2),
                "active": len(active),
                "done": len(done),
                "remaining": len(remaining),
                "launched_total": launched,
                "failed_total": failures,
                "launched_this_round": launched_this_round,
                "reason": reason,
            }
            append_csv(STATE_CSV, state)

            print(
                f"[{state['time']}] "
                f"gpu={state['gpu_util']:.0f}% "
                f"vram={state['gpu_mem_used_mib']:.0f}/{state['gpu_mem_total_mib']:.0f}MiB "
                f"ram_avail={state['ram_avail_mib']:.0f}MiB "
                f"load={state['load1']:.1f} "
                f"active={state['active']} "
                f"done={state['done']} "
                f"remaining={state['remaining']} "
                f"launched={state['launched_total']} "
                f"reason={state['reason']}",
                flush=True,
            )

            time.sleep(args.poll)

    except KeyboardInterrupt:
        print("\n[CTRL-C] scheduler stopped; child jobs are left running unless killed manually.", flush=True)
        raise


if __name__ == "__main__":
    main()
