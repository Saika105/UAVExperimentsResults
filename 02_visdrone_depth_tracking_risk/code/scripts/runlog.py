"""
runlog.py  -  shared helpers so that EVERY run keeps ALL of its outputs (faculty rule).

Used by all experiment scripts (11_train_yolo.py now; detection, tracking and evaluation
scripts later). It guarantees:

1. A NEW folder for every run. Nothing is ever overwritten. If runs/detector/D01_... already
   exists, the new run becomes runs/detector/D01_..._2026-10-08_14-30-05.
2. console_log.txt in the run folder: a copy of everything printed in the terminal.
3. run_info.json: experiment id, start/end time, duration, command used, config, environment.
4. results/all_runs.csv: ONE master table with one row per run and every metric as a column.
   This is the table you copy numbers from for the paper.
"""
import csv
import json
import platform
import sys
from datetime import datetime
from pathlib import Path

MASTER_TABLE = Path("results/all_runs.csv")


def timestamp() -> str:
    return datetime.now().strftime("%Y-%m-%d_%H-%M-%S")


def unique_run_name(project: Path, name: str) -> str:
    """Returns `name` if runs/<project>/<name> is free, otherwise name + timestamp."""
    if not (project / name).exists():
        return name
    return f"{name}_{timestamp()}"


class Tee:
    """Writes everything printed to both the terminal and a log file."""

    def __init__(self, log_path: Path):
        log_path.parent.mkdir(parents=True, exist_ok=True)
        self.file = open(log_path, "a", encoding="utf-8", errors="replace")
        self.stdout, self.stderr = sys.stdout, sys.stderr
        sys.stdout = self._Stream(self.stdout, self.file)
        sys.stderr = self._Stream(self.stderr, self.file)

    class _Stream:
        def __init__(self, terminal, file):
            self.terminal, self.file = terminal, file

        def write(self, text):
            self.terminal.write(text)
            self.file.write(text)
            self.file.flush()

        def flush(self):
            self.terminal.flush()
            self.file.flush()

        def isatty(self):
            return False

    def close(self):
        sys.stdout, sys.stderr = self.stdout, self.stderr
        self.file.close()


def environment_info() -> dict:
    info = {"python": sys.version.split()[0], "os": f"{platform.system()} {platform.release()}"}
    try:
        import torch
        info.update(torch=torch.__version__, torch_cuda=torch.version.cuda,
                    cuda_available=torch.cuda.is_available())
        if torch.cuda.is_available():
            p = torch.cuda.get_device_properties(0)
            info.update(gpu=p.name, vram_gb=round(p.total_memory / 1024**3, 1))
    except ImportError:
        info["torch"] = None
    for lib in ("ultralytics", "boxmot", "numpy", "opencv-python"):
        try:
            from importlib.metadata import version
            info[lib] = version(lib)
        except Exception:
            pass
    return info


def save_json(obj, path: Path):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, indent=2, default=str), encoding="utf-8")


def append_master_row(row: dict, table: Path = MASTER_TABLE):
    """Adds one row to results/all_runs.csv. New metric names simply become new columns."""
    table.parent.mkdir(parents=True, exist_ok=True)
    rows, fields = [], []
    if table.exists():
        with open(table, newline="", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            fields = list(reader.fieldnames or [])
            rows = list(reader)
    for k in row:
        if k not in fields:
            fields.append(k)
    rows.append({k: row.get(k, "") for k in fields})
    with open(table, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        for r in rows:
            writer.writerow({k: r.get(k, "") for k in fields})
    print(f"  added this run to {table}")
