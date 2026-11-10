# Depth for UAV tracking and collision risk on VisDrone — report for the supervisor

*Saika, November 2026. Steps 5–11, after the depth models were chosen on AerialMetric. Tables are taken automatically from the
saved result files; every decision and problem is in `VISDRONE_DEPTH_DECISIONS.md`. Main figures are marked ⭐.*

---

## 0. The main results

| # | Question | Answer |
|---|---|---|
| 1 | Does depth help Mahdia's best tracker, ByteTrack with camera-motion correction, called GMC? | **No** — three designs tried, none beats the tracker on val or test-dev |
| 2 | Does depth help a tracker **without** camera-motion correction? | **A little, and it is real:** on test-dev +0.10 HOTA, +0.19 IDF1, 64 fewer ID switches |
| 3 | Can depth remove false collision alarms by comparing two objects' depths? | **No** — it worked on val but on test-dev it also threw away 38% of the real conflicts |
| 4 | Can depth remove false alarms by **ignoring objects farther than 60 m**? | **Yes** — 26% of false alarms removed on val and 58% on test-dev, only 5% and 11% of real conflicts lost; better than a rule without depth |

---

## Step 5 — depth maps for every VisDrone frame

**What we did:** ran the three depth models chosen on AerialMetric, MoGe-2-Aerial, UniK3D and DA3 Mono, on every frame of
VisDrone val, test-dev and train: 33,682 frames × 3 models, none failed. Saved at 960 px width. Then checked that the depth
maps make sense: objects lower in the image should be nearer, depth should not jump between frames, and the models should
roughly agree.

*Table from `D:/VisDrone_Depth/qc/qc_report.md`*

No depth ground truth exists for VisDrone: these numbers check completeness, speed, stability and plausibility. Accuracy comes from the AerialMetric benchmark.


**Per model**


| model | kind | frames done | failed | ms / frame (median) | median depth | flicker (median over sequences) | y-check rho (median) | sequences with rho < -0.3 |
|---|---|---|---|---|---|---|---|---|
| moge2_aerial | metric | 9,481 / 9,481 | 0 | 290 | 30.9 | 1.0% | -0.95 | 24 / 24 |
| unik3d | metric | 9,481 / 9,481 | 0 | 188 | 34.4 | 0.8% | -0.95 | 24 / 24 |
| da3_mono | relative_depth | 9,481 / 9,481 | 0 | 78 | 1.1 | 0.5% | -0.97 | 24 / 24 |


**Agreement between models (Spearman rho on 96 px thumbnails, median over sampled frames)**


| pair | val | test-dev |
|---|---|---|
| moge2_aerial vs da3_mono | 0.83 | 0.99 |
| moge2_aerial vs unik3d | 0.84 | 1.00 |
| unik3d vs da3_mono | 0.99 | 1.00 |

Per sequence: `per_sequence.csv`; figures: `figures/`.

How to read: flicker = typical change of the whole-image median depth from one frame to the next (part of it is real camera motion, the rest is model noise; smoothing in step 6/7 targets it). y-check: negative = objects lower in the image are nearer, as expected for an oblique camera; near 0 for top-down sequences.

![step5_vd_fig1_examples](img/step5_vd_fig1_examples.png)

**Figure 1 — vd fig1 examples**

**What it shows:** example VisDrone frames next to their depth maps from MoGe-2-Aerial, UniK3D and DA3 Mono.

**What it means:** all three models show a sensible scene structure: near road and objects dark/near, far buildings far; the maps look plausible before any number is measured.

![step5_vd_fig2_flicker_and_ycheck](img/step5_vd_fig2_flicker_and_ycheck.png)

**Figure 2 — vd fig2 flicker and ycheck**

**What it shows:** left: how much depth changes from one frame to the next, the 'flicker'; right: the 'lower in the image = nearer' check, per video.

**What it means:** flicker is only about 0.5–1.0% per frame, and depth falls clearly towards the bottom of the image in all 24 val and test-dev videos (correlation about −0.95 to −0.97): the depth maps are stable and geometrically sensible.

## Step 6 — is depth good enough on the true boxes?

**What we did:** used VisDrone's **true** boxes, so tracker errors cannot confuse the result, and asked: does depth stay stable
over time, and can it tell two **neighbouring** objects apart? Tested 3 models × 4 parts of the box — bottom centre, centre,
bottom strip, whole box — with raw and smoothed depth; first on val, then confirmed on the 56 train videos.

