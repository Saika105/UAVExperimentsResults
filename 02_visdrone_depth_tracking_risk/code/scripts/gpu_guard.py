"""
gpu_guard.py  -  ONE GPU job at a time + free-VRAM gate (training guide §9, §29.3, §29.7).

Why it exists (real incident, 15 Oct 2026): D03 training was started twice (terminal + VS Code
panel). Both ran on the 6 GB GPU at once -> GPU memory full (5912/6144 MB) -> ~20x slower.
Now every GPU script (11_train_yolo, 12_detect_and_save, 13_track) calls gpu_job() at the start:

  1. LOCK: takes runs/_gpu.lock. If another GPU script holds it, this one stops with a message
     saying which script (PID, start time). The operating system frees the lock automatically
     when the holding script ends, crashes or its terminal is closed -> no "stale" locks.
  2. FREE-VRAM GATE: asks nvidia-smi for free memory + programs on the GPU. If free memory is
     below the minimum in configs/gpu.yaml, it stops BEFORE loading anything.
  3. JOB LOG: one row per GPU job in runs/_gpu_jobs.csv (script, PID, start, end, free MB before,
     peak MB used by PyTorch in this process, GPU temperature, result).

Skip the checks (not recommended), PowerShell:  $env:UAV_IGNORE_GPU_CHECK = "1"
Show the lock + GPU state:                      python scripts/gpu_guard.py
"""
import atexit
import csv
import json
import os
import subprocess
import sys
from datetime import datetime
from pathlib import Path

import yaml

CFG_FILE = Path("configs/gpu.yaml")
DEFAULTS = {"lock_file": "runs/_gpu.lock", "jobs_log": "runs/_gpu_jobs.csv", "need_free_mb": {}}
_HELD = {}          # keeps the open lock file alive for the whole process


def load_cfg() -> dict:
    cfg = dict(DEFAULTS)
    if CFG_FILE.exists():
        cfg.update(yaml.safe_load(open(CFG_FILE, encoding="utf-8")) or {})
    return cfg


# ------------------------------------------------------------------ nvidia-smi
def gpu_state() -> dict:
    """Free/total memory, temperature and the programs using the GPU (empty dict if no nvidia-smi)."""
    try:
        out = subprocess.run(["nvidia-smi", "--query-gpu=name,memory.free,memory.total,memory.used,temperature.gpu,utilization.gpu",
                              "--format=csv,noheader,nounits"], capture_output=True, text=True, timeout=20)
        if out.returncode != 0 or not out.stdout.strip():
            return {}
        name, free, total, used, temp, util = [x.strip() for x in out.stdout.strip().splitlines()[0].split(",")]
        st = {"gpu": name, "free_mb": int(float(free)), "total_mb": int(float(total)), "used_mb": int(float(used)),
              "temp_c": temp, "util_pct": util, "processes": []}
        apps = subprocess.run(["nvidia-smi", "--query-compute-apps=pid,process_name,used_memory",
                               "--format=csv,noheader,nounits"], capture_output=True, text=True, timeout=20)
        for line in apps.stdout.strip().splitlines():
            parts = [x.strip() for x in line.split(",")]
            if len(parts) >= 3:
                st["processes"].append({"pid": parts[0], "name": Path(parts[1]).name, "used_mb": parts[2]})
        return st
    except (FileNotFoundError, subprocess.TimeoutExpired, ValueError):
        return {}


