# Handover: what we give each other (UAV depth-aware tracking + collision risk)

*Written 26 Oct 2026 (updated: altitude split moved to Mahdia). Two people: **Mahdia** (detection + tracking, done and
locked; later the altitude split, extra tests and packaging) and **Saika** (depth, tracking-with-depth, collision risk, ablations).*

## Who does which step

| # | Step | Who | Status |
|---|---|---|---|
| 1 | YOLO detector trained (YOLO26s, D04) | Mahdia | ✅ done |
| 2 | Trackers tuned on val, ByteTrack + GMC chosen, all locked | Mahdia | ✅ done |
| 3 | Depth model comparison on AerialMetric | Saika | ✅ done |
| 4 | Pick the 3 best depth models | Saika | next |
| 5 | Run the 3 depth models on VisDrone val + test-dev frames, save depth maps | Saika | |
| 6 | Per-box depth test on ground-truth tracks (box region, raw vs smoothed) | Saika | |
| 7 | Add depth to ByteTrack + GMC, tune λ / τ / smoothing on val | Saika | needs Part A |
| 8 | Add the best depth to OC-SORT, StrongSORT, BoT-SORT | Saika | needs Part A |
| 9 | Final test-dev run, once | Saika | needs Part A |
| 10 | Collision risk (with vs without depth) | Saika | needs Part A |
| 11 | Ablations (λ, depth gate, depth model, persistence) | Saika | |
| 12 | Altitude split analysis (`VISDRONE_ALTITUDE_SPLIT_GUIDE.md`) | **Mahdia** | cells 1–3 now; cells 4–6 need B4 |
| 13 | Extra tests: UAVDT (no retraining / re-tuning), hard cases, speed test | **Mahdia** | needs Part B |
| 14 | Package everything as a Python library | **Mahdia** | needs Part B |

Rules both of us keep: only YOLO is fine-tuned; trackers are tuned on val only; depth models are used zero-shot;
test-dev is used once; nothing locked is changed.

---

## Part A — Mahdia gives Saika (needed from step 7)

| # | What | Exact content | Needed for |
|---|---|---|---|
| A1 | **Saved YOLO detections `DET05_D04`** | one file per sequence, val (7) + test-dev (17); state the format (columns, coordinate system, score threshold, class ids for the 3 classes) | 7–10 |
| A2 | **Detector record** | D04 weights file, training config, input size (1280), class mapping (pedestrian / vehicle / cyclist), confidence threshold used when saving | reproducibility, 13–14 |
| A3 | **Tracker code** | `scripts/custom_trackers.py` (ByteTrack + GMC) + BoxMOT version; ReID weights if StrongSORT / BoT-SORT use them | 7, 8 |
| A4 | **Locked tracker settings** | the exact final settings of ByteTrack + GMC, ByteTrack, OC-SORT, StrongSORT, BoT-SORT, BoT-SORT w/o ReID (YAML or JSON), incl. the GMC (ECC) parameters | 7, 8 |
| A5 | **TrackEval setup** | TrackEval version / commit and the evaluation script + config for **both** protocols (main: 3 classes; standard: 5 classes), IoU ≥ 0.5, how ignored regions are removed | 7–9 |
| A6 | **Baseline scores** | for every tracker: val and test-dev **combined** HOTA, IDF1, MOTA, ID switches (+ the 95% ranges already reported), **and the same per sequence** | 9 |
| A7 | **Baseline output tracks** | ByteTrack + GMC result files (MOT format, one per sequence), val + test-dev — the "without depth" version | 10 |
| A8 | **Data split + folder layout** | the 55 / 7 / 17 sequence lists, VisDrone folder structure, frame rate per sequence if known | 5–11 |
| A9 | **Environment** | Python + package versions (`pip freeze`), GPU used for the FPS numbers (RTX 3050) | speed comparison, 13–14 |
| A10 | **Notes** | progress note, experiment matrix, anything decided while tuning (one-setting-at-a-time results) | report |

---

## Part B — Saika gives Mahdia (as each part is finished)

For the altitude split (step 12), B4's **per-sequence** scores are the key item.

| # | What | Exact content | When | Needed for |
|---|---|---|---|---|
| B1 | **Depth benchmark result** | top 3 models with AerialMetric scores (Oblique / Decoupled), speed, exact version (pinned commit), metric or relative, needs camera or not; tables + figures; decision log | after step 4 | report, 13–14 |
| B2 | **VisDrone depth maps** | for the 3 models, val + test-dev, with the format (resolution, data type, metric or relative) | after step 5 | 13 |
| B3 | **Depth-aware tracker** | code + locked settings (λ, τ, smoothing, box region) for ByteTrack + GMC and the other trackers | after steps 7–8 | 13–14 |
| B4 | **Tracking results with depth** | val + test-dev, combined and **per sequence** (HOTA, IDF1, ID switches), same protocols as A5, + output tracks | after step 9 | **12**, 13, report |
| B5 | **Collision-risk stage** | code + config (thresholds, persistence), risk events with and without depth, the reference events used and how they were made, precision / recall / F1 | after step 10 | 13–14 |
| B6 | **Ablations** | tables, figures, per-sequence results | after step 11 | report |
| B7 | **Final code repository** | all code, configs, `.env.example`, README, `requirements.txt`, the list of model licences (some depth models are research-only, so the package must download weights, not include them) | after step 11 | 14 |

---

## How we hand things over

- **One folder per handover** (e.g. `handover_A_2026-10-xx`) on Google Drive, with a short `README.md` inside: what is in it,
  the format of each file, which code / settings produced it, and the date.
- **Checksums:** a `SHA256SUMS.txt` in each folder, so the receiver can confirm nothing broke in the transfer
  (supervisor's Training Guide §25–26).
- **Tracks and detections in MOT format:** `frame, id, x, y, w, h, score, class, -1, -1` (state if different).
- **Large files** (depth maps, detections) as one zip per split, not thousands of loose files.
- **Never change the other person's locked files.** If something must change, write it down and tell the other person first.

## What to ask Mahdia for right now

A1, A3, A4, A5, A6 and A7 — everything needed to start step 7. A2, A8, A9 and A10 can follow.
