"""VisDrone frames and annotations for step 5 (paths from .env: VD_DATA_ROOT, VD_OUT_ROOT; Training Guide §6)."""
import os
from pathlib import Path

import config                                       # loads .env into the environment
from common import load_yaml

VD_DATA_ROOT = Path(os.environ.get("VD_DATA_ROOT", r"D:\VisDrone Dataset"))
VD_OUT_ROOT = Path(os.environ.get("VD_OUT_ROOT", r"D:\VisDrone_Depth"))
CFG = load_yaml(config.CONFIGS / "visdrone.yaml")


def index():
    """visdrone_index.csv written by the VisDrone check: split, seq, frames, width, height, frames_path, annotation."""
    import pandas as pd
    f = VD_DATA_ROOT / "visdrone_index.csv"
    if not f.exists():
        raise SystemExit(f"{f} not found - run the VisDrone check notebook first")
    return pd.read_csv(f)


def frames_of(row):
    return sorted(Path(row["frames_path"]).glob("*.jpg"))


def load_rgb(path):
    import cv2
    img = cv2.imread(str(path), cv2.IMREAD_COLOR)
    if img is None:
        raise IOError(f"cannot read {path}")
    return cv2.cvtColor(img, cv2.COLOR_BGR2RGB)


def depth_path(model, split, seq, frame_file):
    return VD_OUT_ROOT / "depth" / model / split / seq / (Path(frame_file).stem + ".npz")


def load_depth(model, split, seq, frame_file):
    import numpy as np
    return np.load(depth_path(model, split, seq, frame_file))["depth"].astype("float32")
