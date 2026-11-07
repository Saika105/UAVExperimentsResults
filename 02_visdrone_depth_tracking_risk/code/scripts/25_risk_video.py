"""
25_risk_video.py  -  final output video: tracked objects + collision-risk lines (VISDRONE_DEPTH_DECISIONS.md, F7-F12).

  python scripts/25_risk_video.py
Drawn ONLY from saved results (tracks of Mahdia's tracker, rule-v3 events of step 10, saved depth maps):
  red line    = conflict: rule v3 event with TTC <= red_ttc_s (1.5 s)
  orange line = close interaction: the same rule, red_ttc_s < TTC <= orange_ttc_s (3 s)
  each box    = ID + class (+ depth in metres from the depth model, shown as information only - not a filter)
Output per sequence: results/final/videos/<split>_<seq>.mp4, a snapshot PNG (frame with the most lines) and a CSV of
the drawn events. Resumable: finished videos are skipped.
"""
import importlib.util
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import yaml

F = yaml.safe_load(open("configs/final.yaml"))
V = F["video"]
OUT = Path(F["out"]) / "videos"
COLORS = {0: (60, 220, 60), 1: (255, 200, 0), 2: (0, 220, 255)}           # BGR: pedestrian green, vehicle cyan-blue, cyclist yellow
NAMES = {0: "ped", 1: "veh", 2: "cyc"}


def load_risk(split):
    conf = V["risk_config"][split] if isinstance(V["risk_config"], dict) else (V["risk_config"] if split == "test-dev" else "configs/risk_v3.yaml")
    spec = importlib.util.spec_from_file_location(f"risk_{split}", Path(__file__).resolve().parent / "21_risk.py")
    saved = sys.argv
    sys.argv = [saved[0], conf]
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    sys.argv = saved
    return m


