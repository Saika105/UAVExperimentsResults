# Depth-aware multi-object tracking and collision-risk detection on VisDrone: full experimental report

*Steps 5–11 and 10c of the UAV project (Saika), after the depth models were chosen on AerialMetric (that benchmark has its own report). Every table below is embedded from a saved result file and every figure is the saved figure file; nothing is typed by hand. Generated 2026-11-07 13:16 by `scripts/28_full_report.py`. The reasons behind every decision, every problem met and every fix are in `VISDRONE_DEPTH_DECISIONS.md` (version history v1–v64).*

---

## 0. The result in six sentences

1. **Depth maps** for all VisDrone val, test-dev and train frames (33,682 frames × 3 models: MoGe-2-Aerial, UniK3D,
   DA3 Mono) were produced without failures and pass all plausibility checks (§2).
2. **On true boxes, depth separates ~80% of neighbouring objects** and is stable from frame to frame (~1%); DA3 Mono with the
   whole box is best, MoGe-2-Aerial weakest (§3).
3. **Depth does not improve Mahdia's ByteTrack + camera-motion compensation (GMC)** in any of three designs, on val or
   test-dev; the published depth-cascade design (DepthMOT / SparseTrack) significantly increases ID switches (§4–5).
4. **Without GMC, depth gives a small, real gain** (test-dev: +0.10 HOTA, +0.19 IDF1 significant, −64 ID switches) — GMC
   already covers most of what depth can do for association (§6).
5. **For collision risk**, the image-plane rule v3 is ~85% false alarms (vehicle pairs) / 71–80% (two-wheeler pairs) in blind
   manual audits; a **depth-difference gate** looked excellent on val but lost 38% of real conflicts on test-dev (§7–8).
6. **A depth range filter** (ignore objects farther than 60 m, MoGe-2-Aerial) removes 26% (val) / 58% (test-dev) of false
   alarms while losing 5% / 11% of real conflicts and beats a depth-free box-size rule — the first depth use that holds on
   both splits (§9).

---

## 1. Setting: data, baseline, protocols

- **Data:** VisDrone2019-MOT val (7 videos, 2,846 frames), test-dev (17 videos, 6,635 frames), train (56 videos, only for
  depth-only checks in steps 5–6 because the detector was trained on it).
- **Baseline (Mahdia, handover A, verified 30 / 30):** YOLO26s detector D04, ByteTrack + GMC (v2G14, locked); plain ByteTrack
  without GMC (v2T11). Re-run on this PC: val main HOTA 51.942 / IDF1 66.661 / 156 ID switches; test-dev 49.562 / 63.074 /
  604 (standard protocol 51.458 / 65.474 / 572) — identical to the handover.
- **Protocols:** *main* (her evaluation: road users, ignore regions) and *standard* VisDrone; TrackEval.
- **Rules:** tune on val only, test-dev once per question; resumable code; every figure from saved results.


## 2. Step 5 — depth maps for every frame

Three depth models chosen on AerialMetric: **MoGe-2-Aerial** (best metric depth), **UniK3D** (metric), **DA3 Mono**
(relative). Saved at 960 px width, float16 (`.npz`), depth 0 = no depth. Quality checks: frame-to-frame flicker, the
"lower in the image = nearer" check, agreement between models, median depth.

*Source: `D:/VisDrone_Depth/qc/qc_report.md`*


No depth ground truth exists for VisDrone: these numbers check completeness, speed, stability and plausibility. Accuracy comes from the AerialMetric benchmark.

##### Per model

| model | kind | frames done | failed | ms / frame (median) | median depth | flicker (median over sequences) | y-check rho (median) | sequences with rho < -0.3 |
|---|---|---|---|---|---|---|---|---|
| moge2_aerial | metric | 9,481 / 9,481 | 0 | 290 | 30.9 | 1.0% | -0.95 | 24 / 24 |
| unik3d | metric | 9,481 / 9,481 | 0 | 188 | 34.4 | 0.8% | -0.95 | 24 / 24 |
| da3_mono | relative_depth | 9,481 / 9,481 | 0 | 78 | 1.1 | 0.5% | -0.97 | 24 / 24 |

##### Agreement between models (Spearman rho on 96 px thumbnails, median over sampled frames)

| pair | val | test-dev |
|---|---|---|
| moge2_aerial vs da3_mono | 0.83 | 0.99 |
| moge2_aerial vs unik3d | 0.84 | 1.00 |
| unik3d vs da3_mono | 0.99 | 1.00 |

Per sequence: `per_sequence.csv`; figures: `figures/`.

How to read: flicker = typical change of the whole-image median depth from one frame to the next (part of it is real camera motion, the rest is model noise; smoothing in step 6/7 targets it). y-check: negative = objects lower in the image are nearer, as expected for an oblique camera; near 0 for top-down sequences.

**Figure 1. `vd_fig1_examples`** (step5_qc)

![vd_fig1_examples](report_assets/step5_qc/vd_fig1_examples.png)

*Original: `D:/VisDrone_Depth/qc/figures/vd_fig1_examples.png`; PDF: `D:/VisDrone_Depth/qc/figures/vd_fig1_examples.pdf`; plotted numbers: `D:/VisDrone_Depth/qc/figures/vd_fig1_examples.csv`*

**Figure 2. `vd_fig2_flicker_and_ycheck`** (step5_qc)

![vd_fig2_flicker_and_ycheck](report_assets/step5_qc/vd_fig2_flicker_and_ycheck.png)

*Original: `D:/VisDrone_Depth/qc/figures/vd_fig2_flicker_and_ycheck.png`; PDF: `D:/VisDrone_Depth/qc/figures/vd_fig2_flicker_and_ycheck.pdf`; plotted numbers: `D:/VisDrone_Depth/qc/figures/vd_fig2_flicker_and_ycheck.csv`*


## 3. Step 6 — depth on ground-truth boxes (val)

Question: without any tracker, is depth stable over time and does it separate neighbouring objects? Tested on the
true VisDrone boxes: 3 models × 4 box regions (bottom centre, centre, bottom strip, whole box) × raw / smoothed depth;
val first, train as confirmation (never test-dev).

*Source: `D:/VisDrone_Depth/step6/val/report.md`*


Ground-truth boxes and tracks; heavily occluded boxes excluded. jump % = typical depth change of the same object between consecutive frames (raw / after removing whole-scene changes / smoothed). match error % = how far a new box's depth is from its track's smoothed depth (what the tracker compares). separable % tracker = share of neighbouring object pairs whose depth difference is larger than 2.0 x the match error (higher = depth can tell them apart in the tracker); separable % raw uses the raw jump instead. no depth % = region without valid depth.

##### Model x region (sorted by separable % tracker)

| model | region | jump % frame-normalised | match error % | jump % raw | jump % smoothed | separable % raw | separable % tracker | no depth % | EMA vs raw (log) |
|---|---|---|---|---|---|---|---|---|---|
| da3_mono | whole_box | 0.81 | 1.22 | 0.87 | 0.49 | 85.73 | 81.36 | 0.00 | 0.01 |
| da3_mono | centre | 0.96 | 1.35 | 1.02 | 0.54 | 83.35 | 78.90 | 0.00 | 0.01 |
| da3_mono | bottom_strip | 0.70 | 1.16 | 0.78 | 0.46 | 82.66 | 77.97 | 0.00 | 0.01 |
| da3_mono | bottom_centre | 0.73 | 1.17 | 0.80 | 0.47 | 82.50 | 77.35 | 0.00 | 0.01 |
| unik3d | whole_box | 0.55 | 1.09 | 0.86 | 0.43 | 78.30 | 75.95 | 0.00 | 0.01 |
| unik3d | centre | 0.63 | 1.12 | 0.89 | 0.45 | 78.31 | 75.85 | 0.00 | 0.01 |
| moge2_aerial | whole_box | 0.56 | 1.24 | 1.08 | 0.49 | 75.77 | 73.59 | 0.00 | 0.01 |
| moge2_aerial | centre | 0.64 | 1.27 | 1.11 | 0.50 | 75.85 | 73.24 | 0.00 | 0.01 |
| unik3d | bottom_centre | 0.53 | 1.04 | 0.83 | 0.41 | 75.73 | 72.93 | 0.00 | 0.01 |
| unik3d | bottom_strip | 0.51 | 1.02 | 0.81 | 0.41 | 75.38 | 72.62 | 0.00 | 0.01 |
| moge2_aerial | bottom_centre | 0.53 | 1.23 | 1.07 | 0.49 | 73.31 | 70.48 | 0.00 | 0.01 |
| moge2_aerial | bottom_strip | 0.50 | 1.21 | 1.05 | 0.48 | 72.79 | 70.43 | 0.00 | 0.01 |

**Best combination on val: da3_mono + whole_box** (separable 81.4% in tracker style, match error 1.22%).

##### Match error % by distance band (median, MoGe-2-Aerial metres)

| model | region | variant | 0-20 m | 20-40 m | 40-80 m | 80-1000 m |
|---|---|---|---|---|---|---|
| da3_mono | bottom_centre | match error | 2.24 | 1.22 | 1.02 | 1.17 |
| da3_mono | bottom_strip | match error | 2.28 | 1.16 | 0.97 | 1.14 |
| da3_mono | centre | match error | 2.37 | 1.47 | 1.33 | 1.19 |
| da3_mono | whole_box | match error | 2.22 | 1.29 | 1.09 | 1.16 |
| moge2_aerial | bottom_centre | match error | 1.56 | 1.19 | 1.24 | 1.22 |
| moge2_aerial | bottom_strip | match error | 1.56 | 1.18 | 1.19 | 1.11 |
| moge2_aerial | centre | match error | 1.77 | 1.23 | 1.26 | 1.36 |
| moge2_aerial | whole_box | match error | 1.43 | 1.18 | 1.17 | 1.27 |
| unik3d | bottom_centre | match error | 1.56 | 1.23 | 0.99 | 1.16 |
| unik3d | bottom_strip | match error | 1.61 | 1.20 | 0.97 | 1.15 |
| unik3d | centre | match error | 1.33 | 1.31 | 1.13 | 1.35 |
| unik3d | whole_box | match error | 1.43 | 1.23 | 1.01 | 1.22 |

##### Match error % by class

| model | region | variant | cyclist | pedestrian | vehicle |
|---|---|---|---|---|---|
| da3_mono | bottom_centre | match error | 1.07 | 0.98 | 1.29 |
| da3_mono | bottom_strip | match error | 1.06 | 0.98 | 1.23 |
| da3_mono | centre | match error | 1.19 | 1.23 | 1.35 |
| da3_mono | whole_box | match error | 1.11 | 1.06 | 1.27 |
| moge2_aerial | bottom_centre | match error | 1.15 | 1.08 | 1.36 |
| moge2_aerial | bottom_strip | match error | 1.12 | 1.07 | 1.31 |
| moge2_aerial | centre | match error | 1.18 | 1.21 | 1.36 |
| moge2_aerial | whole_box | match error | 1.13 | 1.14 | 1.35 |
| unik3d | bottom_centre | match error | 1.09 | 0.99 | 1.19 |
| unik3d | bottom_strip | match error | 1.07 | 0.98 | 1.18 |
| unik3d | centre | match error | 1.12 | 1.15 | 1.21 |
| unik3d | whole_box | match error | 1.09 | 1.03 | 1.22 |

Every table: `tables/`; every figure with its numbers: `figures/`; list of all outputs: `OUTPUTS.md`.

**Figure 3. `s6_fig1_separable_and_match_error`** (step6_val)

![s6_fig1_separable_and_match_error](report_assets/step6_val/s6_fig1_separable_and_match_error.png)

*Original: `D:/VisDrone_Depth/step6/val/figures/s6_fig1_separable_and_match_error.png`; PDF: `D:/VisDrone_Depth/step6/val/figures/s6_fig1_separable_and_match_error.pdf`; plotted numbers: `D:/VisDrone_Depth/step6/val/figures/s6_fig1_separable_and_match_error.csv`*

**Figure 4. `s6_fig2_raw_vs_smoothed`** (step6_val)

![s6_fig2_raw_vs_smoothed](report_assets/step6_val/s6_fig2_raw_vs_smoothed.png)

*Original: `D:/VisDrone_Depth/step6/val/figures/s6_fig2_raw_vs_smoothed.png`; PDF: `D:/VisDrone_Depth/step6/val/figures/s6_fig2_raw_vs_smoothed.pdf`; plotted numbers: `D:/VisDrone_Depth/step6/val/figures/s6_fig2_raw_vs_smoothed.csv`*

**Figure 5. `s6_fig3_match_error_by_distance`** (step6_val)

![s6_fig3_match_error_by_distance](report_assets/step6_val/s6_fig3_match_error_by_distance.png)

*Original: `D:/VisDrone_Depth/step6/val/figures/s6_fig3_match_error_by_distance.png`; PDF: `D:/VisDrone_Depth/step6/val/figures/s6_fig3_match_error_by_distance.pdf`; plotted numbers: `D:/VisDrone_Depth/step6/val/figures/s6_fig3_match_error_by_distance.csv`*

**Figure 6. `s6_fig4_match_error_by_class`** (step6_val)

![s6_fig4_match_error_by_class](report_assets/step6_val/s6_fig4_match_error_by_class.png)

*Original: `D:/VisDrone_Depth/step6/val/figures/s6_fig4_match_error_by_class.png`; PDF: `D:/VisDrone_Depth/step6/val/figures/s6_fig4_match_error_by_class.pdf`; plotted numbers: `D:/VisDrone_Depth/step6/val/figures/s6_fig4_match_error_by_class.csv`*

**Figure 7. `s6_fig5_separable_per_video`** (step6_val)

![s6_fig5_separable_per_video](report_assets/step6_val/s6_fig5_separable_per_video.png)

*Original: `D:/VisDrone_Depth/step6/val/figures/s6_fig5_separable_per_video.png`; PDF: `D:/VisDrone_Depth/step6/val/figures/s6_fig5_separable_per_video.pdf`; plotted numbers: `D:/VisDrone_Depth/step6/val/figures/s6_fig5_separable_per_video.csv`*

**Figure 8. `s6_fig6_example_tracks`** (step6_val)

![s6_fig6_example_tracks](report_assets/step6_val/s6_fig6_example_tracks.png)

*Original: `D:/VisDrone_Depth/step6/val/figures/s6_fig6_example_tracks.png`; PDF: `D:/VisDrone_Depth/step6/val/figures/s6_fig6_example_tracks.pdf`; plotted numbers: `D:/VisDrone_Depth/step6/val/figures/s6_fig6_example_tracks.csv`*

Full result files (every row; too long to print here):

- `D:/VisDrone_Depth/step6/val/tables/A_stability_detail.csv`
- `D:/VisDrone_Depth/step6/val/tables/B_separation_per_sequence.csv`
- `D:/VisDrone_Depth/step6/val/tables/C_missing_and_lag.csv`
- `D:/VisDrone_Depth/step6/val/tables/E_jump_by_class.csv`
- `D:/VisDrone_Depth/step6/val/tables/E_jump_by_distance.csv`
- `D:/VisDrone_Depth/step6/val/tables/E_separable_per_sequence.csv`
- `D:/VisDrone_Depth/step6/val/tables/summary.csv`


### 3. Step 6 — depth on ground-truth boxes (train)

Same analysis on the 56 train videos (confirmation).

*Source: `D:/VisDrone_Depth/step6/train/report.md`*


Ground-truth boxes and tracks; heavily occluded boxes excluded. jump % = typical depth change of the same object between consecutive frames (raw / after removing whole-scene changes / smoothed). match error % = how far a new box's depth is from its track's smoothed depth (what the tracker compares). separable % tracker = share of neighbouring object pairs whose depth difference is larger than 2.0 x the match error (higher = depth can tell them apart in the tracker); separable % raw uses the raw jump instead. no depth % = region without valid depth.

##### Model x region (sorted by separable % tracker)

| model | region | jump % frame-normalised | match error % | jump % raw | jump % smoothed | separable % raw | separable % tracker | no depth % | EMA vs raw (log) |
|---|---|---|---|---|---|---|---|---|---|
| da3_mono | whole_box | 0.75 | 1.21 | 0.76 | 0.49 | 88.59 | 84.34 | 0.00 | 0.01 |
| da3_mono | centre | 0.82 | 1.30 | 0.87 | 0.52 | 87.94 | 83.59 | 0.00 | 0.01 |
| da3_mono | bottom_strip | 0.70 | 1.17 | 0.72 | 0.46 | 87.05 | 82.32 | 0.00 | 0.01 |
| da3_mono | bottom_centre | 0.73 | 1.24 | 0.76 | 0.49 | 87.11 | 82.22 | 0.00 | 0.01 |
| unik3d | whole_box | 0.51 | 1.05 | 0.80 | 0.42 | 84.14 | 81.21 | 0.00 | 0.01 |
| unik3d | centre | 0.55 | 1.13 | 0.84 | 0.45 | 83.62 | 80.72 | 0.00 | 0.01 |
| moge2_aerial | whole_box | 0.50 | 1.24 | 0.99 | 0.49 | 81.79 | 79.09 | 0.00 | 0.01 |
| unik3d | bottom_strip | 0.48 | 1.04 | 0.80 | 0.41 | 81.98 | 78.90 | 0.00 | 0.01 |
| unik3d | bottom_centre | 0.51 | 1.06 | 0.81 | 0.42 | 82.00 | 78.82 | 0.00 | 0.01 |
| moge2_aerial | centre | 0.56 | 1.28 | 1.03 | 0.51 | 81.30 | 78.46 | 0.00 | 0.01 |
| moge2_aerial | bottom_strip | 0.49 | 1.24 | 1.00 | 0.49 | 79.16 | 76.32 | 0.00 | 0.01 |
| moge2_aerial | bottom_centre | 0.55 | 1.27 | 1.02 | 0.50 | 79.09 | 76.04 | 0.00 | 0.01 |

**Best combination on train: da3_mono + whole_box** (separable 84.3% in tracker style, match error 1.21%).

##### Match error % by distance band (median, MoGe-2-Aerial metres)

| model | region | variant | 0-20 m | 20-40 m | 40-80 m | 80-1000 m |
|---|---|---|---|---|---|---|
| da3_mono | bottom_centre | match error | 3.77 | 1.66 | 1.04 | 1.02 |
| da3_mono | bottom_strip | match error | 3.79 | 1.63 | 1.03 | 0.99 |
| da3_mono | centre | match error | 3.21 | 1.65 | 1.16 | 1.09 |
| da3_mono | whole_box | match error | 2.77 | 1.55 | 1.05 | 1.03 |
| moge2_aerial | bottom_centre | match error | 2.68 | 1.39 | 1.14 | 1.05 |
| moge2_aerial | bottom_strip | match error | 2.57 | 1.38 | 1.12 | 1.03 |
| moge2_aerial | centre | match error | 2.50 | 1.46 | 1.24 | 1.08 |
| moge2_aerial | whole_box | match error | 2.24 | 1.36 | 1.13 | 1.02 |
| unik3d | bottom_centre | match error | 2.35 | 1.25 | 0.99 | 0.90 |
| unik3d | bottom_strip | match error | 2.40 | 1.21 | 0.97 | 0.89 |
| unik3d | centre | match error | 1.93 | 1.27 | 1.04 | 0.94 |
| unik3d | whole_box | match error | 1.86 | 1.22 | 0.98 | 0.90 |

##### Match error % by class