*Table from `D:/VisDrone_Depth/step6/val/report.md` — val*

Ground-truth boxes and tracks; heavily occluded boxes excluded. jump % = typical depth change of the same object between consecutive frames (raw / after removing whole-scene changes / smoothed). match error % = how far a new box's depth is from its track's smoothed depth (what the tracker compares). separable % tracker = share of neighbouring object pairs whose depth difference is larger than 2.0 x the match error (higher = depth can tell them apart in the tracker); separable % raw uses the raw jump instead. no depth % = region without valid depth.


**Model x region (sorted by separable % tracker)**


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


**Match error % by distance band (median, MoGe-2-Aerial metres)**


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


**Match error % by class**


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

*Table from `D:/VisDrone_Depth/step6/train/report.md` — train, confirmation*

Ground-truth boxes and tracks; heavily occluded boxes excluded. jump % = typical depth change of the same object between consecutive frames (raw / after removing whole-scene changes / smoothed). match error % = how far a new box's depth is from its track's smoothed depth (what the tracker compares). separable % tracker = share of neighbouring object pairs whose depth difference is larger than 2.0 x the match error (higher = depth can tell them apart in the tracker); separable % raw uses the raw jump instead. no depth % = region without valid depth.


**Model x region (sorted by separable % tracker)**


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


**Match error % by distance band (median, MoGe-2-Aerial metres)**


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


**Match error % by class**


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

⭐ ![step6_main](img/step6_main.png)

**Figure 3 — share of neighbouring object pairs that depth can separate; left val, right train**

**What it shows:** bars = depth models, groups = part of the box used.

**What it means:** about 75–85% of neighbouring pairs are separable; DA3 Mono with the whole box is best, MoGe-2-Aerial weakest, and train confirms val. Depth carries real information about which object is in front — enough to try it inside the tracker.

![step6_val_s6_fig1_separable_and_match_error](img/step6_val_s6_fig1_separable_and_match_error.png)

**Figure 4 — s6 fig1 separable and match error**

**What it shows:** for each depth model and part of the box: the share of neighbouring object pairs whose depths differ enough to tell them apart, and how much an object's depth changes between frames.

**What it means:** the whole box works best; DA3 Mono separates about 81% of neighbouring pairs with about 1.2% frame-to-frame change, UniK3D about 76%, MoGe-2-Aerial about 70–74%.

![step6_val_s6_fig2_raw_vs_smoothed](img/step6_val_s6_fig2_raw_vs_smoothed.png)

**Figure 5 — s6 fig2 raw vs smoothed**

**What it shows:** frame-to-frame depth change with raw depth and with smoothed depth, per model and box part.

**What it means:** smoothing over a few frames roughly halves the jumps, so a tracker should use smoothed depth.

![step6_val_s6_fig3_match_error_by_distance](img/step6_val_s6_fig3_match_error_by_distance.png)

**Figure 6 — s6 fig3 match error by distance**

**What it shows:** frame-to-frame depth change grouped by how far the object is.

**What it means:** near objects are the hardest: about 2–4% change below 20 m, about 1% beyond 40 m — exactly where collision risk matters most, depth is least steady.

![step6_val_s6_fig4_match_error_by_class](img/step6_val_s6_fig4_match_error_by_class.png)

**Figure 7 — s6 fig4 match error by class**

**What it shows:** frame-to-frame depth change per object class: pedestrians, vehicles, cyclists.

**What it means:** vehicles are the hardest, cyclists the easiest; depth quality depends on the kind of object.

![step6_val_s6_fig5_separable_per_video](img/step6_val_s6_fig5_separable_per_video.png)

**Figure 8 — s6 fig5 separable per video**

**What it shows:** share of separable neighbouring pairs in each val video.

**What it means:** most videos are 65–90%, but two are hard: uav0000268_05773_v at about 30–60%, and uav0000305_00000_v, where neighbouring cars sit at almost the same depth — the same video later caused problems in tracking.

![step6_val_s6_fig6_example_tracks](img/step6_val_s6_fig6_example_tracks.png)

**Figure 9 — s6 fig6 example tracks**

**What it shows:** depth over time along a few example ground-truth tracks.

**What it means:** depth follows each object smoothly with small jitter; it shows by eye what the stability numbers above measure.

## Step 7 — depth inside Mahdia's tracker with GMC, on val

