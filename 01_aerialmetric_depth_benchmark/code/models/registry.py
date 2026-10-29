"""Model registry: reads configs/models.yaml and builds a predictor for one entry."""
import time
from pathlib import Path

import numpy as np

import config
from common import load_yaml

REQUIRED = ("name", "label", "kind", "source", "key", "env")
KINDS = ("metric", "relative_depth", "relative_disparity", "relative_log1p")


def load_registry():
    entries = load_yaml(config.CONFIGS / "models.yaml")["models"]
    reg = {}
    for e in entries:
        miss = [k for k in REQUIRED if k not in e]
        if miss:
            raise ValueError(f"models.yaml: entry {e.get('name')} is missing {miss}")
        if e["kind"] not in KINDS:
            raise ValueError(f"models.yaml: {e['name']} has unknown kind {e['kind']}")
        if e["env"] not in config.PYTHONS:
            raise ValueError(f"models.yaml: {e['name']} has unknown env {e['env']}")
        if e["name"] in reg:
            raise ValueError(f"models.yaml: duplicate name {e['name']}")
        reg[e["name"]] = e
    return reg


def _selftest():
    # no GPU, no download: returns the ground truth + 5% noise, slowly, to test resume and scoring
    rng = np.random.default_rng(0)

    def predict(rgb, path, K):
        time.sleep(0.2)
        g = np.load(Path(path).parent / "depth.npy").astype(np.float32).squeeze()
        g = np.where(np.isfinite(g) & (g > 0) & (g < 1e5), g, 50.0)
        return g * (1 + 0.05 * rng.standard_normal(g.shape)).astype(np.float32)
    return predict


def build(entry):
    """-> (predict, is_video, run_notes). predict(rgb, path, K) -> HxW raw output."""
    if entry["source"] == "selftest":
        return _selftest(), False, {}
    if entry["source"] == "fyp":
        from models.fyp import fyp_module
        mod = fyp_module()
        if entry["key"] not in mod.MODELS:
            raise KeyError(f"{entry['key']} is not in the FYP runner's MODELS")
        _, loader = mod.MODELS[entry["key"]]
        return loader(), entry["key"] in mod.VIDEO, mod.RUN_NOTES
    if entry["source"] == "new":
        from models import new_loaders
        fn = getattr(new_loaders, entry["key"])
        args = {"repos": entry["repos"]} if entry["key"] == "moge2_aerial" else {}
        return fn(**args), bool(entry.get("video")), new_loaders.RUN_NOTES
    raise ValueError(f"unknown source {entry['source']}")