| model | region | variant | cyclist | pedestrian | vehicle |
|---|---|---|---|---|---|
| da3_mono | bottom_centre | match error | 1.23 | 1.02 | 1.17 |
| da3_mono | bottom_strip | match error | 1.18 | 0.97 | 1.15 |
| da3_mono | centre | match error | 1.24 | 1.18 | 1.22 |
| da3_mono | whole_box | match error | 1.19 | 1.04 | 1.16 |
| moge2_aerial | bottom_centre | match error | 1.24 | 1.09 | 1.18 |
| moge2_aerial | bottom_strip | match error | 1.22 | 1.07 | 1.15 |
| moge2_aerial | centre | match error | 1.23 | 1.18 | 1.16 |
| moge2_aerial | whole_box | match error | 1.17 | 1.06 | 1.12 |
| unik3d | bottom_centre | match error | 1.04 | 0.95 | 1.02 |
| unik3d | bottom_strip | match error | 1.04 | 0.94 | 1.00 |
| unik3d | centre | match error | 1.09 | 1.02 | 1.00 |
| unik3d | whole_box | match error | 1.06 | 0.97 | 0.99 |

Every table: `tables/`; every figure with its numbers: `figures/`; list of all outputs: `OUTPUTS.md`.

**Figure 9. `s6_fig1_separable_and_match_error`** (step6_train)

![s6_fig1_separable_and_match_error](report_assets/step6_train/s6_fig1_separable_and_match_error.png)

*Original: `D:/VisDrone_Depth/step6/train/figures/s6_fig1_separable_and_match_error.png`; PDF: `D:/VisDrone_Depth/step6/train/figures/s6_fig1_separable_and_match_error.pdf`; plotted numbers: `D:/VisDrone_Depth/step6/train/figures/s6_fig1_separable_and_match_error.csv`*

**Figure 10. `s6_fig2_raw_vs_smoothed`** (step6_train)

![s6_fig2_raw_vs_smoothed](report_assets/step6_train/s6_fig2_raw_vs_smoothed.png)

*Original: `D:/VisDrone_Depth/step6/train/figures/s6_fig2_raw_vs_smoothed.png`; PDF: `D:/VisDrone_Depth/step6/train/figures/s6_fig2_raw_vs_smoothed.pdf`; plotted numbers: `D:/VisDrone_Depth/step6/train/figures/s6_fig2_raw_vs_smoothed.csv`*

**Figure 11. `s6_fig3_match_error_by_distance`** (step6_train)

![s6_fig3_match_error_by_distance](report_assets/step6_train/s6_fig3_match_error_by_distance.png)

*Original: `D:/VisDrone_Depth/step6/train/figures/s6_fig3_match_error_by_distance.png`; PDF: `D:/VisDrone_Depth/step6/train/figures/s6_fig3_match_error_by_distance.pdf`; plotted numbers: `D:/VisDrone_Depth/step6/train/figures/s6_fig3_match_error_by_distance.csv`*

**Figure 12. `s6_fig4_match_error_by_class`** (step6_train)

![s6_fig4_match_error_by_class](report_assets/step6_train/s6_fig4_match_error_by_class.png)

*Original: `D:/VisDrone_Depth/step6/train/figures/s6_fig4_match_error_by_class.png`; PDF: `D:/VisDrone_Depth/step6/train/figures/s6_fig4_match_error_by_class.pdf`; plotted numbers: `D:/VisDrone_Depth/step6/train/figures/s6_fig4_match_error_by_class.csv`*

**Figure 13. `s6_fig5_separable_per_video`** (step6_train)

![s6_fig5_separable_per_video](report_assets/step6_train/s6_fig5_separable_per_video.png)

*Original: `D:/VisDrone_Depth/step6/train/figures/s6_fig5_separable_per_video.png`; PDF: `D:/VisDrone_Depth/step6/train/figures/s6_fig5_separable_per_video.pdf`; plotted numbers: `D:/VisDrone_Depth/step6/train/figures/s6_fig5_separable_per_video.csv`*

**Figure 14. `s6_fig6_example_tracks`** (step6_train)

![s6_fig6_example_tracks](report_assets/step6_train/s6_fig6_example_tracks.png)

*Original: `D:/VisDrone_Depth/step6/train/figures/s6_fig6_example_tracks.png`; PDF: `D:/VisDrone_Depth/step6/train/figures/s6_fig6_example_tracks.pdf`; plotted numbers: `D:/VisDrone_Depth/step6/train/figures/s6_fig6_example_tracks.csv`*

Full result files (every row; too long to print here):

- `D:/VisDrone_Depth/step6/train/tables/A_stability_detail.csv`
- `D:/VisDrone_Depth/step6/train/tables/B_separation_per_sequence.csv`
- `D:/VisDrone_Depth/step6/train/tables/C_missing_and_lag.csv`
- `D:/VisDrone_Depth/step6/train/tables/E_jump_by_class.csv`
- `D:/VisDrone_Depth/step6/train/tables/E_jump_by_distance.csv`
- `D:/VisDrone_Depth/step6/train/tables/E_separable_per_sequence.csv`
- `D:/VisDrone_Depth/step6/train/tables/summary.csv`


## 4. Step 7 — depth inside ByteTrack + GMC (val)

All three designs keep Mahdia's locked settings; only the depth term is added. Each grid starts with a sanity check (depth off = her tracks byte-for-byte).


### 4.1 Design v1 — depth in every match.

**Design v1 — depth in every match.** Matching cost = (1 − IoU) + λ · depth difference (relative, threshold τ);
λ ∈ {0, 0.1, 0.2, 0.3, 0.5}, τ ∈ {0.02, 0.05, 0.10}, DA3 Mono and UniK3D. λ = 0 reproduces Mahdia's tracker exactly.

*Source: `results/step7/report.md`*


##### Sanity checks

| check | result |
|---|---|
| lambda 0 tracks identical to baseline (all sequences) | True |
| HOTA main: lambda 0 = baseline | True |
| IDF1 main: lambda 0 = baseline | True |
| IDSW main: lambda 0 = baseline | True |
| HOTA standard: lambda 0 = baseline | True |

##### Best setting on val (by HOTA main, ties -> fewer ID switches)

**D7_da3_mono_l0.1_t0.1**: model da3_mono, lambda 0.1, tau 0.1 -> HOTA 51.940 (-0.002 vs lambda 0), IDF1 66.655 (-0.006), ID switches 169 (+13).

##### Top 12 runs (main protocol; d = change vs lambda 0)

| run_id | model | lam | tau | HOTA main | dHOTA main | AssA main | IDF1 main | dIDF1 main | IDSW main | dIDSW main | HOTA standard | IDSW standard |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| baseline_v2G14 | - | nan | nan | 51.942 | 0.000 | 63.932 | 66.661 | 0.000 | 156 | 0 | 52.989 | 107 |
| D7_L0 | da3_mono | 0.000 | 0.020 | 51.942 | 0.000 | 63.932 | 66.661 | 0.000 | 156 | 0 | 52.989 | 107 |
| D7_da3_mono_l0.1_t0.1 | da3_mono | 0.100 | 0.100 | 51.940 | -0.002 | 63.892 | 66.655 | -0.006 | 169 | 13 | 52.992 | 113 |
| D7_unik3d_l0.1_t0.1 | unik3d | 0.100 | 0.100 | 51.925 | -0.017 | 63.839 | 66.631 | -0.030 | 171 | 15 | 52.967 | 115 |
| D7_unik3d_l0.2_t0.02 | unik3d | 0.200 | 0.020 | 51.871 | -0.071 | 63.649 | 66.304 | -0.357 | 190 | 34 | 52.894 | 134 |
| D7_unik3d_l0.1_t0.02 | unik3d | 0.100 | 0.020 | 51.790 | -0.152 | 63.545 | 66.374 | -0.287 | 169 | 13 | 52.805 | 118 |
| D7_unik3d_l0.2_t0.1 | unik3d | 0.200 | 0.100 | 51.752 | -0.190 | 63.424 | 66.297 | -0.364 | 202 | 46 | 52.727 | 144 |
| D7_unik3d_l0.1_t0.05 | unik3d | 0.100 | 0.050 | 51.738 | -0.204 | 63.423 | 66.326 | -0.335 | 168 | 12 | 52.736 | 114 |
| D7_da3_mono_l0.1_t0.05 | da3_mono | 0.100 | 0.050 | 51.731 | -0.211 | 63.437 | 66.296 | -0.365 | 174 | 18 | 52.734 | 118 |
| D7_da3_mono_l0.1_t0.02 | da3_mono | 0.100 | 0.020 | 51.727 | -0.215 | 63.427 | 66.322 | -0.339 | 176 | 20 | 52.714 | 122 |
| D7_unik3d_l0.2_t0.05 | unik3d | 0.200 | 0.050 | 51.716 | -0.226 | 63.279 | 66.051 | -0.610 | 196 | 40 | 52.693 | 138 |
| D7_da3_mono_l0.2_t0.1 | da3_mono | 0.200 | 0.100 | 51.637 | -0.305 | 63.131 | 66.022 | -0.639 | 222 | 66 | 52.619 | 156 |

All runs: `grid_val.csv`; per sequence: `per_sequence_val.csv`; figures: `figures/`; list: `OUTPUTS.md`.

**Figure 15. `s7_fig1_hota_vs_lambda`** (step7)

![s7_fig1_hota_vs_lambda](report_assets/step7/s7_fig1_hota_vs_lambda.png)

*Original: `results/step7/figures/s7_fig1_hota_vs_lambda.png`; PDF: `results/step7/figures/s7_fig1_hota_vs_lambda.pdf`; plotted numbers: `results/step7/figures/s7_fig1_hota_vs_lambda.csv`*

**Figure 16. `s7_fig2_idsw_vs_lambda`** (step7)

![s7_fig2_idsw_vs_lambda](report_assets/step7/s7_fig2_idsw_vs_lambda.png)

*Original: `results/step7/figures/s7_fig2_idsw_vs_lambda.png`; PDF: `results/step7/figures/s7_fig2_idsw_vs_lambda.pdf`; plotted numbers: `results/step7/figures/s7_fig2_idsw_vs_lambda.csv`*

**Figure 17. `s7_fig3_idf1_vs_lambda`** (step7)

![s7_fig3_idf1_vs_lambda](report_assets/step7/s7_fig3_idf1_vs_lambda.png)

*Original: `results/step7/figures/s7_fig3_idf1_vs_lambda.png`; PDF: `results/step7/figures/s7_fig3_idf1_vs_lambda.pdf`; plotted numbers: `results/step7/figures/s7_fig3_idf1_vs_lambda.csv`*

**Figure 18. `s7_fig4_assa_vs_lambda`** (step7)

![s7_fig4_assa_vs_lambda](report_assets/step7/s7_fig4_assa_vs_lambda.png)

*Original: `results/step7/figures/s7_fig4_assa_vs_lambda.png`; PDF: `results/step7/figures/s7_fig4_assa_vs_lambda.pdf`; plotted numbers: `results/step7/figures/s7_fig4_assa_vs_lambda.csv`*

**Figure 19. `s7_fig5_best_per_video`** (step7)

![s7_fig5_best_per_video](report_assets/step7/s7_fig5_best_per_video.png)

*Original: `results/step7/figures/s7_fig5_best_per_video.png`; PDF: `results/step7/figures/s7_fig5_best_per_video.pdf`; plotted numbers: `results/step7/figures/s7_fig5_best_per_video.csv`*

Full result files (every row; too long to print here):

- `results/step7/grid_val.csv`
- `results/step7/per_sequence_val.csv`
- `results/step7/sanity.csv`


### 4.2 Design v2 — depth only in ambiguous cases

**Design v2 — depth only in ambiguous cases**, frame-normalised depth, track depth from the matched detection;
λ ∈ {0.05, 0.1, 0.2}, τ ∈ {0.1, 0.2, 0.3}.

*Source: `results/step7_v2/report.md`*


##### Sanity checks

| check | result |
|---|---|
| lambda 0 tracks identical to baseline (all sequences) | True |
| HOTA main: lambda 0 = baseline | True |
| IDF1 main: lambda 0 = baseline | True |
| IDSW main: lambda 0 = baseline | True |
| HOTA standard: lambda 0 = baseline | True |

##### Best setting on val (by HOTA main, ties -> fewer ID switches)

**D7b_da3_mono_l0.05_t0.1**: model da3_mono, lambda 0.05, tau 0.1 -> HOTA 51.939 (-0.003 vs lambda 0), IDF1 66.652 (-0.009), ID switches 166 (+10).

##### Top 12 runs (main protocol; d = change vs lambda 0)

| run_id | model | lam | tau | HOTA main | dHOTA main | AssA main | IDF1 main | dIDF1 main | IDSW main | dIDSW main | HOTA standard | IDSW standard |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| baseline_v2G14 | - | nan | nan | 51.942 | 0.000 | 63.932 | 66.661 | 0.000 | 156 | 0 | 52.989 | 107 |
| D7_L0 | da3_mono | 0.000 | 0.100 | 51.942 | 0.000 | 63.932 | 66.661 | 0.000 | 156 | 0 | 52.989 | 107 |
| D7b_da3_mono_l0.05_t0.1 | da3_mono | 0.050 | 0.100 | 51.939 | -0.003 | 63.929 | 66.652 | -0.009 | 166 | 10 | 52.987 | 114 |
| D7b_da3_mono_l0.05_t0.2 | da3_mono | 0.050 | 0.200 | 51.936 | -0.006 | 63.918 | 66.653 | -0.008 | 163 | 7 | 52.983 | 111 |
| D7b_da3_mono_l0.05_t0.3 | da3_mono | 0.050 | 0.300 | 51.936 | -0.006 | 63.918 | 66.653 | -0.008 | 163 | 7 | 52.983 | 111 |
| D7b_unik3d_l0.05_t0.2 | unik3d | 0.050 | 0.200 | 51.936 | -0.006 | 63.919 | 66.654 | -0.007 | 163 | 7 | 52.984 | 111 |
| D7b_unik3d_l0.05_t0.3 | unik3d | 0.050 | 0.300 | 51.936 | -0.006 | 63.919 | 66.654 | -0.007 | 163 | 7 | 52.984 | 111 |
| D7b_da3_mono_l0.1_t0.2 | da3_mono | 0.100 | 0.200 | 51.933 | -0.009 | 63.911 | 66.650 | -0.011 | 168 | 12 | 52.982 | 116 |
| D7b_da3_mono_l0.1_t0.3 | da3_mono | 0.100 | 0.300 | 51.933 | -0.009 | 63.911 | 66.650 | -0.011 | 168 | 12 | 52.982 | 116 |
| D7b_da3_mono_l0.1_t0.1 | da3_mono | 0.100 | 0.100 | 51.932 | -0.010 | 63.913 | 66.645 | -0.016 | 166 | 10 | 52.980 | 114 |
| D7b_unik3d_l0.1_t0.3 | unik3d | 0.100 | 0.300 | 51.931 | -0.011 | 63.907 | 66.647 | -0.014 | 164 | 8 | 52.979 | 112 |
| D7b_da3_mono_l0.2_t0.3 | da3_mono | 0.200 | 0.300 | 51.930 | -0.012 | 63.889 | 66.641 | -0.020 | 177 | 21 | 52.975 | 122 |

All runs: `grid_val.csv`; per sequence: `per_sequence_val.csv`; figures: `figures/`; list: `OUTPUTS.md`.

**Figure 20. `s7_fig1_hota_vs_lambda`** (step7_v2)

![s7_fig1_hota_vs_lambda](report_assets/step7_v2/s7_fig1_hota_vs_lambda.png)

*Original: `results/step7_v2/figures/s7_fig1_hota_vs_lambda.png`; PDF: `results/step7_v2/figures/s7_fig1_hota_vs_lambda.pdf`; plotted numbers: `results/step7_v2/figures/s7_fig1_hota_vs_lambda.csv`*

**Figure 21. `s7_fig2_idsw_vs_lambda`** (step7_v2)

![s7_fig2_idsw_vs_lambda](report_assets/step7_v2/s7_fig2_idsw_vs_lambda.png)

*Original: `results/step7_v2/figures/s7_fig2_idsw_vs_lambda.png`; PDF: `results/step7_v2/figures/s7_fig2_idsw_vs_lambda.pdf`; plotted numbers: `results/step7_v2/figures/s7_fig2_idsw_vs_lambda.csv`*

**Figure 22. `s7_fig3_idf1_vs_lambda`** (step7_v2)

![s7_fig3_idf1_vs_lambda](report_assets/step7_v2/s7_fig3_idf1_vs_lambda.png)

*Original: `results/step7_v2/figures/s7_fig3_idf1_vs_lambda.png`; PDF: `results/step7_v2/figures/s7_fig3_idf1_vs_lambda.pdf`; plotted numbers: `results/step7_v2/figures/s7_fig3_idf1_vs_lambda.csv`*

**Figure 23. `s7_fig4_assa_vs_lambda`** (step7_v2)

![s7_fig4_assa_vs_lambda](report_assets/step7_v2/s7_fig4_assa_vs_lambda.png)

*Original: `results/step7_v2/figures/s7_fig4_assa_vs_lambda.png`; PDF: `results/step7_v2/figures/s7_fig4_assa_vs_lambda.pdf`; plotted numbers: `results/step7_v2/figures/s7_fig4_assa_vs_lambda.csv`*

**Figure 24. `s7_fig5_best_per_video`** (step7_v2)

![s7_fig5_best_per_video](report_assets/step7_v2/s7_fig5_best_per_video.png)

*Original: `results/step7_v2/figures/s7_fig5_best_per_video.png`; PDF: `results/step7_v2/figures/s7_fig5_best_per_video.pdf`; plotted numbers: `results/step7_v2/figures/s7_fig5_best_per_video.csv`*

Full result files (every row; too long to print here):

- `results/step7_v2/grid_val.csv`
- `results/step7_v2/per_sequence_val.csv`
- `results/step7_v2/sanity.csv`


### 4.3 Design v3 — published depth-cascade matching

**Design v3 — published depth-cascade matching** (DepthMOT / SparseTrack): objects sorted into K depth levels and
matched level by level; K ∈ {2, 3, 4, 6, 8}; DA3 Mono, UniK3D and SparseTrack's pseudo-depth (no model).

*Source: `results/step7_v3/report.md`*


##### Sanity checks

| check | result |
|---|---|
| lambda 0 tracks identical to baseline (all sequences) | True |
| HOTA main: lambda 0 = baseline | True |
| IDF1 main: lambda 0 = baseline | True |
| IDSW main: lambda 0 = baseline | True |
| HOTA standard: lambda 0 = baseline | True |

##### Best setting on val (by HOTA main, ties -> fewer ID switches)

**D7c_unik3d_k8**: model unik3d, 8 depth levels -> HOTA 51.998 (+0.056 vs lambda 0), IDF1 66.781 (+0.120), ID switches 158 (+2).

##### Top 12 runs (main protocol; d = change vs lambda 0)