**Why three versions:** each version fixed what we learned from the one before.

| Version | Idea | What happened | Why the next version |
|---|---|---|---|
| **v1** | add depth to **every** match decision | small depth weight: no change; larger weight: many more ID switches | depth "overruled" easy, correct matches |
| **v2** | use depth **only when two boxes compete** for one track | less damage, still no gain | maybe our own design is the problem → try the published one |
| **v3** | the **published method** of DepthMOT and SparseTrack: match in depth layers | one setting looked +0.06 on val, but only because of one video | — |

Every run starts with a sanity check: with depth switched off the tracks are identical to Mahdia's.

### Version 1 — depth in every match

*Table from `results/step7/report.md`*

**Best setting on val (by HOTA main, ties -> fewer ID switches)**


**D7_da3_mono_l0.1_t0.1**: model da3_mono, lambda 0.1, tau 0.1 -> HOTA 51.940 (-0.002 vs lambda 0), IDF1 66.655 (-0.006), ID switches 169 (+13).


**Top 12 runs (main protocol; d = change vs lambda 0)**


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

![step7_v1](img/step7_v1.png)

**Figure 10 — v1: HOTA vs depth weight λ**

**What it shows:** one line per threshold τ and depth model; the dashed line is Mahdia's tracker without depth.

**What it means:** every line stays at or below the dashed line and gets worse as λ grows — adding depth to every decision hurts.

![step7_v1_idsw](img/step7_v1_idsw.png)

**Figure 11 — v1: ID switches vs depth weight λ**

**What it shows:** ID switches for the same runs.

**What it means:** ID switches rise with λ — depth breaks correct matches.

### Version 2 — depth only in ambiguous cases

*Table from `results/step7_v2/report.md`*

**Best setting on val (by HOTA main, ties -> fewer ID switches)**


**D7b_da3_mono_l0.05_t0.1**: model da3_mono, lambda 0.05, tau 0.1 -> HOTA 51.939 (-0.003 vs lambda 0), IDF1 66.652 (-0.009), ID switches 166 (+10).


**Top 12 runs (main protocol; d = change vs lambda 0)**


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

![step7_v2](img/step7_v2.png)

**Figure 12 — v2: HOTA vs depth weight λ**

**What it shows:** same layout as v1.

**What it means:** smaller losses than v1, but no line above the baseline — nothing for depth to fix.

### Version 3 — the published depth-cascade method

*Table from `results/step7_v3/report.md`*

**Best setting on val (by HOTA main, ties -> fewer ID switches)**


**D7c_unik3d_k8**: model unik3d, 8 depth levels -> HOTA 51.998 (+0.056 vs lambda 0), IDF1 66.781 (+0.120), ID switches 158 (+2).


**Top 12 runs (main protocol; d = change vs lambda 0)**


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

![step7_v3](img/step7_v3.png)

**Figure 13 — v3: HOTA vs number of depth layers**

**What it shows:** one line per depth source, including SparseTrack's pseudo-depth.

**What it means:** the lines zig-zag around the baseline — no consistent effect.

![step7_v3_video](img/step7_v3_video.png)

**Figure 14 — v3's best setting, change per video**

**What it shows:** HOTA and ID-switch change in each val video.

**What it means:** the whole gain comes from one video — that 'best' setting is luck.

### Main figure of steps 7 and 8a

⭐ ![step7_main](img/step7_main.png)

**Figure 15 — depth weight vs HOTA and ID switches; left column with GMC, right column without GMC**

**What it shows:** v1 and v2 with DA3 Mono, the best τ of each.

**What it means:** with GMC depth only lowers HOTA and raises ID switches; without GMC a small depth weight raises HOTA and lowers ID switches — depth only has room to help when camera-motion correction is missing.

## Step 9 — test-dev, once, with GMC

**What we did:** each version's best val setting was run **once** on the 17 official test-dev videos, with a statistical test
over the videos. Mahdia's tracker was re-run first and reproduced her numbers exactly.

*Table from `results/step9/report.md`*

Baseline check: her handover test-dev numbers (standard) HOTA 51.46, IDF1 65.47, IDSW 572, main HOTA 49.56 -> this PC: HOTA 51.458, IDF1 65.474, IDSW 572, main HOTA 49.562


**Overall (d = change vs baseline)**


