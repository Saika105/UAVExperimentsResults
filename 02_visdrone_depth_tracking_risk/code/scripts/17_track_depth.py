"""
17_track_depth.py  -  Step 7: ByteTrack + GMC + depth on the SAVED detections (DET05_D04), like 13_track.py.
Output format is identical to 13_track.py, so 14_evaluate.py scores it unchanged.

Config (YAML): everything of the locked v2G14 config  +  a 'depth' section:
    depth: {model: da3_mono, root: D:/VisDrone_Depth/depth, lambda: 0.2, tau: 0.05, ema_old: 0.6}
RESUMABLE per sequence (a sequence is finished when its .json exists).
Usage:  python scripts/17_track_depth.py --config configs/depth_runs/<id>.yaml
"""
import argparse
import json
import shutil
import sys
import time
from pathlib import Path

import cv2
import numpy as np
import pandas as pd
import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mot_common import (atomic_write_json, atomic_write_text, find_split_dir, frame_paths, list_sequences,  # noqa: E402
                        mot_lines, read_mot)


def track_sequence(cfg, dets, frames, out_txt, out_json, seq, split):
    from depth_trackers import ByteTrackGMCDepth
    dc = cfg["depth"]
    tracker = ByteTrackGMCDepth(frame_rate=cfg["frame_rate"], depth_lambda=dc["lambda"], depth_tau=dc["tau"],
                                depth_ema_old=dc.get("ema_old", 0.6), depth_mode=dc.get("mode", "all"),
                                depth_norm=dc.get("norm", "raw"), track_depth_from=dc.get("track_from", "box"),
                                depth_levels=dc.get("levels", 3), depth_source=dc.get("source", "map"),
                                **(cfg.get("params") or {}))
    use_depth = float(dc["lambda"]) > 0 or (dc.get("mode") == "cascade" and dc.get("source", "map") == "map")
    droot = Path(dc["root"]) / dc["model"] / split / seq
    by_frame = dict(tuple(dets.groupby("frame"))) if len(dets) else {}
    img_of = {int(f.stem): f for f in frames}
    n_frames = len(frames)
    lines, ids_seen, n_boxes, t_total, missing = [], set(), 0, 0.0, 0
    min_area = float(cfg.get("min_box_area") or 0)
    for frame in range(1, n_frames + 1):
        rows = by_frame.get(frame)
        if rows is None or len(rows) == 0:
            arr = np.empty((0, 6), dtype=np.float32)
        else:
            x, y, w, h = rows.x.values, rows.y.values, rows.w.values, rows.h.values
            arr = np.column_stack([x, y, x + w, y + h, rows.conf.values, rows.cls.values]).astype(np.float32)
        img = cv2.imread(str(img_of[frame]))
        if use_depth:
            p = droot / (img_of[frame].stem + ".npz")
            if p.exists():
                dmap = np.load(p)["depth"].astype(np.float32)
                tracker.set_depth_map(dmap, dmap.shape[1] / img.shape[1], dmap.shape[0] / img.shape[0])
            else:
                tracker.set_depth_map(None, 1, 1)
                missing += 1
        t0 = time.perf_counter()
        out = tracker.update(arr, img)
        t_total += time.perf_counter() - t0
        if out is None or len(out) == 0:
            continue
        out = np.asarray(out)
        xywh = np.column_stack([out[:, 0], out[:, 1], out[:, 2] - out[:, 0], out[:, 3] - out[:, 1]])
        keep = (xywh[:, 2] * xywh[:, 3]) >= min_area
        if not keep.any():
            continue
        ids = out[keep, 4].astype(int) + 1
        lines += mot_lines(frame, ids, xywh[keep], out[keep, 5], out[keep, 6])
        ids_seen.update(ids.tolist())
        n_boxes += int(keep.sum())
    atomic_write_text(out_txt, "\n".join(lines) + ("\n" if lines else ""))
    ms = 1000 * t_total / max(n_frames, 1)
    info = {"split": split, "sequence": seq, "frames": n_frames, "tracks": len(ids_seen), "boxes": n_boxes,
            "trk_ms_per_frame": round(ms, 3), "trk_fps": round(1000 / ms, 2) if ms else None,
            "depth_maps_missing": missing, "depth_changed_decisions": tracker.depth_changed_decisions}
    atomic_write_json(out_json, info)
    return info


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", required=True)
    ap.add_argument("--sequences", nargs="*")
    args = ap.parse_args()
    cfg = yaml.safe_load(open(args.config))
    out_root = Path(cfg["output_root"]) / cfg["tracking_id"]
    out_root.mkdir(parents=True, exist_ok=True)
    shutil.copy(args.config, out_root / "config_used.yaml")
    det_root = Path(cfg["detections"])
    summary = {}
    for split in cfg["splits"]:
        split_dir = find_split_dir(Path(cfg["visdrone_root"]), split)
        seqs = [s for s in list_sequences(split_dir) if not args.sequences or s in args.sequences]
        rows = []
        for n, seq in enumerate(seqs, 1):
            out_txt, out_json = out_root / split / f"{seq}.txt", out_root / split / f"{seq}.json"
            if out_json.exists() and out_txt.exists():
                info = json.loads(out_json.read_text())
            else:
                info = track_sequence(cfg, read_mot(det_root / split / f"{seq}.txt"), frame_paths(split_dir, seq),
                                      out_txt, out_json, seq, split)
                print(f"  {cfg['tracking_id']} [{n}/{len(seqs)}] {seq}: {info['tracks']} tracks, "
                      f"depth changed {info['depth_changed_decisions']} decisions", flush=True)
            rows.append(info)
        df = pd.DataFrame(rows)
        df.to_csv(out_root / f"summary_{split}.csv", index=False)
        frames_total = int(df.frames.sum())
        ms = float((df.trk_ms_per_frame * df.frames).sum() / max(frames_total, 1))
        summary[split] = {"sequences": len(df), "frames": frames_total, "tracks": int(df.tracks.sum()),
                          "trk_ms_per_frame": round(ms, 3), "trk_fps": round(1000 / ms, 2) if ms else None}
    atomic_write_json(out_root / "summary.json", summary)


if __name__ == "__main__":
    main()