| run_id | model | lam | tau | k | HOTA main | dHOTA main | AssA main | IDF1 main | dIDF1 main | IDSW main | dIDSW main | HOTA standard | IDSW standard |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| D7c_unik3d_k8 | unik3d | 0.000 | 0.100 | 8.000 | 51.998 | 0.056 | 64.071 | 66.781 | 0.120 | 158 | 2 | 53.060 | 109 |
| baseline_v2G14 | - | nan | nan | nan | 51.942 | 0.000 | 63.932 | 66.661 | 0.000 | 156 | 0 | 52.989 | 107 |
| D7_L0 | da3_mono | 0.000 | 0.100 | 1.000 | 51.942 | 0.000 | 63.932 | 66.661 | 0.000 | 156 | 0 | 52.989 | 107 |
| D7c_pseudo_k3 | pseudo | 0.000 | 0.100 | 3.000 | 51.937 | -0.005 | 63.923 | 66.657 | -0.004 | 159 | 3 | 52.986 | 107 |
| D7c_unik3d_k2 | unik3d | 0.000 | 0.100 | 2.000 | 51.935 | -0.007 | 63.919 | 66.655 | -0.006 | 157 | 1 | 52.981 | 108 |
| D7c_da3_mono_k4 | da3_mono | 0.000 | 0.100 | 4.000 | 51.933 | -0.009 | 63.902 | 66.649 | -0.012 | 160 | 4 | 52.978 | 111 |
| D7c_unik3d_k4 | unik3d | 0.000 | 0.100 | 4.000 | 51.931 | -0.011 | 63.915 | 66.647 | -0.014 | 157 | 1 | 52.976 | 108 |
| D7c_da3_mono_k2 | da3_mono | 0.000 | 0.100 | 2.000 | 51.929 | -0.013 | 63.903 | 66.648 | -0.013 | 158 | 2 | 52.973 | 109 |
| D7c_da3_mono_k8 | da3_mono | 0.000 | 0.100 | 8.000 | 51.908 | -0.034 | 63.857 | 66.592 | -0.069 | 162 | 6 | 52.969 | 109 |
| D7c_da3_mono_k3 | da3_mono | 0.000 | 0.100 | 3.000 | 51.877 | -0.065 | 63.768 | 66.504 | -0.157 | 159 | 3 | 52.908 | 110 |
| D7c_da3_mono_k6 | da3_mono | 0.000 | 0.100 | 6.000 | 51.865 | -0.077 | 63.737 | 66.491 | -0.170 | 162 | 6 | 52.890 | 113 |
| D7c_unik3d_k3 | unik3d | 0.000 | 0.100 | 3.000 | 51.861 | -0.081 | 63.756 | 66.555 | -0.106 | 157 | 1 | 52.982 | 105 |

All runs: `grid_val.csv`; per sequence: `per_sequence_val.csv`; figures: `figures/`; list: `OUTPUTS.md`.

**Figure 25. `s7_fig1_hota_vs_levels`** (step7_v3)

![s7_fig1_hota_vs_levels](report_assets/step7_v3/s7_fig1_hota_vs_levels.png)

*Original: `results/step7_v3/figures/s7_fig1_hota_vs_levels.png`; PDF: `results/step7_v3/figures/s7_fig1_hota_vs_levels.pdf`; plotted numbers: `results/step7_v3/figures/s7_fig1_hota_vs_levels.csv`*

**Figure 26. `s7_fig2_idsw_vs_levels`** (step7_v3)

![s7_fig2_idsw_vs_levels](report_assets/step7_v3/s7_fig2_idsw_vs_levels.png)

*Original: `results/step7_v3/figures/s7_fig2_idsw_vs_levels.png`; PDF: `results/step7_v3/figures/s7_fig2_idsw_vs_levels.pdf`; plotted numbers: `results/step7_v3/figures/s7_fig2_idsw_vs_levels.csv`*

**Figure 27. `s7_fig3_idf1_vs_levels`** (step7_v3)

![s7_fig3_idf1_vs_levels](report_assets/step7_v3/s7_fig3_idf1_vs_levels.png)

*Original: `results/step7_v3/figures/s7_fig3_idf1_vs_levels.png`; PDF: `results/step7_v3/figures/s7_fig3_idf1_vs_levels.pdf`; plotted numbers: `results/step7_v3/figures/s7_fig3_idf1_vs_levels.csv`*

**Figure 28. `s7_fig4_assa_vs_levels`** (step7_v3)

![s7_fig4_assa_vs_levels](report_assets/step7_v3/s7_fig4_assa_vs_levels.png)

*Original: `results/step7_v3/figures/s7_fig4_assa_vs_levels.png`; PDF: `results/step7_v3/figures/s7_fig4_assa_vs_levels.pdf`; plotted numbers: `results/step7_v3/figures/s7_fig4_assa_vs_levels.csv`*

**Figure 29. `s7_fig5_best_per_video`** (step7_v3)

![s7_fig5_best_per_video](report_assets/step7_v3/s7_fig5_best_per_video.png)

*Original: `results/step7_v3/figures/s7_fig5_best_per_video.png`; PDF: `results/step7_v3/figures/s7_fig5_best_per_video.pdf`; plotted numbers: `results/step7_v3/figures/s7_fig5_best_per_video.csv`*

Full result files (every row; too long to print here):

- `results/step7_v3/grid_val.csv`
- `results/step7_v3/per_sequence_val.csv`
- `results/step7_v3/sanity.csv`


## 5. Step 9 — test-dev, once (with GMC)

Each design's val-chosen setting run once on test-dev, compared with Mahdia's tracker re-run on test-dev; paired
bootstrap over the 17 videos (10,000 resamples).

*Source: `results/step9/report.md`*


Baseline check: her handover test-dev numbers (standard) HOTA 51.46, IDF1 65.47, IDSW 572, main HOTA 49.56 -> this PC: HOTA 51.458, IDF1 65.474, IDSW 572, main HOTA 49.562

##### Overall (d = change vs baseline)

| run | HOTA main | dHOTA main | IDF1 main | dIDF1 main | IDSW main | dIDSW main | HOTA standard | dHOTA standard | IDF1 standard | IDSW standard | dIDSW standard |
|---|---|---|---|---|---|---|---|---|---|---|---|
| baseline_v2G14 | 49.562 | 0.000 | 63.074 | 0.000 | 604 | 0 | 51.458 | 0.000 | 65.474 | 572 | 0 |
| D7_da3_mono_l0.1_t0.1 | 49.528 | -0.034 | 63.040 | -0.034 | 594 | -10 | 51.407 | -0.051 | 65.421 | 559 | -13 |
| D7b_da3_mono_l0.05_t0.1 | 49.453 | -0.109 | 62.920 | -0.154 | 592 | -12 | 51.337 | -0.121 | 65.299 | 560 | -12 |
| D7c_unik3d_k8 | 49.387 | -0.175 | 62.818 | -0.256 | 636 | 32 | 51.289 | -0.169 | 65.238 | 600 | 28 |

##### Paired bootstrap over the 17 videos (mean per-video change, 95% range; videos better / worse)

| run | protocol | metric | mean_per_video_change | ci95_low | ci95_high | videos_better | videos_worse |
|---|---|---|---|---|---|---|---|
| D7_da3_mono_l0.1_t0.1 | main | HOTA | -0.071 | -0.399 | 0.165 | 10 | 5 |
| D7_da3_mono_l0.1_t0.1 | main | IDF1 | -0.065 | -0.518 | 0.280 | 10 | 5 |
| D7_da3_mono_l0.1_t0.1 | main | IDSW | -0.588 | -2.235 | 0.882 | 8 | 4 |
| D7b_da3_mono_l0.05_t0.1 | main | HOTA | -0.091 | -0.362 | 0.067 | 6 | 4 |
| D7b_da3_mono_l0.05_t0.1 | main | IDF1 | -0.104 | -0.454 | 0.110 | 4 | 5 |
| D7b_da3_mono_l0.05_t0.1 | main | IDSW | -0.706 | -1.706 | 0.118 | 5 | 2 |
| D7c_unik3d_k8 | main | HOTA | -0.131 | -0.323 | 0.033 | 3 | 6 |
| D7c_unik3d_k8 | main | IDF1 | -0.205 | -0.539 | 0.060 | 4 | 5 |
| D7c_unik3d_k8 | main | IDSW | 1.882 | 0.765 | 3.118 | 0 | 8 |
| D7_da3_mono_l0.1_t0.1 | standard | HOTA | -0.100 | -0.482 | 0.166 | 8 | 6 |
| D7_da3_mono_l0.1_t0.1 | standard | IDF1 | -0.109 | -0.643 | 0.284 | 8 | 6 |
| D7_da3_mono_l0.1_t0.1 | standard | IDSW | -0.765 | -2.353 | 0.529 | 7 | 4 |
| D7b_da3_mono_l0.05_t0.1 | standard | HOTA | -0.114 | -0.436 | 0.074 | 6 | 3 |
| D7b_da3_mono_l0.05_t0.1 | standard | IDF1 | -0.141 | -0.573 | 0.119 | 4 | 4 |
| D7b_da3_mono_l0.05_t0.1 | standard | IDSW | -0.706 | -1.706 | 0.118 | 5 | 2 |
| D7c_unik3d_k8 | standard | HOTA | -0.113 | -0.308 | 0.051 | 3 | 6 |
| D7c_unik3d_k8 | standard | IDF1 | -0.165 | -0.509 | 0.094 | 4 | 5 |
| D7c_unik3d_k8 | standard | IDSW | 1.647 | 0.706 | 2.765 | 0 | 8 |

A 95% range that contains 0 means the change is not distinguishable from video-to-video noise.

All numbers: `final_testdev.csv`, `per_sequence_testdev.csv`, `bootstrap_testdev.csv`; figures: `figures/`.

**Figure 30. `s9_fig1_change_vs_baseline`** (step9)

![s9_fig1_change_vs_baseline](report_assets/step9/s9_fig1_change_vs_baseline.png)

*Original: `results/step9/figures/s9_fig1_change_vs_baseline.png`; PDF: `results/step9/figures/s9_fig1_change_vs_baseline.pdf`; plotted numbers: `results/step9/figures/s9_fig1_change_vs_baseline.csv`*

**Figure 31. `s9_fig2_hota_change_per_video`** (step9)

![s9_fig2_hota_change_per_video](report_assets/step9/s9_fig2_hota_change_per_video.png)

*Original: `results/step9/figures/s9_fig2_hota_change_per_video.png`; PDF: `results/step9/figures/s9_fig2_hota_change_per_video.pdf`; plotted numbers: `results/step9/figures/s9_fig2_hota_change_per_video.csv`*

Full result files (every row; too long to print here):

- `results/step9/final_testdev.csv`
- `results/step9/per_sequence_testdev.csv`
- `results/step9/bootstrap_testdev.csv`


## 6. Step 8a — depth in ByteTrack WITHOUT camera-motion correction

Question: does depth help when GMC is missing (her plain ByteTrack v2T11)? Same three designs and grids as step 7; decision rule fixed in advance (gain over more than one video and a smooth pattern → test-dev once).


### 6.1 Summary of the three grids (val)

*Source: `results/step8a/summary.md`*


| grid | best_run | HOTA | dHOTA | IDF1 | dIDF1 | IDSW | dIDSW | baseline_HOTA | baseline_IDSW | runs |
|---|---|---|---|---|---|---|---|---|---|---|
| depth_grid_8a_v1 | D8a1_da3_mono_l0.1_t0.1 | 48.469 | 0.150 | 61.139 | 0.165 | 542 | -17 | 48.319 | 559 | 24 |
| depth_grid_8a_v2 | D8a2_da3_mono_l0.2_t0.2 | 48.497 | 0.178 | 61.212 | 0.238 | 538 | -21 | 48.319 | 559 | 18 |
| depth_grid_8a_v3 | D8a3_unik3d_k8 | 48.325 | 0.006 | 61.011 | 0.037 | 563 | 4 | 48.319 | 559 | 15 |

Each grid's full report: its own results folder (report.md, grid_val.csv, per_sequence_val.csv, figures/).


### 6.2 Design v1 without GMC (val)

*Source: `results/step8a_v1/report.md`*


##### Sanity checks

| check | result |
|---|---|
| lambda 0 tracks identical to baseline (all sequences) | True |
| HOTA main: lambda 0 = baseline | True |
| IDF1 main: lambda 0 = baseline | True |
| IDSW main: lambda 0 = baseline | True |
| HOTA standard: lambda 0 = baseline | True |

##### Best setting on val (by HOTA main, ties -> fewer ID switches)

**D8a1_da3_mono_l0.1_t0.1**: model da3_mono, lambda 0.1, tau 0.1 -> HOTA 48.469 (+0.150 vs lambda 0), IDF1 61.139 (+0.165), ID switches 542 (-17).

##### Top 12 runs (main protocol; d = change vs lambda 0)

| run_id | model | lam | tau | k | HOTA main | dHOTA main | AssA main | IDF1 main | dIDF1 main | IDSW main | dIDSW main | HOTA standard | IDSW standard |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| D8a1_da3_mono_l0.1_t0.1 | da3_mono | 0.100 | 0.100 | 1.000 | 48.469 | 0.150 | 57.387 | 61.139 | 0.165 | 542 | -17 | 50.010 | 396 |
| D8a1_unik3d_l0.1_t0.1 | unik3d | 0.100 | 0.100 | 1.000 | 48.423 | 0.104 | 57.252 | 61.089 | 0.115 | 525 | -34 | 49.948 | 383 |
| D8a_L0 | da3_mono | 0.000 | 0.100 | 1.000 | 48.319 | 0.000 | 57.219 | 60.974 | 0.000 | 559 | 0 | 49.837 | 414 |
| baseline_v2T11 | - | nan | nan | nan | 48.319 | 0.000 | 57.219 | 60.974 | 0.000 | 559 | 0 | 49.837 | 414 |
| D8a1_unik3d_l0.3_t0.1 | unik3d | 0.300 | 0.100 | 1.000 | 48.278 | -0.041 | 56.735 | 60.712 | -0.262 | 644 | 85 | 49.675 | 464 |
| D8a1_da3_mono_l0.1_t0.02 | da3_mono | 0.100 | 0.020 | 1.000 | 48.270 | -0.049 | 57.061 | 60.842 | -0.132 | 541 | -18 | 49.797 | 391 |
| D8a1_unik3d_l0.1_t0.05 | unik3d | 0.100 | 0.050 | 1.000 | 48.267 | -0.052 | 56.974 | 60.836 | -0.138 | 533 | -26 | 49.758 | 391 |
| D8a1_unik3d_l0.2_t0.02 | unik3d | 0.200 | 0.020 | 1.000 | 48.249 | -0.070 | 56.896 | 60.709 | -0.265 | 586 | 27 | 49.690 | 435 |
| D8a1_unik3d_l0.2_t0.1 | unik3d | 0.200 | 0.100 | 1.000 | 48.243 | -0.076 | 56.728 | 60.729 | -0.245 | 587 | 28 | 49.653 | 426 |
| D8a1_da3_mono_l0.2_t0.1 | da3_mono | 0.200 | 0.100 | 1.000 | 48.220 | -0.099 | 56.674 | 60.661 | -0.313 | 612 | 53 | 49.618 | 447 |
| D8a1_unik3d_l0.1_t0.02 | unik3d | 0.100 | 0.020 | 1.000 | 48.210 | -0.109 | 56.929 | 60.743 | -0.231 | 541 | -18 | 49.698 | 398 |
| D8a1_da3_mono_l0.1_t0.05 | da3_mono | 0.100 | 0.050 | 1.000 | 48.205 | -0.114 | 56.851 | 60.699 | -0.275 | 542 | -17 | 49.695 | 395 |

All runs: `grid_val.csv`; per sequence: `per_sequence_val.csv`; figures: `figures/`; list: `OUTPUTS.md`.

**Figure 32. `s7_fig1_hota_vs_lambda`** (step8a_v1)

![s7_fig1_hota_vs_lambda](report_assets/step8a_v1/s7_fig1_hota_vs_lambda.png)

*Original: `results/step8a_v1/figures/s7_fig1_hota_vs_lambda.png`; PDF: `results/step8a_v1/figures/s7_fig1_hota_vs_lambda.pdf`; plotted numbers: `results/step8a_v1/figures/s7_fig1_hota_vs_lambda.csv`*

**Figure 33. `s7_fig2_idsw_vs_lambda`** (step8a_v1)

![s7_fig2_idsw_vs_lambda](report_assets/step8a_v1/s7_fig2_idsw_vs_lambda.png)

*Original: `results/step8a_v1/figures/s7_fig2_idsw_vs_lambda.png`; PDF: `results/step8a_v1/figures/s7_fig2_idsw_vs_lambda.pdf`; plotted numbers: `results/step8a_v1/figures/s7_fig2_idsw_vs_lambda.csv`*

**Figure 34. `s7_fig3_idf1_vs_lambda`** (step8a_v1)

![s7_fig3_idf1_vs_lambda](report_assets/step8a_v1/s7_fig3_idf1_vs_lambda.png)

*Original: `results/step8a_v1/figures/s7_fig3_idf1_vs_lambda.png`; PDF: `results/step8a_v1/figures/s7_fig3_idf1_vs_lambda.pdf`; plotted numbers: `results/step8a_v1/figures/s7_fig3_idf1_vs_lambda.csv`*

**Figure 35. `s7_fig4_assa_vs_lambda`** (step8a_v1)

![s7_fig4_assa_vs_lambda](report_assets/step8a_v1/s7_fig4_assa_vs_lambda.png)

*Original: `results/step8a_v1/figures/s7_fig4_assa_vs_lambda.png`; PDF: `results/step8a_v1/figures/s7_fig4_assa_vs_lambda.pdf`; plotted numbers: `results/step8a_v1/figures/s7_fig4_assa_vs_lambda.csv`*

**Figure 36. `s7_fig5_best_per_video`** (step8a_v1)

![s7_fig5_best_per_video](report_assets/step8a_v1/s7_fig5_best_per_video.png)

*Original: `results/step8a_v1/figures/s7_fig5_best_per_video.png`; PDF: `results/step8a_v1/figures/s7_fig5_best_per_video.pdf`; plotted numbers: `results/step8a_v1/figures/s7_fig5_best_per_video.csv`*

Full result files (every row; too long to print here):

- `results/step8a_v1/grid_val.csv`
- `results/step8a_v1/per_sequence_val.csv`


### 6.3 Design v2 without GMC (val)

*Source: `results/step8a_v2/report.md`*


##### Sanity checks

| check | result |
|---|---|
| lambda 0 tracks identical to baseline (all sequences) | True |
| HOTA main: lambda 0 = baseline | True |
| IDF1 main: lambda 0 = baseline | True |
| IDSW main: lambda 0 = baseline | True |
| HOTA standard: lambda 0 = baseline | True |

##### Best setting on val (by HOTA main, ties -> fewer ID switches)

**D8a2_da3_mono_l0.2_t0.2**: model da3_mono, lambda 0.2, tau 0.2 -> HOTA 48.497 (+0.178 vs lambda 0), IDF1 61.212 (+0.238), ID switches 538 (-21).

##### Top 12 runs (main protocol; d = change vs lambda 0)

