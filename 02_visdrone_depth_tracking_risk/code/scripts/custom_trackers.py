"""
custom_trackers.py
Our own tracker variants, built on BoxMOT 25.0.0 (AGPL-3.0). Used by 13_track.py.

ByteTrackGMC  (tracker name in configs: bytetrack_gmc)   -  Experiment-matrix Step 15
    = BoxMOT's ByteTrack, unchanged, PLUS global camera-motion compensation (GMC).
    Every frame: estimate how the whole picture moved since the last frame (ECC, the same
    method BoT-SORT uses), then move every predicted track box by that motion BEFORE matching.
    Without GMC, a drone that turns or drifts makes all predicted boxes land in the wrong place.

    use_gmc: false  -> behaves EXACTLY like BoxMOT ByteTrack (sanity check: must give the
                       same scores as v2T11).
    Later (Step 9+), depth terms will be added to this same class, so ByteTrack, ByteTrack+GMC,
    ByteTrack+depth and ByteTrack+depth+GMC all come from ONE code base (clean ablation).

Kalman state of ByteTrack (BoxMOT): [x, y, a, h, vx, vy, va, vh]
    x, y = box centre, a = width/height, h = height, v* = their speeds.
The 2x3 camera-motion matrix M = [R | t] is applied as:
    centre  -> R @ centre + t      centre speed -> R @ speed
    height and its speed -> times the scale s = sqrt(|det R|)   (aspect ratio unchanged)
and the covariance is transformed with the same linear map.
"""
import numpy as np

from boxmot import ByteTrack
from boxmot.trackers.box.bytetrack.track import STrack, TrackState
from boxmot.trackers.common.association import AssociationStage, run_association_stage
from boxmot.trackers.common.motion.cmc import cmc_detection_boxes, create_cmc
from boxmot.trackers.common.tracking.lifecycle import joint_stracks, remove_duplicate_stracks, sub_stracks


def gmc_xyah(tracks, warp):
    """Move the Kalman state of ByteTrack tracks (xyah) by a 2x3 camera-motion matrix."""
    if warp is None or not tracks:
        return
    warp = np.asarray(warp, dtype=np.float64)
    if warp.shape == (3, 3):                       # homography -> use its affine part
        warp = warp[:2, :] / warp[2, 2]
    R, t = warp[:2, :2], warp[:2, 2]
    s = float(np.sqrt(abs(np.linalg.det(R)))) or 1.0
    T = np.eye(8)
    T[0:2, 0:2] = R
    T[4:6, 4:6] = R
    T[3, 3] = s
    T[7, 7] = s
    for tr in tracks:
        if getattr(tr, "mean", None) is None or getattr(tr, "covariance", None) is None:
            continue
        m = T @ tr.mean
        m[0:2] += t
        tr.mean = m
        tr.covariance = T @ tr.covariance @ T.T


class ByteTrackGMC(ByteTrack):
    """ByteTrack + optional global camera-motion compensation (GMC)."""

    def __init__(self, use_gmc: bool = True, cmc_method: str = "ecc", **kwargs):
        super().__init__(**kwargs)
        self.use_gmc = bool(use_gmc)
        self.cmc = create_cmc(cmc_method, enabled=self.use_gmc)
        self._requires_frame = bool(self._requires_frame or self.cmc is not None)
        self.last_warp = None

    def _apply_gmc(self, dets, img, tracks):
        self.last_warp = None
        if self.cmc is None:
            return
        if img is None:
            raise ValueError("bytetrack_gmc with use_gmc: true needs the video frames (img).")
        warp = self.cmc.apply(img, cmc_detection_boxes(dets, self.detection_layout))
        self.last_warp = warp
        gmc_xyah(tracks, warp)

    # ---- BoxMOT 25.0.0 ByteTrack._track_detections, unchanged except the GMC line (marked) ----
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

    def reset(self):
        super().reset()
        if self.cmc is not None:
            self.cmc.reset()
        self.last_warp = None
