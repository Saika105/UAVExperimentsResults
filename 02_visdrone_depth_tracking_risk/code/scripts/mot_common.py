"""
mot_common.py  -  shared helpers for the tracking pipeline (scripts 12, 13, 14 and later).

Contains:
    * finding VisDrone-MOT splits, sequences and frames
    * reading VisDrone annotation files
    * reading the sequence lists made by 03_make_subset.py (all / traffic)
    * safe ("atomic") file writing, so a crash never leaves a half-written file
      that looks finished  ->  this is what makes every script resumable
"""
import json
import os
from pathlib import Path

import numpy as np
import pandas as pd

VIS_COLS = ["frame", "id", "x", "y", "w", "h", "score", "cat", "trunc", "occ"]
# saved detection / tracking files use the MOTChallenge text format:
MOT_COLS = ["frame", "id", "x", "y", "w", "h", "conf", "cls", "a", "b"]


# ---------------------------------------------------------------- dataset
def find_split_dir(root: Path, split: str) -> Path:
    """data/VisDrone-MOT/.../VisDrone2019-MOT-<split>  (split = train | val | test-dev)."""
    for seq_dir in Path(root).rglob("sequences"):
        name = seq_dir.parent.name.lower()
        if split == "test-dev" and "test-dev" in name:
            return seq_dir.parent
        if split != "test-dev" and split in name and "test" not in name:
            return seq_dir.parent
    raise SystemExit(f"Could not find the '{split}' split under {root}.")


def list_sequences(split_dir: Path) -> list[str]:
    return sorted(p.name for p in (split_dir / "sequences").iterdir() if p.is_dir())


def frame_paths(split_dir: Path, seq: str) -> list[Path]:
    return sorted((split_dir / "sequences" / seq).glob("*.jpg"))


def read_visdrone_annotations(split_dir: Path, seq: str) -> pd.DataFrame:
    return pd.read_csv(split_dir / "annotations" / f"{seq}.txt", header=None, names=VIS_COLS)


def load_sequence_list(split: str, which: str, all_seqs: list[str]) -> list[str]:
    """which = 'all' -> every sequence; 'traffic' -> data/splits/<split>_traffic.txt (03_make_subset.py)."""
    if which == "all":
        return list(all_seqs)
    f = Path("data/splits") / f"{split}_{which}.txt"
    if not f.exists():
        raise SystemExit(f"{f} not found. Run scripts/03_make_subset.py first.")
    wanted = {s for s in f.read_text().split() if s}
    return [s for s in all_seqs if s in wanted]


# ---------------------------------------------------------------- MOT text files
def read_mot(path: Path) -> pd.DataFrame:
    if not path.exists() or path.stat().st_size == 0:
        return pd.DataFrame(columns=MOT_COLS)
    return pd.read_csv(path, header=None, names=MOT_COLS)


def mot_lines(frame: int, ids, xywh, conf, cls) -> list[str]:
    out = []
    for i, (x, y, w, h), c, k in zip(ids, xywh, conf, cls):
        out.append(f"{frame},{int(i)},{x:.2f},{y:.2f},{w:.2f},{h:.2f},{c:.4f},{int(k)},-1,-1")
    return out


# ---------------------------------------------------------------- safe writing (resumable)
def atomic_write_text(path: Path, text: str):
    """Write to <name>.tmp first, then rename. A crash leaves only a .tmp file, never a broken real file."""
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_text(text, encoding="utf-8")
    os.replace(tmp, path)


def atomic_write_json(path: Path, obj):
    atomic_write_text(path, json.dumps(obj, indent=2, default=_json_default))


def _json_default(o):
    if isinstance(o, (np.integer,)):
        return int(o)
    if isinstance(o, (np.floating,)):
        return float(o)
    return str(o)


# ---------------------------------------------------------------- geometry
def ioa(boxes: np.ndarray, regions: np.ndarray) -> np.ndarray:
    """Intersection over AREA OF BOXES. boxes (N,4) and regions (M,4) as x,y,w,h. Returns (N,M)."""
    if len(boxes) == 0 or len(regions) == 0:
        return np.zeros((len(boxes), len(regions)))
    bx1, by1 = boxes[:, 0:1], boxes[:, 1:2]
    bx2, by2 = bx1 + boxes[:, 2:3], by1 + boxes[:, 3:4]
    rx1, ry1 = regions[:, 0], regions[:, 1]
    rx2, ry2 = rx1 + regions[:, 2], ry1 + regions[:, 3]
    iw = np.clip(np.minimum(bx2, rx2) - np.maximum(bx1, rx1), 0, None)
    ih = np.clip(np.minimum(by2, ry2) - np.maximum(by1, ry1), 0, None)
    area = np.clip(boxes[:, 2:3] * boxes[:, 3:4], 1e-9, None)
    return (iw * ih) / area


def color_for(track_id: int):
    return (int(track_id * 47) % 255, int(track_id * 97) % 255, int(track_id * 151) % 255)