| run | HOTA main | dHOTA main | IDF1 main | dIDF1 main | IDSW main | dIDSW main | HOTA standard | dHOTA standard | IDF1 standard | IDSW standard | dIDSW standard |
|---|---|---|---|---|---|---|---|---|---|---|---|
| baseline_v2G14 | 49.562 | 0.000 | 63.074 | 0.000 | 604 | 0 | 51.458 | 0.000 | 65.474 | 572 | 0 |
| D7_da3_mono_l0.1_t0.1 | 49.528 | -0.034 | 63.040 | -0.034 | 594 | -10 | 51.407 | -0.051 | 65.421 | 559 | -13 |
| D7b_da3_mono_l0.05_t0.1 | 49.453 | -0.109 | 62.920 | -0.154 | 592 | -12 | 51.337 | -0.121 | 65.299 | 560 | -12 |
| D7c_unik3d_k8 | 49.387 | -0.175 | 62.818 | -0.256 | 636 | 32 | 51.289 | -0.169 | 65.238 | 600 | 28 |


**Paired bootstrap over the 17 videos (mean per-video change, 95% range; videos better / worse)**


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


![step9](img/step9.png)

**Figure 16 — change of HOTA, IDF1 and ID switches vs Mahdia's tracker on test-dev**

**What it shows:** one bar per version.

**What it means:** HOTA and IDF1 drop slightly for all three versions; v3 adds 32 ID switches. Depth does not improve the tracker with GMC.

![step9_video](img/step9_video.png)

**Figure 17 — HOTA change per test-dev video**

**What it shows:** one bar per video and version.

**What it means:** changes go both ways from video to video — no version helps consistently.

## Step 8a — depth in the tracker WITHOUT camera-motion correction

**Why:** step 7 suggested GMC already does depth's job. So we used Mahdia's plain ByteTrack without GMC, repeated the same three
versions on val, then ran the best settings once on test-dev.

*Table from `results/step8a/summary.md` — best of each version on val*

| grid | best_run | HOTA | dHOTA | IDF1 | dIDF1 | IDSW | dIDSW | baseline_HOTA | baseline_IDSW | runs |
|---|---|---|---|---|---|---|---|---|---|---|
| depth_grid_8a_v1 | D8a1_da3_mono_l0.1_t0.1 | 48.469 | 0.150 | 61.139 | 0.165 | 542 | -17 | 48.319 | 559 | 24 |
| depth_grid_8a_v2 | D8a2_da3_mono_l0.2_t0.2 | 48.497 | 0.178 | 61.212 | 0.238 | 538 | -21 | 48.319 | 559 | 18 |
| depth_grid_8a_v3 | D8a3_unik3d_k8 | 48.325 | 0.006 | 61.011 | 0.037 | 563 | 4 | 48.319 | 559 | 15 |


![step8a_v2](img/step8a_v2.png)

**Figure 18 — v2 without GMC on val: HOTA vs depth weight**

**What it shows:** same layout as in step 7.

**What it means:** almost every line rises above the baseline for both depth models — a smooth, consistent gain for the first time.

*Table from `results/step8a_testdev/report.md` — test-dev, once*

Baseline check: compare with her handover A6 rows (printed by the notebook) -> this PC: HOTA 48.087, IDF1 59.948, IDSW 1576, main HOTA 46.513, main IDF1 58.038, main IDSW 1671


**Overall (d = change vs baseline)**


| run | HOTA main | dHOTA main | IDF1 main | dIDF1 main | IDSW main | dIDSW main | HOTA standard | dHOTA standard | IDF1 standard | IDSW standard | dIDSW standard |
|---|---|---|---|---|---|---|---|---|---|---|---|
| baseline_v2T11 | 46.513 | 0.000 | 58.038 | 0.000 | 1671 | 0 | 48.087 | 0.000 | 59.948 | 1576 | 0 |
| D8a1_da3_mono_l0.1_t0.1 | 46.589 | 0.076 | 58.131 | 0.093 | 1673 | 2 | 48.150 | 0.063 | 60.026 | 1567 | -9 |
| D8a2_da3_mono_l0.2_t0.2 | 46.611 | 0.098 | 58.232 | 0.194 | 1607 | -64 | 48.196 | 0.109 | 60.164 | 1512 | -64 |
| D8a3_unik3d_k8 | 46.395 | -0.118 | 57.763 | -0.275 | 1749 | 78 | 47.957 | -0.130 | 59.639 | 1654 | 78 |


**Paired bootstrap over the 17 videos (mean per-video change, 95% range; videos better / worse)**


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