| run_id | model | lam | tau | k | HOTA main | dHOTA main | AssA main | IDF1 main | dIDF1 main | IDSW main | dIDSW main | HOTA standard | IDSW standard |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| D8a2_da3_mono_l0.2_t0.2 | da3_mono | 0.200 | 0.200 | 1.000 | 48.497 | 0.178 | 57.553 | 61.212 | 0.238 | 538 | -21 | 50.051 | 395 |
| D8a2_unik3d_l0.2_t0.2 | unik3d | 0.200 | 0.200 | 1.000 | 48.489 | 0.170 | 57.561 | 61.232 | 0.258 | 537 | -22 | 50.067 | 392 |
| D8a2_da3_mono_l0.2_t0.3 | da3_mono | 0.200 | 0.300 | 1.000 | 48.456 | 0.137 | 57.447 | 61.129 | 0.155 | 550 | -9 | 50.001 | 404 |
| D8a2_unik3d_l0.2_t0.3 | unik3d | 0.200 | 0.300 | 1.000 | 48.447 | 0.128 | 57.464 | 61.110 | 0.136 | 553 | -6 | 49.989 | 407 |
| D8a2_da3_mono_l0.1_t0.2 | da3_mono | 0.100 | 0.200 | 1.000 | 48.434 | 0.115 | 57.460 | 61.129 | 0.155 | 535 | -24 | 49.981 | 390 |
| D8a2_da3_mono_l0.1_t0.1 | da3_mono | 0.100 | 0.100 | 1.000 | 48.428 | 0.109 | 57.456 | 61.124 | 0.150 | 532 | -27 | 49.971 | 388 |
| D8a2_unik3d_l0.2_t0.1 | unik3d | 0.200 | 0.100 | 1.000 | 48.424 | 0.105 | 57.421 | 61.172 | 0.198 | 534 | -25 | 49.999 | 388 |
| D8a2_da3_mono_l0.1_t0.3 | da3_mono | 0.100 | 0.300 | 1.000 | 48.410 | 0.091 | 57.404 | 61.075 | 0.101 | 547 | -12 | 49.951 | 401 |
| D8a2_da3_mono_l0.05_t0.1 | da3_mono | 0.050 | 0.100 | 1.000 | 48.409 | 0.090 | 57.406 | 61.118 | 0.144 | 538 | -21 | 49.950 | 392 |
| D8a2_unik3d_l0.1_t0.2 | unik3d | 0.100 | 0.200 | 1.000 | 48.408 | 0.089 | 57.440 | 61.062 | 0.088 | 536 | -23 | 49.949 | 392 |
| D8a2_unik3d_l0.1_t0.3 | unik3d | 0.100 | 0.300 | 1.000 | 48.402 | 0.083 | 57.418 | 61.051 | 0.077 | 546 | -13 | 49.942 | 400 |
| D8a2_unik3d_l0.1_t0.1 | unik3d | 0.100 | 0.100 | 1.000 | 48.401 | 0.082 | 57.415 | 61.067 | 0.093 | 538 | -21 | 49.965 | 394 |

All runs: `grid_val.csv`; per sequence: `per_sequence_val.csv`; figures: `figures/`; list: `OUTPUTS.md`.

**Figure 37. `s7_fig1_hota_vs_lambda`** (step8a_v2)

![s7_fig1_hota_vs_lambda](report_assets/step8a_v2/s7_fig1_hota_vs_lambda.png)

*Original: `results/step8a_v2/figures/s7_fig1_hota_vs_lambda.png`; PDF: `results/step8a_v2/figures/s7_fig1_hota_vs_lambda.pdf`; plotted numbers: `results/step8a_v2/figures/s7_fig1_hota_vs_lambda.csv`*

**Figure 38. `s7_fig2_idsw_vs_lambda`** (step8a_v2)

![s7_fig2_idsw_vs_lambda](report_assets/step8a_v2/s7_fig2_idsw_vs_lambda.png)

*Original: `results/step8a_v2/figures/s7_fig2_idsw_vs_lambda.png`; PDF: `results/step8a_v2/figures/s7_fig2_idsw_vs_lambda.pdf`; plotted numbers: `results/step8a_v2/figures/s7_fig2_idsw_vs_lambda.csv`*

**Figure 39. `s7_fig3_idf1_vs_lambda`** (step8a_v2)

![s7_fig3_idf1_vs_lambda](report_assets/step8a_v2/s7_fig3_idf1_vs_lambda.png)

*Original: `results/step8a_v2/figures/s7_fig3_idf1_vs_lambda.png`; PDF: `results/step8a_v2/figures/s7_fig3_idf1_vs_lambda.pdf`; plotted numbers: `results/step8a_v2/figures/s7_fig3_idf1_vs_lambda.csv`*

**Figure 40. `s7_fig4_assa_vs_lambda`** (step8a_v2)

![s7_fig4_assa_vs_lambda](report_assets/step8a_v2/s7_fig4_assa_vs_lambda.png)

*Original: `results/step8a_v2/figures/s7_fig4_assa_vs_lambda.png`; PDF: `results/step8a_v2/figures/s7_fig4_assa_vs_lambda.pdf`; plotted numbers: `results/step8a_v2/figures/s7_fig4_assa_vs_lambda.csv`*

**Figure 41. `s7_fig5_best_per_video`** (step8a_v2)

![s7_fig5_best_per_video](report_assets/step8a_v2/s7_fig5_best_per_video.png)

*Original: `results/step8a_v2/figures/s7_fig5_best_per_video.png`; PDF: `results/step8a_v2/figures/s7_fig5_best_per_video.pdf`; plotted numbers: `results/step8a_v2/figures/s7_fig5_best_per_video.csv`*

Full result files (every row; too long to print here):

- `results/step8a_v2/grid_val.csv`
- `results/step8a_v2/per_sequence_val.csv`


### 6.4 Design v3 without GMC (val)

*Source: `results/step8a_v3/report.md`*


##### Sanity checks

| check | result |
|---|---|
| lambda 0 tracks identical to baseline (all sequences) | True |
| HOTA main: lambda 0 = baseline | True |
| IDF1 main: lambda 0 = baseline | True |
| IDSW main: lambda 0 = baseline | True |
| HOTA standard: lambda 0 = baseline | True |

##### Best setting on val (by HOTA main, ties -> fewer ID switches)

**D8a3_unik3d_k8**: model unik3d, 8 depth levels -> HOTA 48.325 (+0.006 vs lambda 0), IDF1 61.011 (+0.037), ID switches 563 (+4).

##### Top 12 runs (main protocol; d = change vs lambda 0)

| run_id | model | lam | tau | k | HOTA main | dHOTA main | AssA main | IDF1 main | dIDF1 main | IDSW main | dIDSW main | HOTA standard | IDSW standard |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| D8a3_unik3d_k8 | unik3d | 0.000 | 0.100 | 8.000 | 48.325 | 0.006 | 57.262 | 61.011 | 0.037 | 563 | 4 | 49.843 | 416 |
| baseline_v2T11 | - | nan | nan | nan | 48.319 | 0.000 | 57.219 | 60.974 | 0.000 | 559 | 0 | 49.837 | 414 |
| D8a_L0 | da3_mono | 0.000 | 0.100 | 1.000 | 48.319 | 0.000 | 57.219 | 60.974 | 0.000 | 559 | 0 | 49.837 | 414 |
| D8a3_da3_mono_k2 | da3_mono | 0.000 | 0.100 | 2.000 | 48.319 | 0.000 | 57.220 | 60.982 | 0.008 | 558 | -1 | 49.838 | 413 |
| D8a3_pseudo_k3 | pseudo | 0.000 | 0.100 | 3.000 | 48.318 | -0.001 | 57.219 | 60.972 | -0.002 | 560 | 1 | 49.836 | 415 |
| D8a3_unik3d_k2 | unik3d | 0.000 | 0.100 | 2.000 | 48.314 | -0.005 | 57.213 | 60.968 | -0.006 | 558 | -1 | 49.831 | 413 |
| D8a3_da3_mono_k4 | da3_mono | 0.000 | 0.100 | 4.000 | 48.295 | -0.024 | 57.172 | 60.946 | -0.028 | 559 | 0 | 49.812 | 413 |
| D8a3_unik3d_k3 | unik3d | 0.000 | 0.100 | 3.000 | 48.289 | -0.030 | 57.160 | 60.927 | -0.047 | 564 | 5 | 49.798 | 418 |
| D8a3_unik3d_k4 | unik3d | 0.000 | 0.100 | 4.000 | 48.268 | -0.051 | 57.126 | 60.919 | -0.055 | 560 | 1 | 49.775 | 414 |
| D8a3_da3_mono_k8 | da3_mono | 0.000 | 0.100 | 8.000 | 48.258 | -0.061 | 57.093 | 60.918 | -0.056 | 567 | 8 | 49.758 | 420 |
| D8a3_da3_mono_k3 | da3_mono | 0.000 | 0.100 | 3.000 | 48.242 | -0.077 | 57.041 | 60.889 | -0.085 | 568 | 9 | 49.738 | 421 |
| D8a3_unik3d_k6 | unik3d | 0.000 | 0.100 | 6.000 | 48.231 | -0.088 | 57.041 | 60.859 | -0.115 | 575 | 16 | 49.726 | 429 |

All runs: `grid_val.csv`; per sequence: `per_sequence_val.csv`; figures: `figures/`; list: `OUTPUTS.md`.

**Figure 42. `s7_fig1_hota_vs_levels`** (step8a_v3)

![s7_fig1_hota_vs_levels](report_assets/step8a_v3/s7_fig1_hota_vs_levels.png)

*Original: `results/step8a_v3/figures/s7_fig1_hota_vs_levels.png`; PDF: `results/step8a_v3/figures/s7_fig1_hota_vs_levels.pdf`; plotted numbers: `results/step8a_v3/figures/s7_fig1_hota_vs_levels.csv`*

**Figure 43. `s7_fig2_idsw_vs_levels`** (step8a_v3)

![s7_fig2_idsw_vs_levels](report_assets/step8a_v3/s7_fig2_idsw_vs_levels.png)

*Original: `results/step8a_v3/figures/s7_fig2_idsw_vs_levels.png`; PDF: `results/step8a_v3/figures/s7_fig2_idsw_vs_levels.pdf`; plotted numbers: `results/step8a_v3/figures/s7_fig2_idsw_vs_levels.csv`*

**Figure 44. `s7_fig3_idf1_vs_levels`** (step8a_v3)

![s7_fig3_idf1_vs_levels](report_assets/step8a_v3/s7_fig3_idf1_vs_levels.png)

*Original: `results/step8a_v3/figures/s7_fig3_idf1_vs_levels.png`; PDF: `results/step8a_v3/figures/s7_fig3_idf1_vs_levels.pdf`; plotted numbers: `results/step8a_v3/figures/s7_fig3_idf1_vs_levels.csv`*

**Figure 45. `s7_fig4_assa_vs_levels`** (step8a_v3)

![s7_fig4_assa_vs_levels](report_assets/step8a_v3/s7_fig4_assa_vs_levels.png)

*Original: `results/step8a_v3/figures/s7_fig4_assa_vs_levels.png`; PDF: `results/step8a_v3/figures/s7_fig4_assa_vs_levels.pdf`; plotted numbers: `results/step8a_v3/figures/s7_fig4_assa_vs_levels.csv`*

**Figure 46. `s7_fig5_best_per_video`** (step8a_v3)

![s7_fig5_best_per_video](report_assets/step8a_v3/s7_fig5_best_per_video.png)

*Original: `results/step8a_v3/figures/s7_fig5_best_per_video.png`; PDF: `results/step8a_v3/figures/s7_fig5_best_per_video.pdf`; plotted numbers: `results/step8a_v3/figures/s7_fig5_best_per_video.csv`*

Full result files (every row; too long to print here):

- `results/step8a_v3/grid_val.csv`
- `results/step8a_v3/per_sequence_val.csv`


### 6.5 Test-dev, once (without GMC)

*Source: `results/step8a_testdev/report.md`*


Baseline check: compare with her handover A6 rows (printed by the notebook) -> this PC: HOTA 48.087, IDF1 59.948, IDSW 1576, main HOTA 46.513, main IDF1 58.038, main IDSW 1671

##### Overall (d = change vs baseline)

| run | HOTA main | dHOTA main | IDF1 main | dIDF1 main | IDSW main | dIDSW main | HOTA standard | dHOTA standard | IDF1 standard | IDSW standard | dIDSW standard |
|---|---|---|---|---|---|---|---|---|---|---|---|
| baseline_v2T11 | 46.513 | 0.000 | 58.038 | 0.000 | 1671 | 0 | 48.087 | 0.000 | 59.948 | 1576 | 0 |
| D8a1_da3_mono_l0.1_t0.1 | 46.589 | 0.076 | 58.131 | 0.093 | 1673 | 2 | 48.150 | 0.063 | 60.026 | 1567 | -9 |
| D8a2_da3_mono_l0.2_t0.2 | 46.611 | 0.098 | 58.232 | 0.194 | 1607 | -64 | 48.196 | 0.109 | 60.164 | 1512 | -64 |
| D8a3_unik3d_k8 | 46.395 | -0.118 | 57.763 | -0.275 | 1749 | 78 | 47.957 | -0.130 | 59.639 | 1654 | 78 |

##### Paired bootstrap over the 17 videos (mean per-video change, 95% range; videos better / worse)

| run | protocol | metric | mean_per_video_change | ci95_low | ci95_high | videos_better | videos_worse |
|---|---|---|---|---|---|---|---|
| D8a1_da3_mono_l0.1_t0.1 | main | HOTA | 0.118 | -0.131 | 0.397 | 10 | 6 |
| D8a1_da3_mono_l0.1_t0.1 | main | IDF1 | 0.220 | -0.175 | 0.640 | 9 | 6 |
| D8a1_da3_mono_l0.1_t0.1 | main | IDSW | 0.118 | -3.235 | 3.176 | 5 | 8 |
| D8a2_da3_mono_l0.2_t0.2 | main | HOTA | 0.150 | -0.048 | 0.400 | 9 | 5 |
| D8a2_da3_mono_l0.2_t0.2 | main | IDF1 | 0.330 | 0.011 | 0.726 | 10 | 4 |
| D8a2_da3_mono_l0.2_t0.2 | main | IDSW | -3.765 | -9.941 | 0.529 | 7 | 6 |
| D8a3_unik3d_k8 | main | HOTA | -0.109 | -0.221 | -0.015 | 3 | 12 |
| D8a3_unik3d_k8 | main | IDF1 | -0.230 | -0.462 | -0.027 | 3 | 12 |
| D8a3_unik3d_k8 | main | IDSW | 4.588 | 2.235 | 7.471 | 0 | 14 |
| D8a1_da3_mono_l0.1_t0.1 | standard | HOTA | 0.079 | -0.191 | 0.383 | 9 | 7 |
| D8a1_da3_mono_l0.1_t0.1 | standard | IDF1 | 0.144 | -0.277 | 0.608 | 7 | 9 |
| D8a1_da3_mono_l0.1_t0.1 | standard | IDSW | -0.529 | -3.706 | 2.235 | 5 | 7 |
| D8a2_da3_mono_l0.2_t0.2 | standard | HOTA | 0.157 | -0.046 | 0.414 | 8 | 6 |
| D8a2_da3_mono_l0.2_t0.2 | standard | IDF1 | 0.340 | 0.005 | 0.744 | 10 | 4 |
| D8a2_da3_mono_l0.2_t0.2 | standard | IDSW | -3.765 | -10.000 | 0.412 | 7 | 6 |
| D8a3_unik3d_k8 | standard | HOTA | -0.118 | -0.235 | -0.014 | 3 | 12 |
| D8a3_unik3d_k8 | standard | IDF1 | -0.252 | -0.510 | -0.023 | 3 | 12 |
| D8a3_unik3d_k8 | standard | IDSW | 4.588 | 2.176 | 7.588 | 0 | 14 |

A 95% range that contains 0 means the change is not distinguishable from video-to-video noise.

All numbers: `final_testdev.csv`, `per_sequence_testdev.csv`, `bootstrap_testdev.csv`; figures: `figures/`.

**Figure 47. `s9_fig1_change_vs_baseline`** (step8a_testdev)

![s9_fig1_change_vs_baseline](report_assets/step8a_testdev/s9_fig1_change_vs_baseline.png)

*Original: `results/step8a_testdev/figures/s9_fig1_change_vs_baseline.png`; PDF: `results/step8a_testdev/figures/s9_fig1_change_vs_baseline.pdf`; plotted numbers: `results/step8a_testdev/figures/s9_fig1_change_vs_baseline.csv`*

**Figure 48. `s9_fig2_hota_change_per_video`** (step8a_testdev)

![s9_fig2_hota_change_per_video](report_assets/step8a_testdev/s9_fig2_hota_change_per_video.png)

*Original: `results/step8a_testdev/figures/s9_fig2_hota_change_per_video.png`; PDF: `results/step8a_testdev/figures/s9_fig2_hota_change_per_video.pdf`; plotted numbers: `results/step8a_testdev/figures/s9_fig2_hota_change_per_video.csv`*

Full result files (every row; too long to print here):

- `results/step8a_testdev/final_testdev.csv`
- `results/step8a_testdev/bootstrap_testdev.csv`


## 7. Step 10 — collision risk with and without a depth gate

Risk is measured in the image plane (VisDrone has no calibration): camera-compensated velocities, time to closest
approach t\* and distance at closest approach (DCA); a conflict must last ≥ 5 frames. Reference events = the same rule on the
ground-truth tracks. Because the reference shares the image-plane weakness, the deciding test is a **blind manual audit**
(Steinmaßl et al.): clips shown without any depth / gate information, labelled real conflict / no risk / tracking error /
can't tell. Rule history: v1 (too loose, design flaw in the gate) → **v2** (interaction filters, gate at closest approach)
→ **v3** (stricter: larger-object scale, close-now, real motion, track quality, TTC ≤ 1.5 s).


### 7.1 Rule v2 on val (events, gate, reference)

*Source: `results/step10/val/report.md`*


Image-plane proxies: time to closest approach t* (camera-compensated, constant velocity) and distance at closest approach (in object sizes, <= 1.0); an event lasts >= 5 frames. New in version 2: following / parallel pairs and slowly closing pairs are removed; main analysis on vehicle-involved pairs; depth gate v2 compares the depths extrapolated to the moment of closest approach (v1 = depths now, for comparison). Reference = the same rules on the ground-truth tracks; this measures agreement with ground-truth trajectories, not true danger.

##### Removed by the interaction filters (pair-frames, all videos)

| index | candidate pair-frames removed |
|---|---|
| pipeline_following_or_parallel | 1833 |
| pipeline_slow_closing | 4540 |
| reference_following_or_parallel | 3539 |
| reference_slow_closing | 6932 |

##### Without depth gate - vehicle-involved pairs (main)

| threshold_s | pipeline_events | reference_events | matched | precision | recall | f1 | timing_error_s |
|---|---|---|---|---|---|---|---|
| 1.500 | 581 | 1100 | 352 | 0.606 | 0.320 | 0.419 | 0.133 |
| 2.000 | 755 | 1325 | 450 | 0.596 | 0.340 | 0.433 | 0.133 |
| 2.500 | 887 | 1442 | 516 | 0.582 | 0.358 | 0.443 | 0.133 |
| 3.000 | 917 | 1474 | 533 | 0.581 | 0.362 | 0.446 | 0.133 |

##### Without depth gate - all pairs

| threshold_s | pipeline_events | reference_events | matched | precision | recall | f1 | timing_error_s |
|---|---|---|---|---|---|---|---|
| 1.500 | 1110 | 1964 | 601 | 0.541 | 0.306 | 0.391 | 0.167 |
| 2.000 | 1402 | 2327 | 763 | 0.544 | 0.328 | 0.409 | 0.167 |
| 2.500 | 1608 | 2532 | 863 | 0.537 | 0.341 | 0.417 | 0.167 |
| 3.000 | 1651 | 2608 | 891 | 0.540 | 0.342 | 0.418 | 0.167 |

##### With depth gate - vehicle-involved pairs (best 2 per threshold and gate version, by F1)

