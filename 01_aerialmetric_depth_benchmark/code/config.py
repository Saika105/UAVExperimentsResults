"""Every path of the project, resolved from .env (Training Guide §6).

Usage:  python config.py      -> prints every path and whether it exists
Precedence: a variable already set in the environment > .env > the defaults below.
"""
import os
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent


def _load_env(path):
    # python-dotenv if installed; otherwise a tiny parser (the DA3 environment may not have dotenv)
    if not path.exists():
        return
    try:
        from dotenv import load_dotenv
        load_dotenv(path, override=False)
        return
    except ImportError:
        pass
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, val = line.split("=", 1)
        val = val.split(" #")[0].strip().strip('"').strip("'")
        os.environ.setdefault(key.strip(), val)


_load_env(REPO / ".env")


def _p(key, default):
    return Path(os.environ.get(key, str(default)))


DOWNLOAD_ROOT = _p("AM_DOWNLOAD_ROOT", r"D:\AerialMetric_Dataset")
DATA_ROOT = _p("AM_DATA_ROOT", r"D:\AerialMetric_Data")
RESULTS_ROOT = _p("AM_RESULTS_ROOT", REPO / "results")
SCRATCH_ROOT = _p("AM_SCRATCH_ROOT", REPO / "scratch")
LOG_ROOT = _p("AM_LOG_ROOT", REPO / "logs")
FYP_RUNNER = _p("AM_FYP_RUNNER", r"D:\Depth_Algo_Comparison\100VD Depth Algo Comparison\run_depth.py")
CONFIGS = REPO / "configs"
PYTHONS = {
    "default": os.environ.get("AM_PY_DEFAULT", sys.executable),
    "da3": os.environ.get("AM_PY_DA3", r"D:\envs\da3\Scripts\python.exe"),
}
# model caches stay on C: (user decision 2026-10-24; D: holds data + results); must be set before torch is imported
for _k, _v in (("HF_HOME", r"C:\Users\User\.cache\huggingface"), ("TORCH_HOME", r"C:\Users\User\.cache\torch"),
               ("PYTORCH_CUDA_ALLOC_CONF", "expandable_segments:True")):
    os.environ.setdefault(_k, _v)

PATHS = {
    "DOWNLOAD_ROOT": DOWNLOAD_ROOT, "DATA_ROOT": DATA_ROOT, "RESULTS_ROOT": RESULTS_ROOT,
    "SCRATCH_ROOT": SCRATCH_ROOT, "LOG_ROOT": LOG_ROOT, "FYP_RUNNER": FYP_RUNNER,
    "HF_HOME": Path(os.environ["HF_HOME"]), "TORCH_HOME": Path(os.environ["TORCH_HOME"]),
    "PY_DEFAULT": Path(PYTHONS["default"]), "PY_DA3": Path(PYTHONS["da3"]),
}

if __name__ == "__main__":
    print(f".env: {REPO / '.env'} ({'found' if (REPO / '.env').exists() else 'MISSING - copy .env.example to .env'})")
    for name, path in PATHS.items():
        print(f"{name:14s} {'ok     ' if path.exists() else 'MISSING'} {path}")
