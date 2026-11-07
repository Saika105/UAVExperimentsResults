"""
13_track.py
Reads the SAVED detections (script 12) and runs a tracker on them, frame by frame.
The tracker gives every object an ID and tries to keep the same ID over time.
YOLO is NOT run again, so every tracker gets exactly the same boxes.

Trackers available (BoxMOT library):
    bytetrack   Step 1   boxes only
    ocsort      Step 2   boxes only
    strongsort  Step 3   boxes + appearance (ReID) + camera-motion compensation (ECC)
    botsort     Step 4   boxes + appearance (ReID) + camera-motion compensation
StrongSORT / BoT-SORT read every video frame (to cut out each box for the ReID model and to
measure the camera motion), so they are slower. The ReID model (settings under 'reid:' in the
config) is downloaded automatically the first time into models/.
The tracker FPS of these two INCLUDES the ReID model and the camera-motion step
(reading the image from disk is timed separately as read_ms_per_frame).

RESUMABLE: one sequence at a time; a sequence is finished only when its .json exists.
Re-run the same command after a crash and it skips finished sequences (--overwrite redoes all).

Saves to runs/tracking/<tracking_id>/ :
    <split>/<sequence>.txt    one line per tracked box: frame,id,x,y,w,h,confidence,class,-1,-1
    <split>/<sequence>.json   frames, tracks, boxes, tracker speed (ms per frame, FPS)
    summary_<split>.csv / summary.json
    videos/<sequence>.mp4     optional videos with boxes + IDs (save_videos in the config)
    config_used.yaml, run_info.json, console_log.txt
plus one row per split in results/all_runs.csv. Scores (HOTA, IDF1 ...) come from 14_evaluate.py.

Usage:
    python scripts/13_track.py --config configs/trackers/bytetrack.yaml
    python scripts/13_track.py --config configs/trackers/bytetrack.yaml --splits val test-dev
    python scripts/13_track.py --config configs/trackers/strongsort.yaml
    python scripts/13_track.py --config configs/trackers/botsort.yaml
"""
import argparse
import json
import shutil
import sys
import time
from datetime import datetime
from pathlib import Path

import cv2
import numpy as np
import pandas as pd
import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mot_common import (atomic_write_json, atomic_write_text, color_for, find_split_dir,  # noqa: E402
                        frame_paths, list_sequences, mot_lines, read_mot)
from runlog import Tee, append_master_row, environment_info, save_json  # noqa: E402


NEEDS_FRAME = {"strongsort", "botsort", "bytetrack_gmc"}   # trackers that need the image itself
NEEDS_REID = {"strongsort", "botsort"}                     # trackers that use the ReID (appearance) model


def reid_args(cfg: dict) -> dict:
    """ReID (appearance model) settings for StrongSORT / BoT-SORT."""
    r = cfg.get("reid") or {}
    dev = r.get("device", 0)
    return {"reid_weights": Path(r.get("weights", "models/osnet_x0_25_msmt17.pt")),
            "device": "cpu" if str(dev) == "cpu" else str(dev),
            "half": bool(r.get("half", True)) and str(dev) != "cpu"}