# ------------------------------------------------------------------ lock (released by the OS on exit)
def _try_lock(f) -> bool:
    try:
        if os.name == "nt":
            import msvcrt
            f.seek(0)
            msvcrt.locking(f.fileno(), msvcrt.LK_NBLCK, 1)
        else:
            import fcntl
            fcntl.flock(f.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
        return True
    except OSError:
        return False


def lock_info_path(cfg) -> Path:
    return Path(cfg["lock_file"]).with_suffix(".json")


def lock_holder(cfg):
    """Returns the info of the script holding the lock, or None if the lock is free."""
    lp = Path(cfg["lock_file"])
    if not lp.exists():
        return None
    with open(lp, "a+") as f:
        if _try_lock(f):
            _unlock(f)
            return None
    try:
        return json.loads(lock_info_path(cfg).read_text(encoding="utf-8"))
    except Exception:
        return {"script": "unknown", "pid": "?", "started": "?"}


def _unlock(f):
    try:
        if os.name == "nt":
            import msvcrt
            f.seek(0)
            msvcrt.locking(f.fileno(), msvcrt.LK_UNLCK, 1)
        else:
            import fcntl
            fcntl.flock(f.fileno(), fcntl.LOCK_UN)
    except OSError:
        pass


# ------------------------------------------------------------------ main entry
def gpu_job(script: str, need_key: str = None) -> dict:
    """Call at the start of a GPU script. Stops the script (sys.exit) if the GPU is busy or too full."""
    cfg = load_cfg()
    ignore = os.environ.get("UAV_IGNORE_GPU_CHECK") == "1"
    need = int((cfg.get("need_free_mb") or {}).get(need_key or script, 0))
    started = datetime.now()

    # 1. lock
    lp = Path(cfg["lock_file"])
    lp.parent.mkdir(parents=True, exist_ok=True)
    f = open(lp, "a+")
    if not _try_lock(f):
        f.close()
        h = lock_holder(cfg) or {}
        msg = (f"\n[GPU BUSY] Another GPU job is running: {h.get('script')} (PID {h.get('pid')}, started {h.get('started')}).\n"
               f"  Only ONE GPU job at a time (two at once = ~20x slower, GPU memory full).\n"
               f"  Wait until it finishes, then run this command again.\n"
               f"  Check what runs on the GPU:  nvidia-smi")
        if not ignore:
            sys.exit(msg)
        print(msg + "\n  UAV_IGNORE_GPU_CHECK=1 -> continuing anyway.")
    else:
        _HELD["file"] = f
        lock_info_path(cfg).write_text(json.dumps({"script": script, "pid": os.getpid(),
                                                    "started": started.isoformat(timespec="seconds"),
                                                    "command": " ".join(sys.argv)}, indent=2), encoding="utf-8")

    # 2. free-VRAM gate
    st = gpu_state()
    if st:
        others = ", ".join(f"{p['name']} (PID {p['pid']}, {p['used_mb']} MB)" for p in st["processes"]
                           if str(p["pid"]) != str(os.getpid())) or "none listed"
        print(f"[GPU CHECK] {st['gpu']}: free {st['free_mb']} / {st['total_mb']} MB, {st['temp_c']} C, "
              f"need >= {need} MB | other programs on the GPU: {others}")
        if need and st["free_mb"] < need:
            msg = (f"\n[NOT ENOUGH FREE GPU MEMORY] {st['free_mb']} MB free, this job needs about {need} MB.\n"
                   f"  Close programs that use the GPU (other Python/terminals, Chrome, games, Colab-in-browser is fine),\n"
                   f"  check with nvidia-smi, then run the same command again.")
            if not ignore:
                _release(cfg)
                sys.exit(msg)
            print(msg + "\n  UAV_IGNORE_GPU_CHECK=1 -> continuing anyway.")
    else:
        print("[GPU CHECK] nvidia-smi not available - free memory not checked.")

    job = {"script": script, "pid": os.getpid(), "started": started.isoformat(timespec="seconds"),
           "free_mb_before": st.get("free_mb", ""), "total_mb": st.get("total_mb", ""), "need_mb": need,
           "gpu": st.get("gpu", ""), "temp_c_start": st.get("temp_c", ""), "command": " ".join(sys.argv)}
    atexit.register(_finish, cfg, job)
    return job


def _peak_mb():
    try:
        if "torch" in sys.modules:
            import torch
            if torch.cuda.is_available() and torch.cuda.is_initialized():
                return round(torch.cuda.max_memory_allocated() / 1024**2)
    except Exception:
        pass
    return ""          # 11_train_yolo trains in a sub-process -> measured there by Ultralytics (GPU_mem column)


def _finish(cfg, job):
    end = gpu_state()
    row = dict(job, ended=datetime.now().isoformat(timespec="seconds"), peak_mb_pytorch=_peak_mb(),
               temp_c_end=end.get("temp_c", ""))
    log = Path(cfg["jobs_log"])
    try:
        new = not log.exists()
        with open(log, "a", newline="", encoding="utf-8") as fh:
            w = csv.DictWriter(fh, fieldnames=list(row))
            if new:
                w.writeheader()
            w.writerow(row)
    except OSError:
        pass
    _release(cfg)


def _release(cfg):
    f = _HELD.pop("file", None)
    if f:
        try:
            lock_info_path(cfg).unlink(missing_ok=True)
        except OSError:
            pass
        _unlock(f)
        f.close()


if __name__ == "__main__":
    c = load_cfg()
    h = lock_holder(c)
    print("GPU lock:", "FREE" if h is None else f"HELD by {h.get('script')} (PID {h.get('pid')}, since {h.get('started')})")
    s = gpu_state()
    print("GPU:", json.dumps(s, indent=2) if s else "nvidia-smi not available")
