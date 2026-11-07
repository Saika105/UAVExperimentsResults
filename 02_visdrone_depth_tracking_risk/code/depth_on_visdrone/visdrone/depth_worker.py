"""Runs ONE depth model on a list of VisDrone frames and saves one depth map per frame (step 5).
Started by visdrone/runner.py, one process per model (frees the GPU completely between models).

Usage:  python -m visdrone.depth_worker --model moge2_aerial --mode full|smoke [--crash-after N]
Writes: VD_OUT_ROOT/depth/<model>/<split>/<seq>/<frame>.npz   depth (float16, longest side save_side), resumable per frame
        VD_OUT_ROOT/records/<mode>/<model>.jsonl                one line per finished frame (time, size, depth statistics)
A frame whose .npz exists and is recorded is skipped, so a stopped run continues where it stopped.
"""
import argparse
import os
import time
import traceback

import numpy as np

import config
from common import append_jsonl, log, read_jsonl
from models.registry import build, load_registry
from visdrone.frames import CFG, VD_OUT_ROOT, depth_path, frames_of, index, load_rgb


def work_list(mode):
    I = index()
    items = []
    for split in CFG["splits"]:
        rows = I[I.split == split].sort_values("seq")
        if mode == "smoke":
            rows = rows.head(CFG["smoke"]["sequences_per_split"])
        for _, r in rows.iterrows():
            fr = frames_of(r)
            if mode == "smoke":
                fr = fr[:CFG["smoke"]["frames"]]
            items += [(split, r["seq"], f) for f in fr]
    return items


def save_npz(path, depth):
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp.npz")
    np.savez_compressed(tmp, depth=depth)
    os.replace(tmp, path)                                   # atomic: never a half-written map


def main(model, mode, crash_after=None):
    import cv2
    import torch
    e = load_registry()[model]
    rec_file = VD_OUT_ROOT / "records" / mode / f"{model}.jsonl"
    done = {(r["split"], r["seq"], r["frame"]) for r in read_jsonl(rec_file) if not r.get("error")}   # failed frames are retried
    items = work_list(mode)
    todo = [it for it in items if (it[0], it[1], it[2].stem) not in done or not depth_path(model, *it[:2], it[2]).exists()]
    log(f"{model} [{mode}]: {len(items)} frames, {len(todo)} to do | kind {e['kind']} | offline {os.environ.get('HF_HUB_OFFLINE') == '1'}")
    if not todo:
        return
    predict, is_video, notes = build(e)
    if is_video:
        raise SystemExit(f"{model} is a video model; step 5 runs image models only")
    side = CFG["save_side"]
    t_start, n = time.time(), 0
    for split, seq, f in todo:
        rec = dict(split=split, seq=seq, frame=f.stem, error="")
        try:
            rgb = load_rgb(f)
            H, W = rgb.shape[:2]
            torch.cuda.synchronize()
            t0 = time.perf_counter()
            d = predict(rgb, str(f), None)                  # VisDrone has no camera intrinsics: photo-only models
            torch.cuda.synchronize()
            rec["ms"] = round(1000 * (time.perf_counter() - t0), 1)
            d = np.asarray(d, np.float32).squeeze()
            if d.ndim != 2:
                raise ValueError(f"output shape {d.shape}, expected 2-D")
            if d.shape != (H, W):
                d = cv2.resize(d, (W, H), interpolation=cv2.INTER_LINEAR)
            s = side / max(H, W)
            small = cv2.resize(d, (round(W * s), round(H * s)), interpolation=cv2.INTER_AREA) if s < 1 else d
            fin = np.isfinite(small)
            v = small[fin & (small > 0)]
            rec.update(H=H, W=W, h=small.shape[0], w=small.shape[1], finite_pct=round(100 * float(fin.mean()), 3),
                       p5=float(np.percentile(v, 5)) if v.size else None, median=float(np.median(v)) if v.size else None,
                       p95=float(np.percentile(v, 95)) if v.size else None)
            save_npz(depth_path(model, split, seq, f), np.nan_to_num(small, nan=0, posinf=0, neginf=0).astype(CFG["save_dtype"]))
        except Exception as ex:
            rec["error"] = ("OUT OF GPU MEMORY: " if isinstance(ex, torch.cuda.OutOfMemoryError) else "") + traceback.format_exc()[-800:]
            if isinstance(ex, torch.cuda.OutOfMemoryError):
                torch.cuda.empty_cache()
        append_jsonl(rec_file, rec)
        n += 1
        if n % 200 == 0 or n == len(todo) or n <= 2:
            rate = (time.time() - t_start) / n
            log(f"  {model}: {n}/{len(todo)} | {rate:.2f} s/frame | ETA {rate * (len(todo) - n) / 60:.0f} min")
        if crash_after and n >= crash_after:
            log(f"  simulated crash after {n} frames (resume test)")
            raise SystemExit(1)
    log(f"{model} [{mode}]: finished")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--model", required=True)
    ap.add_argument("--mode", default="full", choices=["full", "smoke"])
    ap.add_argument("--crash-after", type=int)
    a = ap.parse_args()
    main(a.model, a.mode, a.crash_after)