def make_tracker(cfg: dict):
    """Creates a fresh tracker (one per sequence, so IDs and memory start clean)."""
    import logging
    logging.getLogger("boxmot").setLevel(logging.WARNING)
    name, params, frame_rate = cfg["tracker"], dict(cfg.get("params") or {}), cfg["frame_rate"]
    if name == "bytetrack":
        from boxmot import ByteTrack
        return ByteTrack(frame_rate=frame_rate, **params)
    if name == "ocsort":
        from boxmot import OcSort
        return OcSort(**params)
    if name == "bytetrack_gmc":                       # our ByteTrack + camera-motion compensation (Step 15)
        from custom_trackers import ByteTrackGMC
        return ByteTrackGMC(frame_rate=frame_rate, **params)
    if name in NEEDS_FRAME:
        weights = reid_args(cfg)["reid_weights"]
        if not weights.exists():
            print(f"    downloading the ReID model to {weights} (only the first time) ...", flush=True)
        try:
            if name == "strongsort":
                from boxmot import StrongSort
                return StrongSort(**reid_args(cfg), **params)
            from boxmot import BotSort
            return BotSort(frame_rate=frame_rate, **reid_args(cfg), **params)
        except Exception as e:
            if "drive.google" in str(e) or "gdown" in str(e).lower() or "Connection" in str(e):
                raise SystemExit(
                    f"\n[REID DOWNLOAD FAILED] Could not download {weights.name}.\n"
                    f"  1. Open https://drive.google.com/uc?id=1sSwXSUlj4_tHZequ_iZ8w_Jh0VaRQMqF in Chrome\n"
                    f"     (if Google says 'too many downloads': Make a copy -> download your copy)\n"
                    f"  2. Save the file as {weights.resolve()}\n"
                    f"  3. Run the same command again.\n  (error: {e})")
            raise
    raise SystemExit(f"Unknown tracker '{name}'. Available: bytetrack, bytetrack_gmc, ocsort, strongsort, botsort.")


def track_sequence(cfg, dets: pd.DataFrame, n_frames: int, out_txt: Path, out_json: Path, seq: str, split: str,
                   frames: list | None = None):
    tracker = make_tracker(cfg)
    pre = cfg.get("prefilter_conf")                   # drop boxes the tracker would ignore anyway (saves ReID time)
    if pre is not None and len(dets):
        dets = dets[dets.conf >= float(pre)]
    by_frame = dict(tuple(dets.groupby("frame"))) if len(dets) else {}
    need_img = cfg["tracker"] in NEEDS_FRAME
    img_of = {int(f.stem): f for f in (frames or [])}
    if need_img and len(img_of) < n_frames:
        raise SystemExit(f"[STOP] {seq}: found {len(img_of)} images but {n_frames} frames - check the dataset folder.")
    lines, ids_seen, n_boxes, t_total, t_read = [], set(), 0, 0.0, 0.0
    min_area = float(cfg.get("min_box_area") or 0)

    for frame in range(1, n_frames + 1):
        rows = by_frame.get(frame)
        if rows is None or len(rows) == 0:
            arr = np.empty((0, 6), dtype=np.float32)
        else:
            x, y, w, h = rows.x.values, rows.y.values, rows.w.values, rows.h.values
            arr = np.column_stack([x, y, x + w, y + h, rows.conf.values, rows.cls.values]).astype(np.float32)
        img = None
        if need_img:
            tr = time.perf_counter()
            img = cv2.imread(str(img_of[frame]))
            t_read += time.perf_counter() - tr
        t0 = time.perf_counter()
        out = tracker.update(arr, img) if need_img else tracker.update(arr)   # rows: x1,y1,x2,y2,id,conf,cls,det_index
        t_total += time.perf_counter() - t0
        if need_img and frame % 200 == 0:
            print(f"    {seq}: {frame}/{n_frames} frames", flush=True)
        if out is None or len(out) == 0:
            continue
        out = np.asarray(out)
        xywh = np.column_stack([out[:, 0], out[:, 1], out[:, 2] - out[:, 0], out[:, 3] - out[:, 1]])
        keep = (xywh[:, 2] * xywh[:, 3]) >= min_area
        if not keep.any():
            continue
        ids = out[keep, 4].astype(int) + 1             # IDs start at 1 (MOT convention)
        lines += mot_lines(frame, ids, xywh[keep], out[keep, 5], out[keep, 6])
        ids_seen.update(ids.tolist())
        n_boxes += int(keep.sum())

    atomic_write_text(out_txt, "\n".join(lines) + ("\n" if lines else ""))
    ms = 1000 * t_total / max(n_frames, 1)
    info = {"split": split, "sequence": seq, "frames": n_frames, "tracks": len(ids_seen), "boxes": n_boxes,
            "trk_ms_per_frame": round(ms, 3), "trk_fps": round(1000 / ms, 2) if ms else None,
            "read_ms_per_frame": round(1000 * t_read / max(n_frames, 1), 3)}
    atomic_write_json(out_json, info)                  # written LAST = finished
    return info


