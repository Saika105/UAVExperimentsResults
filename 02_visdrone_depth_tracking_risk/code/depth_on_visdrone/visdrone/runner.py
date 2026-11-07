"""Step 5 runner: smoke test, kill-and-resume test, full run and progress, for every selected depth model
(Training Guide §10 smoke test, §11 resume test, §2 long runs). Each model runs in its own process / Python env.

Usage (via vd.py):  python vd.py smoke | resume-test | full | status
"""
import json
import os
import shutil
import subprocess
import time

import numpy as np

import config
from common import FileLock, atomic_write_text, log, now, read_jsonl
from models.registry import load_registry
from visdrone.frames import CFG, VD_OUT_ROOT, depth_path, index

LOGS = VD_OUT_ROOT / "logs"


def run_worker(model, mode, extra=()):
    e = load_registry()[model]
    env = {**os.environ, "PYTHONPATH": str(config.REPO), "MPLBACKEND": "Agg", "PYTHONIOENCODING": "utf-8"}
    if CFG["offline"]:
        env.update(HF_HUB_OFFLINE="1", TRANSFORMERS_OFFLINE="1")
    LOGS.mkdir(parents=True, exist_ok=True)
    with open(LOGS / f"{mode}_{model}.log", "a", encoding="utf-8") as f:
        f.write(f"\n===== {now()} {mode} {model}\n")
        f.flush()
        return subprocess.run([config.PYTHONS[e["env"]], "-u", "-m", "visdrone.depth_worker", "--model", model, "--mode", mode,
                               *extra], cwd=config.REPO, env=env, stdout=f, stderr=subprocess.STDOUT).returncode


def latest(records):
    out = {}
    for r in records:
        out[(r["split"], r["seq"], r["frame"])] = r
    return out


def smoke():
    from visdrone.depth_worker import work_list
    sc = CFG["smoke"]
    items = work_list("smoke")
    lines = [f"# Step 5 smoke test - {now()}", "", f"{len(items)} frames per model ({sc['frames']} frames x "
             f"{sc['sequences_per_split']} sequence per split)", "", "| model | status | frames ok | ms (median) | finite % | depth p5 / median / p95 | saved size | problems |",
             "|---|---|---|---|---|---|---|---|"]
    all_ok = True
    with FileLock(VD_OUT_ROOT / ".gpu.lock"):
        for m in CFG["models"]:
            log(f"smoke: {m}")
            rc = run_worker(m, "smoke")
            R = latest(read_jsonl(VD_OUT_ROOT / "records" / "smoke" / f"{m}.jsonl"))
            ok = [r for k, r in R.items() if not r.get("error") and depth_path(m, *k[:2], k[2] + ".jpg").exists()]
            probs = []
            if rc != 0:
                probs.append(f"process exit code {rc} (see logs/smoke_{m}.log)")
            if len(ok) < len(items):
                errs = [r["error"].strip().splitlines()[-1] for r in R.values() if r.get("error")]
                probs.append(f"{len(items) - len(ok)} frames failed" + (f": {errs[0][:120]}" if errs else ""))
            fin = min((r["finite_pct"] for r in ok), default=0)
            ms = float(np.median([r["ms"] for r in ok])) if ok else None
            if ok and fin < sc["min_finite_pct"]:
                probs.append(f"only {fin:.1f}% finite pixels")
            if ms and ms > sc["max_ms_per_frame"]:
                probs.append(f"slow: {ms:.0f} ms per frame")
            if ok and any((r["median"] or 0) <= 0 for r in ok):
                probs.append("depth median <= 0")
            status = "passed" if not probs else "FAILED"
            all_ok &= not probs
            st = (f"{np.median([r['p5'] for r in ok]):.1f} / {np.median([r['median'] for r in ok]):.1f} / "
                  f"{np.median([r['p95'] for r in ok]):.1f}") if ok else "–"
            size = f"{ok[0]['w']}x{ok[0]['h']} (from {ok[0]['W']}x{ok[0]['H']})" if ok else "–"
            lines.append(f"| {m} | {status} | {len(ok)}/{len(items)} | {ms:.0f} | {fin:.1f} | {st} | {size} | {'; '.join(probs)} |"
                         if ok else f"| {m} | {status} | 0/{len(items)} | – | – | – | – | {'; '.join(probs)} |")
    lines += ["", "SMOKE TEST PASSED - ready for the resume test" if all_ok else "SMOKE TEST FAILED - send this table to Claude"]
    atomic_write_text(VD_OUT_ROOT / "smoke_report.md", "\n".join(lines))
    print("\n".join(lines))