| threshold_s | gate_version | gate | g | pipeline_events | matched | precision | recall | f1 |
|---|---|---|---|---|---|---|---|---|
| 3.000 | v2 | unik3d | 1.000 | 901 | 533 | 0.592 | 0.362 | 0.449 |
| 2.500 | v2 | unik3d | 1.000 | 871 | 516 | 0.592 | 0.358 | 0.446 |
| 3.000 | v2 | da3_mono | 1.000 | 898 | 529 | 0.589 | 0.359 | 0.446 |
| 2.500 | v2 | da3_mono | 1.000 | 869 | 512 | 0.589 | 0.355 | 0.443 |
| 3.000 | v1 | unik3d | 1.000 | 875 | 520 | 0.594 | 0.353 | 0.443 |
| 2.500 | v1 | unik3d | 1.000 | 845 | 503 | 0.595 | 0.349 | 0.440 |
| 2.000 | v2 | unik3d | 1.000 | 740 | 450 | 0.608 | 0.340 | 0.436 |
| 3.000 | v1 | unik3d | 0.750 | 841 | 503 | 0.598 | 0.341 | 0.435 |
| 2.000 | v2 | da3_mono | 1.000 | 738 | 446 | 0.604 | 0.337 | 0.432 |
| 2.500 | v1 | unik3d | 0.750 | 812 | 486 | 0.599 | 0.337 | 0.431 |
| 2.000 | v1 | unik3d | 1.000 | 721 | 436 | 0.605 | 0.329 | 0.426 |
| 1.500 | v2 | unik3d | 1.000 | 569 | 352 | 0.619 | 0.320 | 0.422 |
| 1.500 | v2 | da3_mono | 1.000 | 567 | 349 | 0.616 | 0.317 | 0.419 |
| 2.000 | v1 | unik3d | 0.750 | 697 | 420 | 0.603 | 0.317 | 0.415 |
| 1.500 | v1 | unik3d | 1.000 | 553 | 340 | 0.615 | 0.309 | 0.411 |
| 1.500 | v1 | unik3d | 0.750 | 538 | 328 | 0.610 | 0.298 | 0.400 |

##### Share of vehicle-involved events the gate calls 'different depth' (all thresholds)

Whether these are false alarms is decided by the manual audit (step 10b).

| model | g | ref_flagged_v1 | ref_flagged_v2 | pipe_flagged_v1 | pipe_flagged_v2 |
|---|---|---|---|---|---|
| da3_mono | 0.050 | 0.825 | 0.879 | 0.871 | 0.908 |
| da3_mono | 0.100 | 0.691 | 0.682 | 0.770 | 0.739 |
| da3_mono | 0.200 | 0.465 | 0.372 | 0.587 | 0.418 |
| da3_mono | 0.300 | 0.332 | 0.197 | 0.441 | 0.222 |
| da3_mono | 0.500 | 0.178 | 0.082 | 0.257 | 0.092 |
| da3_mono | 0.750 | 0.096 | 0.040 | 0.130 | 0.045 |
| da3_mono | 1.000 | 0.057 | 0.017 | 0.075 | 0.021 |
| unik3d | 0.050 | 0.810 | 0.835 | 0.841 | 0.850 |
| unik3d | 0.100 | 0.668 | 0.607 | 0.747 | 0.653 |
| unik3d | 0.200 | 0.408 | 0.273 | 0.534 | 0.294 |
| unik3d | 0.300 | 0.271 | 0.150 | 0.363 | 0.143 |
| unik3d | 0.500 | 0.138 | 0.066 | 0.195 | 0.065 |
| unik3d | 0.750 | 0.070 | 0.030 | 0.083 | 0.032 |
| unik3d | 1.000 | 0.033 | 0.016 | 0.046 | 0.017 |

##### Events by pair type (all thresholds)

| pair_type | pipeline | reference |
|---|---|---|
| cyclist-cyclist | 233 | 439 |
| cyclist-pedestrian | 159 | 277 |
| cyclist-vehicle | 340 | 588 |
| pedestrian-pedestrian | 342 | 418 |
| pedestrian-vehicle | 136 | 237 |
| vehicle-vehicle | 441 | 649 |

All numbers: `scores.csv`, `events_pipeline.csv`, `events_reference.csv`, `filtered_counts.csv`; figures: `figures/`.

**Figure 49. `s10_fig1_gate_precision_recall`** (step10_v2)

![s10_fig1_gate_precision_recall](report_assets/step10_v2/s10_fig1_gate_precision_recall.png)

*Original: `results/step10/val/figures/s10_fig1_gate_precision_recall.png`; PDF: `results/step10/val/figures/s10_fig1_gate_precision_recall.pdf`; plotted numbers: `results/step10/val/figures/s10_fig1_gate_precision_recall.csv`*

**Figure 50. `s10_fig2_depth_difference_matched_vs_not`** (step10_v2)

![s10_fig2_depth_difference_matched_vs_not](report_assets/step10_v2/s10_fig2_depth_difference_matched_vs_not.png)

*Original: `results/step10/val/figures/s10_fig2_depth_difference_matched_vs_not.png`; PDF: `results/step10/val/figures/s10_fig2_depth_difference_matched_vs_not.pdf`; plotted numbers: `results/step10/val/figures/s10_fig2_depth_difference_matched_vs_not.csv`*

**Figure 51. `s10_fig3_events_per_video`** (step10_v2)

![s10_fig3_events_per_video](report_assets/step10_v2/s10_fig3_events_per_video.png)

*Original: `results/step10/val/figures/s10_fig3_events_per_video.png`; PDF: `results/step10/val/figures/s10_fig3_events_per_video.pdf`; plotted numbers: `results/step10/val/figures/s10_fig3_events_per_video.csv`*

**Figure 52. `s10_fig4_events_by_pair_type`** (step10_v2)

![s10_fig4_events_by_pair_type](report_assets/step10_v2/s10_fig4_events_by_pair_type.png)

*Original: `results/step10/val/figures/s10_fig4_events_by_pair_type.png`; PDF: `results/step10/val/figures/s10_fig4_events_by_pair_type.pdf`; plotted numbers: `results/step10/val/figures/s10_fig4_events_by_pair_type.csv`*

Full result files (every row; too long to print here):

- `results/step10/val/events_pipeline.csv`
- `results/step10/val/events_reference.csv`
- `results/step10/val/scores.csv`


### 7.2 Rule v2 — manual audit (val; Saika + Mahdia)

*Source: `results/step10/val/audit/audit_report.md`*


Blind labels (the labelling pages showed no depth, gate or reference information). False alarm = 'no risk' or 'tracking error'; 'cannot tell' and disagreements are left out. Rates are weighted by the sampling strata.

##### Labels

| label | events |
|---|---|
| no risk | 57 |
| cannot tell | 1 |
| tracking error | 1 |
| real conflict | 1 |

##### Agreement between the two annotators (shared events)

| shared_events | percent_agreement | cohen_kappa |
|---|---|---|
| 10 | 1.000 | 1.000 |

##### False-alarm rate without and with the depth gate

real_removed_share = share of the real conflicts the gate throws away (should be small); false_removed_share = share of the false alarms it throws away (should be large).

| gate | g | events_judged | false_alarm_rate | real_removed_share | false_removed_share |
|---|---|---|---|---|---|
| none | nan | 59 | 0.957 | 0.000 | 0.000 |
| da3_mono (gate v2) | 0.050 | 5 | 1.000 | 1.000 | 0.774 |
| da3_mono (gate v2) | 0.100 | 8 | 0.875 | 0.000 | 0.683 |
| da3_mono (gate v2) | 0.200 | 16 | 0.938 | 0.000 | 0.321 |
| da3_mono (gate v2) | 0.300 | 20 | 0.945 | 0.000 | 0.222 |
| da3_mono (gate v2) | 0.500 | 37 | 0.953 | 0.000 | 0.076 |
| da3_mono (gate v2) | 0.750 | 46 | 0.955 | 0.000 | 0.044 |
| da3_mono (gate v2) | 1.000 | 54 | 0.956 | 0.000 | 0.017 |
| unik3d (gate v2) | 0.050 | 6 | 0.833 | 0.000 | 0.774 |
| unik3d (gate v2) | 0.100 | 13 | 0.923 | 0.000 | 0.456 |
| unik3d (gate v2) | 0.200 | 17 | 0.941 | 0.000 | 0.275 |
| unik3d (gate v2) | 0.300 | 20 | 0.950 | 0.000 | 0.139 |
| unik3d (gate v2) | 0.500 | 39 | 0.954 | 0.000 | 0.068 |
| unik3d (gate v2) | 0.750 | 48 | 0.955 | 0.000 | 0.037 |
| unik3d (gate v2) | 1.000 | 54 | 0.956 | 0.000 | 0.017 |

##### Events also found on the ground-truth tracks vs not

| in_reference | events | false_alarm_rate |
|---|---|---|
| False | 21.000 | 1.000 |
| True | 38.000 | 0.937 |

Numbers: `audit_scores.csv`; figure: `figures/s10b_fig1_gate_audit`.

**Figure 53. `s10b_fig1_gate_audit`** (step10_v2_audit)

![s10b_fig1_gate_audit](report_assets/step10_v2_audit/s10b_fig1_gate_audit.png)

*Original: `results/step10/val/audit/figures/s10b_fig1_gate_audit.png`; PDF: `results/step10/val/audit/figures/s10b_fig1_gate_audit.pdf`; plotted numbers: `results/step10/val/audit/figures/s10b_fig1_gate_audit.csv`*


### 7.3 Rule v3 on val (events, gate, reference)

*Source: `results/step10_v3/val/report.md`*


Rule v3: distances in the larger object's size, DCA <= 0.5, pair close now (<= 3 sizes), someone moving >= 1.0 sizes/s, slow movers standing, tracks >= 15 frames old, no box jumps. Main threshold TTC <= 1.5 s.

Image-plane proxies: time to closest approach t* (camera-compensated, constant velocity) and distance at closest approach (in object sizes, <= 1.0); an event lasts >= 5 frames. New in version 2: following / parallel pairs and slowly closing pairs are removed; main analysis on vehicle-involved pairs; depth gate v2 compares the depths extrapolated to the moment of closest approach (v1 = depths now, for comparison). Reference = the same rules on the ground-truth tracks; this measures agreement with ground-truth trajectories, not true danger.

##### Removed by the interaction filters (pair-frames, all videos)

| index | candidate pair-frames removed |
|---|---|
| pipeline_following_or_parallel | 644 |
| pipeline_slow_closing | 2556 |
| reference_following_or_parallel | 1606 |
| reference_slow_closing | 4080 |

##### Without depth gate - vehicle-involved pairs (main)

| threshold_s | pipeline_events | reference_events | matched | precision | recall | f1 | timing_error_s |
|---|---|---|---|---|---|---|---|
| 1.500 | 130 | 275 | 85 | 0.654 | 0.309 | 0.420 | 0.133 |
| 2.000 | 147 | 296 | 94 | 0.639 | 0.318 | 0.424 | 0.100 |
| 2.500 | 150 | 299 | 97 | 0.647 | 0.324 | 0.432 | 0.100 |
| 3.000 | 152 | 300 | 97 | 0.638 | 0.323 | 0.429 | 0.100 |

##### Without depth gate - all pairs

| threshold_s | pipeline_events | reference_events | matched | precision | recall | f1 | timing_error_s |
|---|---|---|---|---|---|---|---|
| 1.500 | 259 | 472 | 140 | 0.541 | 0.297 | 0.383 | 0.133 |
| 2.000 | 282 | 504 | 154 | 0.546 | 0.306 | 0.392 | 0.133 |
| 2.500 | 286 | 511 | 157 | 0.549 | 0.307 | 0.394 | 0.133 |
| 3.000 | 288 | 512 | 157 | 0.545 | 0.307 | 0.392 | 0.133 |

##### With depth gate - vehicle-involved pairs (best 2 per threshold and gate version, by F1)

| threshold_s | gate_version | gate | g | pipeline_events | matched | precision | recall | f1 |
|---|---|---|---|---|---|---|---|---|
| 2.500 | v2 | unik3d | 0.750 | 149 | 97 | 0.651 | 0.324 | 0.433 |
| 2.500 | v1 | unik3d | 1.000 | 149 | 97 | 0.651 | 0.324 | 0.433 |
| 2.500 | v2 | unik3d | 1.000 | 150 | 97 | 0.647 | 0.324 | 0.432 |
| 2.500 | v1 | unik3d | 0.750 | 147 | 96 | 0.653 | 0.321 | 0.430 |
| 3.000 | v1 | unik3d | 1.000 | 151 | 97 | 0.642 | 0.323 | 0.430 |
| 3.000 | v2 | unik3d | 0.750 | 151 | 97 | 0.642 | 0.323 | 0.430 |
| 3.000 | v2 | unik3d | 1.000 | 152 | 97 | 0.638 | 0.323 | 0.429 |
| 3.000 | v1 | unik3d | 0.750 | 149 | 96 | 0.644 | 0.320 | 0.428 |
| 2.000 | v1 | unik3d | 1.000 | 146 | 94 | 0.644 | 0.318 | 0.425 |
| 2.000 | v2 | unik3d | 0.750 | 146 | 94 | 0.644 | 0.318 | 0.425 |
| 2.000 | v2 | unik3d | 1.000 | 147 | 94 | 0.639 | 0.318 | 0.424 |
| 2.000 | v1 | unik3d | 0.750 | 144 | 93 | 0.646 | 0.314 | 0.423 |
| 1.500 | v2 | unik3d | 0.750 | 129 | 85 | 0.659 | 0.309 | 0.421 |
| 1.500 | v1 | unik3d | 1.000 | 129 | 85 | 0.659 | 0.309 | 0.421 |
| 1.500 | v2 | da3_mono | 0.500 | 125 | 84 | 0.672 | 0.305 | 0.420 |
| 1.500 | v1 | unik3d | 0.750 | 127 | 84 | 0.661 | 0.305 | 0.418 |

##### Share of vehicle-involved events the gate calls 'different depth' (all thresholds)

Whether these are false alarms is decided by the manual audit (step 10b).

| model | g | ref_flagged_v1 | ref_flagged_v2 | pipe_flagged_v1 | pipe_flagged_v2 |
|---|---|---|---|---|---|
| da3_mono | 0.050 | 0.717 | 0.767 | 0.855 | 0.842 |
| da3_mono | 0.100 | 0.553 | 0.507 | 0.691 | 0.566 |
| da3_mono | 0.200 | 0.323 | 0.220 | 0.507 | 0.257 |
| da3_mono | 0.300 | 0.220 | 0.117 | 0.382 | 0.164 |
| da3_mono | 0.500 | 0.097 | 0.043 | 0.151 | 0.053 |
| da3_mono | 0.750 | 0.023 | 0.027 | 0.059 | 0.033 |
| da3_mono | 1.000 | 0.003 | 0.013 | 0.026 | 0.020 |
| unik3d | 0.050 | 0.710 | 0.720 | 0.822 | 0.737 |
| unik3d | 0.100 | 0.513 | 0.417 | 0.671 | 0.434 |
| unik3d | 0.200 | 0.297 | 0.153 | 0.461 | 0.191 |
| unik3d | 0.300 | 0.203 | 0.040 | 0.270 | 0.079 |
| unik3d | 0.500 | 0.030 | 0.010 | 0.066 | 0.020 |
| unik3d | 0.750 | 0.003 | 0.003 | 0.020 | 0.007 |
| unik3d | 1.000 | 0.000 | 0.003 | 0.007 | 0.000 |

##### Events by pair type (all thresholds)

| pair_type | pipeline | reference |
|---|---|---|
| cyclist-cyclist | 37 | 82 |
| cyclist-pedestrian | 29 | 46 |
| cyclist-vehicle | 66 | 110 |
| pedestrian-pedestrian | 70 | 84 |
| pedestrian-vehicle | 20 | 39 |
| vehicle-vehicle | 66 | 151 |

All numbers: `scores.csv`, `events_pipeline.csv`, `events_reference.csv`, `filtered_counts.csv`; figures: `figures/`.

**Figure 54. `s10_fig1_gate_precision_recall`** (step10_v3_val)

![s10_fig1_gate_precision_recall](report_assets/step10_v3_val/s10_fig1_gate_precision_recall.png)

*Original: `results/step10_v3/val/figures/s10_fig1_gate_precision_recall.png`; PDF: `results/step10_v3/val/figures/s10_fig1_gate_precision_recall.pdf`; plotted numbers: `results/step10_v3/val/figures/s10_fig1_gate_precision_recall.csv`*

**Figure 55. `s10_fig2_depth_difference_matched_vs_not`** (step10_v3_val)

![s10_fig2_depth_difference_matched_vs_not](report_assets/step10_v3_val/s10_fig2_depth_difference_matched_vs_not.png)

*Original: `results/step10_v3/val/figures/s10_fig2_depth_difference_matched_vs_not.png`; PDF: `results/step10_v3/val/figures/s10_fig2_depth_difference_matched_vs_not.pdf`; plotted numbers: `results/step10_v3/val/figures/s10_fig2_depth_difference_matched_vs_not.csv`*

**Figure 56. `s10_fig3_events_per_video`** (step10_v3_val)

![s10_fig3_events_per_video](report_assets/step10_v3_val/s10_fig3_events_per_video.png)

*Original: `results/step10_v3/val/figures/s10_fig3_events_per_video.png`; PDF: `results/step10_v3/val/figures/s10_fig3_events_per_video.pdf`; plotted numbers: `results/step10_v3/val/figures/s10_fig3_events_per_video.csv`*

**Figure 57. `s10_fig4_events_by_pair_type`** (step10_v3_val)

![s10_fig4_events_by_pair_type](report_assets/step10_v3_val/s10_fig4_events_by_pair_type.png)

*Original: `results/step10_v3/val/figures/s10_fig4_events_by_pair_type.png`; PDF: `results/step10_v3/val/figures/s10_fig4_events_by_pair_type.pdf`; plotted numbers: `results/step10_v3/val/figures/s10_fig4_events_by_pair_type.csv`*

Full result files (every row; too long to print here):

- `results/step10_v3/val/events_pipeline.csv`
- `results/step10_v3/val/events_reference.csv`
- `results/step10_v3/val/scores.csv`
- `results/step10_v3/val/filtered_counts.csv`


### 7.4 Rule v3 — manual audit, vehicle pairs (val; Saika + Mahdia)

*Source: `results/step10_v3/val/audit/audit_report.md`*


Blind labels (the labelling pages showed no depth, gate or reference information). False alarm = 'no risk' or 'tracking error'; 'cannot tell' and disagreements are left out. Rates are weighted by the sampling strata.

##### Labels

| label | events |
|---|---|
| no risk | 109 |
| real conflict | 19 |
| disagreement | 2 |

##### Agreement between the two annotators (shared events)

| shared_events | percent_agreement | cohen_kappa |
|---|---|---|
| 10 | 0.800 | 0.545 |

##### False-alarm rate without and with the depth gate

real_removed_share = share of the real conflicts the gate throws away (should be small); false_removed_share = share of the false alarms it throws away (should be large).

