"""
14_evaluate.py
Scores a tracking run (script 13) against the VisDrone-MOT ground truth with TrackEval
(the official HOTA code), using the class-agnostic protocol in configs/evaluation.yaml:
    * a predicted track matches a ground-truth track if IoU >= 0.5, regardless of class
    * VisDrone categories that count: pedestrian, car, van, truck, bus
    * other objects (people, bicycle, tricycle, motor, ...) and boxes VisDrone marks as ignored
      are "distractors": a tracker box on them is neither rewarded nor punished
    * boxes covered > 50% by an ignored region are removed (official VisDrone toolkit rule)

Reports, per sequence and overall, for BOTH sequence lists ('all' and 'traffic'):
    HOTA, DetA, AssA, DetRe, DetPr, AssRe, AssPr, LocA, IDF1, IDP, IDR, MOTA, MOTP,
    IDSW, Frag, MT, PT, ML, FP, FN, GT_IDs, Tracker IDs  +  detector / tracker / combined FPS

Safe to re-run any time (it recomputes from the saved files; nothing is lost).

Saves to runs/tracking/<tracking_id>/<eval_dir>/  (eval_dir from the evaluation config; default eval/) :
    <split>_<list>/metrics_per_sequence.csv   every metric, every sequence + COMBINED row
    <split>_<list>/metrics_summary.json       overall numbers + FPS
    <split>_<list>/trackeval/...              TrackEval's own summary + detailed files
    <split>_<list>/eval_console.txt           everything TrackEval printed
plus one row per split+list in results/all_runs.csv

Usage:
    python scripts/14_evaluate.py --tracking runs/tracking/T01_bytetrack_default
    python scripts/14_evaluate.py --tracking runs/tracking/T01_bytetrack_default --splits val --lists all
"""
import argparse
import contextlib
import io
import json
import shutil
import sys
from datetime import datetime
from pathlib import Path

import numpy as np
import pandas as pd
import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mot_common import (atomic_write_json, atomic_write_text, find_split_dir, ioa,  # noqa: E402
                        list_sequences, load_sequence_list, read_mot, read_visdrone_annotations)
from runlog import Tee, append_master_row  # noqa: E402

# TrackEval was written for old numpy; these names were removed in numpy 2. Restore them here
# (so you never have to edit TrackEval's files).
for _name, _type in (("float", float), ("int", int), ("bool", bool)):
    if not hasattr(np, _name):
        setattr(np, _name, _type)

GT_CLASS_EVAL = 1        # TrackEval 'pedestrian' id = "counts"
GT_CLASS_DISTRACTOR = 8  # TrackEval 'distractor' id = "neither rewarded nor punished"


# ---------------------------------------------------------------- ground truth (cached)
def build_gt(split: str, ecfg: dict) -> Path:
    """Converts VisDrone annotations into TrackEval's MOTChallenge format (once per split)."""
    root = Path(ecfg["gt_cache"]) / f"visdrone_mot_{split}"
    split_dir = find_split_dir(Path(ecfg["visdrone_root"]), split)
    eval_cats, dis_cats = set(ecfg["eval_categories"]), set(ecfg["distractor_categories"])
    for seq in list_sequences(split_dir):
        seq_dir = root / seq
        done = seq_dir / "gt" / "gt.txt"
        if done.exists():
            continue
        ann = read_visdrone_annotations(split_dir, seq)
        n_frames = len(list((split_dir / "sequences" / seq).glob("*.jpg")))
        ign = ann[ann.cat == 0]
        ign_by_frame = {f: g[["x", "y", "w", "h"]].values.astype(float) for f, g in ign.groupby("frame")}
        rows = ann[ann.cat != 0].copy()
        counts = rows.cat.isin(eval_cats) & (rows.score == 1)
        rows["cls"] = np.where(counts, GT_CLASS_EVAL,
                               np.where(rows.cat.isin(dis_cats) | (rows.score == 0), GT_CLASS_DISTRACTOR, -1))
        rows = rows[rows.cls != -1]
        # ground-truth boxes mostly inside an ignored region do not count either
        for f, g in rows.groupby("frame"):
            regions = ign_by_frame.get(f)
            if regions is None:
                continue
            inside = ioa(g[["x", "y", "w", "h"]].values.astype(float), regions).max(axis=1) > ecfg["ignore_ioa"]
            rows.loc[g.index[inside], "cls"] = GT_CLASS_DISTRACTOR
        # unique IDs across categories (VisDrone IDs may repeat between categories)
        rows["uid"] = rows.cat.astype(int) * 100000 + rows.id.astype(int)
        lines = [f"{int(r.frame)},{int(r.uid)},{r.x},{r.y},{r.w},{r.h},1,{int(r.cls)},1" for r in rows.itertuples()]
        img_w, img_h = 0, 0
        first = next((split_dir / "sequences" / seq).glob("*.jpg"), None)
        if first is not None:
            import cv2
            img = cv2.imread(str(first))
            img_h, img_w = img.shape[:2]
        atomic_write_text(seq_dir / "seqinfo.ini",
                          f"[Sequence]\nname={seq}\nimDir=img1\nframeRate=30\nseqLength={n_frames}\n"
                          f"imWidth={img_w}\nimHeight={img_h}\nimExt=.jpg\n")
        atomic_write_json(seq_dir / "ignore_regions.json",
                          {int(f): r.tolist() for f, r in ign_by_frame.items()})
        atomic_write_text(done, "\n".join(lines) + "\n")
        print(f"  ground truth prepared: {split}/{seq} ({int((rows.cls == 1).sum())} counted boxes)")
    return root