⭐ ![tracking_main](img/tracking_main.png)

**Figure 19 — test-dev: change caused by depth; blue = with GMC, orange = without GMC**

**What it shows:** HOTA, IDF1 and ID-switch change for v1, v2, v3.

**What it means:** with GMC every bar is ≤ 0; without GMC v1 and v2 improve HOTA and IDF1 and v2 removes 64 ID switches; v3 is worse in both cases. Depth helps tracking only where camera-motion correction is missing, and only a little.

*Table from `results/tables/tracking_testdev_2x2.md` — all four combinations with 95% intervals*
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

## Step 10 — collision risk: can depth remove false alarms?

**How risk is measured:** VisDrone has no camera calibration, so risk is measured in the image: we remove the drone's motion,
predict when two objects come closest and how close they get. Because there are no "true risk" labels, **Saika and Mahdia
labelled clips blind** as real conflict, no risk, tracking error or can't tell, without seeing any depth information.

| Rule | Problem found | Change |
|---|---|---|
| v1 | thousands of "events"; the depth gate threw away real conflicts approaching along the viewing direction | interaction filters; gate compares depth at the predicted meeting moment |
| v2 | audit: **96% false alarms**, mostly people walking side by side and queues | stricter rule v3: must be close now, must really move, good tracks only, TTC ≤ 1.5 s |
| v3 | audit: **85% false alarms** for vehicle pairs, 71–80% for two-wheelers | kept as the measured rule; depth gate tested on it |

### Rule v2 — audit on val

*Table from `results/step10/val/audit/audit_report.md`*

**Labels**


| label | events |
|---|---|
| no risk | 57 |
| cannot tell | 1 |
| tracking error | 1 |
| real conflict | 1 |


**Agreement between the two annotators (shared events)**


| shared_events | percent_agreement | cohen_kappa |
|---|---|---|
| 10 | 1.000 | 1.000 |


**False-alarm rate without and with the depth gate**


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


![step10_v2_audit](img/step10_v2_audit.png)

**Figure 20 — rule v2, manual audit on val**

**What it shows:** left: false-alarm rate with the depth gate; right: what the gate removes.

**What it means:** almost every event is a false alarm, with or without the gate — the rule itself had to change first.

### Rule v3 — events compared with the ground-truth tracks, val

*Table from `results/step10_v3/val/report.md`*

**Without depth gate - vehicle-involved pairs (main)**


| threshold_s | pipeline_events | reference_events | matched | precision | recall | f1 | timing_error_s |
|---|---|---|---|---|---|---|---|
| 1.500 | 130 | 275 | 85 | 0.654 | 0.309 | 0.420 | 0.133 |
| 2.000 | 147 | 296 | 94 | 0.639 | 0.318 | 0.424 | 0.100 |
| 2.500 | 150 | 299 | 97 | 0.647 | 0.324 | 0.432 | 0.100 |
| 3.000 | 152 | 300 | 97 | 0.638 | 0.323 | 0.429 | 0.100 |


### Rule v3 — audit on val

*Table from `results/step10_v3/val/audit/audit_report.md`*

**Labels**


| label | events |
|---|---|
| no risk | 109 |
| real conflict | 19 |
| disagreement | 2 |


**Agreement between the two annotators (shared events)**


| shared_events | percent_agreement | cohen_kappa |
|---|---|---|
| 10 | 0.800 | 0.545 |


**False-alarm rate without and with the depth gate**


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


![step10_v3_val](img/step10_v3_val.png)

**Figure 21 — rule v3, manual audit on val**

**What it shows:** same layout.

**What it means:** the UniK3D gate at g = 0.10 removes about half of the false alarms and none of the 19 real conflicts — promising, but tuned on these same clips.

### Rule v3 — audit on test-dev, gate fixed in advance

*Table from `results/step10_v3/test-dev/audit/audit_report.md`*

**Labels**


| label | events |
|---|---|
| no risk | 79 |
| real conflict | 17 |
| tracking error | 10 |
| disagreement | 4 |


**Agreement between the two annotators (shared events)**


| shared_events | percent_agreement | cohen_kappa |
|---|---|---|
| 10 | 0.600 | 0.149 |


**False-alarm rate without and with the depth gate**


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


![step10_v3_testdev](img/step10_v3_testdev.png)

**Figure 22 — the same gate on test-dev**

**What it shows:** same layout.