| gate | g | events_judged | false_alarm_rate | real_removed_share | false_removed_share |
|---|---|---|---|---|---|
| none | nan | 128 | 0.852 | 0.000 | 0.000 |
| da3_mono (gate v2) | 0.050 | 22 | 0.682 | 0.632 | 0.862 |
| da3_mono (gate v2) | 0.100 | 60 | 0.767 | 0.263 | 0.578 |
| da3_mono (gate v2) | 0.200 | 100 | 0.810 | 0.000 | 0.257 |
| da3_mono (gate v2) | 0.300 | 109 | 0.826 | 0.000 | 0.174 |
| da3_mono (gate v2) | 0.500 | 123 | 0.846 | 0.000 | 0.046 |
| da3_mono (gate v2) | 0.750 | 125 | 0.848 | 0.000 | 0.028 |
| da3_mono (gate v2) | 1.000 | 126 | 0.849 | 0.000 | 0.018 |
| unik3d (gate v2) | 0.050 | 37 | 0.676 | 0.368 | 0.771 |
| unik3d (gate v2) | 0.100 | 77 | 0.753 | 0.000 | 0.468 |
| unik3d (gate v2) | 0.200 | 106 | 0.821 | 0.000 | 0.202 |
| unik3d (gate v2) | 0.300 | 118 | 0.839 | 0.000 | 0.092 |
| unik3d (gate v2) | 0.500 | 125 | 0.848 | 0.000 | 0.028 |
| unik3d (gate v2) | 0.750 | 127 | 0.850 | 0.000 | 0.009 |
| unik3d (gate v2) | 1.000 | 128 | 0.852 | 0.000 | 0.000 |

##### Events also found on the ground-truth tracks vs not

| in_reference | events | false_alarm_rate |
|---|---|---|
| False | 42.000 | 0.905 |
| True | 86.000 | 0.826 |

Numbers: `audit_scores.csv`; figure: `figures/s10b_fig1_gate_audit`.

**Figure 58. `s10b_fig1_gate_audit`** (step10_v3_val_audit)

![s10b_fig1_gate_audit](report_assets/step10_v3_val_audit/s10b_fig1_gate_audit.png)

*Original: `results/step10_v3/val/audit/figures/s10b_fig1_gate_audit.png`; PDF: `results/step10_v3/val/audit/figures/s10b_fig1_gate_audit.pdf`; plotted numbers: `results/step10_v3/val/audit/figures/s10b_fig1_gate_audit.csv`*


### 7.5 Rule v3 on test-dev (events, gate, reference)

*Source: `results/step10_v3/test-dev/report.md`*


Rule v3: distances in the larger object's size, DCA <= 0.5, pair close now (<= 3 sizes), someone moving >= 1.0 sizes/s, slow movers standing, tracks >= 15 frames old, no box jumps. Main threshold TTC <= 1.5 s.

Image-plane proxies: time to closest approach t* (camera-compensated, constant velocity) and distance at closest approach (in object sizes, <= 1.0); an event lasts >= 5 frames. New in version 2: following / parallel pairs and slowly closing pairs are removed; main analysis on vehicle-involved pairs; depth gate v2 compares the depths extrapolated to the moment of closest approach (v1 = depths now, for comparison). Reference = the same rules on the ground-truth tracks; this measures agreement with ground-truth trajectories, not true danger.

##### Removed by the interaction filters (pair-frames, all videos)

| index | candidate pair-frames removed |
|---|---|
| pipeline_following_or_parallel | 1544 |
| pipeline_slow_closing | 6211 |
| reference_following_or_parallel | 4892 |
| reference_slow_closing | 16059 |

##### Without depth gate - vehicle-involved pairs (main)

| threshold_s | pipeline_events | reference_events | matched | precision | recall | f1 | timing_error_s |
|---|---|---|---|---|---|---|---|
| 1.500 | 364 | 591 | 165 | 0.453 | 0.279 | 0.346 | 0.100 |
| 2.000 | 427 | 650 | 187 | 0.438 | 0.288 | 0.347 | 0.100 |
| 2.500 | 448 | 671 | 196 | 0.438 | 0.292 | 0.350 | 0.100 |
| 3.000 | 452 | 674 | 198 | 0.438 | 0.294 | 0.352 | 0.100 |

##### Without depth gate - all pairs

| threshold_s | pipeline_events | reference_events | matched | precision | recall | f1 | timing_error_s |
|---|---|---|---|---|---|---|---|
| 1.500 | 610 | 1518 | 287 | 0.470 | 0.189 | 0.270 | 0.133 |
| 2.000 | 677 | 1631 | 313 | 0.462 | 0.192 | 0.271 | 0.133 |
| 2.500 | 701 | 1662 | 323 | 0.461 | 0.194 | 0.273 | 0.133 |
| 3.000 | 705 | 1665 | 325 | 0.461 | 0.195 | 0.274 | 0.133 |

##### With depth gate - vehicle-involved pairs (best 2 per threshold and gate version, by F1)

| threshold_s | gate_version | gate | g | pipeline_events | matched | precision | recall | f1 |
|---|---|---|---|---|---|---|---|---|
| 3.000 | v1 | unik3d | 1.000 | 452 | 198 | 0.438 | 0.294 | 0.352 |
| 3.000 | v1 | da3_mono | 1.000 | 447 | 197 | 0.441 | 0.292 | 0.351 |
| 3.000 | v2 | da3_mono | 1.000 | 442 | 196 | 0.443 | 0.291 | 0.351 |
| 2.500 | v1 | unik3d | 1.000 | 448 | 196 | 0.438 | 0.292 | 0.350 |
| 2.500 | v1 | da3_mono | 1.000 | 443 | 195 | 0.440 | 0.291 | 0.350 |
| 2.500 | v2 | da3_mono | 1.000 | 438 | 194 | 0.443 | 0.289 | 0.350 |
| 3.000 | v2 | unik3d | 1.000 | 448 | 196 | 0.438 | 0.291 | 0.349 |
| 2.500 | v2 | unik3d | 1.000 | 444 | 194 | 0.437 | 0.289 | 0.348 |
| 2.000 | v1 | unik3d | 1.000 | 427 | 187 | 0.438 | 0.288 | 0.347 |
| 2.000 | v2 | da3_mono | 1.000 | 417 | 185 | 0.444 | 0.285 | 0.347 |
| 2.000 | v1 | da3_mono | 1.000 | 423 | 186 | 0.440 | 0.286 | 0.347 |
| 1.500 | v2 | da3_mono | 1.000 | 357 | 164 | 0.459 | 0.277 | 0.346 |
| 1.500 | v1 | unik3d | 1.000 | 364 | 165 | 0.453 | 0.279 | 0.346 |
| 1.500 | v1 | unik3d | 0.750 | 360 | 164 | 0.456 | 0.277 | 0.345 |
| 2.000 | v2 | unik3d | 1.000 | 423 | 185 | 0.437 | 0.285 | 0.345 |
| 1.500 | v2 | unik3d | 1.000 | 362 | 164 | 0.453 | 0.277 | 0.344 |

##### Share of vehicle-involved events the gate calls 'different depth' (all thresholds)

Whether these are false alarms is decided by the manual audit (step 10b).

| model | g | ref_flagged_v1 | ref_flagged_v2 | pipe_flagged_v1 | pipe_flagged_v2 |
|---|---|---|---|---|---|
| da3_mono | 0.050 | 0.859 | 0.877 | 0.892 | 0.878 |
| da3_mono | 0.100 | 0.737 | 0.672 | 0.810 | 0.701 |
| da3_mono | 0.200 | 0.491 | 0.374 | 0.615 | 0.358 |
| da3_mono | 0.300 | 0.364 | 0.233 | 0.469 | 0.179 |
| da3_mono | 0.500 | 0.184 | 0.117 | 0.190 | 0.073 |
| da3_mono | 0.750 | 0.067 | 0.073 | 0.060 | 0.044 |
| da3_mono | 1.000 | 0.025 | 0.047 | 0.011 | 0.022 |
| unik3d | 0.050 | 0.834 | 0.815 | 0.896 | 0.850 |
| unik3d | 0.100 | 0.677 | 0.580 | 0.770 | 0.639 |
| unik3d | 0.200 | 0.405 | 0.260 | 0.553 | 0.288 |
| unik3d | 0.300 | 0.295 | 0.162 | 0.369 | 0.135 |
| unik3d | 0.500 | 0.111 | 0.085 | 0.108 | 0.051 |
| unik3d | 0.750 | 0.025 | 0.047 | 0.020 | 0.013 |
| unik3d | 1.000 | 0.007 | 0.030 | 0.000 | 0.009 |

##### Events by pair type (all thresholds)

| pair_type | pipeline | reference |
|---|---|---|
| cyclist-cyclist | 36 | 158 |
| cyclist-pedestrian | 8 | 82 |
| cyclist-vehicle | 108 | 239 |
| pedestrian-pedestrian | 209 | 751 |
| pedestrian-vehicle | 42 | 125 |
| vehicle-vehicle | 302 | 310 |

All numbers: `scores.csv`, `events_pipeline.csv`, `events_reference.csv`, `filtered_counts.csv`; figures: `figures/`.

**Figure 59. `s10_fig1_gate_precision_recall`** (step10_v3_test-dev)

![s10_fig1_gate_precision_recall](report_assets/step10_v3_test-dev/s10_fig1_gate_precision_recall.png)

*Original: `results/step10_v3/test-dev/figures/s10_fig1_gate_precision_recall.png`; PDF: `results/step10_v3/test-dev/figures/s10_fig1_gate_precision_recall.pdf`; plotted numbers: `results/step10_v3/test-dev/figures/s10_fig1_gate_precision_recall.csv`*

**Figure 60. `s10_fig2_depth_difference_matched_vs_not`** (step10_v3_test-dev)

![s10_fig2_depth_difference_matched_vs_not](report_assets/step10_v3_test-dev/s10_fig2_depth_difference_matched_vs_not.png)

*Original: `results/step10_v3/test-dev/figures/s10_fig2_depth_difference_matched_vs_not.png`; PDF: `results/step10_v3/test-dev/figures/s10_fig2_depth_difference_matched_vs_not.pdf`; plotted numbers: `results/step10_v3/test-dev/figures/s10_fig2_depth_difference_matched_vs_not.csv`*

**Figure 61. `s10_fig3_events_per_video`** (step10_v3_test-dev)

![s10_fig3_events_per_video](report_assets/step10_v3_test-dev/s10_fig3_events_per_video.png)

*Original: `results/step10_v3/test-dev/figures/s10_fig3_events_per_video.png`; PDF: `results/step10_v3/test-dev/figures/s10_fig3_events_per_video.pdf`; plotted numbers: `results/step10_v3/test-dev/figures/s10_fig3_events_per_video.csv`*

**Figure 62. `s10_fig4_events_by_pair_type`** (step10_v3_test-dev)

![s10_fig4_events_by_pair_type](report_assets/step10_v3_test-dev/s10_fig4_events_by_pair_type.png)

*Original: `results/step10_v3/test-dev/figures/s10_fig4_events_by_pair_type.png`; PDF: `results/step10_v3/test-dev/figures/s10_fig4_events_by_pair_type.pdf`; plotted numbers: `results/step10_v3/test-dev/figures/s10_fig4_events_by_pair_type.csv`*

Full result files (every row; too long to print here):

- `results/step10_v3/test-dev/events_pipeline.csv`
- `results/step10_v3/test-dev/events_reference.csv`
- `results/step10_v3/test-dev/scores.csv`
- `results/step10_v3/test-dev/filtered_counts.csv`


### 7.6 Rule v3 — manual audit, vehicle pairs (test-dev; Saika + Mahdia)

Gate fixed on val in advance (UniK3D, g = 0.10); success criterion stated in advance.

*Source: `results/step10_v3/test-dev/audit/audit_report.md`*


Blind labels (the labelling pages showed no depth, gate or reference information). False alarm = 'no risk' or 'tracking error'; 'cannot tell' and disagreements are left out. Rates are weighted by the sampling strata.

##### Labels

| label | events |
|---|---|
| no risk | 79 |
| real conflict | 17 |
| tracking error | 10 |
| disagreement | 4 |

##### Agreement between the two annotators (shared events)

| shared_events | percent_agreement | cohen_kappa |
|---|---|---|
| 10 | 0.600 | 0.149 |

##### False-alarm rate without and with the depth gate

real_removed_share = share of the real conflicts the gate throws away (should be small); false_removed_share = share of the false alarms it throws away (should be large).

| gate | g | events_judged | false_alarm_rate | real_removed_share | false_removed_share |
|---|---|---|---|---|---|
| none | nan | 106 | 0.852 | 0.000 | 0.000 |
| da3_mono (gate v2) | 0.050 | 17 | 0.891 | 0.897 | 0.853 |
| da3_mono (gate v2) | 0.100 | 42 | 0.791 | 0.511 | 0.678 |
| da3_mono (gate v2) | 0.200 | 77 | 0.845 | 0.280 | 0.319 |
| da3_mono (gate v2) | 0.300 | 94 | 0.855 | 0.152 | 0.133 |
| da3_mono (gate v2) | 0.500 | 100 | 0.853 | 0.076 | 0.066 |
| da3_mono (gate v2) | 0.750 | 100 | 0.853 | 0.076 | 0.066 |
| da3_mono (gate v2) | 1.000 | 103 | 0.847 | 0.000 | 0.040 |
| unik3d (gate v2) | 0.050 | 24 | 0.875 | 0.845 | 0.811 |
| unik3d (gate v2) | 0.100 | 54 | 0.778 | 0.381 | 0.623 |
| unik3d (gate v2) | 0.200 | 84 | 0.848 | 0.229 | 0.252 |
| unik3d (gate v2) | 0.300 | 98 | 0.849 | 0.076 | 0.093 |
| unik3d (gate v2) | 0.500 | 100 | 0.853 | 0.076 | 0.066 |
| unik3d (gate v2) | 0.750 | 103 | 0.847 | 0.000 | 0.040 |
| unik3d (gate v2) | 1.000 | 104 | 0.848 | 0.000 | 0.027 |

##### Events also found on the ground-truth tracks vs not

| in_reference | events | false_alarm_rate |
|---|---|---|
| False | 45.000 | 0.963 |
| True | 61.000 | 0.773 |

Numbers: `audit_scores.csv`; figure: `figures/s10b_fig1_gate_audit`.

**Figure 63. `s10b_fig1_gate_audit`** (step10_v3_test-dev_audit)

![s10b_fig1_gate_audit](report_assets/step10_v3_test-dev_audit/s10b_fig1_gate_audit.png)

*Original: `results/step10_v3/test-dev/audit/figures/s10b_fig1_gate_audit.png`; PDF: `results/step10_v3/test-dev/audit/figures/s10b_fig1_gate_audit.pdf`; plotted numbers: `results/step10_v3/test-dev/audit/figures/s10b_fig1_gate_audit.csv`*


### 7.7 Rule v3 — manual audit, two-wheeler pairs (val; Saika only)

Motorcycle / bicycle / tricycle pairs with each other or with pedestrians (left out of the first audits by mistake).

*Source: `results/step10_v3/val/audit_twowheeler/audit_report.md`*


Blind labels (the labelling pages showed no depth, gate or reference information). False alarm = 'no risk' or 'tracking error'; 'cannot tell' and disagreements are left out. Rates are weighted by the sampling strata.

##### Labels

| label | events |
|---|---|
| no risk | 43 |
| real conflict | 18 |
| tracking error | 1 |

##### Agreement between the two annotators (shared events)

| shared_events | percent_agreement | cohen_kappa |
|---|---|---|
| 0 | nan | nan |

##### False-alarm rate without and with the depth gate

real_removed_share = share of the real conflicts the gate throws away (should be small); false_removed_share = share of the false alarms it throws away (should be large).

| gate | g | events_judged | false_alarm_rate | real_removed_share | false_removed_share |
|---|---|---|---|---|---|
| none | nan | 62 | 0.710 | 0.000 | 0.000 |
| da3_mono (gate v2) | 0.050 | 30 | 0.767 | 0.611 | 0.477 |
| da3_mono (gate v2) | 0.100 | 50 | 0.720 | 0.222 | 0.182 |
| da3_mono (gate v2) | 0.200 | 60 | 0.700 | 0.000 | 0.045 |
| da3_mono (gate v2) | 0.300 | 62 | 0.710 | 0.000 | 0.000 |
| da3_mono (gate v2) | 0.500 | 62 | 0.710 | 0.000 | 0.000 |
| da3_mono (gate v2) | 0.750 | 62 | 0.710 | 0.000 | 0.000 |
| da3_mono (gate v2) | 1.000 | 62 | 0.710 | 0.000 | 0.000 |
| unik3d (gate v2) | 0.050 | 43 | 0.721 | 0.333 | 0.295 |
| unik3d (gate v2) | 0.100 | 58 | 0.690 | 0.000 | 0.091 |
| unik3d (gate v2) | 0.200 | 62 | 0.710 | 0.000 | 0.000 |
| unik3d (gate v2) | 0.300 | 62 | 0.710 | 0.000 | 0.000 |
| unik3d (gate v2) | 0.500 | 62 | 0.710 | 0.000 | 0.000 |
| unik3d (gate v2) | 0.750 | 62 | 0.710 | 0.000 | 0.000 |
| unik3d (gate v2) | 1.000 | 62 | 0.710 | 0.000 | 0.000 |

##### Events also found on the ground-truth tracks vs not

| in_reference | events | false_alarm_rate |
|---|---|---|
| False | 20.000 | 0.850 |
| True | 42.000 | 0.643 |

Numbers: `audit_scores.csv`; figure: `figures/s10b_fig1_gate_audit`.

**Figure 64. `s10b_fig1_gate_audit`** (twowheeler_val)

![s10b_fig1_gate_audit](report_assets/twowheeler_val/s10b_fig1_gate_audit.png)

*Original: `results/step10_v3/val/audit_twowheeler/figures/s10b_fig1_gate_audit.png`; PDF: `results/step10_v3/val/audit_twowheeler/figures/s10b_fig1_gate_audit.pdf`; plotted numbers: `results/step10_v3/val/audit_twowheeler/figures/s10b_fig1_gate_audit.csv`*


### 7.8 Rule v3 — manual audit, two-wheeler pairs (test-dev; Saika only)

Motorcycle / bicycle / tricycle pairs with each other or with pedestrians (left out of the first audits by mistake).

*Source: `results/step10_v3/test-dev/audit_twowheeler/audit_report.md`*


Blind labels (the labelling pages showed no depth, gate or reference information). False alarm = 'no risk' or 'tracking error'; 'cannot tell' and disagreements are left out. Rates are weighted by the sampling strata.

##### Labels

| label | events |
|---|---|
| no risk | 30 |
| real conflict | 8 |
| tracking error | 2 |

##### Agreement between the two annotators (shared events)

| shared_events | percent_agreement | cohen_kappa |
|---|---|---|
| 0 | nan | nan |

##### False-alarm rate without and with the depth gate

real_removed_share = share of the real conflicts the gate throws away (should be small); false_removed_share = share of the false alarms it throws away (should be large).

| gate | g | events_judged | false_alarm_rate | real_removed_share | false_removed_share |
|---|---|---|---|---|---|
| none | nan | 40 | 0.800 | 0.000 | 0.000 |
| da3_mono (gate v2) | 0.050 | 12 | 0.917 | 0.875 | 0.656 |
| da3_mono (gate v2) | 0.100 | 28 | 0.786 | 0.250 | 0.312 |
| da3_mono (gate v2) | 0.200 | 37 | 0.784 | 0.000 | 0.094 |
| da3_mono (gate v2) | 0.300 | 38 | 0.789 | 0.000 | 0.062 |
| da3_mono (gate v2) | 0.500 | 40 | 0.800 | 0.000 | 0.000 |
| da3_mono (gate v2) | 0.750 | 40 | 0.800 | 0.000 | 0.000 |
| da3_mono (gate v2) | 1.000 | 40 | 0.800 | 0.000 | 0.000 |
| unik3d (gate v2) | 0.050 | 15 | 0.867 | 0.750 | 0.594 |
| unik3d (gate v2) | 0.100 | 27 | 0.741 | 0.125 | 0.375 |
| unik3d (gate v2) | 0.200 | 36 | 0.778 | 0.000 | 0.125 |
| unik3d (gate v2) | 0.300 | 39 | 0.795 | 0.000 | 0.031 |
| unik3d (gate v2) | 0.500 | 40 | 0.800 | 0.000 | 0.000 |
| unik3d (gate v2) | 0.750 | 40 | 0.800 | 0.000 | 0.000 |
| unik3d (gate v2) | 1.000 | 40 | 0.800 | 0.000 | 0.000 |