def render(risk, split, seq):
    import cv2
    out = OUT / f"{split}_{seq}{V.get('suffix', '')}.mp4"
    if out.exists():
        print(f"  {out.name}: already done - skipped")
        return
    CFG = risk.CFG
    split_dir = risk.find_split_dir(Path(CFG["visdrone_root"]), split)
    frames = risk.frame_paths(split_dir, seq)
    if V.get("max_frames"):
        frames = frames[:V["max_frames"]]
    trk = risk.read_mot(Path(CFG["tracker_run"]) / split / f"{seq}.txt")
    T = risk.clean_tracks(trk[["frame", "id", "x", "y", "w", "h", "cls"]])
    E = pd.read_csv(risk.OUT / "events_pipeline.csv")
    E = E[E.seq == seq]
    if V.get("pairs", "vehicle") == "vehicle":
        E = E[E.pair_type.astype(str).str.contains("vehicle")]
    E = E[E.min_tstar_s <= V["orange_ttc_s"]].copy()
    E["level"] = np.where(E.min_tstar_s <= V["red_ttc_s"], "red (conflict)", "orange (close interaction)")
    # per-frame mode (v4, like the old pipeline test): colour and t* of the CURRENT frame, only inside persistent events
    PF = None
    cf = risk.CACHE / "conflicts" / f"{seq}.csv.gz"
    if V.get("per_frame") and cf.exists():
        C = pd.read_csv(cf)
        keep = []
        for e in E.itertuples():
            m = (C.a == e.a) & (C.b == e.b) & (C.frame >= e.start) & (C.frame <= e.end)
            keep.append(C[m])
        PF = pd.concat(keep) if keep else C.iloc[:0]
        PF["level"] = np.where((PF.tstar_s <= V["red_ttc_s"]) & (PF.dca <= V.get("red_dca", 0.5)), "red",
                               np.where((PF.tstar_s <= V["orange_ttc_s"]) & (PF.dca <= V.get("orange_dca", 1.0)), "orange", ""))
        PF = PF[PF.level != ""]
    by_frame = dict(tuple(T.groupby("frame")))
    H0, W0 = cv2.imread(str(frames[0])).shape[:2]
    s = V["width"] / W0
    size = (V["width"], int(round(H0 * s)))
    OUT.mkdir(parents=True, exist_ok=True)
    tmp = out.with_name(out.stem + "_tmp.mp4")
    wr = cv2.VideoWriter(str(tmp), cv2.VideoWriter_fourcc(*"mp4v"), CFG["fps"], size)
    dm_root = Path(CFG["depth_root"]) / V["depth_model"] / split / seq
    best, best_n = None, -1
    for i, fp in enumerate(frames, 1):
        img = cv2.resize(cv2.imread(str(fp)), size)
        rows = by_frame.get(i)
        pos = {}
        if rows is not None:
            dmap = None
            p = dm_root / f"{fp.stem}.npz"
            if p.exists():
                dmap = np.load(p)["depth"].astype(np.float32)
            lim = V.get("range_limit_m")                     # v5: objects farther than this are ignored (grey, no lines)
            for r in rows.itertuples():
                x1, y1, x2, y2 = int(r.x * s), int(r.y * s), int((r.x + r.w) * s), int((r.y + r.h) * s)
                d = np.nan
                if dmap is not None:
                    d = risk.box_depth(dmap, dmap.shape[1] / W0, dmap.shape[0] / H0, r.x, r.y, r.w, r.h)
                far = lim is not None and np.isfinite(d) and d > lim
                c = (150, 150, 150) if far else COLORS.get(int(r.cls), (200, 200, 200))
                cv2.rectangle(img, (x1, y1), (x2, y2), c, 1)
                if not far:
                    lab = f"{int(r.tid)} {NAMES.get(int(r.cls), '?')}" + (f" {d:.0f}m" if np.isfinite(d) else "")
                    cv2.putText(img, lab, (x1, max(10, y1 - 3)), cv2.FONT_HERSHEY_SIMPLEX, 0.35, c, 1, cv2.LINE_AA)
                    pos[int(r.tid)] = ((x1 + x2) // 2, y2)
        if PF is not None:
            act = PF[PF.frame == i].rename(columns={"tstar_s": "t_show"})
        else:
            act = E[(E.start <= i) & (E.end >= i)].rename(columns={"min_tstar_s": "t_show"})
        n = 0
        for e in act.sort_values("t_show", ascending=False).itertuples():               # red drawn last (on top)
            if int(e.a) in pos and int(e.b) in pos:
                red = str(e.level).startswith("red")
                col = (0, 0, 255) if red else (0, 165, 255)
                cv2.line(img, pos[int(e.a)], pos[int(e.b)], col, 3 if red else 2, cv2.LINE_AA)
                mid = ((pos[int(e.a)][0] + pos[int(e.b)][0]) // 2, (pos[int(e.a)][1] + pos[int(e.b)][1]) // 2)
                cv2.putText(img, f"t* {e.t_show:.1f}s" if PF is not None else f"min TTC {e.t_show:.1f}s", mid,
                            cv2.FONT_HERSHEY_SIMPLEX, 0.45, col, 1, cv2.LINE_AA)
                n += red * 2 + 1
        cv2.rectangle(img, (5, 5), (560, 79 if V.get("range_limit_m") else 62), (0, 0, 0), -1)
        if V.get("range_limit_m"):
            cv2.putText(img, f"grey = farther than {V['range_limit_m']} m ({V['depth_model']}): ignored", (12, 74),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.45, (170, 170, 170), 1, cv2.LINE_AA)
        cv2.putText(img, f"{split}/{seq}  frame {i}", (12, 22), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (255, 255, 255), 1, cv2.LINE_AA)
        cv2.putText(img, f"red = conflict (t* <= {V['red_ttc_s']} s, gap <= {V.get('red_dca', 0.5)} size)", (12, 40),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.45, (0, 0, 255), 1, cv2.LINE_AA)
        cv2.putText(img, f"orange = close interaction (t* <= {V['orange_ttc_s']} s, gap <= {V.get('orange_dca', 1.0)} size)", (12, 57),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.45, (0, 165, 255), 1, cv2.LINE_AA)
        wr.write(img)
        if n > best_n:
            best, best_n = img.copy(), n
    wr.release()
    tmp.replace(out)
    if best is not None:
        cv2.imwrite(str(OUT / f"{split}_{seq}{V.get('suffix', '')}_snapshot.png"), best)
    (PF if PF is not None else E).to_csv(OUT / f"{split}_{seq}{V.get('suffix', '')}_events.csv", index=False)
    print(f"  {out.name}: {len(frames)} frames, {int((E.level.str.startswith('red')).sum())} red / "
          f"{int((~E.level.str.startswith('red')).sum())} orange events", flush=True)


def main():
    mods = {}
    for split, seq in V["sequences"]:
        if split not in mods:
            mods[split] = load_risk(split)
        render(mods[split], split, seq)
    print("VIDEOS DONE")


if __name__ == "__main__":
    main()