def prepare_tracker(trk_dir: Path, split: str, seqs: list[str], gt_root: Path, ecfg: dict, dest: Path):
    """Copies the tracker output for TrackEval: class set to 1, boxes in ignored regions removed."""
    data = dest / "data"
    if dest.exists():
        shutil.rmtree(dest)
    data.mkdir(parents=True)
    for seq in seqs:
        src = trk_dir / split / f"{seq}.txt"
        if not (trk_dir / split / f"{seq}.json").exists():
            raise SystemExit(f"[STOP] Tracking output for {split}/{seq} is missing. Run 13_track.py first.")
        df = read_mot(src)
        regions = json.loads((gt_root / seq / "ignore_regions.json").read_text())
        keep = np.ones(len(df), dtype=bool)
        for f, g in df.groupby("frame"):
            r = regions.get(str(int(f)))
            if r:
                keep[df.index.get_indexer(g.index)] = ioa(g[["x", "y", "w", "h"]].values.astype(float),
                                                          np.array(r, dtype=float)).max(axis=1) <= ecfg["ignore_ioa"]
        df = df[keep]
        lines = [f"{int(r.frame)},{int(r.id)},{r.x},{r.y},{r.w},{r.h},{r.conf},1,-1,-1" for r in df.itertuples()]
        (data / f"{seq}.txt").write_text("\n".join(lines) + ("\n" if lines else ""))


def run_trackeval(gt_root: Path, trk_parent: Path, trk_name: str, seqs: list[str], out_dir: Path):
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):          # TrackEval prints a lot; keep it in a log file
        import trackeval
    seqmap = out_dir / "seqmap.txt"
    seqmap.write_text("name\n" + "\n".join(seqs) + "\n")
    eval_cfg = trackeval.Evaluator.get_default_eval_config()
    eval_cfg.update(USE_PARALLEL=False, PRINT_CONFIG=False, PLOT_CURVES=False, TIME_PROGRESS=False,
                    LOG_ON_ERROR=str(out_dir / "trackeval_error_log.txt"))
    ds_cfg = trackeval.datasets.MotChallenge2DBox.get_default_dataset_config()
    ds_cfg.update(GT_FOLDER=str(gt_root), TRACKERS_FOLDER=str(trk_parent), OUTPUT_FOLDER=str(out_dir / "trackeval"),
                  TRACKERS_TO_EVAL=[trk_name], CLASSES_TO_EVAL=["pedestrian"], BENCHMARK="VisDrone",
                  SPLIT_TO_EVAL="val", SKIP_SPLIT_FOL=True, SEQMAP_FILE=str(seqmap), TRACKER_SUB_FOLDER="data",
                  PRINT_CONFIG=False, DO_PREPROC=True)
    with contextlib.redirect_stdout(buf):
        metrics = [trackeval.metrics.HOTA(), trackeval.metrics.CLEAR(), trackeval.metrics.Identity()]
        res, msg = trackeval.Evaluator(eval_cfg).evaluate(
            [trackeval.datasets.MotChallenge2DBox(ds_cfg)], metrics)
    (out_dir / "eval_console.txt").write_text(buf.getvalue(), encoding="utf-8")
    status = msg["MotChallenge2DBox"][trk_name]
    if status != "Success":
        raise SystemExit(f"[STOP] TrackEval failed: {status}\nSee {out_dir / 'eval_console.txt'}")
    return res["MotChallenge2DBox"][trk_name]