##### Events also found on the ground-truth tracks vs not

| in_reference | events | false_alarm_rate |
|---|---|---|
| False | 19.000 | 0.895 |
| True | 21.000 | 0.714 |

Numbers: `audit_scores.csv`; figure: `figures/s10b_fig1_gate_audit`.

**Figure 65. `s10b_fig1_gate_audit`** (twowheeler_test-dev)

![s10b_fig1_gate_audit](report_assets/twowheeler_test-dev/s10b_fig1_gate_audit.png)

*Original: `results/step10_v3/test-dev/audit_twowheeler/figures/s10b_fig1_gate_audit.png`; PDF: `results/step10_v3/test-dev/audit_twowheeler/figures/s10b_fig1_gate_audit.pdf`; plotted numbers: `results/step10_v3/test-dev/audit_twowheeler/figures/s10b_fig1_gate_audit.csv`*


## 8. Step 10c — ignore far objects (range filter)

Idea of Saika and Mahdia: far objects should not raise alarms. Tested on the **existing** audit labels (no new labelling):
an event is ignored if either object is farther than X m (median whole-box depth over the event; MoGe-2-Aerial main,
UniK3D second) or, as a depth-free comparison, if a box is smaller than Y px. Limit chosen on val (most false alarms
removed with ≤ 10% of real conflicts lost), checked once on test-dev.

*Source: `results/step10_range/report.md`*


An event is ignored if either object is farther than the limit (median whole-box depth over the event) or, for the depth-free comparison, if a box is smaller than the size limit. Rule fixed in advance: on val, per method, the limit that removes the most false alarms with at most 10% of the real conflicts lost; then checked once on test-dev. Labels: vehicle-pair and two-wheeler audits of rule v3 (val and test-dev). Rates weighted by sampling strata.

##### Chosen limits (on val)

| method | chosen limit |
|---|---|
| moge2_aerial | 60.000 |
| size | 30.000 |
| unik3d | 60.000 |

##### Chosen limits: val and test-dev

| split | method | limit | events_kept | events | real_conflicts | real_removed_n | real_removed_share | false_removed_share | false_alarm_rate_kept |
|---|---|---|---|---|---|---|---|---|---|
| val | moge2_aerial | 60.000 | 148 | 190 | 37 | 2 | 0.054 | 0.261 | 0.764 |
| test-dev | moge2_aerial | 60.000 | 84 | 146 | 25 | 2 | 0.111 | 0.583 | 0.721 |
| val | size | 30.000 | 174 | 190 | 37 | 3 | 0.081 | 0.085 | 0.805 |
| test-dev | size | 30.000 | 108 | 146 | 25 | 2 | 0.033 | 0.287 | 0.803 |
| val | unik3d | 60.000 | 153 | 190 | 37 | 2 | 0.054 | 0.229 | 0.771 |
| test-dev | unik3d | 60.000 | 84 | 146 | 25 | 2 | 0.111 | 0.579 | 0.723 |

##### Main method (moge2_aerial) by pair type

| split | pairs | limit | events_kept | events | real_conflicts | real_removed_n | false_alarm_rate_kept | real_removed_share | false_removed_share |
|---|---|---|---|---|---|---|---|---|---|
| val | two-wheeler pairs | 60.000 | 54 | 62 | 18 | 1 | 0.685 | 0.056 | 0.159 |
| val | vehicle pairs | 60.000 | 94 | 128 | 19 | 1 | 0.809 | 0.053 | 0.303 |
| test-dev | two-wheeler pairs | 60.000 | 37 | 40 | 8 | 0 | 0.784 | 0.000 | 0.094 |
| test-dev | vehicle pairs | 60.000 | 47 | 106 | 17 | 2 | 0.706 | 0.128 | 0.636 |

##### All limits

| split | method | limit | events_kept | events | real_conflicts | real_removed_n | real_removed_share | false_removed_share | false_alarm_rate_kept |
|---|---|---|---|---|---|---|---|---|---|
| val | none | nan | 190 | 190 | 37 | 0 | 0.000 | 0.000 | 0.805 |
| val | moge2_aerial | 20.000 | 3 | 190 | 37 | 35 | 0.946 | 0.993 | 0.333 |
| val | moge2_aerial | 30.000 | 34 | 190 | 37 | 25 | 0.676 | 0.856 | 0.647 |
| val | moge2_aerial | 40.000 | 75 | 190 | 37 | 10 | 0.270 | 0.686 | 0.640 |
| val | moge2_aerial | 60.000 | 148 | 190 | 37 | 2 | 0.054 | 0.261 | 0.764 |
| val | moge2_aerial | 80.000 | 171 | 190 | 37 | 0 | 0.000 | 0.124 | 0.784 |
| val | moge2_aerial | 100.000 | 185 | 190 | 37 | 0 | 0.000 | 0.033 | 0.800 |
| val | unik3d | 20.000 | 6 | 190 | 37 | 35 | 0.946 | 0.974 | 0.667 |
| val | unik3d | 30.000 | 32 | 190 | 37 | 24 | 0.649 | 0.876 | 0.594 |
| val | unik3d | 40.000 | 68 | 190 | 37 | 12 | 0.324 | 0.719 | 0.632 |
| val | unik3d | 60.000 | 153 | 190 | 37 | 2 | 0.054 | 0.229 | 0.771 |
| val | unik3d | 80.000 | 166 | 190 | 37 | 0 | 0.000 | 0.157 | 0.777 |
| val | unik3d | 100.000 | 182 | 190 | 37 | 0 | 0.000 | 0.052 | 0.797 |
| val | size | 10.000 | 190 | 190 | 37 | 0 | 0.000 | 0.000 | 0.805 |
| val | size | 15.000 | 190 | 190 | 37 | 0 | 0.000 | 0.000 | 0.805 |
| val | size | 20.000 | 188 | 190 | 37 | 2 | 0.054 | 0.000 | 0.814 |
| val | size | 30.000 | 174 | 190 | 37 | 3 | 0.081 | 0.085 | 0.805 |
| test-dev | none | nan | 146 | 146 | 25 | 0 | 0.000 | 0.000 | 0.846 |
| test-dev | moge2_aerial | 20.000 | 1 | 146 | 25 | 24 | 0.955 | 1.000 | 0.000 |
| test-dev | moge2_aerial | 30.000 | 16 | 146 | 25 | 20 | 0.839 | 0.921 | 0.731 |
| test-dev | moge2_aerial | 40.000 | 64 | 146 | 25 | 6 | 0.289 | 0.720 | 0.685 |
| test-dev | moge2_aerial | 60.000 | 84 | 146 | 25 | 2 | 0.111 | 0.583 | 0.721 |
| test-dev | moge2_aerial | 80.000 | 100 | 146 | 25 | 0 | 0.000 | 0.448 | 0.753 |
| test-dev | moge2_aerial | 100.000 | 125 | 146 | 25 | 0 | 0.000 | 0.213 | 0.813 |
| test-dev | unik3d | 20.000 | 2 | 146 | 25 | 24 | 0.955 | 0.992 | 0.500 |
| test-dev | unik3d | 30.000 | 11 | 146 | 25 | 23 | 0.939 | 0.936 | 0.852 |
| test-dev | unik3d | 40.000 | 51 | 146 | 25 | 11 | 0.555 | 0.786 | 0.726 |
| test-dev | unik3d | 60.000 | 84 | 146 | 25 | 2 | 0.111 | 0.579 | 0.723 |
| test-dev | unik3d | 80.000 | 100 | 146 | 25 | 0 | 0.000 | 0.448 | 0.753 |
| test-dev | unik3d | 100.000 | 126 | 146 | 25 | 0 | 0.000 | 0.201 | 0.815 |
| test-dev | size | 10.000 | 146 | 146 | 25 | 0 | 0.000 | 0.000 | 0.846 |
| test-dev | size | 15.000 | 144 | 146 | 25 | 0 | 0.000 | 0.020 | 0.844 |
| test-dev | size | 20.000 | 135 | 146 | 25 | 0 | 0.000 | 0.089 | 0.834 |
| test-dev | size | 30.000 | 108 | 146 | 25 | 2 | 0.033 | 0.287 | 0.803 |

Per-event distances: `events_with_distance_<split>.csv`; figure: `figures/fig_range_filter` (+ data).

**Figure 66. `fig_range_filter`** (step10c)

![fig_range_filter](report_assets/step10c/fig_range_filter.png)

*Original: `results/step10_range/figures/fig_range_filter.png`; PDF: `results/step10_range/figures/fig_range_filter.pdf`; plotted numbers: `results/step10_range/figures/data/fig_range_filter.csv`*

Full result files (every row; too long to print here):

- `results/step10_range/events_with_distance_val.csv`
- `results/step10_range/events_with_distance_test-dev.csv`
- `results/step10_range/scores.csv`


## 9. Output videos (snapshots)

Three videos per version (val uav0000137_00458_v; test-dev uav0000355_00001_v, uav0000161_00000_v). Red = conflict,
orange = close interaction. **v3** (no suffix): rule v3, vehicle pairs, larger-object scale — lines to far vehicles,
no motorcycle pairs. **v4**: display like the old pipeline test (mean size, all pairs, per-frame t\* / gap). **v5 (final)**:
v4 + objects beyond 60 m (MoGe-2-Aerial) grey and ignored. The v4 / v5 display rule itself is not audited.

**Figure 67. `test-dev_uav0000161_00000_v_snapshot`** (videos)

![test-dev_uav0000161_00000_v_snapshot](report_assets/videos/test-dev_uav0000161_00000_v_snapshot.png)

*Original: `results/animations/test-dev_uav0000161_00000_v_snapshot.png`*

**Figure 68. `test-dev_uav0000161_00000_v_v4_snapshot`** (videos)

![test-dev_uav0000161_00000_v_v4_snapshot](report_assets/videos/test-dev_uav0000161_00000_v_v4_snapshot.png)

*Original: `results/animations/test-dev_uav0000161_00000_v_v4_snapshot.png`*

**Figure 69. `test-dev_uav0000161_00000_v_v5_snapshot`** (videos)

![test-dev_uav0000161_00000_v_v5_snapshot](report_assets/videos/test-dev_uav0000161_00000_v_v5_snapshot.png)

*Original: `results/animations/test-dev_uav0000161_00000_v_v5_snapshot.png`*

**Figure 70. `test-dev_uav0000355_00001_v_snapshot`** (videos)

![test-dev_uav0000355_00001_v_snapshot](report_assets/videos/test-dev_uav0000355_00001_v_snapshot.png)

*Original: `results/animations/test-dev_uav0000355_00001_v_snapshot.png`*

**Figure 71. `test-dev_uav0000355_00001_v_v4_snapshot`** (videos)

![test-dev_uav0000355_00001_v_v4_snapshot](report_assets/videos/test-dev_uav0000355_00001_v_v4_snapshot.png)

*Original: `results/animations/test-dev_uav0000355_00001_v_v4_snapshot.png`*

**Figure 72. `test-dev_uav0000355_00001_v_v5_snapshot`** (videos)

![test-dev_uav0000355_00001_v_v5_snapshot](report_assets/videos/test-dev_uav0000355_00001_v_v5_snapshot.png)

*Original: `results/animations/test-dev_uav0000355_00001_v_v5_snapshot.png`*

**Figure 73. `val_uav0000137_00458_v_snapshot`** (videos)

![val_uav0000137_00458_v_snapshot](report_assets/videos/val_uav0000137_00458_v_snapshot.png)

*Original: `results/animations/val_uav0000137_00458_v_snapshot.png`*

**Figure 74. `val_uav0000137_00458_v_v4_snapshot`** (videos)

![val_uav0000137_00458_v_v4_snapshot](report_assets/videos/val_uav0000137_00458_v_v4_snapshot.png)

*Original: `results/animations/val_uav0000137_00458_v_v4_snapshot.png`*

**Figure 75. `val_uav0000137_00458_v_v5_snapshot`** (videos)

![val_uav0000137_00458_v_v5_snapshot](report_assets/videos/val_uav0000137_00458_v_v5_snapshot.png)

*Original: `results/animations/val_uav0000137_00458_v_v5_snapshot.png`*

**Figure 76. `test-dev_uav0000161_00000_v_snapshot`** (videos)

![test-dev_uav0000161_00000_v_snapshot](report_assets/videos/test-dev_uav0000161_00000_v_snapshot.png)

*Original: `results/final/videos/test-dev_uav0000161_00000_v_snapshot.png`*

**Figure 77. `test-dev_uav0000161_00000_v_v4_snapshot`** (videos)

![test-dev_uav0000161_00000_v_v4_snapshot](report_assets/videos/test-dev_uav0000161_00000_v_v4_snapshot.png)

*Original: `results/final/videos/test-dev_uav0000161_00000_v_v4_snapshot.png`*

**Figure 78. `test-dev_uav0000161_00000_v_v5_snapshot`** (videos)

![test-dev_uav0000161_00000_v_v5_snapshot](report_assets/videos/test-dev_uav0000161_00000_v_v5_snapshot.png)

*Original: `results/final/videos/test-dev_uav0000161_00000_v_v5_snapshot.png`*

**Figure 79. `test-dev_uav0000355_00001_v_snapshot`** (videos)

![test-dev_uav0000355_00001_v_snapshot](report_assets/videos/test-dev_uav0000355_00001_v_snapshot.png)

*Original: `results/final/videos/test-dev_uav0000355_00001_v_snapshot.png`*

**Figure 80. `test-dev_uav0000355_00001_v_v4_snapshot`** (videos)

![test-dev_uav0000355_00001_v_v4_snapshot](report_assets/videos/test-dev_uav0000355_00001_v_v4_snapshot.png)

*Original: `results/final/videos/test-dev_uav0000355_00001_v_v4_snapshot.png`*

**Figure 81. `test-dev_uav0000355_00001_v_v5_snapshot`** (videos)

![test-dev_uav0000355_00001_v_v5_snapshot](report_assets/videos/test-dev_uav0000355_00001_v_v5_snapshot.png)

*Original: `results/final/videos/test-dev_uav0000355_00001_v_v5_snapshot.png`*

**Figure 82. `val_uav0000137_00458_v_snapshot`** (videos)

![val_uav0000137_00458_v_snapshot](report_assets/videos/val_uav0000137_00458_v_snapshot.png)

*Original: `results/final/videos/val_uav0000137_00458_v_snapshot.png`*

**Figure 83. `val_uav0000137_00458_v_v4_snapshot`** (videos)

![val_uav0000137_00458_v_v4_snapshot](report_assets/videos/val_uav0000137_00458_v_v4_snapshot.png)

*Original: `results/final/videos/val_uav0000137_00458_v_v4_snapshot.png`*

**Figure 84. `val_uav0000137_00458_v_v5_snapshot`** (videos)

![val_uav0000137_00458_v_v5_snapshot](report_assets/videos/val_uav0000137_00458_v_v5_snapshot.png)

*Original: `results/final/videos/val_uav0000137_00458_v_v5_snapshot.png`*


## 10. Final summary tables (all main comparisons)

*Source: `results/final/summary.md`*


##### Tracking on val - best setting per design and depth model (main protocol)

| split | camera_motion | design | depth_model | best_run | HOTA | dHOTA | IDF1 | dIDF1 | IDSW | dIDSW | baseline_HOTA | baseline_IDSW |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| val | GMC | v1 | da3_mono | D7_da3_mono_l0.1_t0.1 | 51.940 | -0.002 | 66.655 | -0.006 | 169 | 13 | 51.942 | 156 |
| val | GMC | v1 | unik3d | D7_unik3d_l0.1_t0.1 | 51.925 | -0.017 | 66.631 | -0.030 | 171 | 15 | 51.942 | 156 |
| val | GMC | v2 | da3_mono | D7b_da3_mono_l0.05_t0.1 | 51.939 | -0.003 | 66.652 | -0.009 | 166 | 10 | 51.942 | 156 |
| val | GMC | v2 | unik3d | D7b_unik3d_l0.05_t0.2 | 51.936 | -0.006 | 66.654 | -0.007 | 163 | 7 | 51.942 | 156 |
| val | GMC | v3 | da3_mono | D7c_da3_mono_k4 | 51.933 | -0.009 | 66.649 | -0.012 | 160 | 4 | 51.942 | 156 |
| val | GMC | v3 | pseudo | D7c_pseudo_k3 | 51.937 | -0.005 | 66.657 | -0.004 | 159 | 3 | 51.942 | 156 |
| val | GMC | v3 | unik3d | D7c_unik3d_k8 | 51.998 | 0.056 | 66.781 | 0.120 | 158 | 2 | 51.942 | 156 |
| val | none | v1 | da3_mono | D8a1_da3_mono_l0.1_t0.1 | 48.469 | 0.150 | 61.139 | 0.165 | 542 | -17 | 48.319 | 559 |
| val | none | v1 | unik3d | D8a1_unik3d_l0.1_t0.1 | 48.423 | 0.104 | 61.089 | 0.115 | 525 | -34 | 48.319 | 559 |
| val | none | v2 | da3_mono | D8a2_da3_mono_l0.2_t0.2 | 48.497 | 0.178 | 61.212 | 0.238 | 538 | -21 | 48.319 | 559 |
| val | none | v2 | unik3d | D8a2_unik3d_l0.2_t0.2 | 48.489 | 0.170 | 61.232 | 0.258 | 537 | -22 | 48.319 | 559 |
| val | none | v3 | da3_mono | D8a3_da3_mono_k2 | 48.319 | 0.000 | 60.982 | 0.008 | 558 | -1 | 48.319 | 559 |
| val | none | v3 | pseudo | D8a3_pseudo_k3 | 48.318 | -0.001 | 60.972 | -0.002 | 560 | 1 | 48.319 | 559 |
| val | none | v3 | unik3d | D8a3_unik3d_k8 | 48.325 | 0.006 | 61.011 | 0.037 | 563 | 4 | 48.319 | 559 |

##### Tracking on test-dev - the 2 x 2 (with / without camera-motion correction x with / without depth)

| camera_motion | design | run | HOTA | dHOTA | IDF1 | dIDF1 | IDSW | dIDSW |
|---|---|---|---|---|---|---|---|---|
| GMC | baseline | baseline_v2G14 | 49.562 | 0.000 | 63.074 | 0.000 | 604 | 0.000 |
| GMC | v1 cost term | D7_da3_mono_l0.1_t0.1 | 49.528 | -0.034 | 63.040 | -0.034 | 594 | -10.000 |
| GMC | v2 ambiguous only | D7b_da3_mono_l0.05_t0.1 | 49.453 | -0.109 | 62.920 | -0.154 | 592 | -12.000 |
| GMC | v3 depth cascade | D7c_unik3d_k8 | 49.387 | -0.175 | 62.818 | -0.256 | 636 | 32.000 |
| none | baseline | baseline_v2T11 | 46.513 | 0.000 | 58.038 | 0.000 | 1671 | 0.000 |
| none | v1 cost term | D8a1_da3_mono_l0.1_t0.1 | 46.589 | 0.076 | 58.131 | 0.093 | 1673 | 2.000 |
| none | v2 ambiguous only | D8a2_da3_mono_l0.2_t0.2 | 46.611 | 0.098 | 58.232 | 0.194 | 1607 | -64.000 |
| none | v3 depth cascade | D8a3_unik3d_k8 | 46.395 | -0.118 | 57.763 | -0.275 | 1749 | 78.000 |

