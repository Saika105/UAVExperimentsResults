"""
depth_trackers.py  -  Step 7 of the depth project (VISDRONE_DEPTH_DECISIONS.md, decisions T1-T11).

ByteTrackGMCDepth = Mahdia's locked ByteTrackGMC (custom_trackers.py, BoxMOT 25.0.0), UNCHANGED, plus a depth term in
the two association stages that use the score-fused IoU cost (high-confidence boxes and unconfirmed tracks):

    cost = (1 - lambda) * base + lambda * min(|log D_track - log D_det| / tau, 1)

    base     = ByteTrack's own cost (IoU distance fused with the detection score), exactly as before
    D_det    = median depth of the whole detection box in this frame's depth map (0 = no depth -> ignored)
    D_track  = the track's smoothed depth: 0.6 * previous + 0.4 * depth of its box after each update
    Rules    : a pair IoU already rejects (base > match_thresh) stays rejected - depth can only re-rank or veto pairs
               IoU allows (T10); low-confidence boxes (second stage, IoU only) get no depth term (T11); if a depth is
               missing the cost is the base cost.
With lambda = 0 the class behaves EXACTLY like ByteTrackGMC (sanity check, decision T2).

Design options (step 7 v2, decisions T17-T19; the defaults reproduce the first design exactly):
    depth_mode        "all"       depth on every pair IoU allows (first design)
                      "ambiguous" depth only where a track has 2+ allowed boxes or a box has 2+ allowed tracks
    depth_norm        "raw"       depth as saved (first design)
                      "frame"     depth divided by the frame's median depth (removes whole-scene flicker)
    track_depth_from  "box"       track depth from the track's corrected box (first design)
                      "detection" track depth from the detection it was matched to in this frame
Design v3 (decisions T21-T24): depth_mode "cascade" = the published depth cascade matching (SparseTrack / DepthMOT):
    tracks (at their predicted boxes) and high-confidence detections get a depth from THIS frame - the mean depth along
    the bottom edge of the box (DepthMOT Eq. 13), or SparseTrack's pseudo-depth (image height - box bottom) when
    depth_source = "pseudo"; they are split into depth_levels evenly spaced levels, matched level by level from near to far
    with ByteTrack's own IoU cost and threshold; whatever stays unmatched is carried to the next level. depth_levels = 1
    is exactly ByteTrackGMC (sanity check).
"""
from types import SimpleNamespace

import numpy as np

from boxmot.trackers.box.bytetrack.track import STrack, TrackState
from boxmot.trackers.common.association import AssociationStage, run_association_stage
from boxmot.trackers.common.tracking.lifecycle import joint_stracks, remove_duplicate_stracks, sub_stracks
from custom_trackers import ByteTrackGMC


def box_xyxy(track):
    return np.asarray(track.xyxy, dtype=np.float64)[:4]


