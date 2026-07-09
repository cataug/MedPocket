#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import argparse
import csv
import json
import os
import re
import signal
import subprocess
import sys
import time
from pathlib import Path
from typing import Dict, List, Set, Optional

ROOT = Path("/home/tahiti/MedPocket")
RUN_SCRIPT = ROOT / "scripts/medpocket_existing_colon_full.py"
RUNS = ROOT / "results/runs"
LOGS = ROOT / "logs"
DYN = ROOT / "logs/dynamic_scheduler"
CFG_DIR = DYN / "configs"
FAILED_DIR = DYN / "failed"
STATE = DYN / "dynamic_state.csv"

for p in [LOGS, DYN, CFG_DIR, FAILED_DIR]:
    p.mkdir(parents=True, exist_ok=True)


def now():
    return time.strftime("%Y-%m-%d %H:%M:%S")


def sanitize_name(s: str) -> str:
    allowed = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_-.,"
    return "".join(c if c in allowed else "_" for c in str(s))


def sh_out(cmd: List[str]) -> str:
    try:
        return subprocess.check_output(cmd, text=True, stderr=subprocess.STDOUT)
    except subprocess.CalledProcessError as e:
        return e.output or ""


def get_gpu(gpu: int) -> Dict[str, float]:
    cmd = [
        "nvidia-smi",
        f"--id={gpu}",
        "--query-gpu=utilization.gpu,utilization.memory,memory.used,memory.total,power.draw,temperature.gpu",
        "--format=csv,noheader,nounits",
    ]
    out = sh_out(cmd).strip()
    if not out:
        return {
            "gpu_util": 0.0,
            "mem_util": 0.0,
            "mem_used": 0.0,
            "mem_total": 1.0,
            "mem_free": 1.0,
            "power": 0.0,
            "temp": 0.0,
        }

    parts = [x.strip() for x in out.split(",")]
    vals = [float(x) for x in parts[:6]]
    gpu_util, mem_util, mem_used, mem_total, power, temp = vals
    return {
        "gpu_util": gpu_util,
        "mem_util": mem_util,
        "mem_used": mem_used,
        "mem_total": mem_total,
        "mem_free": mem_total - mem_used,
        "power": power,
        "temp": temp,
    }


def list_python_processes() -> List[Dict[str, str]]:
    out = sh_out(["ps", "-eo", "pid,ppid,stat,etime,pcpu,pmem,args"])
    rows = []
    for line in out.splitlines()[1:]:
        if "medpocket_existing_colon_full.py" not in line:
            continue
        parts = line.split(None, 6)
        if len(parts) < 7:
            continue
        rows.append({
            "pid": parts[0],
            "ppid": parts[1],
            "stat": parts[2],
            "etime": parts[3],
            "cpu": parts[4],
            "mem": parts[5],
            "args": parts[6],
        })
    return rows


def parse_config_from_cmd(args: str) -> Optional[Path]:
    m = re.search(r"--config\s+(\S+)", args)
    if not m:
        return None
    return Path(m.group(1))


def get_active_run_jobs() -> Dict[str, Dict[str, str]]:
    active = {}
    for proc in list_python_processes():
        args = proc["args"]
        if " run_job " not in f" {args} ":
            continue
        cfg_path = parse_config_from_cmd(args)
        job_name = None
        if cfg_path and cfg_path.exists():
            try:
                d = json.loads(cfg_path.read_text())
                job_name = str(d.get("name", ""))
            except Exception:
                job_name = None

        if not job_name:
            # fallback: use config file stem
            job_name = cfg_path.stem if cfg_path else f"pid_{proc['pid']}"

        active[job_name] = proc
    return active


def done_jobs() -> Set[str]:
    if not RUNS.exists():
        return set()
    out = set()
    for p in RUNS.glob("*/DONE"):
        out.add(p.parent.name)
    return out


def failed_jobs() -> Set[str]:
    out = set()
    for p in FAILED_DIR.glob("*.failed"):
        out.add(p.stem)
    return out


