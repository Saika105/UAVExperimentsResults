"""
21_risk.py  -  Step 10a: collision-risk events in the image plane, with and without the depth gate
(VISDRONE_DEPTH_DECISIONS.md, R1-R12). Runs in the tracking environment (D:\\envs\\track).

  python scripts/21_risk.py [configs/risk.yaml]

Per sequence (resumable, cached in <out>/<split>/cache/):
  1. camera motion between frames (ECC, BoxMOT - the same method as Mahdia's GMC)
  2. tracks of the pipeline (her tracker) and of the ground truth, cleaned (split gaps, drop short pieces, interpolate,
     stationary suppression, duplicate removal)
  3. for every pair of nearby objects and every frame: camera-compensated velocities -> time to closest approach t* and
     distance at closest approach (DCA, in object sizes); per-object depth (whole-box median) for the gate
  4. events = conflicts lasting >= persist frames; an event at threshold T has min t* <= T
Then: pipeline events are matched to ground-truth events (precision, recall, F1, timing error) for every TTC threshold,
without and with the depth gate (each depth model, each g); tables, figures, report.

Version 3 (R20-R25): distances in the LARGER object's size, pair must be close now, real motion required (slow movers
count as standing), track-quality filter (age, box jumps), main threshold TTC <= 1.5 s; cache/events_v3.
Version 2 (R16-R19): interaction filters (following / parallel / too slow closing), main analysis on vehicle-involved
pairs, and depth gate v2 = depth difference extrapolated to the moment of closest approach (v1 = depth difference now,
kept for comparison). Cached events of version 1 are not reused (cache/events_v2).
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mot_common import find_split_dir, frame_paths, list_sequences, read_mot, read_visdrone_annotations  # noqa: E402

CFG = yaml.safe_load(open(sys.argv[1] if len(sys.argv) > 1 else "configs/risk.yaml"))
SPLIT = CFG["split"]
OUT = Path(CFG["out"]) / SPLIT
CACHE = OUT / "cache"
CAT2CLS = {c: k for k, v in CFG["classes"].items() for c in v}


# ---------------------------------------------------------------- 1. camera motion
def camera_warps(seq, frames, dets):
    """2x3 warp per frame t mapping frame t-1 coordinates to frame t (identity for frame 1); cached."""
    f = Path(CFG.get("warps_cache", CACHE / "warps")) / f"{seq}.npy"
    if f.exists():
        return np.load(f)
    import cv2
    from boxmot.trackers.common.motion.cmc import create_cmc
    cmc = create_cmc("ecc", enabled=True)
    by_frame = dict(tuple(dets.groupby("frame"))) if len(dets) else {}
    W = np.zeros((len(frames) + 1, 2, 3))
    W[:, 0, 0] = W[:, 1, 1] = 1
    for i, fp in enumerate(frames, 1):
        r = by_frame.get(i)
        boxes = np.column_stack([r.x, r.y, r.x + r.w, r.y + r.h, r.conf, r.cls]) if r is not None else np.empty((0, 6))
        w = np.asarray(cmc.apply(cv2.imread(str(fp)), boxes), dtype=np.float64)
        W[i] = w[:2, :] / (w[2, 2] if w.shape == (3, 3) else 1)
    f.parent.mkdir(parents=True, exist_ok=True)
    np.save(f, W)
    return W


# ---------------------------------------------------------------- 2. tracks + clean-up
def clean_tracks(df):
    """df: frame, id, x, y, w, h, cls. Returns cleaned pieces with columns frame, tid, x, y, w, h, cls, stationary."""
    c = CFG["cleanup"]
    out, nid = [], 0
    for _, g in df.sort_values(["id", "frame"]).groupby("id"):
        g = g.drop_duplicates("frame")
        piece_starts = np.flatnonzero(np.diff(g.frame.to_numpy()) > c["split_gap"]) + 1
        for p in np.split(g, piece_starts):
            if len(p) < c["min_len"]:
                continue
            if c["interpolate"]:
                full = pd.DataFrame({"frame": np.arange(p.frame.min(), p.frame.max() + 1)})
                p = full.merge(p, on="frame", how="left")
                p[["x", "y", "w", "h"]] = p[["x", "y", "w", "h"]].interpolate()
                p["cls"] = p["cls"].ffill().bfill()
            nid += 1
            p = p.assign(tid=nid)
            out.append(p[["frame", "tid", "x", "y", "w", "h", "cls"]])
    return pd.concat(out, ignore_index=True) if out else pd.DataFrame(columns=["frame", "tid", "x", "y", "w", "h", "cls"])


def iou_xywh(a, b):
    x1, y1 = np.maximum(a[:, None, 0], b[None, :, 0]), np.maximum(a[:, None, 1], b[None, :, 1])
    x2 = np.minimum(a[:, None, 0] + a[:, None, 2], b[None, :, 0] + b[None, :, 2])
    y2 = np.minimum(a[:, None, 1] + a[:, None, 3], b[None, :, 1] + b[None, :, 3])
    inter = np.clip(x2 - x1, 0, None) * np.clip(y2 - y1, 0, None)
    return inter / np.clip(a[:, None, 2] * a[:, None, 3] + b[None, :, 2] * b[None, :, 3] - inter, 1e-9, None)


# ---------------------------------------------------------------- 3. per-frame conflicts
def box_depth(dmap, sx, sy, x, y, w, h):
    H, W = dmap.shape
    a, b = int(max(0, x * sx)), int(max(0, y * sy))
    c, d = int(min(W, np.ceil((x + w) * sx))), int(min(H, np.ceil((y + h) * sy)))
    if c <= a or d <= b:
        return np.nan
    v = dmap[b:d, a:c]
    v = v[v > 0]
    return float(np.median(v)) if v.size else np.nan


def track_depths(T, seq, img_wh):
    """Whole-box median depth of every object in every frame, per model; smoothed log-depth and its rate per frame."""
    k = CFG["depth_smooth_frames"]
    for m in CFG["depth_models"]:
        T[f"ld_{m}"] = np.nan
    for fr, g in T.groupby("frame"):
        for m in CFG["depth_models"]:
            p = Path(CFG["depth_root"]) / m / SPLIT / seq / f"{int(fr):07d}.npz"
            if not p.exists():
                continue
            dmap = np.load(p)["depth"].astype(np.float32)
            sx, sy = dmap.shape[1] / img_wh[0], dmap.shape[0] / img_wh[1]
            d = np.array([box_depth(dmap, sx, sy, *bx) for bx in g[["x", "y", "w", "h"]].to_numpy()])
            with np.errstate(divide="ignore", invalid="ignore"):
                T.loc[g.index, f"ld_{m}"] = np.where(d > 0, np.log(d), np.nan)
    for m in CFG["depth_models"]:
        sm = T.groupby("tid")[f"ld_{m}"].transform(lambda v: v.rolling(k, min_periods=2).mean())
        T[f"lds_{m}"] = sm
        T[f"ldr_{m}"] = (sm - T.groupby("tid")[f"lds_{m}"].shift(k)) / k          # log-depth change per frame
    return T


def conflicts(T, W, seq, img_wh, use_depth):
    """Per-frame candidate conflicts of a cleaned track table T (camera-compensated, image plane)."""
    k, fps = CFG["velocity_frames"], CFG["fps"]
    F = CFG["filters"]
    hmax = max(CFG["ttc_thresholds_s"]) * fps
    T = T.sort_values(["tid", "frame"]).copy()
    T["px"], T["py"] = T.x + T.w / 2, T.y + T.h                     # ground contact point (bottom centre)
    T["size"] = np.sqrt(T.w * T.h)
    prev = T.groupby("tid")[["px", "py", "frame"]].shift(1)
    Wf = W[T.frame.to_numpy().astype(int)]
    wx = Wf[:, 0, 0] * prev.px + Wf[:, 0, 1] * prev.py + Wf[:, 0, 2]
    wy = Wf[:, 1, 0] * prev.px + Wf[:, 1, 1] * prev.py + Wf[:, 1, 2]
    ok = (T.frame - prev.frame) == 1
    T["dx"], T["dy"] = np.where(ok, T.px - wx, np.nan), np.where(ok, T.py - wy, np.nan)
    T["vx"] = T.groupby("tid").dx.transform(lambda s: s.rolling(k, min_periods=2).mean())
    T["vy"] = T.groupby("tid").dy.transform(lambda s: s.rolling(k, min_periods=2).mean())
    T["step"] = np.hypot(T.dx, T.dy)
    path = T.groupby("tid")["step"].sum(min_count=0)
    size = T.groupby("tid")["size"].median()
    stat = (path < CFG["cleanup"]["stationary_size"] * size)
    T["stationary"] = T.tid.map(stat).fillna(False)
    T.loc[T.stationary, ["vx", "vy"]] = 0.0
    V3 = CFG["rule_v3"]
    T["speed_sizes_s"] = np.hypot(T.vx, T.vy) * fps / T["size"]
    T.loc[T.speed_sizes_s < V3["standing_below_sizes_per_s"], ["vx", "vy"]] = 0.0          # R22: slow movers = standing
    T["speed_sizes_s"] = np.hypot(T.vx, T.vy) * fps / T["size"]
    T["jump"] = (T.step > V3["jump_sizes"] * T["size"]).astype(float)                     # R23: box jumps
    T["recent_jump"] = T.groupby("tid").jump.transform(lambda v: v.rolling(V3["jump_window"], min_periods=1).max())
    T["age"] = T.frame - T.groupby("tid").frame.transform("min")
    if use_depth:
        T = track_depths(T, seq, img_wh)
    dup_pairs, rows = {}, []
    n_filtered = {"following_or_parallel": 0, "slow_closing": 0}
    for fr, g in T.groupby("frame"):
        g = g.dropna(subset=["vx", "vy"])
        if len(g) < 2:
            continue
        P = g[["px", "py"]].to_numpy()
        V = g[["vx", "vy"]].to_numpy()
        S = g["size"].to_numpy()
        ids = g.tid.to_numpy()
        st = g.stationary.to_numpy()
        spd = g.speed_sizes_s.to_numpy()
        good = (g.age.to_numpy() >= V3["min_track_age"]) & (g.recent_jump.to_numpy() < 1)   # R23 track quality
        ii, jj = np.triu_indices(len(g), 1)
        rel = P[jj] - P[ii]
        dist = np.hypot(rel[:, 0], rel[:, 1])
        msize = (np.maximum(S[ii], S[jj]) if V3.get("scale", "larger") == "larger"            # R20: larger object
                 else (S[ii] + S[jj]) / 2)                                                # v4: mean of the two (old pipeline test)
        near = (dist < V3["close_now_sizes"] * msize) & ~(st[ii] & st[jj])                 # R21: close now
        near &= good[ii] & good[jj]
        near &= np.maximum(spd[ii], spd[jj]) >= V3["min_mover_sizes_per_s"]                # R22: someone really moves
        if not near.any():
            continue
        boxes = g[["x", "y", "w", "h"]].to_numpy()
        iou = iou_xywh(boxes, boxes)[ii, jj]
        # duplicate box = overlapping AND moving together (v3: a car overtaking / occluding another overlaps but moves differently)
        rel_speed = np.hypot(*(V[jj] - V[ii]).T) * fps / np.maximum(S[ii], S[jj])
        dup = (iou >= CFG["cleanup"]["duplicate_iou"]) & (rel_speed < CFG["rule_v3"]["standing_below_sizes_per_s"])
        for a, b in zip(ids[ii][dup], ids[jj][dup]):
            dup_pairs[(a, b)] = dup_pairs.get((a, b), 0) + 1
        ii, jj, rel, msize, dist = ii[near], jj[near], rel[near], msize[near], dist[near]
        dv = V[jj] - V[ii]
        vv = (dv ** 2).sum(1)
        with np.errstate(divide="ignore", invalid="ignore"):
            tstar = -(rel * dv).sum(1) / vv                       # frames until closest approach
            closing = -(rel * dv).sum(1) / np.clip(dist, 1e-9, None) * fps / msize   # sizes per second
        dca = np.hypot(rel[:, 0] + dv[:, 0] * tstar, rel[:, 1] + dv[:, 1] * tstar) / msize
        cand = np.isfinite(tstar) & (tstar > 0) & (tstar <= hmax) & (dca <= V3["dca_max_sizes"])
        # R16 interaction filters: following / parallel (both moving, same heading, similar speed) and slow closing
        si, sj = np.hypot(V[ii, 0], V[ii, 1]), np.hypot(V[jj, 0], V[jj, 1])
        moving = (si > 0) & (sj > 0)
        with np.errstate(divide="ignore", invalid="ignore"):
            cosang = (V[ii] * V[jj]).sum(1) / (si * sj)
            ratio = si / sj
        lo, hi = F["parallel_speed_ratio"]
        parallel = moving & (cosang >= np.cos(np.radians(F["parallel_heading_deg"]))) & (ratio >= lo) & (ratio <= hi)
        slow = closing < F["min_closing_sizes_per_s"]
        n_filtered["following_or_parallel"] += int((cand & parallel).sum())
        n_filtered["slow_closing"] += int((cand & ~parallel & slow).sum())
        cand = cand & ~parallel & ~slow
        if not cand.any():
            continue
        for n in np.flatnonzero(cand):
            a, b = ii[n], jj[n]
            row = dict(frame=int(fr), a=int(ids[a]), b=int(ids[b]), tstar_s=float(tstar[n] / fps), dca=float(dca[n]))
            if use_depth:
                ga, gb = g.iloc[a], g.iloc[b]
                for m in CFG["depth_models"]:
                    la, lb = ga[f"ld_{m}"], gb[f"ld_{m}"]
                    row[f"dlog_{m}"] = float(abs(la - lb)) if np.isfinite(la) and np.isfinite(lb) else np.nan   # gate v1: now
                    sa, sb, ra, rb = ga[f"lds_{m}"], gb[f"lds_{m}"], ga[f"ldr_{m}"], gb[f"ldr_{m}"]
                    if all(np.isfinite([sa, sb, ra, rb])):                                                  # gate v2: at t*
                        row[f"dlogp_{m}"] = float(abs((sa + ra * tstar[n]) - (sb + rb * tstar[n])))
                    elif np.isfinite(la) and np.isfinite(lb):
                        row[f"dlogp_{m}"] = float(abs(la - lb))          # no depth rate yet -> depth now
                    else:
                        row[f"dlogp_{m}"] = np.nan
            rows.append(row)
    C = pd.DataFrame(rows)
    dups = {p for p, n in dup_pairs.items() if n >= CFG["persist_frames"]}
    if len(C) and dups:
        C = C[~C.apply(lambda r: (r.a, r.b) in dups, axis=1)]
    C.attrs["filtered"] = n_filtered
    return C, T


def to_events(C):
    """Runs of consecutive conflict frames (gap <= 1) per pair, lasting >= persist frames."""
    ev = []
    if not len(C):
        return pd.DataFrame(columns=["a", "b", "start", "end", "min_tstar_s", "min_dca"])
    for (a, b), g in C.sort_values("frame").groupby(["a", "b"]):
        f = g.frame.to_numpy()
        cuts = np.flatnonzero(np.diff(f) > 2) + 1
        for part in np.split(np.arange(len(g)), cuts):
            p = g.iloc[part]
            if p.frame.max() - p.frame.min() + 1 < CFG["persist_frames"]:
                continue
            e = dict(a=a, b=b, start=int(p.frame.min()), end=int(p.frame.max()), min_tstar_s=float(p.tstar_s.min()),
                     min_dca=float(p.dca.min()))
            for m in CFG["depth_models"]:
                for col in (f"dlog_{m}", f"dlogp_{m}"):
                    e[col] = float(p[col].median()) if col in p else np.nan
            ev.append(e)
    return pd.DataFrame(ev)


# ---------------------------------------------------------------- 4. pipeline track -> ground-truth object
def map_to_gt(Tp, Tg):
    from scipy.optimize import linear_sum_assignment
    mp = {}
    G = dict(tuple(Tg.groupby("frame")))
    for fr, g in Tp.groupby("frame"):
        h = G.get(fr)
        if h is None:
            continue
        iou = iou_xywh(g[["x", "y", "w", "h"]].to_numpy(), h[["x", "y", "w", "h"]].to_numpy())
        r, c = linear_sum_assignment(-iou)
        for i, j in zip(r, c):
            if iou[i, j] >= CFG["match_iou"]:
                mp[(int(fr), int(g.tid.iloc[i]))] = int(h.tid.iloc[j])
    return mp


def gt_of(mp, tid, start, end):
    ids = [mp.get((f, tid)) for f in range(start, end + 1)]
    ids = [i for i in ids if i is not None]
    return max(set(ids), key=ids.count) if ids else None


def process_sequence(seq, split_dir, dets_all):
    f = CACHE / CFG.get("events_cache", "events_v3") / f"{seq}.json"
    if f.exists():
        return json.loads(f.read_text())
    import cv2
    frames = frame_paths(split_dir, seq)
    img = cv2.imread(str(frames[0]))
    wh = (img.shape[1], img.shape[0])
    dets = read_mot(Path(CFG["detections"]) / SPLIT / f"{seq}.txt")
    W = camera_warps(seq, frames, dets)
    trk = read_mot(Path(CFG["tracker_run"]) / SPLIT / f"{seq}.txt")
    Tp = clean_tracks(trk.rename(columns={"cls": "cls"})[["frame", "id", "x", "y", "w", "h", "cls"]])
    ann = read_visdrone_annotations(split_dir, seq)
    ann = ann[(ann.score == 1) & ann.cat.isin(CFG["gt_categories"])].copy()
    ann["id"] = ann.cat * 100000 + ann.id
    ann["cls"] = ann.cat.map(lambda c: {"pedestrian": 0, "vehicle": 1, "cyclist": 2}[CAT2CLS[c]])
    Tg = clean_tracks(ann[["frame", "id", "x", "y", "w", "h", "cls"]])
    use_depth = CFG.get("use_depth", True)
    Cp, Tp2 = conflicts(Tp, W, seq, wh, use_depth=use_depth)
    Cg, Tg2 = conflicts(Tg, W, seq, wh, use_depth=use_depth)
    (CACHE / "conflicts").mkdir(parents=True, exist_ok=True)                 # per-frame t* / DCA of the pipeline (for videos)
    Cp.to_csv(CACHE / "conflicts" / f"{seq}.csv.gz", index=False, compression="gzip")
    Ep, Eg = to_events(Cp), to_events(Cg)
    mp = map_to_gt(Tp2, Tg2)
    if len(Ep):
        Ep["ga"] = [gt_of(mp, r.a, r.start, r.end) for r in Ep.itertuples()]
        Ep["gb"] = [gt_of(mp, r.b, r.start, r.end) for r in Ep.itertuples()]
    cls_p = Tp2.groupby("tid").cls.first().to_dict()
    cls_g = Tg2.groupby("tid").cls.first().to_dict()
    names = {0: "pedestrian", 1: "vehicle", 2: "cyclist"}
    for E, cl in ((Ep, cls_p), (Eg, cls_g)):
        if len(E):
            E["pair_type"] = ["-".join(sorted([names.get(int(cl.get(r.a, 1)), "?"), names.get(int(cl.get(r.b, 1)), "?")]))
                              for r in E.itertuples()]
    res = dict(seq=seq, frames=len(frames), pipeline=Ep.to_dict("records"), reference=Eg.to_dict("records"),
               filtered_pipeline=Cp.attrs.get("filtered", {}), filtered_reference=Cg.attrs.get("filtered", {}))
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(json.dumps(res, default=float))
    print(f"  {seq}: {len(Ep)} pipeline events, {len(Eg)} reference events", flush=True)
    return res


# ---------------------------------------------------------------- 5. scoring
def score(Ep, Eg, T, gate_model=None, g=None, kind="v2", pairs="vehicle-involved"):
    """Precision / recall / F1 / timing error of pipeline events vs reference events at threshold T (seconds).
    kind: depth gate v1 (depth difference now) or v2 (extrapolated to closest approach); pairs: vehicle-involved / all."""
    P = Ep[Ep.min_tstar_s <= T].copy()
    R = Eg[Eg.min_tstar_s <= T].copy()
    if pairs == "vehicle-involved":
        P, R = P[P.pair_type.astype(str).str.contains("vehicle")], R[R.pair_type.astype(str).str.contains("vehicle")]
    if gate_model:
        col = f"dlog_{gate_model}" if kind == "v1" else f"dlogp_{gate_model}"
        P = P[P[col].fillna(0) <= g]                                 # missing depth -> event kept (gate cannot judge)
    tol = CFG["match_tolerance_frames"]
    used, tp, dt = set(), 0, []
    for r in P.itertuples():
        if pd.isna(r.ga) or pd.isna(r.gb):
            continue
        cand = R[(R.seq == r.seq) & (((R.a == r.ga) & (R.b == r.gb)) | ((R.a == r.gb) & (R.b == r.ga)))
                 & (R.start <= r.end + tol) & (R.end >= r.start - tol)]
        cand = cand[~cand.index.isin(used)]
        if len(cand):
            used.add(cand.index[0])
            tp += 1
            dt.append(abs(r.start - cand.iloc[0].start) / CFG["fps"])
    prec = tp / len(P) if len(P) else np.nan
    rec = len(used) / len(R) if len(R) else np.nan
    f1 = 2 * prec * rec / (prec + rec) if prec and rec and prec + rec > 0 else 0.0
    return dict(pairs=pairs, threshold_s=T, gate=gate_model or "none", gate_version=kind if gate_model else "-",
                g=g if gate_model else np.nan, pipeline_events=len(P),
                reference_events=len(R), matched=tp, precision=prec, recall=rec, f1=f1,
                timing_error_s=float(np.median(dt)) if dt else np.nan)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    split_dir = find_split_dir(Path(CFG["visdrone_root"]), SPLIT)
    seqs = list_sequences(split_dir)
    if CFG.get("only_sequences"):
        seqs = [q for q in seqs if q in CFG["only_sequences"]]
    print(f"step 10a on {SPLIT}: {len(seqs)} sequences", flush=True)
    res = [process_sequence(s, split_dir, None) for s in seqs]
    Ep = pd.concat([pd.DataFrame(r["pipeline"]).assign(seq=r["seq"]) for r in res], ignore_index=True)
    Eg = pd.concat([pd.DataFrame(r["reference"]).assign(seq=r["seq"]) for r in res], ignore_index=True)
    for E in (Ep, Eg):
        for col in ["ga", "gb", "pair_type"] + [f"dlog_{m}" for m in CFG["depth_models"]] + [f"dlogp_{m}" for m in CFG["depth_models"]]:
            if col not in E:
                E[col] = np.nan
    Ep.to_csv(OUT / "events_pipeline.csv", index=False)
    Eg.to_csv(OUT / "events_reference.csv", index=False)
    S = []
    for pairs in ("vehicle-involved", "all"):
        for T in CFG["ttc_thresholds_s"]:
            S.append(score(Ep, Eg, T, pairs=pairs))
            for m in CFG["depth_models"]:
                for g in CFG["gate_g"]:
                    for kind in ("v1", "v2"):
                        S.append(score(Ep, Eg, T, m, g, kind, pairs))
    S = pd.DataFrame(S)
    filt = pd.DataFrame([dict(seq=r["seq"], **{f"pipeline_{k}": v for k, v in r.get("filtered_pipeline", {}).items()},
                              **{f"reference_{k}": v for k, v in r.get("filtered_reference", {}).items()}) for r in res])
    filt.to_csv(OUT / "filtered_counts.csv", index=False)
    S.to_csv(OUT / "scores.csv", index=False)
    figures(Ep, Eg, S)
    report(Ep, Eg, S, filt)


def figures(Ep, Eg, S):
    import os
    os.environ["MPLBACKEND"] = "Agg"
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fd = OUT / "figures"
    fd.mkdir(parents=True, exist_ok=True)
    made = []

    def save(fig, name, data):
        fig.savefig(fd / f"{name}.pdf")
        fig.savefig(fd / f"{name}.png", dpi=200)
        plt.close(fig)
        data.to_csv(fd / f"{name}.csv", index=False)
        made.append(name)
    T0 = CFG.get("main_ttc_s", 2.0)
    veh = lambda E: E[E.pair_type.astype(str).str.contains("vehicle")]
    # fig1: precision / recall / F1 vs gate g, vehicle-involved pairs, TTC <= T0; solid = gate v2, dashed = gate v1
    X = S[(S.threshold_s == T0) & (S.pairs == "vehicle-involved")]
    base = X[X.gate == "none"].iloc[0]
    fig, axes = plt.subplots(1, 3, figsize=(6.9, 2.3))
    for ax, col in zip(axes, ["precision", "recall", "f1"]):
        for i, m in enumerate(CFG["depth_models"]):
            for kind, ls in (("v2", "-"), ("v1", ":")):
                Y = X[(X.gate == m) & (X.gate_version == kind)].sort_values("g")
                ax.plot(Y.g, Y[col], ls=ls, marker="o", ms=2.5, color=f"C{i}", label=f"{m} gate {kind}")
        ax.axhline(base[col], color="k", lw=0.6, ls="--", label="no gate")
        ax.set_xlabel("depth gate g", fontsize=6)
        ax.set_title(f"{col} (vehicle pairs, TTC <= {T0} s)", fontsize=6.5)
    axes[0].legend(fontsize=4.5, frameon=False)
    fig.tight_layout()
    save(fig, "s10_fig1_gate_precision_recall", X)
    # fig2: gate-v2 depth difference of pipeline events with vs without a matching reference event
    P = veh(Ep[Ep.min_tstar_s <= T0]).copy()
    R = Eg[Eg.min_tstar_s <= T0]
    P["matched"] = [(not pd.isna(r.ga)) and (not pd.isna(r.gb)) and
                    len(R[(R.seq == r.seq) & (((R.a == r.ga) & (R.b == r.gb)) | ((R.a == r.gb) & (R.b == r.ga)))]) > 0
                    for r in P.itertuples()]
    fig, axes = plt.subplots(1, len(CFG["depth_models"]), figsize=(6.9, 2.2), squeeze=False)
    for j, m in enumerate(CFG["depth_models"]):
        for flag, lab in ((True, "matches a reference event"), (False, "no reference event")):
            v = P[P.matched == flag][f"dlogp_{m}"].dropna()
            if len(v):
                axes[0, j].hist(v.clip(upper=1.5), bins=30, alpha=0.6, label=f"{lab} (n={len(v)})", density=True)
        axes[0, j].set_title(f"{m}: depth difference at closest approach (gate v2)", fontsize=6.5)
        axes[0, j].set_xlabel("|log depth difference| at t* (clipped at 1.5)", fontsize=6)
    axes[0, 0].legend(fontsize=5, frameon=False)
    fig.tight_layout()
    save(fig, "s10_fig2_depth_difference_matched_vs_not", P[["seq", "a", "b", "start", "pair_type", "matched"] +
                                                         [f"dlogp_{m}" for m in CFG["depth_models"]]])
    # fig3: events per video, vehicle-involved pairs
    cnt = pd.DataFrame({"pipeline": veh(Ep[Ep.min_tstar_s <= T0]).groupby("seq").size(),
                        "reference": veh(Eg[Eg.min_tstar_s <= T0]).groupby("seq").size()}).fillna(0)
    fig, ax = plt.subplots(figsize=(6.9, 0.25 * max(len(cnt), 4) + 1))
    y = np.arange(len(cnt))
    ax.barh(y - 0.2, cnt.pipeline, 0.4, label="pipeline (YOLO + tracker)")
    ax.barh(y + 0.2, cnt.reference, 0.4, label="reference (ground-truth tracks)")
    ax.set_yticks(y)
    ax.set_yticklabels(cnt.index, fontsize=5)
    ax.set_xlabel(f"risk events, vehicle-involved pairs (TTC <= {T0} s)", fontsize=7)
    ax.legend(fontsize=6, frameon=False)
    fig.tight_layout()
    save(fig, "s10_fig3_events_per_video", cnt.reset_index())
    # fig4: events by pair type, pipeline vs reference
    pt = pd.DataFrame({"pipeline": Ep[Ep.min_tstar_s <= T0].groupby("pair_type").size(),
                       "reference": Eg[Eg.min_tstar_s <= T0].groupby("pair_type").size()}).fillna(0)
    fig, ax = plt.subplots(figsize=(6.9, 2.2))
    x = np.arange(len(pt))
    ax.bar(x - 0.2, pt.pipeline, 0.4, label="pipeline")
    ax.bar(x + 0.2, pt.reference, 0.4, label="reference")
    ax.set_xticks(x)
    ax.set_xticklabels(pt.index, fontsize=5.5, rotation=15)
    ax.set_ylabel(f"events (TTC <= {T0} s)", fontsize=7)
    ax.legend(fontsize=6, frameon=False)
    fig.tight_layout()
    save(fig, "s10_fig4_events_by_pair_type", pt.reset_index())
    (OUT / "OUTPUTS.md").write_text("# Step 10a outputs (rule v3)\n\n- `events_pipeline.csv`, `events_reference.csv`, `scores.csv`, "
                                    "`gate_flagged_share.csv`, `filtered_counts.csv`\n"
                                    + "".join(f"- `figures/{m}` (.pdf/.png/.csv)\n" for m in made), encoding="utf-8")


def report(Ep, Eg, S, filt):
    def md(df):
        lines = ["| " + " | ".join(map(str, df.columns)) + " |", "|" + "---|" * len(df.columns)]
        for row in df.itertuples(index=False):
            lines.append("| " + " | ".join(f"{v:.3f}" if isinstance(v, float) else str(v) for v in row) + " |")
        return "\n".join(lines)
    cols = ["threshold_s", "pipeline_events", "reference_events", "matched", "precision", "recall", "f1", "timing_error_s"]
    nogate_v = S[(S.gate == "none") & (S.pairs == "vehicle-involved")][cols]
    nogate_a = S[(S.gate == "none") & (S.pairs == "all")][cols]
    G = S[(S.gate != "none") & (S.pairs == "vehicle-involved")]
    best = G.sort_values("f1", ascending=False).groupby(["threshold_s", "gate_version"]).head(2)
    veh = lambda E: E[E.pair_type.astype(str).str.contains("vehicle")]
    flag = []
    for m in CFG["depth_models"]:
        for g in CFG["gate_g"]:
            flag.append(dict(model=m, g=g,
                             ref_flagged_v1=float((veh(Eg)[f"dlog_{m}"] > g).mean()) if len(Eg) else np.nan,
                             ref_flagged_v2=float((veh(Eg)[f"dlogp_{m}"] > g).mean()) if len(Eg) else np.nan,
                             pipe_flagged_v1=float((veh(Ep)[f"dlog_{m}"] > g).mean()) if len(Ep) else np.nan,
                             pipe_flagged_v2=float((veh(Ep)[f"dlogp_{m}"] > g).mean()) if len(Ep) else np.nan))
    flag = pd.DataFrame(flag)
    flag.to_csv(OUT / "gate_flagged_share.csv", index=False)
    fsum = filt.drop(columns="seq").sum().rename("candidate pair-frames removed").reset_index()
    pt = pd.DataFrame({"pipeline": Ep.groupby("pair_type").size(), "reference": Eg.groupby("pair_type").size()}).fillna(0).reset_index()
    rep = [f"# Step 10a (rule v3) - collision-risk events, {SPLIT}", "",
           "Rule v3: distances in the larger object's size, DCA <= " + str(CFG["rule_v3"]["dca_max_sizes"]) + ", pair close now (<= "
           + str(CFG["rule_v3"]["close_now_sizes"]) + " sizes), someone moving >= " + str(CFG["rule_v3"]["min_mover_sizes_per_s"])
           + " sizes/s, slow movers standing, tracks >= " + str(CFG["rule_v3"]["min_track_age"]) + " frames old, no box jumps. "
           f"Main threshold TTC <= {CFG.get('main_ttc_s', 2.0)} s.", "",
           "Image-plane proxies: time to closest approach t* (camera-compensated, constant velocity) and distance at closest "
           f"approach (in object sizes, <= {CFG['dca_max']}); an event lasts >= {CFG['persist_frames']} frames. New in version 2: "
           "following / parallel pairs and slowly closing pairs are removed; main analysis on vehicle-involved pairs; depth gate "
           "v2 compares the depths extrapolated to the moment of closest approach (v1 = depths now, for comparison). Reference = "
           "the same rules on the ground-truth tracks; this measures agreement with ground-truth trajectories, not true danger.", "",
           "## Removed by the interaction filters (pair-frames, all videos)", "", md(fsum), "",
           "## Without depth gate - vehicle-involved pairs (main)", "", md(nogate_v), "",
           "## Without depth gate - all pairs", "", md(nogate_a), "",
           "## With depth gate - vehicle-involved pairs (best 2 per threshold and gate version, by F1)", "",
           md(best[["threshold_s", "gate_version", "gate", "g", "pipeline_events", "matched", "precision", "recall", "f1"]]), "",
           "## Share of vehicle-involved events the gate calls 'different depth' (all thresholds)", "",
           "Whether these are false alarms is decided by the manual audit (step 10b).", "", md(flag), "",
           "## Events by pair type (all thresholds)", "", md(pt), "",
           "All numbers: `scores.csv`, `events_pipeline.csv`, `events_reference.csv`, `filtered_counts.csv`; figures: `figures/`."]
    (OUT / "report.md").write_text("\n".join(rep), encoding="utf-8")
    print("\n".join(rep))
    print("\nSTEP 10a DONE")


if __name__ == "__main__":
    main()