##### Collision risk - manual audits

| audit | events_judged | false_alarm_rate_no_gate | gate | false_alarm_rate_with_gate | false_alarms_removed | real_conflicts_removed |
|---|---|---|---|---|---|---|
| v2_val | 59 | 0.957 | unik3d g=0.1 | 0.923 | 0.456 | 0.000 |
| v3_val | 128 | 0.852 | unik3d g=0.1 | 0.753 | 0.468 | 0.000 |
| v3_testdev | 106 | 0.852 | unik3d g=0.1 | 0.778 | 0.623 | 0.381 |

Figures: `figures/final_fig1_tracking_2x2`, `figures/final_fig2_gate_val_vs_testdev`

**Figure 85. `final_fig1_tracking_2x2`** (final_summary)

![final_fig1_tracking_2x2](report_assets/final_summary/final_fig1_tracking_2x2.png)

*Original: `results/final/figures/final_fig1_tracking_2x2.png`; PDF: `results/final/figures/final_fig1_tracking_2x2.pdf`; plotted numbers: `results/final/figures/final_fig1_tracking_2x2.csv`*

**Figure 86. `final_fig2_gate_val_vs_testdev`** (final_summary)

![final_fig2_gate_val_vs_testdev](report_assets/final_summary/final_fig2_gate_val_vs_testdev.png)

*Original: `results/final/figures/final_fig2_gate_val_vs_testdev.png`; PDF: `results/final/figures/final_fig2_gate_val_vs_testdev.pdf`; plotted numbers: `results/final/figures/final_fig2_gate_val_vs_testdev.csv`*


## 11. Paper tables and figures (Training Guide §18 style)

Redrawn from the saved results in the paper style (serif, column widths, panel letters, colour-blind safe, CIs). LaTeX versions: `results/tables/*.tex`.


### Table: depth_quality_gt_tracks

*Source: `results/tables/depth_quality_gt_tracks.md`*

| Split | Depth model | Separable pairs (%) | Match error (%) | Jump raw (%) | Jump smoothed (%) |
|---|---|---|---|---|---|
| val | DA3 Mono | \underline{81.36} | 1.22 | 0.87 | 0.49 |
| val | UniK3D | 75.95 | \underline{1.09} | 0.86 | 0.43 |
| val | MoGe-2-Aerial | 73.59 | 1.24 | 1.08 | 0.49 |
| train | DA3 Mono | \textbf{84.34} | 1.21 | 0.76 | 0.49 |
| train | UniK3D | 81.21 | \textbf{1.05} | 0.8 | 0.42 |
| train | MoGe-2-Aerial | 79.09 | 1.24 | 0.99 | 0.49 |


### Table: risk_audits

*Source: `results/tables/risk_audits.md`*

| Audit | Judged | Real conflicts | False alarms, no gate (%) | False alarms, with gate (%) | False alarms removed (%) | Real conflicts removed (%) |
|---|---|---|---|---|---|---|
| rule v2 (val) | 59 | 1 | 95.7 [86.5, 100.0] | 92.3 [75.0, 100.0] | 45.6 [27.5, 65.8] | 0.0 (n<5) |
| rule v3 (val) | 128 | 19 | 85.2 [78.9, 91.4] | 75.3 [65.2, 84.7] | 46.8 [37.5, 56.1] | 0.0 [0.0, 17.6] |
| rule v3 (test-dev) | 106 | 17 | 85.2 [78.4, 91.5] | 77.8 [65.9, 88.7] | 62.3 [52.2, 72.2] | 38.1 [11.0, 62.1] |
| two-wheelers (val) | 62 | 18 | 71.0 [59.7, 82.3] | 69.0 [56.4, 80.0] | 9.1 [2.1, 18.2] | 0.0 [0.0, 18.5] |
| two-wheelers (test-dev) | 40 | 8 | 80.0 [67.5, 90.0] | 74.1 [56.7, 88.9] | 37.5 [20.7, 53.3] | 12.5 [0.0, 40.0] |


### Table: risk_range_filter

*Source: `results/tables/risk_range_filter.md`*

| Filter | Limit | Split | False alarms removed (%) | Real conflicts lost | Real conflicts lost (%) | False alarms left (%) |
|---|---|---|---|---|---|---|
| MoGe-2-Aerial | 60 m | val | 26.1 | 2 of 37 | 5.4 | 76.4 |
| MoGe-2-Aerial | 60 m | test-dev | \textbf{58.3} | 2 of 25 | 11.1 | 72.1 |
| UniK3D | 60 m | val | 22.9 | 2 of 37 | 5.4 | 77.1 |
| UniK3D | 60 m | test-dev | \underline{57.9} | 2 of 25 | 11.1 | 72.3 |
| box size | 30 px | val | 8.5 | 3 of 37 | 8.1 | 80.5 |
| box size | 30 px | test-dev | 28.7 | 2 of 25 | 3.3 | 80.3 |


### Table: tracking_testdev_2x2

*Source: `results/tables/tracking_testdev_2x2.md`*

| Camera motion | Depth | HOTA | IDF1 | IDSW | ΔHOTA per video [95% CI] | ΔIDSW per video [95% CI] |
|---|---|---|---|---|---|---|
| with GMC | none (baseline) | \textbf{49.56} | \textbf{63.07} | 604 | -- | -- |
| with GMC | v1 cost term | \underline{49.53} | \underline{63.04} | \underline{594} | -0.07 [-0.40, +0.16] | -0.59 [-2.24, +0.88] |
| with GMC | v2 ambiguous only | 49.45 | 62.92 | \textbf{592} | -0.09 [-0.36, +0.07] | -0.71 [-1.71, +0.12] |
| with GMC | v3 depth cascade | 49.39 | 62.82 | 636 | -0.13 [-0.32, +0.03] | +1.88 [+0.76, +3.12] |
| without GMC | none (baseline) | 46.51 | 58.04 | 1671 | -- | -- |
| without GMC | v1 cost term | 46.59 | 58.13 | 1673 | +0.12 [-0.13, +0.40] | +0.12 [-3.24, +3.18] |
| without GMC | v2 ambiguous only | 46.61 | 58.23 | 1607 | +0.15 [-0.05, +0.40] | -3.76 [-9.94, +0.53] |
| without GMC | v3 depth cascade | 46.4 | 57.76 | 1749 | -0.11 [-0.22, -0.01] | +4.59 [+2.24, +7.47] |


### Table: tracking_val_best

*Source: `results/tables/tracking_val_best.md`*

| Camera motion | Design | Depth model | ΔHOTA | ΔIDF1 | ΔIDSW |
|---|---|---|---|---|---|
| with GMC | v1 cost term | DA3 Mono | -0.002 | -0.006 | 13 |
| with GMC | v1 cost term | UniK3D | -0.017 | -0.03 | 15 |
| with GMC | v2 ambiguous only | DA3 Mono | -0.003 | -0.009 | 10 |
| with GMC | v2 ambiguous only | UniK3D | -0.006 | -0.007 | 7 |
| with GMC | v3 depth cascade | DA3 Mono | -0.009 | -0.012 | 4 |
| with GMC | v3 depth cascade | pseudo-depth | -0.005 | -0.004 | 3 |
| with GMC | v3 depth cascade | UniK3D | 0.056 | 0.12 | 2 |
| without GMC | v1 cost term | DA3 Mono | 0.15 | 0.165 | -17 |
| without GMC | v1 cost term | UniK3D | 0.104 | 0.115 | \textbf{-34} |
| without GMC | v2 ambiguous only | DA3 Mono | \textbf{0.178} | \underline{0.238} | -21 |
| without GMC | v2 ambiguous only | UniK3D | \underline{0.17} | \textbf{0.258} | \underline{-22} |
| without GMC | v3 depth cascade | DA3 Mono | 0.0 | 0.008 | -1 |
| without GMC | v3 depth cascade | pseudo-depth | -0.001 | -0.002 | 1 |
| without GMC | v3 depth cascade | UniK3D | 0.006 | 0.037 | 4 |


### 11.b Paper figures

**Figure 87. `fig_depth_separation`** (paper_figures)

![fig_depth_separation](report_assets/paper_figures/fig_depth_separation.png)

*Original: `results/figures/fig_depth_separation.png`; PDF: `results/figures/fig_depth_separation.pdf`; plotted numbers: `results/figures/data/fig_depth_separation.csv`*

**Figure 88. `fig_depth_weight_val`** (paper_figures)

![fig_depth_weight_val](report_assets/paper_figures/fig_depth_weight_val.png)

*Original: `results/figures/fig_depth_weight_val.png`; PDF: `results/figures/fig_depth_weight_val.pdf`; plotted numbers: `results/figures/data/fig_depth_weight_val.csv`*

**Figure 89. `fig_gate_val_vs_testdev`** (paper_figures)

![fig_gate_val_vs_testdev](report_assets/paper_figures/fig_gate_val_vs_testdev.png)

*Original: `results/figures/fig_gate_val_vs_testdev.png`; PDF: `results/figures/fig_gate_val_vs_testdev.pdf`; plotted numbers: `results/figures/data/fig_gate_val_vs_testdev.csv`*

**Figure 90. `fig_range_filter`** (paper_figures)

![fig_range_filter](report_assets/paper_figures/fig_range_filter.png)

*Original: `results/figures/fig_range_filter.png`; PDF: `results/figures/fig_range_filter.pdf`; plotted numbers: `results/figures/data/fig_range_filter.csv`*

**Figure 91. `fig_risk_false_alarms`** (paper_figures)

![fig_risk_false_alarms](report_assets/paper_figures/fig_risk_false_alarms.png)

*Original: `results/figures/fig_risk_false_alarms.png`; PDF: `results/figures/fig_risk_false_alarms.pdf`; plotted numbers: `results/figures/data/fig_risk_false_alarms.csv`*

**Figure 92. `fig_tracking_2x2_testdev`** (paper_figures)

![fig_tracking_2x2_testdev](report_assets/paper_figures/fig_tracking_2x2_testdev.png)

*Original: `results/figures/fig_tracking_2x2_testdev.png`; PDF: `results/figures/fig_tracking_2x2_testdev.pdf`; plotted numbers: `results/figures/data/fig_tracking_2x2_testdev.csv`*


## 12. Results ledger

Every paper figure / table and the files it is built from.

*Source: `results/LEDGER.md`*


Generated 2026-11-07 01:21 by `scripts/26_paper_outputs.py` (configs/paper.yaml). Every paper figure / table and the result files it is built from. The experiment steps that produced those files are described in `VISDRONE_DEPTH_DECISIONS.md`.

| Output | Built from | Note |
|---|---|---|
| `tables/depth_quality_gt_tracks.tex|csv|md` | `D:/VisDrone_Depth/step6/val/tables/summary.csv`<br>`D:/VisDrone_Depth/step6/train/tables/summary.csv` | Depth on VisDrone ground-truth tracks (whole box): share of neighbouring pairs separable by depth, and frame-to-frame depth change. |
| `figures/fig_depth_separation.pdf|png (+ figures/data/fig_depth_separation.csv)` | `D:/VisDrone_Depth/step6/val/tables/summary.csv`<br>`D:/VisDrone_Depth/step6/train/tables/summary.csv` | (a) val, (b) train |
| `tables/tracking_testdev_2x2.tex|csv|md` | `results/step9/final_testdev.csv`<br>`results/step9/bootstrap_testdev.csv`<br>`results/step8a_testdev/final_testdev.csv`<br>`results/step8a_testdev/bootstrap_testdev.csv` | Test-dev (17 videos, main protocol): Mahdia's trackers with / without camera-motion compensation (GMC), without depth and with each depth design's val-selected setting. Per-video changes with 95\% paired bootstrap intervals over videos. |
| `figures/fig_tracking_2x2_testdev.pdf|png (+ figures/data/fig_tracking_2x2_testdev.csv)` | `results/step9/final_testdev.csv`<br>`results/step9/bootstrap_testdev.csv`<br>`results/step8a_testdev/final_testdev.csv`<br>`results/step8a_testdev/bootstrap_testdev.csv` | change vs the same tracker without depth, test-dev |
| `figures/fig_depth_weight_val.pdf|png (+ figures/data/fig_depth_weight_val.csv)` | `results/step7/grid_val.csv`<br>`results/step7_v2/grid_val.csv`<br>`results/step8a_v1/grid_val.csv`<br>`results/step8a_v2/grid_val.csv` | val, DA3 Mono, best tau per design; λ = 0 = no depth |
| `tables/tracking_val_best.tex|csv|md` | `results/step7/grid_val.csv`<br>`results/step7_v2/grid_val.csv`<br>`results/step7_v3/grid_val.csv`<br>`results/step8a_v1/grid_val.csv`<br>`results/step8a_v2/grid_val.csv`<br>`results/step8a_v3/grid_val.csv` | Val (7 videos, main protocol): best setting of each depth design and depth model, change vs the same tracker without depth. |
| `tables/risk_audits.tex|csv|md` | `results\step10\val\audit\sample.csv`<br>`results\step10\val\audit\labels_*.csv`<br>`results\step10_v3\val\audit\sample.csv`<br>`results\step10_v3\val\audit\labels_*.csv`<br>`results\step10_v3\test-dev\audit\sample.csv`<br>`results\step10_v3\test-dev\audit\labels_*.csv`<br>`results\step10_v3\val\audit_twowheeler\sample.csv`<br>`results\step10_v3\val\audit_twowheeler\labels_*.csv`<br>`results\step10_v3\test-dev\audit_twowheeler\sample.csv`<br>`results\step10_v3\test-dev\audit_twowheeler\labels_*.csv` | Manual audit of the collision-risk events (vehicle-involved pairs). Depth gate: UniK3D, g = 0.1 (fixed on val). Brackets: 95\% bootstrap intervals over events (weighted by the sampling strata). |
| `figures/fig_risk_false_alarms.pdf|png (+ figures/data/fig_risk_false_alarms.csv)` | `results\step10\val\audit\sample.csv`<br>`results\step10\val\audit\labels_*.csv`<br>`results\step10_v3\val\audit\sample.csv`<br>`results\step10_v3\val\audit\labels_*.csv`<br>`results\step10_v3\test-dev\audit\sample.csv`<br>`results\step10_v3\test-dev\audit\labels_*.csv`<br>`results\step10_v3\val\audit_twowheeler\sample.csv`<br>`results\step10_v3\val\audit_twowheeler\labels_*.csv`<br>`results\step10_v3\test-dev\audit_twowheeler\sample.csv`<br>`results\step10_v3\test-dev\audit_twowheeler\labels_*.csv` | false-alarm rate with 95% bootstrap CI |
| `figures/fig_gate_val_vs_testdev.pdf|png (+ figures/data/fig_gate_val_vs_testdev.csv)` | `results\step10_v3\val\audit\audit_scores.csv`<br>`results\step10_v3\test-dev\audit\audit_scores.csv` | depth gate trade-off, (a) val, (b) test-dev; diagonal = no filtering value |
| `tables/risk_range_filter.tex|csv|md` | `results\step10_range\scores.csv`<br>`results\step10_range\events_with_distance_val.csv`<br>`results\step10_range\events_with_distance_test-dev.csv` | Ignoring far objects: an event is dropped if either object is farther than the limit (median whole-box depth) or, without depth, if a box is smaller than the size limit. Limits chosen on val (most false alarms removed with at most 10\% of the real conflicts lost) and applied once to test-dev; existing audit labels (vehicle and two-wheeler pairs). |
| `figures/fig_range_filter.pdf|png (+ figures/data/fig_range_filter.csv)` | `results\step10_range\scores.csv` | made by scripts/27_range_filter.py; (a) val, (b) test-dev; circles = limits chosen on val |
| `animations/*.mp4|png|csv` | `results\final\videos` | output videos (25_risk_video.py). Files without suffix = rule v3 (superseded), _v4 = old-pipeline display, _v5 = v4 + objects beyond 60 m (MoGe-2-Aerial) ignored (final) |
| `summary/environment.json` | `pip freeze of both environments`<br>`nvidia-smi` | recorded after the experiments (the step 7-10 scripts did not save it per run) |


## 13. Limitations

- Risk is measured in the image plane (no calibration); metric depth from monocular models has ~10–15% error.
- Real conflicts are few (8–37 per audit); confidence intervals are wide; annotator agreement kappa 0.55 (val) / 0.15
  (test-dev); the two-wheeler audits have one annotator.
- The 60 m range filter was chosen on val and checked on test-dev labels that had been looked at before; UAVDT is the clean
  confirmation (Mahdia, step 13).
- Rule v3 measures closeness in the larger object's size (over-sensitive near big vehicles); v4 / v5 change this for the
  video only and are not audited.
- Training Guide deviations kept until packaging: hard-coded paths from step 7 on, no timestamps in step 7–10 logs, no per-run
  metadata in steps 7–10 (environment recorded afterwards).


## Appendix — what this report contains

| Section | Figures | Embedded tables |
|---|---|---|
| 1. Setting: data, baseline, protocols | 0 | 0 |
| 2. Step 5 — depth maps for every frame | 2 | 2 |
| 3. Step 6 — depth on ground-truth boxes (val) | 6 | 3 |
| 3. Step 6 — depth on ground-truth boxes (train) | 6 | 3 |
| 4.1 Design v1 — depth in every match. | 5 | 2 |
| 4.2 Design v2 — depth only in ambiguous cases | 5 | 2 |
| 4.3 Design v3 — published depth-cascade matching | 5 | 2 |
| 5. Step 9 — test-dev, once (with GMC) | 2 | 2 |
| 6.1 Summary of the three grids (val) | 0 | 1 |
| 6.2 Design v1 without GMC (val) | 5 | 2 |
| 6.3 Design v2 without GMC (val) | 5 | 2 |
| 6.4 Design v3 without GMC (val) | 5 | 2 |
| 6.5 Test-dev, once (without GMC) | 2 | 2 |
| 7.1 Rule v2 on val (events, gate, reference) | 4 | 6 |
| 7.2 Rule v2 — manual audit (val; Saika + Mahdia) | 1 | 4 |
| 7.3 Rule v3 on val (events, gate, reference) | 4 | 6 |
| 7.4 Rule v3 — manual audit, vehicle pairs (val; Saika + Mahdia) | 1 | 4 |
| 7.5 Rule v3 on test-dev (events, gate, reference) | 4 | 6 |
| 7.6 Rule v3 — manual audit, vehicle pairs (test-dev; Saika + Mahdia) | 1 | 4 |
| 7.7 Rule v3 — manual audit, two-wheeler pairs (val; Saika only) | 1 | 4 |
| 7.8 Rule v3 — manual audit, two-wheeler pairs (test-dev; Saika only) | 1 | 4 |
| 8. Step 10c — ignore far objects (range filter) | 1 | 4 |
| 9. Output videos (snapshots) | 18 | 0 |
| 10. Final summary tables (all main comparisons) | 2 | 3 |
| 11. Paper tables | 0 | 5 |
| 11.b Paper figures | 6 | 0 |
| 12. Results ledger | 0 | 1 |
| **total** | **92** | **76** |
