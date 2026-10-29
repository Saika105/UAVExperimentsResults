"""Small shared helpers: YAML, atomic writes, resumable JSONL, lock file, run metadata, logging."""
import datetime as dt
import json
import os
import platform
import socket
import subprocess
import sys
from pathlib import Path


def now():
    return dt.datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def log(msg):
    print(f"[{now()}] {msg}", flush=True)


def load_yaml(path):
    import yaml
    with open(path, encoding="utf-8") as f:
        return yaml.safe_load(f)


def atomic_write_text(path, text):
    # write x.tmp, then rename: a crash never leaves a half-written final file (Training Guide §3)
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_text(text, encoding="utf-8")
    os.replace(tmp, path)


def atomic_write_json(path, obj):
    atomic_write_text(path, json.dumps(obj, indent=1, default=str))


def append_jsonl(path, record):
    # one line per finished item, flushed to disk immediately
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    start = ""
    if path.exists() and path.stat().st_size:
        with open(path, "rb") as f:                      # after a crash the last line may be cut off:
            f.seek(-1, os.SEEK_END)                      # start a new line so the next record is not glued to it
            if f.read(1) != b"\n":
                start = "\n"
    with open(path, "a", encoding="utf-8") as f:
        f.write(start + json.dumps(record, default=str) + "\n")
        f.flush()
        os.fsync(f.fileno())


def read_jsonl(path):
    # tolerates a truncated last line (process killed mid-write)
    path = Path(path)
    out = []
    if not path.exists():
        return out
    for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            out.append(json.loads(line))
        except json.JSONDecodeError:
            pass
    return out


class FileLock:
    """Lock that the operating system releases when the process dies (msvcrt on Windows, flock on Linux).
    The PID of the holder is written to a separate <lock>.pid file, for information only."""

    def __init__(self, path):
        self.path = Path(path)
        self.f = None

    def __enter__(self):
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.f = open(self.path, "a+")
        try:
            if os.name == "nt":
                import msvcrt
                self.f.seek(0)
                msvcrt.locking(self.f.fileno(), msvcrt.LK_NBLCK, 1)
            else:
                import fcntl
                fcntl.flock(self.f.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError:
            self.f.close()
            raise SystemExit(f"another runner holds the lock {self.path} - only one GPU job at a time")
        Path(str(self.path) + ".pid").write_text(f"pid={os.getpid()} started={now()}\n")
        return self

    def __exit__(self, *exc):
        try:
            if os.name == "nt":
                import msvcrt
                self.f.seek(0)
                msvcrt.locking(self.f.fileno(), msvcrt.LK_UNLCK, 1)
        except OSError:
            pass
        self.f.close()


def git_commit(repo):
    try:
        c = subprocess.run(["git", "rev-parse", "HEAD"], cwd=repo, capture_output=True, text=True, timeout=10)
        d = subprocess.run(["git", "status", "--porcelain"], cwd=repo, capture_output=True, text=True, timeout=10)
        return (c.stdout.strip() or "no-git") + (" (dirty)" if d.stdout.strip() else "")
    except Exception:
        return "no-git"


def meta_block(repo, extra=None):
    m = dict(time=now(), host=socket.gethostname(), platform=platform.platform(), python=sys.version.split()[0],
             command=" ".join(sys.argv), git=git_commit(repo))
    for lib in ("torch", "transformers", "diffusers", "numpy", "huggingface_hub"):
        mod = sys.modules.get(lib)
        if mod is not None:
            m[lib] = getattr(mod, "__version__", "?")
    torch = sys.modules.get("torch")
    if torch is not None and torch.cuda.is_available():
        m["gpu"] = torch.cuda.get_device_name(0)
        m["cuda"] = torch.version.cuda
    if extra:
        m.update(extra)
    return m
