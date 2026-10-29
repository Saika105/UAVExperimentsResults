"""Single entry point for every stage (Training Guide §21 - plays the Makefile's role, since Windows has no make).

  python run.py check          paths, Python envs, GPU, disk space, registry - run this first
  python run.py verify         check downloads against the official SHA-256 checksums
  python run.py unpack         unpack the verified archives
  python run.py index          sample index + data check report
  python run.py resume-test    kill-and-resume test of the pipeline (no GPU, no downloads)
  python run.py smoke [...]    smoke test of every depth model  (--only / --redo / --status / --list)
  python run.py scale-check    is a far-off metric scale the model or our loader? (Depth Pro, Metric3D v2, DA3 Metric)
  python run.py pin            record the smoke-tested model versions (configs/pinned_revisions.yaml)
  python run.py full [...]     full benchmark of every model  (--only / --redo / --status / --online)
  python run.py report         result tables of the full benchmark
  python run.py analysis       figures + LaTeX tables from the saved full results (no model is run)
Every stage is resumable and safe to re-run.
"""
import argparse
import json
import os
import shutil
import subprocess
import sys

import config
from common import load_yaml, log


def check():
    print("== paths (from .env)")
    for name, p in config.PATHS.items():
        print(f"  {name:14s} {'ok     ' if p.exists() else 'MISSING'} {p}")
    print("== python environments")
    for env, py in config.PYTHONS.items():
        ok = os.path.exists(py)
        ver = subprocess.run([py, "--version"], capture_output=True, text=True).stdout.strip() if ok else ""
        print(f"  {env:8s} {'ok     ' if ok else 'MISSING'} {py} {ver}")
    print("== GPU")
    try:
        import torch
        if torch.cuda.is_available():
            free, total = torch.cuda.mem_get_info()
            print(f"  {torch.cuda.get_device_name(0)} | {free / 1e9:.1f} / {total / 1e9:.1f} GB free | torch {torch.__version__} "
                  f"| CUDA {torch.version.cuda} | bf16 {torch.cuda.is_bf16_supported()}")
        else:
            print("  CUDA NOT available in this Python")
    except ImportError:
        print("  torch not installed in this Python")
    try:
        q = subprocess.run(["nvidia-smi", "--query-compute-apps=pid,process_name,used_memory", "--format=csv,noheader"],
                           capture_output=True, text=True, timeout=20).stdout.strip()
        print("  programs on the GPU:", q.replace("\n", " | ") if q else "none")
    except Exception:
        print("  nvidia-smi not available")
    print("== disk")
    for p in (config.DATA_ROOT, config.SCRATCH_ROOT):
        root = p if p.exists() else p.anchor
        print(f"  {p}: {shutil.disk_usage(root).free / 1e9:.0f} GB free")
    print("== configs")
    from models.registry import load_registry
    reg = load_registry()
    print(f"  models.yaml: {len([e for e in reg.values() if not e.get('test_only')])} smoke-test runs, valid")
    load_yaml(config.CONFIGS / "smoke.yaml")
    load_yaml(config.CONFIGS / "data.yaml")
    print("  smoke.yaml, data.yaml: valid")


def resume_test():
    from scripts.runner import SMOKE_DIR, pin_items
    pin_items()
    out = SMOKE_DIR / "_selftest"
    shutil.rmtree(out, ignore_errors=True)
    env = {**os.environ, "PYTHONPATH": str(config.REPO)}
    cmd = [sys.executable, "-u", "-m", "eval.smoke", "--model", "_selftest"]
    log("run 1: will be killed after 7 images (leaves a half-written line)")
    r1 = subprocess.run(cmd + ["--crash-after", "7"], cwd=config.REPO, env=env)
    log(f"run 1 exit code {r1.returncode} (1 expected)")
    log("run 2: must resume at image 8")
    subprocess.run(cmd, cwd=config.REPO, env=env, check=True)
    res = json.loads((out / "result.json").read_text())
    n = len(json.loads((SMOKE_DIR / "smoke_items.json").read_text())["items"])
    items = [r["item"] for r in res["records"]]
    ok = r1.returncode == 1 and len(items) == n and len(set(items)) == n and res["status"] == "passed"
    print(f"\nrecords {len(items)} / expected {n} | duplicates {len(items) - len(set(items))} | status {res['status']}")
    print("RESUME TEST PASSED" if ok else "RESUME TEST FAILED")
    shutil.rmtree(out, ignore_errors=True)
    return ok


def scale_check():
    from eval.scale_check import MODELS, OUT_DIR
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    for name, env in MODELS.items():
        py = config.PYTHONS[env]
        log(f"scale check: {name} (Python env '{env}')")
        subprocess.run([py, "-u", "-m", "eval.scale_check", "--model", name], cwd=config.REPO,
                       env={**os.environ, "PYTHONPATH": str(config.REPO), "PYTHONIOENCODING": "utf-8",
                            "MPLBACKEND": "Agg"})   # Jupyter's plotting backend is unknown outside the notebook
    print("\n==== SUMMARY: median GT / prediction (1.00 = perfect scale) ====")
    for name in MODELS:
        f = OUT_DIR / f"{name}.json"
        if not f.exists():
            print(f"{name:12s} NOT DONE - see the output above")
            continue
        r = json.loads(f.read_text())
        print(f"{name:12s} " + " | ".join(f"{k}: {v}" for k, v in r["summary_median_gt_over_pred"].items()))
        print(f"{'':12s} true FOV of the images: {[x['true_fov_x_deg'] for x in r['rows']]} deg")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("stage", choices=["check", "verify", "unpack", "index", "resume-test", "smoke", "scale-check",
                                       "pin", "full", "report", "analysis"])
    ap.add_argument("--only", help="smoke / full: comma-separated model names")
    ap.add_argument("--redo", help="smoke / full: delete these models' results first")
    ap.add_argument("--status", action="store_true", help="smoke / full: show progress only")
    ap.add_argument("--list", action="store_true", help="smoke: list the registry")
    ap.add_argument("--online", action="store_true", help="full: allow model downloads (normally only cached versions)")
    a = ap.parse_args()
    if a.stage == "check":
        check()
    elif a.stage == "verify":
        from data.verify import main as m
        m()
    elif a.stage == "unpack":
        from data.unpack import main as m
        m()
    elif a.stage == "index":
        from data.index import main as m
        m()
    elif a.stage == "resume-test":
        resume_test()
    elif a.stage == "scale-check":
        scale_check()
    elif a.stage == "analysis":
        from analysis.figures import main as m
        m()
    elif a.stage in ("pin", "full", "report"):
        from scripts import full_runner as fr
        if a.stage == "pin":
            fr.pin()
        elif a.stage == "report":
            fr.report()
        elif a.status:
            fr.status()
        else:
            fr.run(only=a.only, redo=a.redo, online=a.online)
    else:
        from scripts.runner import main as m
        m(only=a.only, redo=a.redo, show_status=a.status, show_list=a.list)


if __name__ == "__main__":
    main()