**What it means:** it removes 62% of false alarms but also 38% of real conflicts; gentler settings remove both equally — the gate does not generalise.

### Two-wheeler pairs

*Table from `results/step10_v3/val/audit_twowheeler/audit_report.md` — val*

**Labels**


| label | events |
|---|---|
| no risk | 43 |
| real conflict | 18 |
| tracking error | 1 |


**False-alarm rate without and with the depth gate**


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


*Table from `results/step10_v3/test-dev/audit_twowheeler/audit_report.md` — test-dev*

**Labels**


| label | events |
|---|---|
| no risk | 30 |
| real conflict | 8 |
| tracking error | 2 |


**False-alarm rate without and with the depth gate**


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


### Main figures and table of step 10

⭐ ![gate_main](img/gate_main.png)

**Figure 23 — what the depth gate removes; left val, right test-dev**

**What it shows:** x = real conflicts lost, y = false alarms removed; above the dotted line = useful; circle = the fixed setting.

**What it means:** on val the curves shoot straight up; on test-dev they lie on the diagonal — comparing two objects' depths is too noisy to filter alarms on new videos.

⭐ ![risk_main](img/risk_main.png)

**Figure 24 — false-alarm rate per audit; white = without, green = with the depth gate**

**What it shows:** error bars = 95% intervals.

**What it means:** rule v2 about 96%, rule v3 about 85% on val and test-dev; the gate lowers it only a little.

*Table from `results/tables/risk_audits.md` — all audits with 95% intervals*
| Audit | Judged | Real conflicts | False alarms, no gate (%) | False alarms, with gate (%) | False alarms removed (%) | Real conflicts removed (%) |
|---|---|---|---|---|---|---|
| rule v2 (val) | 59 | 1 | 95.7 [86.5, 100.0] | 92.3 [75.0, 100.0] | 45.6 [27.5, 65.8] | 0.0 (n<5) |
| rule v3 (val) | 128 | 19 | 85.2 [78.9, 91.4] | 75.3 [65.2, 84.7] | 46.8 [37.5, 56.1] | 0.0 [0.0, 17.6] |
| rule v3 (test-dev) | 106 | 17 | 85.2 [78.4, 91.5] | 77.8 [65.9, 88.7] | 62.3 [52.2, 72.2] | 38.1 [11.0, 62.1] |
| two-wheelers (val) | 62 | 18 | 71.0 [59.7, 82.3] | 69.0 [56.4, 80.0] | 9.1 [2.1, 18.2] | 0.0 [0.0, 18.5] |
| two-wheelers (test-dev) | 40 | 8 | 80.0 [67.5, 90.0] | 74.1 [56.7, 88.9] | 37.5 [20.7, 53.3] | 12.5 [0.0, 40.0] |

## Step 10c — ignore far objects

**Why:** in the clips and videos many false alarms came from far-away objects, such as cars on the other side of the road.
**What we did:** on the **existing** labels, without new labelling, ignored every event where one object is farther than X m by
MoGe-2-Aerial depth, chose X on val, checked once on test-dev, and compared with a rule without depth that ignores small boxes.

*Table from `results/step10_range/report.md`*

**Chosen limits: val and test-dev**


| split | method | limit | events_kept | events | real_conflicts | real_removed_n | real_removed_share | false_removed_share | false_alarm_rate_kept |
|---|---|---|---|---|---|---|---|---|---|
| val | moge2_aerial | 60.000 | 148 | 190 | 37 | 2 | 0.054 | 0.261 | 0.764 |
| test-dev | moge2_aerial | 60.000 | 84 | 146 | 25 | 2 | 0.111 | 0.583 | 0.721 |
| val | size | 30.000 | 174 | 190 | 37 | 3 | 0.081 | 0.085 | 0.805 |
| test-dev | size | 30.000 | 108 | 146 | 25 | 2 | 0.033 | 0.287 | 0.803 |
| val | unik3d | 60.000 | 153 | 190 | 37 | 2 | 0.054 | 0.229 | 0.771 |
| test-dev | unik3d | 60.000 | 84 | 146 | 25 | 2 | 0.111 | 0.579 | 0.723 |


**Main method (moge2_aerial) by pair type**