def draw_video(frames, trk_txt: Path, out_mp4: Path, max_frames: int):
    df = read_mot(trk_txt)
    by_frame = dict(tuple(df.groupby("frame"))) if len(df) else {}
    if max_frames:
        frames = frames[:max_frames]
    h, w = cv2.imread(str(frames[0])).shape[:2]
    scale = min(1.0, 1280 / w)
    size = (int(w * scale), int(h * scale))
    out_mp4.parent.mkdir(parents=True, exist_ok=True)
    tmp = out_mp4.with_name(out_mp4.stem + "_tmp.mp4")
    wr = cv2.VideoWriter(str(tmp), cv2.VideoWriter_fourcc(*"mp4v"), 25, size)
    for fp in frames:
        img = cv2.imread(str(fp))
        rows = by_frame.get(int(fp.stem))
        if rows is not None:
            for r in rows.itertuples():
                c = color_for(int(r.id))
                cv2.rectangle(img, (int(r.x), int(r.y)), (int(r.x + r.w), int(r.y + r.h)), c, 2)
                cv2.putText(img, str(int(r.id)), (int(r.x), max(int(r.y) - 3, 10)),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.5, c, 2, cv2.LINE_AA)
        cv2.putText(img, f"{fp.parent.name} frame {int(fp.stem)}", (10, 30),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 255, 255), 2, cv2.LINE_AA)
        wr.write(cv2.resize(img, size))
    wr.release()
    tmp.replace(out_mp4)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", default="configs/trackers/bytetrack.yaml")
    ap.add_argument("--splits", nargs="*", help="override the splits in the config")
    ap.add_argument("--sequences", nargs="*", help="only these sequences")
    ap.add_argument("--overwrite", action="store_true")
    args = ap.parse_args()

    cfg = yaml.safe_load(open(args.config))
    splits = args.splits or cfg["splits"]
    det_root = Path(cfg["detections"])
    out_root = Path(cfg["output_root"]) / cfg["tracking_id"]
    out_root.mkdir(parents=True, exist_ok=True)
    started = datetime.now()
    tee = Tee(out_root / "console_log.txt")
    print(f"\n=== {started:%Y-%m-%d %H:%M:%S} | {' '.join(sys.argv)}")

    cfg_copy = out_root / "config_used.yaml"
    if cfg_copy.exists() and not args.overwrite:
        old = yaml.safe_load(open(cfg_copy))
        keys = ["tracker", "detections", "params", "frame_rate", "min_box_area", "reid", "prefilter_conf"]
        if any(old.get(k) != cfg.get(k) for k in keys):
            tee.close()
            sys.exit(f"[STOP] {out_root} was made with different settings. "
                     f"Give this run a new tracking_id (or use --overwrite).")
    shutil.copy(args.config, cfg_copy)
    from gpu_guard import gpu_job              # ONE GPU job at a time + free-memory check (configs/gpu.yaml)
    gpu_job("13_track", "13_track_reid" if cfg["tracker"] in NEEDS_REID else "13_track_boxes_only")
    env = environment_info()
    print(f"Tracker: {cfg['tracker']} | params: {cfg.get('params')} | detections: {det_root}")

    summary = {}
    for split in splits:
        split_dir = find_split_dir(Path(cfg["visdrone_root"]), split)
        seqs = list_sequences(split_dir)
        if args.sequences:
            seqs = [s for s in seqs if s in args.sequences]
        print(f"\n##### {split}: {len(seqs)} sequences")
        rows, new_work = [], False
        for n, seq in enumerate(seqs, 1):
            det_txt, det_json = det_root / split / f"{seq}.txt", det_root / split / f"{seq}.json"
            if not det_json.exists():
                tee.close()
                sys.exit(f"[STOP] Detections for {split}/{seq} are missing. Run scripts/12_detect_and_save.py first.")
            out_txt, out_json = out_root / split / f"{seq}.txt", out_root / split / f"{seq}.json"
            if out_json.exists() and out_txt.exists() and not args.overwrite:
                info = json.loads(out_json.read_text())
                print(f"  [{n}/{len(seqs)}] {seq}: already done ({info['tracks']} tracks) - skipped")
            else:
                n_frames = json.loads(det_json.read_text())["frames"]
                new_work = True
                if cfg["tracker"] in NEEDS_FRAME:
                    what = "images + ReID" if cfg["tracker"] in NEEDS_REID else "images for camera-motion compensation"
                    print(f"  [{n}/{len(seqs)}] {seq}: {n_frames} frames (with {what}, slower) ...", flush=True)
                try:
                    info = track_sequence(cfg, read_mot(det_txt), n_frames, out_txt, out_json, seq, split,
                                          frame_paths(split_dir, seq) if cfg["tracker"] in NEEDS_FRAME else None)
                except Exception as e:
                    if "out of memory" in str(e).lower():
                        tee.close()
                        sys.exit("\n[GPU OUT OF MEMORY] Close other programs using the GPU (check nvidia-smi) and run "
                                 "the same command again. Finished sequences are kept and skipped.")
                    raise
                print(f"  [{n}/{len(seqs)}] {seq}: {info['tracks']} tracks, {info['boxes']} boxes, "
                      f"{info['trk_fps']} FPS")
            rows.append(info)
            if seq in (cfg.get("save_videos") or []):
                mp4 = out_root / "videos" / f"{seq}.mp4"
                if not mp4.exists() or args.overwrite:
                    print(f"    making video {mp4} ...")
                    draw_video(frame_paths(split_dir, seq), out_txt, mp4, cfg.get("video_max_frames", 0))

        df = pd.DataFrame(rows)
        df.to_csv(out_root / f"summary_{split}.csv", index=False)
        frames_total = int(df.frames.sum())
        ms = float((df.trk_ms_per_frame * df.frames).sum() / max(frames_total, 1))
        summary[split] = {"sequences": len(df), "frames": frames_total, "tracks": int(df.tracks.sum()),
                          "trk_ms_per_frame": round(ms, 3), "trk_fps": round(1000 / ms, 2) if ms else None}
        print(f"\n  {split}: {summary[split]}")
        if new_work and not args.sequences:   # only add a row when something new was computed
            append_master_row({"run_type": "tracking", "experiment_id": cfg["tracking_id"],
                               "run_name": cfg["tracking_id"], "date": datetime.now().strftime("%Y-%m-%d %H:%M"),
                               "split": split, "tracker": cfg["tracker"], "detections": str(det_root),
                               "tracker_params": json.dumps(cfg.get("params")), "sequences": len(df),
                               "frames": frames_total, "tracks": int(df.tracks.sum()),
                               "trk_ms_per_frame": round(ms, 3), "trk_fps": summary[split]["trk_fps"],
                               "run_dir": str(out_root.resolve())})

    save_json(summary, out_root / "summary.json")
    save_json({"tracking_id": cfg["tracking_id"], "command": " ".join(sys.argv), "config": cfg,
               "environment": env, "started": started.isoformat(timespec="seconds"),
               "finished": datetime.now().isoformat(timespec="seconds"), "summary": summary},
              out_root / "run_info.json")
    print(f"\nAll outputs: {out_root.resolve()}")
    print(f"Next: python scripts/14_evaluate.py --tracking {out_root.as_posix()}")
    tee.close()


if __name__ == "__main__":
    main()