class ByteTrackGMCDepth(ByteTrackGMC):
    def __init__(self, depth_lambda: float = 0.0, depth_tau: float = 0.05, depth_ema_old: float = 0.6,
                 depth_mode: str = "all", depth_norm: str = "raw", track_depth_from: str = "box",
                 depth_levels: int = 3, depth_source: str = "map", **kwargs):
        super().__init__(**kwargs)
        self.depth_levels, self.depth_source = int(depth_levels), depth_source
        self.depth_lambda = float(depth_lambda)
        self.depth_tau = float(depth_tau)
        self.depth_ema_old = float(depth_ema_old)
        self.depth_mode, self.depth_norm, self.track_depth_from = depth_mode, depth_norm, track_depth_from
        self._dmap, self._sx, self._sy, self._fmed = None, 1.0, 1.0, 1.0
        self._det_depth = None                     # depth of every input detection of this frame (by det_ind)
        self.depth_changed_decisions = 0           # pairs whose allowed/rejected status depth changed (diagnostics)

    def set_depth_map(self, dmap, sx: float, sy: float):
        """dmap: this frame's saved depth map; sx, sy: depth-map pixels per image pixel."""
        self._dmap, self._sx, self._sy = dmap, float(sx), float(sy)
        if dmap is not None and self.depth_norm == "frame":
            v = dmap[dmap > 0]
            self._fmed = float(np.median(v)) if v.size else np.nan
        else:
            self._fmed = 1.0

    def _norm(self, d):
        return d / self._fmed if self.depth_norm == "frame" else d

    def _det_depth_of(self, det):
        i = int(getattr(det, "det_ind", -1))
        if self._det_depth is not None and 0 <= i < len(self._det_depth):
            return self._det_depth[i]
        return self._norm(self._box_depth(box_xyxy(det)))

    def _box_depth(self, xyxy):
        if self._dmap is None:
            return np.nan
        H, W = self._dmap.shape
        x1, y1, x2, y2 = xyxy * np.array([self._sx, self._sy, self._sx, self._sy])
        a, b = int(max(0, np.floor(x1))), int(max(0, np.floor(y1)))
        c, d = int(min(W, np.ceil(x2))), int(min(H, np.ceil(y2)))
        if c <= a or d <= b:
            return np.nan
        p = self._dmap[b:d, a:c]
        v = p[p > 0]
        return float(np.median(v)) if v.size else np.nan

    def _fused_association_cost(self, tracks, detections):
        base = super()._fused_association_cost(tracks, detections)
        if self.depth_lambda <= 0 or self._dmap is None or base.size == 0:
            return base
        dt = np.array([getattr(t, "depth_ema", np.nan) for t in tracks], dtype=np.float64)
        dd = np.array([self._det_depth_of(d) for d in detections], dtype=np.float64)
        with np.errstate(divide="ignore", invalid="ignore"):
            term = np.minimum(np.abs(np.log(dt)[:, None] - np.log(dd)[None, :]) / self.depth_tau, 1.0)
        comb = np.where(np.isfinite(term), (1 - self.depth_lambda) * base + self.depth_lambda * term, base)
        allowed = base <= self.match_thresh                      # T10: depth never creates a match IoU rejects
        use = allowed
        if self.depth_mode == "ambiguous":                       # T17: only where there is a real choice to make
            use = allowed & ((allowed.sum(1) >= 2)[:, None] | (allowed.sum(0) >= 2)[None, :])
        out = np.where(use, comb, base)
        self.depth_changed_decisions += int(((out <= self.match_thresh) != allowed).sum())
        return out.astype(base.dtype, copy=False)


    # ---------------------------------------------------------------- design v3: depth cascade matching
    def _bottom_edge_depth(self, xyxy, img_h):
        """Depth of a box for the cascade: pseudo-depth (SparseTrack) or mean depth along the box's bottom edge (DepthMOT)."""
        if self.depth_source == "pseudo":
            return float(img_h - xyxy[3])                      # lower in the image = nearer = smaller value
        if self._dmap is None:
            return np.nan
        H, W = self._dmap.shape
        x1, x2 = xyxy[0] * self._sx, xyxy[2] * self._sx
        yb = min(H - 1, max(0, int(np.floor(xyxy[3] * self._sy)) - 1))
        a, c = int(max(0, np.floor(x1))), int(min(W, np.ceil(x2)))
        if c <= a:
            return np.nan
        row = self._dmap[max(0, yb - 1):yb + 1, a:c]
        v = row[row > 0]
        return float(np.mean(v)) if v.size else np.nan

    def _cascade_first_stage(self, tracks, detections, img):
        stage = AssociationStage(name="bytetrack_high", cost=self._fused_association_cost, threshold=self.match_thresh)
        K = self.depth_levels
        if K <= 1 or not tracks or not detections:
            return run_association_stage(stage, tracks, detections)
        img_h = img.shape[0] if img is not None else 0
        td = np.array([self._bottom_edge_depth(box_xyxy(t), img_h) for t in tracks])
        dd = np.array([self._bottom_edge_depth(box_xyxy(d), img_h) for d in detections])
        allv = np.concatenate([td, dd])
        allv = allv[np.isfinite(allv)]
        if allv.size == 0 or allv.max() <= allv.min():
            return run_association_stage(stage, tracks, detections)
        edges = np.linspace(allv.min(), allv.max(), K + 1)[1:-1]
        lt = np.where(np.isfinite(td), np.digitize(td, edges), K - 1)      # missing depth -> last level
        ld = np.where(np.isfinite(dd), np.digitize(dd, edges), K - 1)
        matches, carry_t, carry_d = [], [], []
        for k in range(K):                                                   # near -> far
            ti = [i for i in range(len(tracks)) if lt[i] == k] + carry_t
            di = [j for j in range(len(detections)) if ld[j] == k] + carry_d
            if not ti or not di:
                carry_t, carry_d = ti, di
                continue
            r = run_association_stage(AssociationStage(name=f"depth_level_{k}", cost=self._fused_association_cost,
                                                       threshold=self.match_thresh),
                                      [tracks[i] for i in ti], [detections[j] for j in di])
            matches += [(ti[a], di[b]) for a, b in r.matches]
            carry_t = [ti[a] for a in r.unmatched_tracks]
            carry_d = [di[b] for b in r.unmatched_dets]
        plain = run_association_stage(stage, tracks, detections)                # diagnostics only: what IoU alone matches
        self.depth_changed_decisions += len(set(map(tuple, plain.matches)) ^ set(matches))
        return SimpleNamespace(matches=matches, unmatched_tracks=carry_t, unmatched_dets=carry_d)

    # ---- Mahdia's ByteTrackGMC._track_detections (custom_trackers.py), copied unchanged except the first association
    #      stage, which becomes depth cascade matching when depth_mode == 'cascade' (design v3, T21-T24) ----
    def _track_detections(self, dets, img=None, embs=None, masks=None):
        all_dets = dets
        batch = self._make_detection_batch(dets, embs=embs, masks=masks)
        self.frame_count += 1
        activated_starcks, refind_stracks, lost_stracks, removed_stracks = [], [], [], []
        high_batch, second_batch = batch.split_by_confidence(high_thresh=self.track_thresh, low_thresh=self.min_conf)
        dets_second = second_batch.as_indexed_detections(dtype=dets.dtype)
        dets = high_batch.as_indexed_detections(dtype=dets.dtype)

        detections = [STrack(d, max_obs=self.max_obs, id_allocator=self.id_allocator, is_obb=self.is_obb)
                      for d in dets] if len(dets) > 0 else []

        unconfirmed, tracked_stracks = [], []
        for track in self.active_tracks:
            (tracked_stracks if track.is_activated else unconfirmed).append(track)

        strack_pool = joint_stracks(tracked_stracks, self.lost_stracks)
        STrack.multi_predict(strack_pool, dt=self._prediction_dt)
        self._apply_gmc(all_dets, img, strack_pool + unconfirmed)          # <-- GMC (new)

        if self.depth_mode == "cascade":                                    # <-- depth cascade (v3)
            first = self._cascade_first_stage(strack_pool, detections, img)
        else:
            first = run_association_stage(
                AssociationStage(name="bytetrack_high", cost=self._fused_association_cost, threshold=self.match_thresh),
                strack_pool, detections)
        for itracked, idet in first.matches:
            track, det = strack_pool[itracked], detections[idet]
            if track.state == TrackState.Tracked:
                track.update(det, self.frame_count)
                activated_starcks.append(track)
            else:
                track.re_activate(det, self.frame_count, new_id=False)
                refind_stracks.append(track)
        u_track, u_detection = first.unmatched_tracks, first.unmatched_dets

        detections_second = [STrack(d, max_obs=self.max_obs, id_allocator=self.id_allocator, is_obb=self.is_obb)
                             for d in dets_second] if len(dets_second) > 0 else []
        r_tracked = [strack_pool[i] for i in u_track if strack_pool[i].state == TrackState.Tracked]
        second = run_association_stage(
            AssociationStage(name="bytetrack_low", cost=self.association_distance, threshold=0.5),
            r_tracked, detections_second)
        for itracked, idet in second.matches:
            track, det = r_tracked[itracked], detections_second[idet]
            if track.state == TrackState.Tracked:
                track.update(det, self.frame_count)
                activated_starcks.append(track)
            else:
                track.re_activate(det, self.frame_count, new_id=False)
                refind_stracks.append(track)
        for it in second.unmatched_tracks:
            track = r_tracked[it]
            if not track.state == TrackState.Lost:
                track.mark_lost()
                lost_stracks.append(track)

        detections = [detections[i] for i in u_detection]
        unc = run_association_stage(
            AssociationStage(name="bytetrack_unconfirmed", cost=self._fused_association_cost, threshold=0.7),
            unconfirmed, detections)
        for itracked, idet in unc.matches:
            unconfirmed[itracked].update(detections[idet], self.frame_count)
            activated_starcks.append(unconfirmed[itracked])
        for it in unc.unmatched_tracks:
            unconfirmed[it].mark_removed()
            removed_stracks.append(unconfirmed[it])

        for inew in unc.unmatched_dets:
            track = detections[inew]
            if track.conf < self.det_thresh:
                continue
            track.activate(self.kalman_filter, self.frame_count)
            activated_starcks.append(track)
        for track in self.lost_stracks:
            if self.frame_count - track.end_frame > self.max_time_lost:
                track.mark_removed()
                removed_stracks.append(track)

        self.active_tracks = [t for t in self.active_tracks if t.state == TrackState.Tracked]
        self.active_tracks = joint_stracks(self.active_tracks, activated_starcks)
        self.active_tracks = joint_stracks(self.active_tracks, refind_stracks)
        self.lost_stracks = sub_stracks(self.lost_stracks, self.active_tracks)
        self.lost_stracks.extend(lost_stracks)
        self.lost_stracks = sub_stracks(self.lost_stracks, self.removed_stracks)
        self.removed_stracks.extend(removed_stracks)
        self.active_tracks, self.lost_stracks = remove_duplicate_stracks(self.active_tracks, self.lost_stracks)
        output_stracks = [t for t in self.active_tracks if t.is_activated]
        return self.format_outputs(output_stracks, dtype=np.float32)

    def update(self, dets, img=None, *args, **kwargs):
        self._det_depth = None
        if self._dmap is not None and self.depth_lambda > 0 and dets is not None and len(dets):
            self._det_depth = np.array([self._norm(self._box_depth(np.asarray(r[:4], np.float64))) for r in dets])
        out = super().update(dets, img, *args, **kwargs)
        if self._dmap is not None:
            a = self.depth_ema_old
            for t in self.active_tracks:
                if t.end_frame == self.frame_count:              # updated in this frame
                    if self.track_depth_from == "detection" and self._det_depth is not None \
                            and 0 <= int(getattr(t, "det_ind", -1)) < len(self._det_depth):
                        d = self._det_depth[int(t.det_ind)]       # T19: the depth of the matched detection
                    else:
                        d = self._norm(self._box_depth(box_xyxy(t)))
                    if np.isfinite(d) and d > 0:
                        prev = getattr(t, "depth_ema", np.nan)
                        t.depth_ema = d if not np.isfinite(prev) else a * prev + (1 - a) * d
        return out

    def reset(self):
        super().reset()
        self._dmap, self._det_depth = None, None
        self.depth_changed_decisions = 0