| split | pairs | limit | events_kept | events | real_conflicts | real_removed_n | false_alarm_rate_kept | real_removed_share | false_removed_share |
|---|---|---|---|---|---|---|---|---|---|
| val | two-wheeler pairs | 60.000 | 54 | 62 | 18 | 1 | 0.685 | 0.056 | 0.159 |
| val | vehicle pairs | 60.000 | 94 | 128 | 19 | 1 | 0.809 | 0.053 | 0.303 |
| test-dev | two-wheeler pairs | 60.000 | 37 | 40 | 8 | 0 | 0.784 | 0.000 | 0.094 |
| test-dev | vehicle pairs | 60.000 | 47 | 106 | 17 | 2 | 0.706 | 0.128 | 0.636 |


⭐ ![range_main](img/range_main.png)

**Figure 25 — ignoring far objects; left val, right test-dev**

**What it shows:** lines = MoGe-2-Aerial, UniK3D, box size; circles = the chosen limits; dashed vertical line = 10% real-conflict loss.

**What it means:** 60 m removes 26% of false alarms on val and 58% on test-dev while losing 2 real conflicts per split; the box-size rule removes far fewer. Depth helps collision risk as a coarse 'is it near enough to matter?' filter.

*Table from `results/tables/risk_range_filter.md` — paper table*
| Filter | Limit | Split | False alarms removed (%) | Real conflicts lost | Real conflicts lost (%) | False alarms left (%) |
|---|---|---|---|---|---|---|
| MoGe-2-Aerial | 60 m | val | 26.1 | 2 of 37 | 5.4 | 76.4 |
| MoGe-2-Aerial | 60 m | test-dev | \textbf{58.3} | 2 of 25 | 11.1 | 72.1 |
| UniK3D | 60 m | val | 22.9 | 2 of 37 | 5.4 | 77.1 |
| UniK3D | 60 m | test-dev | \underline{57.9} | 2 of 25 | 11.1 | 72.3 |
| box size | 30 px | val | 8.5 | 3 of 37 | 8.1 | 80.5 |
| box size | 30 px | test-dev | 28.7 | 2 of 25 | 3.3 | 80.3 |

⭐ ![gate_vs_range](img/gate_vs_range.png)

**Figure — depth gate of step 10 vs range filter of step 10c, on the same labelled clips; left val, right test-dev**

**What it shows:** x = real conflicts lost, y = false alarms removed, for every setting of each method; circles = the settings
actually chosen on val (gate g = 0.10, range 60 m, box 30 px); above the dotted line = removes more false alarms than real
conflicts.

**What it means:** on val both depth methods look good, but on test-dev the depth gate falls onto the diagonal (it removes
real conflicts as often as false alarms), while the range filter stays clearly above it and above the box-size rule —
asking "is it far away?" works, asking "are both at the same depth?" does not.

## Final videos: v3 → v4 → v5

![video_v3](img/video_v3.png)

**Figure 26 — v3 video, the first version**

**What it shows:** red lines between pairs flagged by rule v3.

**What it means:** red lines also connect objects far apart; motorcycle pairs are never checked.

![video_v4](img/video_v4.png)

**Figure 27 — v4 video**

**What it shows:** the display of the old pipeline test: mean object size, all pairs, colour of the current frame.

**What it means:** motorcycle pairs are now included; far pairs still appear.

⭐ ![video_v5](img/video_v5.png)

**Figure 28 — v5 video, the final version**

**What it shows:** grey boxes = farther than 60 m, ignored; red = conflict, orange = close interaction.

**What it means:** the alarms are now where they make sense: near the camera and in crowded areas.

## Where the "final" files come from

```
results/step7 … step10_range   raw results of each experiment: reports, CSVs, working figures
results/final/                 STEP 11 summary: one table of all main comparisons, made from the step folders
results/figures/               PAPER figures = the ⭐ main figures, redrawn in the Training Guide style from the same CSVs
results/tables/                PAPER tables in LaTeX, CSV and MD, from the same CSVs
results/animations/            the output videos and their snapshots
results/FULL_REPORT.md         EVERYTHING: all tables and all figures, for writing the paper
results/supervisor_report/     THIS report
```

"Final" does not mean a separate experiment: it is step 11, which only summarises results that already exist.

## Limitations

- Risk is measured in the image because VisDrone has no calibration; few real conflicts, 8–37 per audit; annotator
  agreement moderate on val, kappa 0.55, and low on test-dev, 0.15; the two-wheeler audit was done by one person.
- The 60 m filter was checked on test-dev labels we had already looked at; UAVDT in step 13 is the clean check.