def read_plan(plan: Path) -> List[Dict[str, str]]:
    rows = []
    with plan.open("r", newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for r in reader:
            rows.append(dict(r))
    return rows


def write_state(row: Dict[str, object]):
    exists = STATE.exists()
    with STATE.open("a", newline="", encoding="utf-8") as f:
        fieldnames = [
            "time", "gpu_util", "mem_used", "mem_total", "mem_free", "power", "temp",
            "active_total", "active_known", "done", "remaining", "launched_total",
            "last_action"
        ]
        w = csv.DictWriter(f, fieldnames=fieldnames)
        if not exists:
            w.writeheader()
        w.writerow({k: row.get(k, "") for k in fieldnames})


def launch_job(job: Dict[str, str], gpu: int, omp_threads: int) -> subprocess.Popen:
    name = sanitize_name(str(job["name"]))
    cfg_path = CFG_DIR / f"{name}.json"
    log_path = LOGS / f"dynamic__{name}.log"

    cfg_path.write_text(json.dumps(job, indent=2, ensure_ascii=False), encoding="utf-8")

    env = os.environ.copy()
    env["CUDA_VISIBLE_DEVICES"] = str(gpu)
    env["PYTHONUNBUFFERED"] = "1"
    env["OMP_NUM_THREADS"] = str(omp_threads)
    env["MKL_NUM_THREADS"] = str(omp_threads)

    cmd = [
        sys.executable,
        str(RUN_SCRIPT),
        "run_job",
        "--config",
        str(cfg_path),
    ]

    lf = open(log_path, "a", buffering=1)
    lf.write("\n" + "=" * 100 + "\n")
    lf.write(f"LAUNCH {now()}\n")
    lf.write("CMD: " + " ".join(cmd) + "\n")
    lf.write("CONFIG: " + str(cfg_path) + "\n")
    lf.write("=" * 100 + "\n")
    lf.flush()

    p = subprocess.Popen(
        cmd,
        stdout=lf,
        stderr=subprocess.STDOUT,
        env=env,
        preexec_fn=os.setsid,
    )

    # keep fd attached to process object so it does not close immediately
    p._log_fh = lf
    p._job_name = name
    p._log_path = str(log_path)
    return p


def print_status(gpu_info, active, done, remaining, launched_total, action):
    print(
        f"[{now()}] "
        f"gpu={gpu_info['gpu_util']:.0f}% "
        f"mem={gpu_info['mem_used']:.0f}/{gpu_info['mem_total']:.0f}MiB "
        f"free={gpu_info['mem_free']:.0f}MiB "
        f"power={gpu_info['power']:.0f}W "
        f"active={len(active)} "
        f"done={done} "
        f"remaining={remaining} "
        f"launched={launched_total} "
        f"action={action}",
        flush=True
    )


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--plan", required=True)
    ap.add_argument("--gpu", type=int, default=0)

    ap.add_argument("--min-parallel", type=int, default=2)
    ap.add_argument("--max-parallel", type=int, default=8)

    ap.add_argument("--target-util", type=float, default=85.0)
    ap.add_argument("--low-util", type=float, default=55.0)
    ap.add_argument("--high-util", type=float, default=92.0)

    ap.add_argument("--min-free-mem", type=float, default=3500.0)
    ap.add_argument("--max-mem-used-frac", type=float, default=0.92)

    ap.add_argument("--poll", type=int, default=30)
    ap.add_argument("--launch-delay", type=int, default=8)
    ap.add_argument("--warmup-sec", type=int, default=90)
    ap.add_argument("--omp-threads", type=int, default=1)
    ap.add_argument("--force-workers", type=int, default=0)

    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    plan_path = Path(args.plan)
    jobs = read_plan(plan_path)
    by_name = {sanitize_name(str(j["name"])): j for j in jobs}

    print("=" * 100)
    print("DYNAMIC GPU SCHEDULER")
    print("time          :", now())
    print("python        :", sys.executable)
    print("plan          :", plan_path)
    print("jobs          :", len(jobs))
    print("gpu           :", args.gpu)
    print("min_parallel  :", args.min_parallel)
    print("max_parallel  :", args.max_parallel)
    print("target_util   :", args.target_util)
    print("low_util      :", args.low_util)
    print("high_util     :", args.high_util)
    print("min_free_mem  :", args.min_free_mem)
    print("dry_run       :", args.dry_run)
    print("=" * 100, flush=True)

    local_children: List[subprocess.Popen] = []
    launched_total = 0
    last_launch_t = 0.0

    def cleanup_children():
        nonlocal local_children
        alive = []
        for p in local_children:
            ret = p.poll()
            if ret is None:
                alive.append(p)
            else:
                job_name = getattr(p, '_job_name', '?')
                try:
                    p._log_fh.write(f"\nFINISHED {now()} exit={ret}\n")
                    p._log_fh.close()
                except Exception:
                    pass

                if ret != 0 and job_name != "?":
                    fail_marker = FAILED_DIR / f"{job_name}.failed"
                    fail_marker.write_text(
                        f"time={now()}\nexit={ret}\nlog={getattr(p, '_log_path', '?')}\n",
                        encoding="utf-8"
                    )
                    print(f"[FAILED-MARKED] {job_name} exit={ret} marker={fail_marker}", flush=True)

                print(f"[FINISHED] {job_name} exit={ret} log={getattr(p, '_log_path', '?')}", flush=True)
        local_children = alive

    try:
        while True:
            cleanup_children()

            gpu_info = get_gpu(args.gpu)
            done = done_jobs()
            active = get_active_run_jobs()
            active_names = set(sanitize_name(x) for x in active.keys())

            failed = failed_jobs()

            remaining = []
            for name, job in by_name.items():
                if name in done:
                    continue
                if name in failed:
                    continue
                if name in active_names:
                    continue
                remaining.append(job)

            if not remaining and not active:
                print("[ALL DONE]", now(), flush=True)
                break

            active_n = len(active)
            mem_limit_used = gpu_info["mem_total"] * args.max_mem_used_frac
            mem_ok = (
                gpu_info["mem_free"] >= args.min_free_mem and
                gpu_info["mem_used"] <= mem_limit_used
            )

            should_launch = False
            reason = "wait"

            # Always try to keep at least min_parallel jobs alive.
            if active_n < args.min_parallel and remaining:
                should_launch = True
                reason = "below_min_parallel"

            # If GPU is underused and memory is enough, add jobs up to max_parallel.
            elif (
                active_n < args.max_parallel
                and remaining
                and mem_ok
                and gpu_info["gpu_util"] < args.target_util
            ):
                should_launch = True
                if gpu_info["gpu_util"] <= args.low_util:
                    reason = "low_gpu_util"
                else:
                    reason = "below_target_util"

            # Avoid launching too often.
            if time.time() - last_launch_t < args.launch_delay:
                should_launch = False
                reason = "launch_cooldown"

            action = reason

            if should_launch and remaining:
                job = dict(remaining[0])
                job["workers"] = int(args.force_workers)
                name = sanitize_name(str(job["name"]))
                action = f"launch:{name}:{reason}"

                if not args.dry_run:
                    p = launch_job(job, gpu=args.gpu, omp_threads=args.omp_threads)
                    local_children.append(p)
                    launched_total += 1
                    last_launch_t = time.time()
                    print(f"[LAUNCHED] {name} pid={p.pid} log={p._log_path}", flush=True)
                else:
                    print(f"[DRY RUN] would launch {name}", flush=True)
                    launched_total += 1
                    last_launch_t = time.time()

            print_status(
                gpu_info=gpu_info,
                active=active,
                done=len(done),
                remaining=len(remaining),
                launched_total=launched_total,
                action=action,
            )

            write_state({
                "time": now(),
                "gpu_util": gpu_info["gpu_util"],
                "mem_used": gpu_info["mem_used"],
                "mem_total": gpu_info["mem_total"],
                "mem_free": gpu_info["mem_free"],
                "power": gpu_info["power"],
                "temp": gpu_info["temp"],
                "active_total": len(active),
                "active_known": len(active_names),
                "done": len(done),
                "remaining": len(remaining),
                "launched_total": launched_total,
                "last_action": action,
            })

            time.sleep(args.poll)

    except KeyboardInterrupt:
        print("\n[CTRL-C] stopping dynamic scheduler only. Running jobs are left alive.", flush=True)
        print("To kill running jobs too:")
        print('  pkill -TERM -f "medpocket_existing_colon_full.py run_job"')
        raise


if __name__ == "__main__":
    main()