def table_from_results(res: dict, seqs: list[str]) -> pd.DataFrame:
    rows = []
    for seq in seqs + ["COMBINED_SEQ"]:
        r = res[seq]["pedestrian"]
        h, c, i = r["HOTA"], r["CLEAR"], r["Identity"]
        rows.append({
            "sequence": "COMBINED" if seq == "COMBINED_SEQ" else seq,
            "HOTA": 100 * float(np.mean(h["HOTA"])), "DetA": 100 * float(np.mean(h["DetA"])),
            "AssA": 100 * float(np.mean(h["AssA"])), "DetRe": 100 * float(np.mean(h["DetRe"])),
            "DetPr": 100 * float(np.mean(h["DetPr"])), "AssRe": 100 * float(np.mean(h["AssRe"])),
            "AssPr": 100 * float(np.mean(h["AssPr"])), "LocA": 100 * float(np.mean(h["LocA"])),
            "IDF1": 100 * i["IDF1"], "IDP": 100 * i["IDP"], "IDR": 100 * i["IDR"],
            "MOTA": 100 * c["MOTA"], "MOTP": 100 * c["MOTP"],
            "IDSW": int(c["IDSW"]), "Frag": int(c["Frag"]), "MT": int(c["MT"]), "PT": int(c["PT"]),
            "ML": int(c["ML"]), "FP": int(c["CLR_FP"]), "FN": int(c["CLR_FN"]), "TP": int(c["CLR_TP"]),
            "GT_dets": int(c["CLR_TP"] + c["CLR_FN"]),
        })
    return pd.DataFrame(rows).round(3)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tracking", required=True, help="tracking run folder, e.g. runs/tracking/T01_bytetrack_default")
    ap.add_argument("--config", default="configs/evaluation.yaml")
    ap.add_argument("--splits", nargs="*", help="default: every split the tracking run has")
    ap.add_argument("--lists", nargs="*", help="default: lists in the config (all, traffic)")
    args = ap.parse_args()

    ecfg = yaml.safe_load(open(args.config))
    trk_dir = Path(args.tracking)
    tcfg = yaml.safe_load(open(trk_dir / "config_used.yaml"))
    trk_name = trk_dir.name
    eval_root = trk_dir / ecfg.get("eval_dir", "eval")      # one folder per evaluation protocol
    eval_root.mkdir(parents=True, exist_ok=True)
    tee = Tee(eval_root / "console_log.txt")
    print(f"\n=== {datetime.now():%Y-%m-%d %H:%M:%S} | {' '.join(sys.argv)}")
    shutil.copy(args.config, eval_root / "evaluation_config_used.yaml")

    splits = args.splits or [p.name for p in trk_dir.iterdir() if p.is_dir() and p.name in ("val", "test-dev", "train")]
    lists = args.lists or ecfg["lists"]
    det_root = Path(tcfg["detections"])
    det_summary = json.loads((det_root / "summary.json").read_text()) if (det_root / "summary.json").exists() else {}
    trk_summary = json.loads((trk_dir / "summary.json").read_text()) if (trk_dir / "summary.json").exists() else {}

    for split in splits:
        print(f"\n##### {split}")
        gt_root = build_gt(split, ecfg)
        split_dir = find_split_dir(Path(ecfg["visdrone_root"]), split)
        available = [s for s in list_sequences(split_dir) if (trk_dir / split / f"{s}.json").exists()]
        for which in lists:
            seqs = load_sequence_list(split, which, available)
            out_dir = eval_root / f"{split}_{which}"
            out_dir.mkdir(parents=True, exist_ok=True)
            trk_parent = out_dir / "trackers"
            prepare_tracker(trk_dir, split, seqs, gt_root, ecfg, trk_parent / trk_name)
            res = run_trackeval(gt_root, trk_parent, trk_name, seqs, out_dir)
            table = table_from_results(res, seqs)
            table.to_csv(out_dir / "metrics_per_sequence.csv", index=False)

            comb = table[table.sequence == "COMBINED"].iloc[0].to_dict()
            det_fps = (det_summary.get(split) or {}).get("det_fps")
            trk_fps = (trk_summary.get(split) or {}).get("trk_fps")
            e2e = round(1 / (1 / det_fps + 1 / trk_fps), 2) if det_fps and trk_fps else None
            summary = {"tracking_id": trk_name, "split": split, "list": which, "sequences": seqs,
                       "metrics": comb, "det_fps": det_fps, "trk_fps": trk_fps, "det_plus_trk_fps": e2e,
                       "protocol": ecfg.get("protocol_name", "standard_5class"),
                       "protocol_details": f"class-agnostic, IoU>=0.5, counted categories {ecfg['eval_categories']}, distractors {ecfg['distractor_categories']}, ignored regions removed",
                       "evaluated": datetime.now().isoformat(timespec="seconds")}
            atomic_write_json(out_dir / "metrics_summary.json", summary)

            print(f"\n  {split} / {which} ({len(seqs)} sequences)")
            print(table[["sequence", "HOTA", "DetA", "AssA", "IDF1", "MOTA", "IDSW", "Frag", "FP", "FN"]].to_string(index=False))
            print(f"  FPS: detector {det_fps} | tracker {trk_fps} | detector+tracker {e2e}")

            row = {"run_type": "tracking_eval", "experiment_id": trk_name, "run_name": trk_name,
                   "date": datetime.now().strftime("%Y-%m-%d %H:%M"), "split": split, "seq_list": which,
                   "protocol": ecfg.get("protocol_name", "standard_5class"),
                   "sequences": len(seqs), "tracker": tcfg.get("tracker"), "detections": tcfg.get("detections"),
                   "tracker_params": json.dumps(tcfg.get("params"))}
            for k in ["HOTA", "DetA", "AssA", "DetRe", "DetPr", "AssRe", "AssPr", "LocA", "IDF1", "IDP", "IDR",
                      "MOTA", "MOTP", "IDSW", "Frag", "MT", "PT", "ML", "FP", "FN"]:
                row[k] = comb[k]
            row.update(det_fps=det_fps, trk_fps=trk_fps, det_plus_trk_fps=e2e, run_dir=str(out_dir.resolve()))
            append_master_row(row)

    print(f"\nAll outputs: {eval_root.resolve()}")
    tee.close()


if __name__ == "__main__":
    main()