def resume_test():
    """Kill-and-resume test on the smoke frames of the fastest model: crash after 3 frames, rerun, check that every
    frame is there exactly once and nothing was recomputed."""
    m = CFG["models"][-1]
    rec = VD_OUT_ROOT / "records" / "smoke" / f"{m}.jsonl"
    backup = rec.with_suffix(".bak")
    if rec.exists():
        shutil.move(rec, backup)
    from visdrone.depth_worker import work_list
    items = work_list("smoke")
    for split, seq, f in items:                               # start from nothing for these frames
        depth_path(m, split, seq, f).unlink(missing_ok=True)
    with FileLock(VD_OUT_ROOT / ".gpu.lock"):
        rc1 = run_worker(m, "smoke", ["--crash-after", "3"])
        n1 = len(read_jsonl(rec))
        rc2 = run_worker(m, "smoke")
    recs = read_jsonl(rec)
    keys = [(r["split"], r["seq"], r["frame"]) for r in recs if not r.get("error")]
    ok = rc1 != 0 and n1 == 3 and rc2 == 0 and len(keys) == len(items) and len(set(keys)) == len(keys) \
        and all(depth_path(m, s, q, f).exists() for s, q, f in items)
    print(f"model {m}: run 1 stopped after {n1} frames (exit {rc1}); run 2 exit {rc2}; "
          f"{len(keys)} records for {len(items)} frames, {len(keys) - len(set(keys))} duplicates")
    print("RESUME TEST PASSED" if ok else "RESUME TEST FAILED - send this output to Claude")
    if backup.exists():
        backup.unlink()


def status():
    I = index()
    I = I[I.split.isin(CFG["splits"])]
    total = int(I.frames.sum())
    print(f"{'model':16s} {'frames done':>14s} {'failed':>7s} {'s/frame':>8s} {'left':>8s}")
    left_all = 0
    for m in CFG["models"]:
        R = latest(read_jsonl(VD_OUT_ROOT / "records" / "full" / f"{m}.jsonl"))
        ok = [r for r in R.values() if not r.get("error")]
        bad = len(R) - len(ok)
        ms = [r["ms"] for r in ok[-300:] if r.get("ms")]
        rate = (np.median(ms) / 1000 + 0.15) if ms else None              # + ~0.15 s reading, resizing, saving
        left = (total - len(ok)) * rate if rate else None
        left_all += left or 0
        print(f"{m:16s} {len(ok):>7d}/{total:<6d} {bad:>7d} {('%.2f' % rate) if rate else '-':>8s} "
              f"{('%.1f h' % (left / 3600)) if left else '-':>8s}")
    print(f"\nestimated time left: {left_all / 3600:.1f} h (models that have not started yet are not counted)")


def full():
    with FileLock(VD_OUT_ROOT / ".gpu.lock"):
        t0 = time.time()
        for m in CFG["models"]:
            for attempt in range(2):
                log(f"full: {m} (attempt {attempt + 1})")
                rc = run_worker(m, "full")
                log(f"full: {m} exit {rc}")
                if rc == 0:
                    break
        log(f"all models done in {(time.time() - t0) / 3600:.1f} h")
    status()
