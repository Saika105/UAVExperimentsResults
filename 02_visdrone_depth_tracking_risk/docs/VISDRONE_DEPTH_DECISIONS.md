# Depth on VisDrone (steps 5–10c): decisions, problems and why

## Supervisor summary — the whole story on one page (7 Nov)

*Each row: what we wanted, what went wrong or what we found, what we decided and why, and the result. Details, every
setting and every number follow in the step sections below; every change is in the version history at the end (v1–v58).*

| Step | Question | Problem met / finding | Decision and why | Result |
|---|---|---|---|---|
| 5 | Depth maps for all VisDrone frames | full-size maps would need ~60 GB; one model left 2% pixels empty (sky) | save at 960 px, float16 (models work at ≤ 1,000 px internally); treat empty pixels as "no depth" | 33,682 frames × 3 models, 0 failed; depth plausible in 24 / 24 videos |
| 6 | Is depth stable and does it separate neighbouring objects? (true boxes, no tracker) | — | test 3 models × 4 box regions × raw / smoothed on val, confirm on train (never test-dev: step 6 makes choices) | ~80% of neighbouring pairs separable, ~1% frame-to-frame change; best DA3 Mono + whole box |
| 7 | Does depth help Mahdia's ByteTrack + camera-motion correction (GMC)? | v1 (depth in every match) and v2 (only in ambiguous cases) gave no gain; v3 (published DepthMOT/SparseTrack method) looked +0.06 on val but carried by one video | 3 designs, tuned on val only; λ = 0 must reproduce her tracker byte-for-byte (it did); read gains critically (winner's curse) | no gain beyond noise; matches DepthMOT's own VisDrone table |
| 9 | Same on test-dev, once | — | each design's val choice run once; paired bootstrap over videos | no HOTA / IDF1 gain; v3 significantly more ID switches (+32) |
| 8a | Does depth help **without** GMC? | step 8 had been skipped silently — restored | same 3 designs on her plain ByteTrack | small but real gain (v2: +0.10 HOTA, +0.19 IDF1 significant, −64 ID switches) → GMC already covers most of what depth could do |
| 10 | Collision risk: can depth filter false alarms? | rule v1/v2 measured "close" not "risk" (thousands of events, ~96% false alarms); first depth gate rejected real conflicts along the viewing direction; audit scoring once used the wrong label file; two-wheeler pairs had been left out | rule v3 (stricter, larger-object scale, motion and track-quality filters); gate v2 (depth at closest approach); blind manual audits by Saika and Mahdia (Steinmaßl et al. protocol); fixed bugs; extra two-wheeler audit | rule v3: ~85% false alarms (vehicles), 71–80% (two-wheelers); **depth gate: 47% of false alarms removed with 0 real lost on val, but 38% real lost on test-dev → does not generalise**; annotator agreement kappa 0.55 (val) / 0.15 (test-dev) |
| 10c | Ignore far objects (idea of Saika and Mahdia) | videos showed alarms between far / opposite-side objects | range filter: ignore events with an object beyond X m (MoGe-2-Aerial), chosen on val on the existing labels, checked on test-dev; box size as depth-free comparison | **60 m: 26% (val) / 58% (test-dev) of false alarms removed, 5% / 11% of real conflicts lost — first depth use that generalises; beats box size** |
| 11 | Paper outputs | figures / tables did not follow the Training Guide §18 (I had only a summary of the guide) | redrawn from saved results: guide style, panel letters, LaTeX tables with CIs, ledger, environment record | done; remaining deviations (.env paths, timestamps) listed for packaging |

**Overall finding:** monocular depth does **not** help as a fine cue (association cost, depth-difference gate) on VisDrone
with a strong tracker; it helps a little where camera-motion correction is missing, and it **does help as a coarse range
filter** for collision-risk alarms. Limitations: small numbers of real conflicts, moderate-to-low annotator agreement,
test-dev labels re-used for 10c, risk measured in the image plane (no calibration).

---


## Where to find everything (local PC and GitHub) — read this before showing results

*GitHub repo:* `github.com/Saika105/UAVExperimentsResults`, folder **`02_visdrone_depth_tracking_risk/`** (below shortened to
**GH**). Locally, results are in **`D:\UAV_Tracking\results\`** (shortened to **R**) and **`D:\VisDrone_Depth\`** (**VD**);
notebooks in **`D:\UAV Project Codes\Running Depth Algos on VisDrone\`** (**NB**).

### Start here (for the supervisor)

| What | Local | GitHub |
|---|---|---|
| **This decision file** (story, every decision / problem / fix) | `D:\UAV_Tracking\docs\VISDRONE_DEPTH_DECISIONS.md` | GH `docs/VISDRONE_DEPTH_DECISIONS.md` (also repo root) |
| **Full report: every table + every figure** | `R\FULL_REPORT.md` (+ figures in `R\report_assets\`) | GH `results/FULL_REPORT.md` |
| **Paper figures** (Training Guide style, PDF + PNG) | `R\figures\` (plotted numbers in `R\figures\data\`) | GH `results/figures/` |
| **Paper tables** (LaTeX + CSV + MD) | `R\tables\` | GH `results/tables/` |
| **Which file made which figure / table** | `R\LEDGER.md` | GH `results/LEDGER.md` |
| **Final summary of all comparisons** | `R\final\summary.md` | GH `results/final/summary.md` |
| **Final videos (v5)** | `R\animations\*_v5.mp4` (also `R\final\videos\`) | not on GitHub (too big) — snapshots: GH `results/animations/*_v5_snapshot.png` |
| Handover to Mahdia | `D:\UAV_Tracking\docs\HANDOVER_B_SAIKA_TO_MAHDIA.md`, zips `D:\UAV_Tracking\handover_B_saika.zip`, `handover_B2_depth.zip` | GH `docs/` |

### Step by step

| Step / version | Notebook (NB = …\Running Depth Algos on VisDrone) | Results (local) | GitHub (GH) |
|---|---|---|---|
| **Step 5** depth maps | `NB\Step5\visdrone_depth_step5.ipynb` (and an older copy `…step5(2).ipynb`) | maps: `VD\depth\<model>\<split>\` (not on GitHub); quality checks: `VD\qc\` | GH `results_depth/qc/`, notebook GH `notebooks/Step5/` |
| **Step 6** depth on true boxes | `NB\Step6\visdrone_step6_depth_analysis.ipynb` (and `…analysis2.ipynb`) | `VD\step6\val\`, `VD\step6\train\` (report.md, tables, figures) | GH `results_depth/step6/` |
| **Step 7 v1** depth in every match (with GMC) | `NB\Step7\visdrone_step7_depth_tracking.ipynb` (and `…tracking1.ipynb`) | `R\step7\` | GH `results/step7/` |
| **Step 7 v2** ambiguous only | `NB\Step7\step7_v2_clean.ipynb` | `R\step7_v2\` | GH `results/step7_v2/` |
| **Step 7 v3** depth cascade | `NB\Step7\step7_v3_clean.ipynb` | `R\step7_v3\` | GH `results/step7_v3/` |
| **Step 9** test-dev with GMC | `NB\Step9\step9_testdev.ipynb` | `R\step9\` | GH `results/step9/` |
| **Step 8a** without GMC (val, 3 designs) | `NB\Step8\step8a_no_gmc.ipynb` | `R\step8a\summary.md`, `R\step8a_v1\`, `R\step8a_v2\`, `R\step8a_v3\` | GH `results/step8a*/` |
| **Step 8a** test-dev | `NB\Step8\step8a_testdev.ipynb` | `R\step8a_testdev\` | GH `results/step8a_testdev/` |
| **Step 10 rule v1** (first risk rule) | `NB\Step10\step10a_risk.ipynb` | **not kept** — overwritten by rule v2 in the same folder; its numbers are only in this file (section "Step 10a — first result on val") | — |
| **Step 10 rule v2** + its audit | `NB\Step10\step10a_risk_v2.ipynb`, audit `NB\Step10\step10b_audit.ipynb` | `R\step10\val\` (report, events, figures); audit `R\step10\val\audit\` | GH `results/step10/val/` |
| **Step 10 rule v3** val + audit | `NB\Step10\step10_rule_v3.ipynb` | `R\step10_v3\val\`; audit `R\step10_v3\val\audit\` | GH `results/step10_v3/val/` |
| **Step 10 rule v3** test-dev + audit | `NB\Step10\step10_testdev.ipynb` | `R\step10_v3\test-dev\`; audit `…\test-dev\audit\` | GH `results/step10_v3/test-dev/` |
| **Two-wheeler audits** (val, test-dev) | `NB\Step10\two_wheeler_audit.ipynb` | `R\step10_v3\val\audit_twowheeler\`, `R\step10_v3\test-dev\audit_twowheeler\` | GH same paths under `results/` |
| **Step 10c** range filter (60 m) | `NB\Step10\step10c_range_filter.ipynb` | `R\step10_range\` | GH `results/step10_range/` |
| **Videos v3** (no suffix, superseded) | `NB\Step11\final_summary_and_videos.ipynb` | snapshots + events in `R\final\videos\`, `R\animations\` (videos deleted) | GH `results/animations/` (snapshots) |
| **Video rule v4** | `NB\Step11\fix_video_and_figures.ipynb` | events `R\step10_v4\`; snapshots `…_v4_snapshot.png` (videos deleted) | GH `results/step10_v4/`, `results/animations/` |
| **Video v5 (final)** | `NB\Step11\video_v5_range.ipynb` | `R\final\videos\*_v5.*`, `R\animations\*_v5.*` | snapshots on GH |
| **Step 11** summary, paper outputs | `NB\Step11\final_summary_and_videos.ipynb`, `paper_outputs.ipynb`, `paper_outputs_update.ipynb` | `R\final\`, `R\figures\`, `R\tables\`, `R\LEDGER.md`, `R\summary\environment.json` | GH `results/final/`, `figures/`, `tables/` |
| **Full report** | `D:\UAV Project Codes\full_report.ipynb` | `R\FULL_REPORT.md`, `R\report_assets\` | GH `results/FULL_REPORT.md` |
| Checks (handover A, VisDrone) | `D:\UAV Project Codes\Checks\` | — | GH `notebooks/checks/` |
| **All code** (.py) and settings (.yaml) | written by the notebooks | `D:\UAV_Tracking\scripts\`, `configs\`, `viz\`; depth stage `D:\AerialMetric_Bench\visdrone\`, `vd.py` | GH `code/` |

Not on GitHub (too big, can be re-made): depth maps (`VD\depth\`), tracking runs (`D:\UAV_Tracking\runs\`), caches,
audit GIF clips, videos. Where two copies of a notebook exist (Step 5, 6, 7), the one **without** a number is the one these
results came from; the numbered copy is an earlier / alternative version (check the file dates if unsure).

---

# Step 5 — depth maps on VisDrone: decisions and why

*Running the selected depth models on every VisDrone-MOT val + test-dev frame. Started 30 Oct 2026. Code in
`D:\AerialMetric_Bench\visdrone\` + `vd.py`; outputs in `D:\VisDrone_Depth\`; notebook `visdrone_depth_step5.ipynb`.*

## How depth works here (plain words)

- Each model looks at **one frame at a time** and returns a depth map: one number per pixel saying how far that point is.
- **MoGe-2-Aerial and UniK3D** return **metres** (metric models). **DA3 Mono** returns **relative depth**: the shape is right
  (what is nearer / farther), but the unit is unknown, so only comparisons inside one frame make sense.
- **VisDrone has no depth ground truth.** So this step cannot measure accuracy (that was done on AerialMetric). It only
  checks that every frame was processed, how fast, how stable the depth is over time, and whether it is physically plausible.
- Because each frame is processed **independently**, the depth of the whole scene can jump a little from frame to frame
  ("flicker"). We measure it here; smoothing (step 6/7) is designed to remove it.

## Decisions

| # | Decision | Why |
|---|---|---|
| D1 | **Models: MoGe-2-Aerial, UniK3D, DA3 Mono** (set in `configs/visdrone.yaml`) | the top 3 proposed from the AerialMetric benchmark: best overall (and aerial-trained), best worst-case scene and a different family, best relative + fastest. Changeable in one line |
| D2 | **Photo-only, no camera input** | VisDrone gives no camera intrinsics, so the "with camera" versions cannot be used |
| D3 | **Saved maps: longest side 960 px, float16, compressed** (e.g. 1360×765 → 960×540) | full-size maps for ~9,500 frames × 3 models would need ~60 GB; the models work internally at roughly 500–1,000 px anyway, so 960 px keeps practically all their detail; float16 is precise to ~0.05% — far below the models' own error. Resized with area averaging |
| D4 | **val first, then test-dev; one process per model; offline** (only the cached, smoke-tested versions) | val is needed first (tuning in steps 6–7); one process per model frees the GPU completely; offline = pinned versions (Training Guide §20) |
| D5 | **Smoke test (6 frames × 1 val + 1 test-dev sequence, every model) and kill-and-resume test before the full run** | Training Guide §10–11: a broken wrapper or a resume bug must show up in 5 minutes, not after 3 hours. Pass rules: every frame done, ≥ 95% finite pixels (99% until v3), positive depth, < 5 s per frame |
| D6 | **Quality checks instead of accuracy**: completeness; speed; flicker = median frame-to-frame change of the whole-image median depth; y-check = Spearman rho between a ground-truth object's box-bottom position and the depth there (objects lower in an oblique image are nearer → expected negative; ~0 for top-down sequences); agreement = Spearman rho between models on 96 px thumbnails | the only honest checks without depth ground truth; they catch broken outputs (inverted depth, constant maps, jumps) and show which sequences are top-down |
| D7 | **Resumable per frame; atomic saves; failed frames retried on rerun** | a crash or power cut loses at most one frame; never a half-written file |
| D9 | **Train added for the depth-only analysis (every frame, all 56 videos), after val + test-dev** | the depth models never saw VisDrone, so train videos are as new to them as test videos: more videos (80 instead of 24) make the step-6 depth checks more convincing. Every frame (not every 3rd) so raw-vs-smoothed tests work as in the tracker. **Train is never used with YOLO / the tracker** (YOLO was trained on it). Cells T7–T9 |
| D8 | **Not done in this step:** choosing the box region (bottom-centre vs centre vs strip), raw vs smoothed depth, scale alignment between frames | that is step 6, which needs these saved maps plus the ground-truth tracks |

## Results of the val + test-dev run (30 Oct)

All 9,481 frames × 3 models done, 0 failed (MoGe-2-Aerial 290 ms, UniK3D 188 ms, DA3 Mono 78 ms per frame).
Flicker 0.5–1.0% per frame; y-check rho −0.95 to −0.97, negative in **24 / 24** sequences (depth physically plausible,
oblique views); models agree strongly (rho 0.83–1.00). Median scene depth ≈ 31 m (MoGe-2-Aerial) / 34 m (UniK3D).

## Expected size and time (estimates; T4 shows the real numbers)

~9,500 frames (7 val + 17 test-dev sequences). Time per frame ≈ model time + ~0.15 s reading / resizing / saving:
MoGe-2-Aerial ~1.2 h, UniK3D ~0.9 h, DA3 Mono ~0.7 h → **about 3 hours** in total. Disk: roughly **15–25 GB** in
`D:\VisDrone_Depth\depth`.

## What you can delete after this step

| What | Safe? |
|---|---|
| `D:\VisDrone_Depth\depth\<model>\...` of a model that is dropped later | yes, once that model is no longer considered |
| Smoke / resume-test records (`D:\VisDrone_Depth\records\smoke\`) | yes, after the full run (the smoke report stays) |
| Everything else in `D:\VisDrone_Depth` | **no**: steps 6–10 read the depth maps and records |

---

# Step 6 — depth-only analysis on VisDrone ground-truth boxes

*Code: `D:\AerialMetric_Bench\visdrone\step6.py`, settings `configs\step6.yaml`, notebook `visdrone_step6_depth_analysis.ipynb`. Outputs: `D:\VisDrone_Depth\step6\<split>\` — `report.md`, `OUTPUTS.md` (list of everything), `tables\` (every comparison as CSV), `figures\` (every figure as PDF + PNG + CSV of its numbers), `boxdepth\` (depth of every box, cache).*

## What this step does (plain words)

The tracker will use depth to decide "is this new box the same object as that track?". That only works if
(1) one object's depth stays steady from frame to frame, and (2) two objects close together in the image get clearly
different depths. Step 6 measures both, on VisDrone's **true** boxes and IDs, for every model × box region, and picks
the combination for step 7. It does **not** measure accuracy in metres (VisDrone has no depth ground truth).

## Measures

| Name | Meaning | Better |
|---|---|---|
| jump % raw | typical depth change of the same object between consecutive frames | lower |
| jump % frame-normalised | the same after dividing by the whole frame's median depth (removes whole-scene flicker) | lower |
| jump % smoothed | the same after smoothing 0.6 old + 0.4 new | lower |
| **match error %** | difference between a new box's depth and its track's smoothed depth up to the previous frame — **exactly what the tracker compares** | lower |
| **separable % tracker** | share of neighbouring object pairs (same frame) whose depth difference is > 2 × the match error | **higher = depth can stop ID switches** |
| separable % raw | the same with the raw jump as yardstick | higher |
| no depth % | boxes whose region had no valid depth (e.g. MoGe marks sky / haze as invalid) | lower |

All depth comparisons use ratios (log differences), so they work the same for metric (metres) and relative models.

## Decisions

| # | Decision | Why |
|---|---|---|
| S1 | **Ground-truth boxes and IDs only** (no YOLO, no tracker) | isolates depth quality; tracker effects come in step 7 |
| S2 | **Classes as the detector:** pedestrian (1); vehicle (4 car, 5 van, 6 truck, 9 bus); cyclist (3, 7, 8, 10); only boxes VisDrone marks as considered (score 1) | same objects the tracker will see |
| S3 | **Heavily occluded boxes excluded** (occlusion 2) | their box shows mostly the occluder, so their depth is not the object's |
| S4 | **Four regions:** bottom-centre (small patch at the bottom middle), centre, bottom strip (full width, bottom 20%), whole box; median of valid pixels | bottom = ground contact point in oblique views; centre / whole box may be more stable; median ignores outliers |
| S5 | **Neighbours:** centres closer than 1.5 × the mean box size | the pairs a tracker can mix up |
| S6 | **Separable if the depth difference > 2 × the match error** | a difference twice the typical noise is a clear signal; the factor is in the config |
| S7 | **Smoothing 0.6 / 0.4 (EMA)**, as in the pipeline | the tracker keeps a smoothed depth per track |
| S8 | **Distance bands from MoGe-2-Aerial metres** (0–20, 20–40, 40–80, 80+ m), used for all models | one common definition of "near / far"; relative models have no metres |
| S9 | **Choice = best "separable % tracker"**, with few boxes without depth; ties → faster model | that is what helps association |
| S10 | **Val for the choice, train for confirmation, never test-dev** | step 6 makes choices; test data must stay untouched |

## Every comparison is saved (Training Guide §14–15, §18)

| Comparison | Table (CSV) | Figure (PDF + PNG + CSV) |
|---|---|---|
| model × region: separable %, match error, jumps, no depth % | `tables/summary.csv` | `s6_fig1_separable_and_match_error` |
| raw vs frame-normalised vs smoothed vs match error | `tables/summary.csv`, `A_stability_detail.csv` | `s6_fig2_raw_vs_smoothed` |
| by distance band (0–20 / 20–40 / 40–80 / 80+ m) | `tables/E_jump_by_distance.csv` | `s6_fig3_match_error_by_distance` |
| by class (pedestrian / vehicle / cyclist) | `tables/E_jump_by_class.csv` | `s6_fig4_match_error_by_class` |
| per video | `tables/E_separable_per_sequence.csv`, `B_separation_per_sequence.csv` | `s6_fig5_separable_per_video` |
| missing depth and smoothing lag | `tables/C_missing_and_lag.csv` | (in fig1 / fig2 tables) |
| example tracks, raw vs smoothed | — | `s6_fig6_example_tracks` |

## Step 6 results on val (30 Oct)

- **Depth separates neighbouring objects in 70–81% of pairs** (all 12 model × region combinations); match error only
  1.0–1.35% per frame. No region lacks depth (0%).
- **Best: DA3 Mono + whole box** — 81.4% separable, match error 1.22%, and the fastest model (78 ms). UniK3D next
  (whole box / centre ~76%), MoGe-2-Aerial last (70–74%): the most accurate model in metres (AerialMetric) is not the
  best at telling neighbours apart. Regions differ little (≤ 5 points); whole box / centre slightly ahead.
- **Smoothing halves the frame-to-frame jump** (≈ 0.8–1.1% → 0.4–0.5%). For MoGe-2-Aerial and UniK3D about half of the
  raw jump is whole-scene flicker (frame-normalised jump ≈ half of raw); for DA3 Mono it is small.
- **Near objects (0–20 m) are harder** (match error up to 2.2–2.4%, mostly DA3 Mono); beyond 20 m 1.0–1.4%.
- **Large differences between videos:** most videos 65–90% separable, but `uav0000268_05773_v` (≈ 30–60%) and
  `uav0000305_00000_v` (MoGe-2-Aerial bottom regions ≈ 5%, DA3 Mono ≈ 55–70%) are hard — depth helps unevenly.
- **Caveat:** DA3 Mono is relative (unknown scale and shift per frame), so its log differences are not true distance
  ratios; that is fine for comparing objects inside the tracker, not for metres.
- **Proposed for step 7:** DA3 Mono + whole box as the main setting, UniK3D + whole box as the second, after the train
  confirmation (R2).

## Step 6 results on train — confirmation on 56 more videos (30 Oct)

- **Same ranking as val:** DA3 Mono + whole box 84.3% separable (match error 1.21%), UniK3D + whole box 81.2% (1.05%),
  MoGe-2-Aerial + whole box 79.1% (1.24%). Whole box is the best region for all three models. All values a few points
  higher than on val.
- **UniK3D is the steadiest model:** lowest match error overall, for every class and at every distance; best on near
  objects (0–20 m: 1.86% vs DA3 Mono 2.77% and MoGe-2-Aerial 2.24%, whole box).
- **Near objects are clearly harder on train:** 0–20 m match error 1.9–3.8% vs ~1% beyond 40 m.
- **Classes differ little** (≤ ~0.25 points).
- **Per video:** most 60–95% separable; a few hard videos (e.g. uav0000248_00001_v, uav0000326_01035_v,
  uav0000266_03598_v / 04830_v, uav0000013_01073_v). In several of them MoGe-2-Aerial and UniK3D give neighbouring
  vehicles practically the same depth (~0–10% separable) while DA3 Mono keeps a small, stable difference (35–55%);
  in uav0000218_00001_v the region matters (bottom regions far better than centre / whole box).
- **Decision (step 6 final):** step 7 uses **DA3 Mono + whole box** (main) and **UniK3D + whole box** (second: steadiest,
  best for near objects). MoGe-2-Aerial is not carried into step 7 (kept as a possible ablation in step 11).
- **Caveat:** DA3 Mono is relative; in hard videos its small but stable differences may partly come from image position
  rather than true distance — step 7 (fewer ID switches or not) is the real test.

## What you can delete after step 6

| What | Safe? |
|---|---|
| `D:\VisDrone_Depth\step6\<split>\boxdepth\` | only after step 7 is settled (lets the analysis rerun in minutes) |
| everything else | keep |

---

# Step 7 — depth inside ByteTrack + GMC (tuning on val)

*Code: `D:\UAV_Tracking\scripts\` — Mahdia's files unchanged (13_track.py, custom_trackers.py, mot_common.py, runlog.py, gpu_guard.py, 14_evaluate.py) + ours: `depth_trackers.py`, `17_track_depth.py`, `18_depth_grid.py`; settings `configs\depth_grid.yaml`; notebook `visdrone_step7_depth_tracking.ipynb`. Results: `D:\UAV_Tracking\results\step7\` (report.md, grid_val.csv, per_sequence_val.csv, sanity.csv, OUTPUTS.md, figures\).*

## What this step does (plain words)

Mahdia's locked tracker (ByteTrack + GMC, setting `v2G14`) decides which new box belongs to which track mainly by box
overlap (IoU) after correcting for camera motion. Step 7 adds one more clue: **depth**. Each track remembers its
(smoothed) depth; a new box whose depth is very different from a track's depth becomes a worse match. Everything else in
her tracker stays exactly as she locked it.

## Decisions

| # | Decision | Why |
|---|---|---|
| T1 | **Wrap her locked tracker, never rewrite it:** only the association cost gets the depth term; all her settings stay as in `v2G14` | the baseline must stay identical, otherwise a gain could come from changes other than depth |
| T2 | **Sanity check first: with λ = 0 the run must reproduce her val scores exactly** (HOTA / IDF1 / IDSW from handover A6) | proves the wrapper changed nothing; if it does not match, nothing else is trusted |
| T3 | **Cost = (1 − λ) · (1 − IoU) + λ · min(\|log D_track − log D_det\| / τ, 1)** | the pipeline's planned formula; log differences = ratios, so it works for the relative DA3 Mono and the metric UniK3D alike (as in step 6) |
| T4 | **Depth of a detection = median depth of the whole box** (step 6 best region); track depth smoothed 0.6 old + 0.4 new | step 6 result |
| T5 | **Models: DA3 Mono (main) and UniK3D (second)** | step 6 result |
| T6 | **Grid on val only: λ ∈ {0, 0.1, 0.2, 0.3, 0.5}, τ ∈ {2%, 5%, 10%}** (log units 0.02 / 0.05 / 0.10) | λ = how much depth counts; τ = how big a depth difference is "completely different". Step 6 found ~1.2% normal wobble, so 2% is strict, 10% tolerant |
| T7 | **Choice by HOTA on val (main protocol), ties → fewer ID switches;** both protocols reported | HOTA is the main tracking score in her work; ID switches are where depth should help |
| T8 | **Detection depths computed once and cached** (val + test-dev, both models), resumable | the grid then only reruns the fast tracker, not the depth reading |
| T9 | **Test-dev is not touched in step 7** — it is used once in step 9 with the chosen setting | project rule: tune on val, test once |
| T10 | **Depth can only re-rank or veto pairs that IoU already allows** (pairs with base cost > match_thresh stay rejected) | without this, a large λ could match boxes that do not overlap at all — depth would then replace motion instead of helping it |
| T11 | **No depth term in ByteTrack's second stage** (low-confidence boxes, IoU only); missing depth → base cost | low-confidence boxes are often partial / wrong; the second stage stays exactly as Mahdia's |
| T12 | **Separate environment `D:\envs\track` with her exact versions** (BoxMOT 25.0.0, TrackEval master zip, numpy 2.5.3, filterpy 1.4.5, lapx 0.10.0, OpenCV 4.14.0.94, …); PyTorch CPU | her numbers can only reproduce with her versions; keeps the depth environment untouched; ByteTrack does not use PyTorch for its maths |
| T13 | **Before any depth run: her baseline is re-run on this PC (her 13_track.py + 14_evaluate.py, unchanged) and compared with her handover numbers** | proves the set-up (data paths, versions, detections) reproduces her result |
| T14 | **Smoke test: λ = 0 must give byte-identical track files** to that baseline; λ = 0.3 must find every depth map | strongest possible proof the wrapper changes nothing by itself |
| T15 | **Every run scored with both protocols (main 9-class, standard 5-class), on the 'all' sequence list**; all metrics, per sequence, saved | same reporting as her baseline; every comparison kept (grid table, per-video table, 5 figures with CSVs) |
| T16 | **Track depth = depth of the track's box after each update** (Kalman-corrected box, ≈ the matched detection) | uses BoxMOT's public track box; avoids relying on internal detection indices |


## Step 7 — progress, problems and fixes (30 Oct)

| When | What happened | Problem? | What we changed | Why |
|---|---|---|---|---|
| B1 | tracking environment `D:\envs\track` built with Mahdia's versions | none | — | — |
| B2 | Mahdia's baseline v2G14 re-run on this PC (val, all sequences) | none: **identical to her numbers** — main HOTA 51.942 / IDF1 66.661 / IDSW 156 / MOTA 48.279; standard HOTA 52.989 / IDF1 66.464 / IDSW 107 / MOTA 45.103 | — | proves data, versions and detections reproduce her result (T13) |
| S1 (first run) | smoke test finished (exit code 0) but printed nothing in the notebook | **yes**: in a notebook, `subprocess.run` sends the program's text to the background console, not to the cell | S1 and G2 now use `capture_output=True` and print the captured text (INFO lines from BoxMOT filtered out) | the results of the checks must be visible to be checked |
| S1 (rerun) | λ = 0 byte-identical to the baseline tracks (uav0000086_00000_v); λ = 0.3: 0 depth maps missing, depth changed 576 matching decisions, 87 tracks | none: **SMOKE TEST PASSED** | — | the wrapper changes nothing by itself, and depth really acts on the matching (T14) |
| G1 | 25-run grid started in the background; all 25 runs tracked and scored | none | — | — |
| v2 smoke | second design on uav0000086_00000_v: λ = 0 byte-identical to the baseline; λ = 0.2: 0 depth maps missing, depth changed 247 matching decisions (first design at λ = 0.3: 576 — fewer now because depth only acts on ambiguous cases), 86 tracks | none: **SMOKE TEST PASSED** | — | — |
| v3 smoke | third design on uav0000086_00000_v: 1 depth level byte-identical to the baseline; 8 levels: 0 depth maps missing, depth changed 8 matching decisions (v2: 247, v1: 576 — the cascade only changes a match when IoU candidates fall into different depth levels), 85 tracks | none: **SMOKE TEST PASSED** | — | — |
| G1 end | tables saved, but the figures / report crashed: `MPLBACKEND = module://matplotlib_inline...` is not a valid backend | **yes**: the notebook passes its own plotting setting to the background program, which the tracking environment does not know (same problem as AerialMetric v10) | `18_depth_grid.py` sets `MPLBACKEND=Agg` before loading matplotlib; G1 also starts the program with `MPLBACKEND=Agg`; rerun only rebuilds tables, figures and report (all runs are skipped) | figures and report must be produced without redoing the grid |


## Step 7 — grid result on val (30 Oct)

- **Sanity: all checks passed** (λ = 0 byte-identical to Mahdia's v2G14 tracks on all 7 val videos; same scores).
- **Result: in its first form, depth does not improve the tracker — it makes it slightly worse.** No setting beat the
  baseline. Best: DA3 Mono, λ 0.1, τ 0.10 → HOTA 51.940 (−0.002), IDF1 66.655 (−0.006), ID switches 169 (+13; baseline 156).
  Stronger depth (larger λ, smaller τ) is worse: e.g. DA3 Mono λ 0.2 τ 0.10 → HOTA −0.305, ID switches +66.
- **Likely reasons (to be tested, not yet proven):**
  1. The baseline already has few ID switches on val (156): little left to fix, and the 7 videos give little room.
  2. Depth acts on **every** pair the IoU allows, not only on the confusing neighbours where step 6 showed its value; its
     normal wobble (and 2–4% jumps for near objects) then sometimes vetoes **correct** matches, breaking tracks
     (more ID switches).
  3. Raw depth contains whole-scene flicker (step 6: about half of UniK3D's / MoGe-2-Aerial's jump); the smoothed track
     depth lags behind it, so correct matches look "different".
  4. Track depth comes from the Kalman-corrected box (T16), not from the matched detection: a small extra mismatch.
- **This is a valid (negative) result for the first design; it is kept.** A second, targeted design is proposed below
  (still tuning on val; test-dev untouched).


## Step 7 — second design (v2): what changes and why (31 Oct)

Only the depth add-on changes (`depth_trackers.py`, `17_track_depth.py`, `18_depth_grid.py`, new `configs/depth_grid_v2.yaml`).
Mahdia's tracker, settings, detections and evaluation are unchanged. The new options default to the first design, so the
first grid still reproduces exactly.

| # | Decision | Problem it addresses | Why this fix |
|---|---|---|---|
| T17 | **Depth only where there is a real choice:** a track with 2+ boxes IoU allows, or a box with 2+ allowed tracks (`depth_mode: ambiguous`) | first design: depth judged every match, and its normal wobble vetoed correct, easy matches → more ID switches | step 6 measured depth's value exactly for neighbouring objects; easy matches stay as in her tracker |
| T18 | **Frame-normalised depth:** every depth divided by the frame's median depth (`depth_norm: frame`) | whole-scene flicker (step 6: about half of the raw jump for UniK3D) made correct matches look "different" | removes changes that affect the whole frame equally; differences between objects stay |
| T19 | **Track depth from the matched detection** (`track_depth_from: detection`, via BoxMOT's detection index) instead of the Kalman box | small extra mismatch between the track's depth and the boxes it is compared with | detection compared with detection; checked: the index points to the matched box (≤ 1.4 px apart in the test) |
| T20 | **Gentler grid:** λ ∈ {0.05, 0.1, 0.2}, τ ∈ {0.10, 0.20, 0.30}; same 2 models; λ = 0 reused (identical by construction); run ids `D7b_*`, results `results/step7_v2/` | first grid: weaker depth and larger τ were always better | search where the trend points |

**Decision rule after v2:** if a v2 setting beats the baseline on val (HOTA, with fewer or equal ID switches), it goes to
step 9 (test-dev, once). If not, the honest conclusion is that depth adds nothing to this strong IoU + camera-motion
tracker on VisDrone, and depth is used where the pipeline needs it anyway: the gate in the collision-risk stage (step 10).


## Step 7 — what the literature says (DepthMOT paper read in full; Perplexity summary checked) (31 Oct)

**DepthMOT (Wu & Liu, arXiv 2404.05518)** — the paper this pipeline builds on:
- Depth of an object = **average depth along the bottom edge of its box** (their Eq. 13; not the whole-box average).
- Depth is used for **depth cascade matching** (SparseTrack style): objects are split into depth levels and matched level by
  level with IoU — **not** as a cost term like ours.
- Depth is **self-supervised, learned jointly** with the detector (FairMOT base), and the camera pose from the same network
  is used for **motion compensation**.
- **Their own ablation on VisDrone test-dev (Table 3) shows depth matching did NOT improve over ByteTrack:**
  ByteTrack 40.089 HOTA / 49.843 IDF1 / 2216 ID switches → + SparseTrack pseudo-depth 40.102 / 49.124 / **2721** →
  + their learned depth 40.088 / 49.639 / **2689**. HOTA unchanged, IDF1 slightly lower, **ID switches up by ~470–500**.
  Their total gain (HOTA 41.704, IDSW 1381) comes from the **camera-motion compensation**, not from depth.
- **This matches our first-design result** (HOTA −0.002, ID switches +13 on val): on VisDrone, depth-based association adds
  little on top of a ByteTrack-style tracker, and our baseline already has camera-motion compensation (GMC).

**Perplexity summary — corrections (do not cite these points as written there):**
- It says DepthMOT uses the box-average depth → wrong: bottom edge of the box (Eq. 13).
- It says DepthMOT's depth matching "alone improved HOTA/IDF1/IDs" → misleading: the gains are relative to FairMOT; compared
  with ByteTrack, depth matching gave no gain and more ID switches (Table 3).
- It reports "HOTA 66.44, IDF1 62.28, IDs 134 on DanceTrack" → wrong dataset: these are DepthMOT's **UAVDT** numbers (Table 2;
  66.44 HOTA, 62.279 MOTA, 78.13 IDF1, 82 IDs — the numbers are also mixed up).
- SparseTrack (MOT17 / MOT20 gains), UTrack (pseudo-depth binning alone not clearly better than IoU), Khanchi et al. ICIP 2025,
  CylindTrack 2026 and FDTA CVPR 2026 are **not yet checked** against the papers — read them before citing.

**Consequences for step 7:**
- A negative or near-zero depth result is consistent with the published VisDrone evidence — it is a defensible finding.
- A third design (v3) would test the **published method on our strong baseline**: DepthMOT/SparseTrack-style **depth cascade
  matching** with **bottom-edge depth** (step 6's bottom strip is close to it). This gives a direct, fair comparison with the
  literature. Decision on v3 after the v2 result.


## Step 7 — second design (v2) result on val (31 Oct)

- **Sanity: all checks passed** (λ = 0 byte-identical to the baseline on all 7 videos).
- **No v2 setting beats the baseline either.** Best: DA3 Mono, λ 0.05, τ 0.10 → HOTA 51.939 (−0.003), IDF1 66.652
  (−0.009), ID switches 166 (+10; baseline 156). Every setting adds ID switches, and the more depth counts, the more:
  ≈ +7–10 at λ 0.05, ≈ +8–12 at λ 0.1, ≈ +17–26 at λ 0.2 (both models, all τ). DA3 Mono at λ 0.2, τ 0.10 drops to HOTA 51.49.
- **Per video (best setting):** only uav0000086_00000_v improves (+0.008 HOTA, no change in ID switches); uav0000305_00000_v
  (−0.013 HOTA, +7 ID switches) and uav0000117_02622_v (+3) get worse; the others are unchanged.
- **v2 vs v1:** restricting depth to ambiguous cases, removing flicker and taking track depth from the matched box made the
  damage much smaller (v1 at λ 0.2: up to +66 ID switches; v2: up to +26) but did not turn it into a gain.
- **Conclusion of steps 7 v1 + v2:** with this strong baseline (ByteTrack + camera-motion compensation), monocular depth used
  as an association cue does not improve tracking on VisDrone val; it slightly increases ID switches. This agrees with
  DepthMOT's own VisDrone ablation (depth matching vs ByteTrack: no HOTA gain, more ID switches; their gain came from
  camera-motion compensation, which this baseline already has).


## Step 7 — third design (v3): the published depth cascade matching — what and why (31 Oct)

**Plan agreed with the user: A (v3) → B (step 9: test-dev once) → C (step 10: depth as the collision-risk gate).**
Only the depth add-on changes; Mahdia's tracker file, settings, detections and evaluation are untouched.

| # | Decision | Why |
|---|---|---|
| T21 | **Depth cascade matching instead of a cost term** (`depth_mode: cascade`): tracks and high-confidence detections are split into depth levels; matching runs level by level from near to far with ByteTrack's own IoU cost and threshold; whatever stays unmatched is carried to the next level | it is the published way of using depth on VisDrone (DepthMOT, following SparseTrack); reviewers will ask whether the published method helps on a strong baseline |
| T22 | **Object depth = mean depth along the bottom edge of the box** (DepthMOT Eq. 13), measured for tracks at their predicted boxes and for detections, both in **the same frame's** depth map | exactly DepthMOT's definition; measuring tracks and detections in one frame avoids whole-scene flicker by construction |
| T23 | **Three depth sources:** DA3 Mono, UniK3D, and **SparseTrack's pseudo-depth** (image height − box bottom, no depth model) | the pseudo-depth row replicates SparseTrack exactly and shows whether a real depth model adds anything over "lower in the image = nearer" |
| T24 | **Depth levels K ∈ {2, 3, 4, 6, 8}**, evenly spaced between the smallest and largest depth of the frame; missing depth → farthest level | SparseTrack used 3 (MOT17) and 8 (MOT20) levels; even spacing as in DepthMOT |
| T25 | **Only ByteTrack's first stage is cascaded;** the low-confidence second stage and the unconfirmed-track stage stay as hers | same rule as T11: low-confidence boxes stay unchanged |
| T26 | **Sanity: K = 1 must give byte-identical tracks to the baseline** (smoke test) | one level = no depth = her tracker |
| T27 | Diagnostics: per sequence, the number of matches that differ from IoU-only matching ("depth changed … decisions") | shows how often depth actually changed something |

Code: `depth_trackers.py` (a copy of her `_track_detections` inside our subclass, with only the first stage replaced when
`depth_mode = cascade`; her file is unchanged), `17_track_depth.py`, `18_depth_grid.py` (grid over levels, figures vs
number of levels), `configs/depth_grid_v3.yaml`; notebook `step7_v3_clean.ipynb`; results `results/step7_v3/`.
Tested on fake data with BoxMOT 25.0.0: K = 1 identical to the baseline; cascade runs for both depth sources and matches
all tracks; v1 and v2 smoke tests still pass.


## Step 7 — third design (v3) result on val, read critically (1 Nov)

- **Sanity passed** (1 level = baseline on all 7 videos).
- Best: **UniK3D, 8 levels → HOTA 51.998 (+0.056), IDF1 66.781 (+0.120), AssA 64.071 (+0.139), but ID switches 158 (+2).**
  It is the only one of the 15 runs above the baseline.
- **Why this is most likely noise, not a real gain:**
  1. **One video carries it:** uav0000086_00000_v +0.38 HOTA; three others are slightly worse, three unchanged; ID switches
     go down in one video (−2) and up in three.
  2. **No pattern over the number of levels:** UniK3D −0.007 (2), −0.081 (3), −0.011 (4), −0.090 (6), +0.056 (8) — a real
     effect would change smoothly, this zig-zags.
  3. **Picking the best of 15 runs on 7 videos** almost guarantees one run above the baseline by chance (winner's curse).
- **SparseTrack's pseudo-depth (no depth model) is the worst source:** down to −0.25 HOTA, up to +10 ID switches — the same
  direction as in DepthMOT's own VisDrone table (+505 ID switches vs ByteTrack).
- **Conclusion of step 7 (v1, v2, v3):** on VisDrone val, none of the three ways of using depth for association gives a
  gain distinguishable from noise over ByteTrack + camera-motion compensation; most settings add ID switches.

## Step 9 — test-dev once: decisions (1 Nov)

| # | Decision | Why |
|---|---|---|
| F1 | **Each design's val-chosen setting runs once on test-dev:** v1 `D7_da3_mono_l0.1_t0.1`, v2 `D7b_da3_mono_l0.05_t0.1`, v3 `D7c_unik3d_k8` | the settings were fixed on val before test-dev was touched; all three results are reported (none is picked by its test-dev score) |
| F2 | **Mahdia's baseline is re-run on test-dev with her own scripts** and compared with her handover numbers (standard HOTA 51.46 / IDF1 65.47 / IDSW 572; main HOTA 49.56) | same reproduction check as on val (T13) |
| F3 | **Both protocols, all 17 videos, all metrics,** per video | same reporting as her baseline |
| F4 | **Paired bootstrap over the 17 videos** (10,000 resamples, seed 0): mean per-video change vs baseline with a 95% range, plus how many videos get better / worse | tells whether a difference is larger than video-to-video noise; a range containing 0 = no demonstrated effect |
| F5 | **Nothing is tuned or re-run after seeing test-dev** | otherwise test-dev becomes a second validation set |
| F6 | Results: `results/step9/` (report.md, final_testdev.csv, per_sequence_testdev.csv, bootstrap_testdev.csv, 2 figures + CSVs); notebook `step9_testdev.ipynb`; code `scripts/19_testdev_final.py`, `configs/final_testdev.yaml` | Training Guide: every number and figure saved |


## Step 9 — result on test-dev (1 Nov)

- **Baseline reproduced exactly on this PC:** standard HOTA 51.458 / IDF1 65.474 / IDSW 572, main HOTA 49.562 (her handover:
  51.46 / 65.47 / 572 / 49.56).
- **No design improves HOTA or IDF1 on test-dev** (main protocol): v1 −0.034 HOTA / −0.034 IDF1; v2 −0.109 / −0.154;
  v3 −0.175 / −0.256.
- **ID switches:** v1 **−10** (604 → 594), v2 **−12** (→ 592), v3 **+32** (→ 636). Standard protocol: −13, −12, +28.
- **Paired bootstrap over the 17 videos (95% ranges):** for v1 and v2 every range contains 0 (e.g. v2 ID switches per video
  −0.71, range −1.71 to +0.12) → **not distinguishable from noise**. For v3 the ID-switch increase is **real**: +1.88 per
  video, range +0.77 to +3.12, 0 videos better, 8 worse.
- **Per video:** v1 and v2 lose about 2.1–2.2 HOTA on one video (uav0000201_00000_v); v1 is slightly better on 10 of 17
  videos. This one video is noted, **not removed** — results stay as measured (removing it after seeing test-dev would be
  cherry-picking). It is a candidate for the hard-case analysis (step 13).
- **v3's +0.056 on val was chance, as suspected** (winner's curse): on test-dev it is the worst design.
- **Final tracking conclusion (val + test-dev):** monocular depth used for association does not improve ByteTrack + GMC on
  VisDrone; the gentle designs (v1, v2) may cut ID switches by ~2% at a small HOTA / IDF1 cost, but this is within noise;
  the published depth cascade (v3) significantly increases ID switches. This matches DepthMOT's own VisDrone ablation.
- Cosmetic: the x-axis labels of s9_fig1 overlap — to be fixed when the paper figures are made.


---

# Step 8 — depth in the other trackers (1 Nov)

**Problem:** step 8 of the pipeline plan was skipped without saying so (the move went from step 7 straight to step 9).
Reason at the time: step 8 assumed a winning depth setting from step 7, and there is none. That reason must be stated, and
the step itself still makes sense in a changed form.

| # | Decision | Why |
|---|---|---|
| K1 | **Step 8 is kept, with a sharper question: does depth help trackers that are WEAKER than ByteTrack + GMC?** | on ByteTrack + GMC there were only 156 ID switches on val left to fix; a tracker with more mistakes leaves depth more room — and DepthMOT's own numbers suggest camera-motion compensation, not depth, was the main gain |
| K2 | **First: ByteTrack without GMC** (Mahdia's v2T11) — the same code with `use_gmc: false`, so all three depth designs work unchanged | cheapest and cleanest test of "depth vs camera-motion compensation": same tracker, only GMC removed |
| K3 | **Then, only if K2 shows a gain beyond noise: OC-SORT, StrongSORT, BoT-SORT** — each needs its own wrapper of its matching code (different BoxMOT classes) | real work per tracker; worth it only if depth can help at all without GMC |
| K4 | Same rules as step 7: tune on val only; her locked settings unchanged; λ = 0 / 1 level must reproduce her val numbers exactly | fair comparison |

### Step 8a — set-up (1 Nov)

| # | Decision | Why |
|---|---|---|
| K5 | **Baseline = Mahdia's locked plain ByteTrack v2T11** (from handover A4, only the data path changed), re-run on this PC with her 13_track.py and compared with her handover val numbers before any depth run | same reproduction rule as T13 |
| K6 | **Our depth tracker with `use_gmc: false`** — checked on fake data: identical output to BoxMOT's plain ByteTrack (Mahdia's own check: v2G00 = v2T11) | one code base for all comparisons |
| K7 | **The same three designs and grids as step 7** (v1: 24 runs, v2: 18, v3: 15 incl. pseudo-depth) + one depth-off run `D8a_L0`; tuned on val only | the tracker changed, so the settings are tuned again on val — but over exactly the same grids, so the comparison with step 7 is like for like |
| K8 | **Smoke tests:** depth off byte-identical to her v2T11 tracks (v1 grid) and 1 depth level identical (v3 grid) | proves the add-on changes nothing by itself on this tracker too |
| K9 | **Decision rule:** if a design beats v2T11 on val clearly (more than one video, smooth pattern over the grid), it goes to test-dev once (as step 9) and the other trackers (OC-SORT, BoT-SORT without camera correction) get depth add-ons; otherwise step 8 ends here | avoids building add-ons for a cue that does not help; "clearly" defined in advance to avoid the winner's curse seen in v3 |
| K10 | Code: `18_depth_grid.py` generalised (own depth-off run id, parameter overrides, baseline name — step-7 grids behave as before), new `20_run_grids.py` (three grids in a row + `results/step8a/summary.md`); notebook `step8a_no_gmc.ipynb` | — |

### Step 8a — checks passed (1 Nov)

| Check | Result | Problem? |
|---|---|---|
| Her plain ByteTrack v2T11 re-run on val (cell 5) | **identical to her handover:** main HOTA 48.319 / IDF1 60.974 / IDSW 559 / MOTA 45.516; standard 49.837 / 61.596 / 414 / 42.665 | none |
| Smoke v1 grid | depth off byte-identical to her v2T11 tracks; λ = 0.5: 0 depth maps missing, depth changed 1,416 decisions | none |
| Smoke v3 grid | 1 level byte-identical; 8 levels: 0 maps missing, depth changed 10 decisions | none |

Note: without camera-motion correction the tracker makes **559 ID switches on val instead of 156** (3.6×) — much more
room for depth than in step 7. Grids started (cell 7).

### Step 8a — val result (2 Nov)

Baseline: plain ByteTrack v2T11 on val — main HOTA 48.319, IDF1 60.974, 559 ID switches. All sanity checks passed.

| Design | Best on val | HOTA | IDF1 | ID switches | Pattern over the grid |
|---|---|---|---|---|---|
| v1 cost term | DA3 Mono, λ 0.1, τ 0.10 | **+0.150** | +0.165 | **−17** | narrow: only λ 0.1 helps (both models: ID switches 525–542); λ ≥ 0.2 hurts strongly (up to ~1,000 ID switches at λ 0.5) |
| v2 ambiguous only | DA3 Mono, λ 0.2, τ 0.20 | **+0.178** | +0.238 | **−21** | **consistent: all 12 best runs above the baseline (+0.08 to +0.18 HOTA), ID switches −6 to −27, both models, HOTA rising smoothly with λ** (one exception: DA3 Mono λ 0.2, τ 0.10 drops) |
| v3 depth cascade | UniK3D, 8 levels | +0.006 | +0.037 | +4 | no gain; zig-zag over the number of levels; pseudo-depth worst |

**Reading:** without camera-motion correction, depth used only in ambiguous cases (v2) gives a **small but consistent** gain
on val — the first design / tracker combination where the pattern is smooth and holds for both depth models. It is still
small compared with camera-motion correction itself: on the same val set, adding GMC to ByteTrack gives +3.6 HOTA and cuts ID
switches from 559 to 156; depth gives at most +0.18 and −21. The published cascade (v3) again does nothing.

**Decision rule K9:** smooth pattern — met for v2 (partly for v1). "More than one video" — checked next (per-video table,
step8a_testdev.ipynb cell 4). Test-dev once for each design's val choice is prepared (same as step 9): results in
`results/step8a_testdev/`; config `configs/final_testdev_8a.yaml`; `19_testdev_final.py` generalised (own baseline name,
config path as argument; step 9 behaves as before).

### Step 8a — per-video check on val (rule K9) (2 Nov)

| Design (val-best) | HOTA better / worse / same (7 videos) | ID switches fewer / more | K9 "more than one video" |
|---|---|---|---|
| v1 DA3 Mono λ 0.1 τ 0.10 | 5 / 1 / 1 (+0.11 to +0.42; worse: uav0000305_00000_v −0.05) | 4 / 1 (305: +16) | **met** |
| v2 DA3 Mono λ 0.2 τ 0.20 | 5 / 1 / 1 (+0.04 to +0.41; worse: uav0000305_00000_v −0.05) | 5 / 1 (305: +17) | **met** |
| v3 UniK3D 8 levels | 1 / 4 / 2 (gain only in uav0000086_00000_v) | 1 / 2 | **not met** (winner's curse again) |

uav0000305_00000_v is again the video where depth hurts (also in step 7 and step 6, where neighbouring vehicles had almost
the same depth). Her v2T11 on test-dev (handover A6): main HOTA 46.513 / IDF1 58.038 / IDSW 1,671 / MOTA 45.683; standard
48.087 / 59.948 / 1,576 / 47.675 — to be reproduced by the test-dev run. Test-dev run started.

### Step 8a — test-dev result (2 Nov)

- **Baseline reproduced exactly:** v2T11 main HOTA 46.513 / IDF1 58.038 / IDSW 1,671; standard 48.087 / 59.948 / 1,576.

| Design (val choice) | HOTA | IDF1 | ID switches | Paired bootstrap, main (95% range) |
|---|---|---|---|---|
| v1 DA3 Mono λ 0.1 τ 0.10 | +0.076 | +0.093 | +2 | all ranges contain 0 → no demonstrated effect |
| **v2 DA3 Mono λ 0.2 τ 0.20** | **+0.098** | **+0.194** | **−64 (−3.8%)** | **IDF1 +0.33 per video, range +0.011 to +0.726 (excludes 0, both protocols)**; HOTA +0.15 (−0.05 to +0.40) and ID switches −3.8 per video (−9.9 to +0.5) just include 0; 9–10 of 17 videos better, 4–6 worse |
| v3 UniK3D 8 levels | −0.118 | −0.275 | **+78** | **significantly worse:** HOTA, IDF1 and ID-switch ranges all exclude 0; 0 videos with fewer ID switches, 14 with more |

- Per video (v2): gains in uav0000088_00290_v (+1.7 HOTA), uav0000370 (+0.52), uav0000201 (+0.48), uav0000249_00001
  (+0.43), uav0000297_02761 (+0.40); losses in uav0000009, uav0000073_04464, uav0000077 (≈ −0.35 to −0.38).
- **Reading:** without camera-motion correction, depth used only in ambiguous cases (v2) gives a **small gain that holds on
  test-dev** (statistically supported for IDF1; HOTA and ID switches in the same direction but within noise). The evidence
  is modest: the IDF1 range only just excludes 0, and three designs were tested. The published depth cascade (v3)
  **significantly hurts** — on both trackers (with and without GMC).
- **The 2 × 2 on test-dev (main protocol):**

| | without depth | with depth (v2, val-chosen) |
|---|---|---|
| **with camera-motion correction** | HOTA 49.562, IDF1 63.074, 604 ID switches | HOTA 49.453 (−0.109), IDF1 62.920, 592 (−12) — no gain |
| **without camera-motion correction** | HOTA 46.513, IDF1 58.038, 1,671 ID switches | HOTA 46.611 (+0.098), IDF1 58.232 (+0.194), 1,607 (−64) — small gain |

  Camera-motion correction alone: +3.05 HOTA, −1,067 ID switches. Depth adds a little only where that correction is
  missing → **camera-motion correction covers most of what depth can do for association on VisDrone.**
- **K9 decision:** the gain is real enough to report, but small. OC-SORT / BoT-SORT-without-correction add-ons (K3) are
  optional (they would show whether the small no-GMC gain generalises); they are put **after step 10**, because collision risk
  is the main goal.


---

# Step 10 — collision risk: literature input and draft plan (31 Oct; plan, not yet built)

## Literature — checked in the papers themselves (31 Oct)

| Paper | What it actually says (checked) | What we take from it |
|---|---|---|
| **Zong & Chen (Purdue), "Using UAVs for vehicle tracking and collision risk assessment at intersections"**, arXiv 2110.06775 (journal version: MDPI Sustainability 14(7) 4034) | Uses **VisDrone** (train 56 clips; test 16 clips, 6,322 frames). **Metric scale from vehicle size:** a typical car is assumed 4 m × 1.7 m and boxes are aligned to it. TTC threshold **2.5 s** (critical vs safe). **Reference TTC = the same risk module run on the true trajectories**; scored per pair: true-positive rate 80%, false-negative rate 31% | closest prior work: same dataset, same "reference from ground-truth trajectories" evaluation (our R4); a precedent for an approximate metric scale without calibration |
| **Liu, Saunier & Bilodeau, arXiv 2503.09807** | **Driving data (KITTI, stereo), not drones.** TTC = first time the BEV boxes overlap at constant velocity, capped at 10 s. All tested methods **over-estimate the number of interactions and under-estimate TTC**. Best method (YoloStereo3D): **2,564 vs 164** interactions with TTC_min < 1.5 s in the ground truth (966 vs 80 after post-processing). Post-processing: split tracks at gaps > 10 frames and drop pieces < 3 frames (IDsplit); interpolate missing frames; **stationary suppression** (positions fixed, speed 0 if start–end distance < 2 m) — this alone cut ground-truth interactions < 1.5 s by **51.21%** | trackers create many false conflicts → motivation for a filter; adopt their three post-processing steps |
| **Steinmaßl et al. 2025, "A framework for reliable traffic surrogate safety assessment based on multi-object tracking data"**, Traffic Safety Research 9, e000123 | Reliability check in 4 steps: select a **representative subset** of detected conflicts → visualise each → **manually decide whether it is a data error (false positive) and record the error type** → compute the **false discovery rate (FDR)**. Evaluates the positives only; states that false negatives are not covered and argues false positives dominate in rare-event detection | the protocol for our manual audit (R5): FDR with vs without the depth gate |
| **SinD 2.0, arXiv 2607.16943** | Safety-critical event if **min(PET, TTC_robust) < 3.0 s**, then automatic filters remove stationary vehicles, non-interacting parallel driving and routine car-following | a second event definition / filter set to compare with |
| **FLUID, arXiv 2509.00497** | Conflict event: **0 ≤ DGT ≤ 4.0 s and 0 ≤ TTC ≤ 2.0 s** (DGT = time difference between two vehicles entering their shared conflict area). TTC / DGT are also used to **remove duplicate boxes**: a pair that overlaps persistently (TTC ≡ −1, DGT ≡ 0) is a duplicate detection, not a conflict | thresholds for the sensitivity check; duplicate-box filter |

Also from the Perplexity answer (not checked here): SSAM's TTC < 1.5 s (conflict) / < 1.0 s (serious) — a long-standing
FHWA convention; the claim that no UAV study gates risk events with monocular depth could not be checked and must be
phrased carefully ("we found no study that …").

**How papers are used in this project (rule set by the user, 31 Oct):** papers are **input, not proof**. A published claim is
never adopted because it is published. Every idea taken from a paper is either (a) **tested on our own data** — e.g.
DepthMOT's depth cascade becomes design v3 and is measured against Mahdia's baseline; the clean-up steps and the depth gate
get their own on/off comparison — or (b) **written down as an assumption** with its limits — e.g. the 4 m × 1.7 m car size,
the 30 fps frame rate, the TTC thresholds (tested at several values, not one). Known weaknesses of the papers read so far:
DepthMOT's abstract claims depth helps, but its own Table 3 shows no gain over ByteTrack; Zong & Chen report a single
evaluation on VisDrone with an assumed vehicle size; Liu et al. is driving data, not drones; thresholds differ between
papers (1.5–3.0 s) without a shared justification.

## Draft plan (to be confirmed before building)

| # | Draft decision | Why |
|---|---|---|
| R1 | Risk measured in **image coordinates, after camera-motion compensation** (positions mapped into one frame with the GMC warps, so drone motion is not read as object motion) | no calibration on VisDrone; uncompensated velocities would measure the drone, not the traffic |
| R2 | **Candidate events from three image-plane proxies:** time to rectangle overlap (t\*), distance at closest approach (DCA, in pixels relative to box size), pixel PET; persistence over ≥ N frames | standard surrogate measures that work without metres; persistence removes one-frame flicker |
| R2b | **Trajectory clean-up before risk (Liu et al.):** split tracks at gaps > 10 frames, drop pieces < 3 frames, interpolate missing frames, stationary suppression; **remove duplicate boxes** that overlap persistently (FLUID) | these steps removed about half of the false interactions in the literature; without them the depth gate would be judged on tracker noise |
| R2c | **Optional metric scale from vehicle size (Zong & Chen):** assume a car is ~4 m × 1.7 m to turn pixels into approximate metres per sequence; VisDrone frame rate taken as 30 fps (as in Mahdia's evaluation) | allows TTC in seconds and the published thresholds; stated as an approximation |
| R2d | **Threshold sensitivity:** TTC thresholds 1.5 s (SSAM), 2.0 s (FLUID), 2.5 s (Zong & Chen), 3.0 s (SinD 2.0) | thresholds differ across papers; results must not hinge on one choice |
| R3 | **Depth as a gate only** (as in the original pipeline): a candidate pair is kept only if the two objects are at a similar depth (frame-normalised, bottom-edge depth); otherwise it is an image-plane overlap of objects at different distances | the open contribution; uses what step 6 showed depth does well (telling neighbouring objects apart) |
| R4 | **Evaluation 1 — pipeline vs ground-truth tracks** (as Zong & Chen on VisDrone): the same risk module on VisDrone ground-truth tracks gives reference events; the pipeline's events (YOLO + tracker) are scored against them: event precision / recall / F1, timing error | measures how much tracking errors create or miss events (the over-counting problem in the literature) |
| R5 | **Evaluation 2 — does the depth gate remove false alarms?** Steinmaßl et al.'s protocol: a seeded, representative sample of detected events (kept and removed by the gate) is **inspected by hand** (real conflict / data error + error type) → **false discovery rate with and without the gate** | image-plane reference events share the same depth blindness, so the gate can only be judged by a manual audit |
| R6 | Tune thresholds on **val**, report on **test-dev** once | project rule |


---

# UAVDT — second dataset (plan from Mahdia, 1 Nov; agreed in principle)

**Mahdia's plan (summary):** VisDrone stays the main dataset. UAVDT (20 test videos, her ByteTrack + GMC baseline there:
HOTA 54.09) is the "does it still work somewhere new?" check — first tracking with depth, then vehicle collision risk.
Same rules: no retraining, no re-tuning. UAVDT has **real altitude and weather labels** (VisDrone only has a guess from
vehicle size), so it gives the stronger answer to "does depth help more at some altitudes / in fog?" (her baseline:
31–44 HOTA at high altitude and in fog).

| # | Decision / note | Why |
|---|---|---|
| U1 | **The depth settings that go to UAVDT are the val-chosen ones from step 7 (v1, v2, v3), unchanged** | "no re-tuning" — the same settings that go to VisDrone test-dev in step 9 |
| U2 | **Expectation stated before running:** on VisDrone none of the designs beat the baseline beyond noise, so a general gain on UAVDT is not expected; the real question is whether depth helps **in specific conditions** (high altitude, fog, night) — results reported per altitude / weather label | prevents reading a lucky subset as a gain; the per-condition breakdown is planned in advance, not chosen after looking |
| U3 | **Depth maps for UAVDT (~16,600 frames):** only the two tracking models (DA3 Mono, UniK3D) — about 2.5–3 h on the RTX 5060 at the measured speeds; proposed: Saika runs it with the step-5 code (it already exists and is tested), after a UAVDT index like `visdrone_index.csv` | reuses the checked depth pipeline; same saved format (960 px, float16) |
| U4 | **Needed from Mahdia for UAVDT:** frame folder layout, the list of the 20 test videos, the altitude / weather / view labels per video, her UAVDT detections and tracker output, her UAVDT evaluation set-up and per-video baseline scores | same as handover A for VisDrone; her baseline must be reproduced on Saika's PC first (as in T13) |
| U5 | **Collision risk on UAVDT:** vehicles only; no true-risk labels. Besides the demo (example videos, how often warnings fire, stability), the **same agreement score as on VisDrone** is possible — risk events from the pipeline vs events from UAVDT's ground-truth tracks (R4) — plus a small manual audit (R5) | gives a number on UAVDT too, not only a demo — but it measures agreement with ground-truth trajectories, not true danger |
| U6 | **Order:** step 9 (VisDrone test-dev) → step 10 (collision risk on VisDrone) → UAVDT (tracking with depth, then risk) | VisDrone is the main dataset; UAVDT checks the finished method |


## Step 10a — built (2 Nov): risk events with / without the depth gate, scored against ground-truth events

| # | Decision | Why |
|---|---|---|
| R7 | **Pipeline tracks = Mahdia's locked ByteTrack + GMC (v2G14), without depth** | steps 7–9: depth adds nothing to that tracker; the pipeline's best tracker is used as it is |
| R8 | **Camera motion recomputed per frame with BoxMOT's ECC** (the method inside her GMC; her detections used only to mask moving objects) and cached per video | velocities must be "object motion minus drone motion"; the tracker does not save its warps |
| R9 | **Object point = bottom centre of the box; velocity = mean camera-compensated motion over the last 5 frames**; for every pair closer than 10 object sizes: **t\*** (time to closest approach, constant velocity) and **DCA** (distance at closest approach, divided by the pair's mean box size) | image-plane proxies (no calibration); bottom centre = ground contact; DCA in object sizes makes it independent of zoom / altitude |
| R10 | **Candidate conflict:** 0 < t\* ≤ 3 s and DCA ≤ 1 object size; **event** = ≥ 5 consecutive conflict frames (gaps ≤ 1 frame); an event counts at threshold T if its smallest t\* ≤ T, T ∈ {1.5, 2.0, 2.5, 3.0} s (fps 30) | persistence removes one-frame noise; several thresholds because papers disagree |
| R11 | **Clean-up (Liu et al., FLUID):** split tracks at gaps > 10 frames, drop pieces < 3 frames, interpolate gaps, stationary suppression (a piece moving < 0.5 × its size in total gets speed 0; pairs of two stationary objects are skipped), duplicate pairs (IoU ≥ 0.5 for ≥ 5 frames) removed | the literature's main sources of false conflicts |
| R12 | **Depth gate:** per event, median over its frames of \|log d_i − log d_j\| (whole-box median depth, step 6's best region), kept if ≤ g, g ∈ {0.05, 0.10, 0.20, 0.30}; missing depth → event kept; DA3 Mono and UniK3D | log ratio works for metric and relative depth; "missing → keep" so the gate never hides an event it cannot judge |
| R13 | **Scoring (R4):** pipeline tracks are mapped to ground-truth objects per frame (Hungarian, IoU ≥ 0.5, majority over the event); a pipeline event matches a reference event of the same object pair whose time window overlaps within ±15 frames → precision, recall, F1, median timing error (s), without gate and for every gate setting | same idea as Zong & Chen on VisDrone |
| R14 | **Known limitation, stated in the report:** reference events are computed in the image plane too, so they also contain pairs at very different depths; a gate that removes those lowers "recall" against this reference even if it is right. The report therefore also lists the share of reference / pipeline events the gate flags, and the gate's real value is judged by the **manual audit (step 10b)** | otherwise the gate would be judged by a reference that shares the very weakness it is meant to fix |
| R15 | **Val only** in 10a; settings for test-dev fixed after 10a + 10b | project rule |

Code `scripts/21_risk.py`, settings `configs/risk.yaml`, notebook `step10a_risk.ipynb`; results `results/step10/val/`
(report.md, events_pipeline.csv, events_reference.csv, scores.csv, gate_flagged_share.csv, 3 figures + CSVs).
Tested on fake data: a real conflict (same depth) and an image-plane-only conflict (very different depth) are both found on
pipeline and reference tracks, matched correctly; the gate removes only the different-depth pair.


## Step 10a — first result on val, read critically (2 Nov)

- **Far too many events:** at TTC ≤ 2 s, 1,848 pipeline and 3,038 reference events on 7 videos. By pair type (reference):
  pedestrian–pedestrian 700, cyclist–cyclist 495, cyclist–pedestrian 314, vehicle–vehicle 950, cyclist–vehicle 641,
  pedestrian–vehicle 254. People walking side by side, cyclists in groups and cars in queues all satisfy "close + slowly
  converging" → **the rule measures closeness, not risk.** Filters the literature uses (SinD 2.0: car-following, parallel
  driving, low relative speed) are missing.
- **Pipeline vs reference:** precision ≈ 0.55, recall ≈ 0.33 (all thresholds), timing error ≈ 0.2 s. Recall is low mainly
  because the reference contains many small pedestrians / cyclists that YOLO + tracker miss (e.g. uav0000137: 1,290 vs 760).
- **Depth gate:** precision changes by at most +0.003 (UniK3D, g 0.3) while recall drops (0.33 → 0.27); F1 always below no
  gate. **Fig. 2: the depth difference of pipeline events that match a reference event and of those that do not have almost
  the same distribution** → against this reference, depth does not separate confirmed from unconfirmed events (unconfirmed
  ones are mostly tracking differences, which depth cannot fix).
- **A design flaw found in the gate (R12):** two objects on a collision course **along the viewing direction** (one behind the
  other, e.g. rear-end) have **different depths until they meet** — so "same depth now" wrongly rejects real conflicts. At
  g 0.1, 50–62% of all events are flagged, far more than plausible image-only conflicts on mostly flat roads.
- **Physical limit:** monocular depth error in metres (AerialMetric: ≈ 12–15%, i.e. several metres at 50–150 m) is larger
  than conflict distances (1–5 m), so depth cannot measure the 3D gap precisely; it can only catch gross depth differences.

## Step 10a — proposed second version (to be confirmed by the user)

| # | Change | Problem it fixes |
|---|---|---|
| R16 | **Interaction filters:** drop pairs moving in almost the same direction at almost the same speed (heading difference < 20° and speed ratio 0.8–1.25 = following / parallel), and pairs whose closing speed is below a minimum (in object sizes per second) | too many "events" from queues, groups and parallel movement (SinD 2.0's filters) |
| R17 | **Main analysis on vehicle-involved pairs** (vehicle–vehicle, vehicle–pedestrian, vehicle–cyclist); pedestrian–pedestrian / cyclist–cyclist reported separately | traffic-safety risk is about vehicles; walking groups are not collision risk |
| R18 | **Depth gate v2 — depth at the moment of closest approach:** extrapolate each object's (smoothed) log-depth to t\* with its depth rate; keep the event if the two depths **meet** there (\|Δlog d(t\*)\| ≤ g) | the v1 gate rejected real conflicts along the viewing direction; v2 rejects only pairs that come close in the image but stay apart in depth |
| R19 | **Manual audit (10b) remains the deciding test for the gate**; the reference comparison measures tracking-induced errors | the reference shares the image-plane weakness (R14) |


## Step 10a — version 2 built (2 Nov): what changes and why

**Why a version 2 was needed (problems found in version 1's val result):**
1. **The rule measured closeness, not risk** — thousands of events, incl. 700 pedestrian–pedestrian and 495 cyclist–cyclist
   reference events: people walking side by side, cyclists in groups, cars in queues.
2. **The depth gate rejected real conflicts:** it required equal depth *now*, but two objects approaching each other along the
   viewing direction (e.g. rear-end) differ in depth until they meet. It flagged 50–60% of all events.
3. **Against the reference, depth did not separate confirmed from unconfirmed events** (same distributions), so the gate only
   lowered recall.

**What version 2 changes (and the exact settings):**

| # | Change | Setting | Fixes problem |
|---|---|---|---|
| R16 | Interaction filter "following / parallel": both objects moving, heading within 20°, speed ratio 0.8–1.25 → not a conflict | `filters.parallel_heading_deg: 20`, `parallel_speed_ratio: [0.8, 1.25]` | 1 |
| R16 | Interaction filter "too slow": closing speed below 0.5 object sizes per second → not a conflict | `filters.min_closing_sizes_per_s: 0.5` | 1 |
| R16 | How many candidate pair-frames each filter removes is saved and reported | `filtered_counts.csv` | transparency |
| R17 | Main scores on **vehicle-involved pairs**; all pairs reported as well; events by pair type in a new figure (fig 4) | — | 1 |
| R18 | **Gate v2:** each object's log-depth smoothed over 5 frames, its rate over 5 frames; both extrapolated to t\*; event kept if the depths there differ by ≤ g. Gate v1 (depth now) kept in the same tables for comparison | `depth_smooth_frames: 5` | 2 |
| R18 | Depth of every object in every frame is now computed (needed for the rate); cached events of version 1 are not reused (`cache/events_v2`); the camera-motion cache is reused | — | — |
| R19 | The manual audit (10b) still decides whether the gate removes false alarms | — | 3 |

**Tested on fake data:** a rear-end conflict along the viewing direction — gate v1 depth difference 0.23 (rejected at
g ≤ 0.2), gate v2 0.11 (kept at g ≥ 0.2): v2 moves in the intended direction. The earlier real / image-only pair test still
behaves as before. Notebook `step10a_risk_v2.ipynb` (cell 4 now refuses to start if cell 3 has not written the new settings).


## Step 10a — version 2 result on val (2 Nov)

- **Filters worked:** removed 1,833 following / parallel and 4,540 slow-closing pair-frames (pipeline); 3,539 and 6,932
  (reference). Vehicle-involved events at TTC ≤ 2 s: **755 pipeline, 1,325 reference** (version 1, all pairs: 1,848 / 3,038).
- **Still many events:** 1,325 reference events in ≈ 95 s of val video (2,846 frames) — far more than real near-misses can be;
  the rule (DCA ≤ 1 object size within ≤ 2 s) still catches ordinary close passes in dense scenes. Without true-risk labels
  this cannot be settled by the reference → manual audit (10b) is required.
- **Pipeline vs reference, vehicle pairs, no gate:** precision 0.58–0.61, recall 0.32–0.36, F1 0.42–0.45, timing error 0.13 s.
- **Gate v2 is clearly better than gate v1** (at g 0.3: recall 0.29–0.30 vs 0.21–0.24; flags 14–22% of pipeline events vs
  36–44%) — the extrapolation to the closest approach fixed the design flaw as intended.
- **Gate v2 raises precision a little and costs recall:** at g 0.3, DA3 Mono precision 0.637 (+0.04) / recall 0.288 (−0.05);
  UniK3D 0.618 (+0.02) / 0.304 (−0.04); F1 stays below no gate (0.396–0.408 vs 0.433).
- **Fig. 2 (gate v2):** the bulk (< 0.3) looks the same for confirmed and unconfirmed events, but **above ≈ 0.5 the unconfirmed
  events dominate** (a heavier tail) → a looser gate (g ≈ 0.5–1.0) might remove mostly unconfirmed events. The grid stopped at
  0.3, so this is untested.

## Step 10b — plan (to be confirmed by the user)

| # | Decision | Why |
|---|---|---|
| A1 | **Rescore with looser gates g ∈ {0.3, 0.5, 0.75, 1.0}** (no recomputation — events are cached) | fig. 2 suggests the useful range is above 0.3 |
| A2 | **Manual audit (Steinmaßl et al.):** a seeded random sample of ~150 vehicle-involved pipeline events (TTC ≤ 2 s), stratified: kept by the gate / removed by the gate / also in the reference / not in the reference | the only way to judge the gate without true-risk labels |
| A3 | Each event shown as a strip of 3 frames (start, closest approach, end) with the two boxes marked; labelled by hand in a CSV: **real conflict / normal interaction (no risk) / tracking error / cannot tell** | the four outcomes the literature uses (real conflict vs data error + error type) |
| A4 | Results: false discovery rate with vs without the gate; how often the gate removes real conflicts; which error types the gate catches | answers "does depth filter false alarms?" directly |
| A5 | Labels are made **before** seeing which group (kept / removed) each event belongs to — the strip shows no gate information | avoids biased labelling |


## Step 10b — audit kit built (2 Nov)

**Why:** the reference comparison cannot judge the depth gate (R14); a human must look at the events. The user finds
labelling hard and tiring, so the kit is built to make it as quick and easy as possible.

| # | Decision | Why |
|---|---|---|
| A6 | **60 events, split between two people:** Saika and Mahdia label 35 each — 25 own + **10 shared** for an agreement check (percent agreement, Cohen's kappa) | ~12–15 min per person; two annotators make the labels more trustworthy |
| A7 | **Stratified sample (seeded):** equal parts with small (< 0.3), medium (0.3–0.5) and large (> 0.5) predicted depth difference (gate v2, UniK3D); results weighted back to all events | the large-difference events are rare but are exactly what the gate acts on |
| A8 | **Per event a slow, zoomed, looping GIF:** only the two objects (red / blue boxes + their paths), cropped and enlarged, 1/4 speed, yellow border while the rule fires | the full videos are too fast and too busy to judge |
| A9 | **Labelling page:** keys 1 real conflict / 2 no risk / 3 tracking error / 4 can't tell, Backspace = back, auto-save, progress bar, CSV download; shows **no** depth / gate / reference information | quick, keyboard only, blind (A5) |
| A10 | **Scoring:** false-alarm rate = ('no risk' + 'tracking error') / all judged ('can't tell' and disagreements left out), without the gate and for every gate v2 setting; plus share of real conflicts vs false alarms each gate removes; events found on ground-truth tracks vs not | answers "does depth remove false alarms without removing real conflicts?" |
| A1 | Gate grid extended to g ∈ {0.05, 0.10, 0.20, 0.30, 0.50, 0.75, 1.00} (rescoring only) | fig. 2 of 10a v2 pointed above 0.3 |

Code `scripts/22_audit_kit.py`, `scripts/23_audit_score.py`, settings in `configs/risk.yaml` (`audit:`), notebook
`step10b_audit.ipynb`; output `results/step10/val/audit/` (gifs/, labeler_saika.html, labeler_mahdia.html,
audit_mahdia.zip, sample.csv — **not to be opened while labelling**, it shows the depth values —, labels, audit_report.md,
audit_scores.csv, figure). Tested on fake data end to end (sample, GIFs with boxes / paths / yellow border, both pages,
scoring with fake labels).


## Step 10b — preview (Saika's 25 own events, 2 Nov)

- **All 25 events labelled "no risk"** → false-alarm rate of rule v2 ≈ 100% in this preview (Mahdia's 25 + the 10 shared
  still missing). **Also the 16 events found on the ground-truth tracks are all "no risk"** → the false alarms come from the
  **rule itself**, not from tracking errors.
- The depth gate cannot be judged on these events: without real conflicts it can only remove false alarms (it would remove
  e.g. 12–32% at g 0.2–0.3), which says nothing about what it does to real conflicts.
- **Failure types seen while labelling:** (1) objects far apart (other side of the road) flagged because distances were
  measured in sizes of **tiny** boxes; (2) a person next to a **parked / slowly parking** car — boxes almost touching, tiny
  movements read as "closing in".

## Step 10 — rule v3 (planned, to be confirmed)

| # | Change | Fixes |
|---|---|---|
| R20 | Distances measured in the size of the **larger** object of the pair (not the mean), and DCA ≤ 0.5 × that size (≈ half a car length) | far-apart tiny objects (failure 1) |
| R21 | The pair must already be **close now** (current distance ≤ 3 × larger size) | conflicts far in the future / far apart |
| R22 | **Real motion required:** at least one object moving clearly (≥ 1 size / s, camera-compensated) and closing speed ≥ 1 size / s; slow movers (< 0.5 size / s) treated as standing | parking / waiting scenes (failure 2) |
| R23 | **Track-quality filter:** both tracks ≥ 15 frames old at the event, and no box jump (frame-to-frame motion > 1 size) during the event | tracking errors becoming events |
| R24 | Main threshold TTC ≤ 1.5 s (SSAM conflict); others as sensitivity | stricter, standard definition |
| R25 | If few events remain on val (≤ ~60), **all** of them are audited (no sampling) | real conflicts are rare; every one counts |


## Step 10 — rule v3 built (2 Nov): what changes and why

**Why:** the audit preview showed rule v2 is ~100% false alarms, also on ground-truth tracks (the rule, not the tracker,
is the problem); the depth gate cannot be judged on such events.

| # | Change (exact setting, `configs/risk_v3.yaml`) | Fixes |
|---|---|---|
| R20 | distances in the **larger** object's size; DCA ≤ 0.5 of it (`dca_max_sizes: 0.5`) | far-apart tiny objects flagged |
| R21 | pair must be within 3 larger-object sizes **now** (`close_now_sizes: 3`) | flags for objects far apart |
| R22 | someone moves ≥ 1 own size / s (`min_mover_sizes_per_s: 1.0`); slower than 0.5 size / s = standing (`standing_below_sizes_per_s: 0.5`); closing ≥ 1 size / s (`min_closing_sizes_per_s: 1.0`) | parking / waiting scenes |
| R23 | tracks ≥ 15 frames old (`min_track_age: 15`); no box jump (> 1 size per frame) in the last 5 frames (`jump_sizes: 1.0`, `jump_window: 5`) | tracking errors becoming events |
| R24 | main threshold **TTC ≤ 1.5 s** (`main_ttc_s: 1.5`); 2.0–3.0 s as sensitivity | standard conflict definition |
| R25 | if ≤ 60 events: **Saika labels all**, Mahdia 10 of them (agreement); pages save as `labels_saika_v3.csv` / `labels_mahdia_v3.csv` (own saved progress, no clash with the v2 labels) | real conflicts are rare |
| R26 | **Duplicate filter fixed:** overlapping boxes count as one object only if they also **move together** (relative speed < 0.5 size / s) | found while testing v3: a car catching up with / occluding another overlaps in the image and was wrongly removed as a "duplicate" — a real rear-end conflict disappeared |
| R27 | scoring: a shared clip labelled by only one person so far still counts (agreement only from clips both labelled) | the preview had dropped the 10 shared clips |

Results go to `results/step10_v3/` (rule v2 results stay in `results/step10/`); camera motion reused. Tested on fake data:
real conflict kept, image-only conflict found and removable by the gate, rear-end conflict along the viewing direction kept
(after R26). Notebook `step10_rule_v3.ipynb`.


## Step 10 — rule v3 result on val (2 Nov)

- **Far fewer events:** vehicle-involved, TTC ≤ 1.5 s: **130 pipeline, 275 reference** (rule v2: 581 / 1,100; v1, all pairs,
  2 s: 1,848 / 3,038). All pairs: 259 / 472. Pedestrian–pedestrian and cyclist–cyclist events dropped most.
- Pipeline vs reference (vehicle pairs, 1.5 s): precision 0.654, recall 0.309, F1 0.420, timing error 0.13 s.
- The depth gate now flags few events at loose settings (UniK3D gate v2: 8% at g 0.3, 2% at g 0.5) and, against the
  reference, changes F1 by ≤ 0.001 — its value can only come from the audit.
- **Audit decision (R25 updated):** 130 events is more than 60, but small enough to label **all** of them instead of a
  sample: Saika and Mahdia 70 each, 10 shared (≈ 20–25 min each); no sampling weights needed.


## Final output — two risk levels in the video (planned for the end; user's request, 2 Nov)

The user showed an older pipeline-test video her supervisor liked (boxes with ID + depth, orange / red lines between
objects). Its **logic is not reused** (it came from an early test), only the **idea of the display**:

| # | Plan | Why |
|---|---|---|
| O1 | **Two risk levels:** **red = conflict** (the final, audited rule — e.g. rule v3 at TTC ≤ 1.5 s, DCA ≤ 0.5 size, + depth gate if the audit supports it); **orange = close interaction** (a looser rule — e.g. TTC ≤ 3 s or DCA ≤ 1 size — paths that might cross but the objects pass or avoid each other) | matches what labelling showed: many "close, but they avoided each other" cases are worth showing, but are not conflicts |
| O2 | The video shows per object: box, ID, class; per pair: an orange or red line with TTC (s); optional depth difference | readable for supervisor / paper figures |
| O3 | Both levels come from saved event tables (CSV) — the video is drawn from saved results, never computed separately (Training Guide: figures from saved results) | reproducible |
| O4 | **Not now:** the current audit keeps its 4 labels unchanged (a 5th "close pass" label mid-way would make the two annotators' labels incomparable). If needed later, a separate small audit can measure how well "orange" matches "close pass" | keeps the current audit clean |


## Observations while labelling rule-v3 clips (2 Nov)

| Observation (user) | Explanation | Planned handling |
|---|---|---|
| Stopped vehicles take part in "conflicts" | by design, a moving object vs a standing one is checked (rear-end into a waiting car is real); "standing" = slower than 0.5 own size / s per frame. Likely cause of wrong cases: imperfect camera-motion correction makes parked cars "drift" a little | after the audit: stricter standing threshold and / or require the moving object to head **into** the standing one; decided from the labels |
| No cyclist–cyclist (or pedestrian–pedestrian, cyclist–pedestrian) clips | intended (R17): the audit and the main scores cover vehicle-involved pairs only; the other pairs are computed and counted in the report | none |
| Many close passes labelled "no risk" | correct under the guide; these are the "orange" close interactions of O1 | orange level in the final output; thresholds for red vs orange set from the labels (which TTC / DCA / depth values separate label 1 from label 2) |


## Step 10b — audit of rule v3 on val, Saika's 70 events (2 Nov; Mahdia's 70 pending)

- **8 real conflicts, 62 no risk** (no tracking errors, no "can't tell") → false-alarm rate of rule v3 without gate **88.6%**.
- **Depth gate v2 — first positive result for depth:**
  - **UniK3D, g 0.10:** removes **45% of the false alarms and 0 of the 8 real conflicts**; false-alarm rate 88.6% → 81.0%.
  - **DA3 Mono, g 0.20:** removes 31% of the false alarms, 0 real conflicts; UniK3D g 0.20: 23%, 0 real.
  - Stricter gates (g 0.05) start removing real conflicts (DA3 Mono 3 of 8, UniK3D 2 of 8).
  - On the right panel of fig. s10b_fig1 every gate setting lies **above the diagonal** (removes far more false alarms than
    real conflicts).
- **Caveats (must be stated):** only 8 real conflicts → "0 of 8 removed" is compatible with up to ~31–37% loss of real
  conflicts in general (95% upper bound, rule of three); one annotator so far (agreement from the 10 shared clips still
  open); the gate setting is chosen on these same val labels → **must be confirmed once on test-dev** before it is reported.
- Events also on ground-truth tracks: 86% false alarms; pipeline-only events: 95% — the rule, not mainly the tracker,
  causes the false alarms.
- Cosmetic: the report title says "TTC <= 2 s"; the v3 audit used TTC ≤ 1.5 s (title text hard-coded) — to be fixed.


## Step 10b — audit of rule v3 on val, both annotators (5 Nov)

- **128 judged events: 19 real conflicts, 109 no risk** (+ 2 disagreements left out) → false-alarm rate without gate **85.2%**.
- **Agreement (10 shared clips): 80%, Cohen's kappa 0.55** (moderate) — the labels are reasonably consistent.
- **Depth gate v2 — confirmed with both annotators:**
  - **UniK3D, g 0.10: removes 46.8% of the false alarms and 0 of the 19 real conflicts;** false-alarm rate 85.2% → 75.3%.
  - DA3 Mono, g 0.20: removes 25.7% of the false alarms, 0 real conflicts.
  - Stricter gates lose real conflicts (g 0.05: 37–63%; DA3 Mono g 0.10: 26%).
- **Statistical note:** 0 of 19 real conflicts removed → the true loss rate is below ≈ 16% with 95% confidence (rule of three,
  3 / 19) — much tighter than with 8 conflicts.
- **Setting chosen on val: gate v2, UniK3D, g = 0.10** → to be confirmed once on test-dev.
- Pipeline-only events 90.5% false alarms, events also on ground-truth tracks 82.6%.

## Problem: the old-rule (v2) audit was scored with the wrong labels (5 Nov)

- **What happened:** cell 7 of `step10b_audit.ipynb` copies the newest `labels_saika*.csv` from Downloads. Since the v3 labels
  (`labels_saika_v3.csv`) were downloaded later, that pattern picked them and copied them over the v2 labels — the report shows
  `labels found: {'mahdia': 35, 'saika_v3': 70}`. **The v2 audit numbers of 5 Nov are therefore invalid.**
- **Fix:** copy exactly `labels_saika.csv` (not a pattern), check that its annotator is "saika" and that it has 35 rows, then
  rescore. The v3 audit is not affected (its cell looks for `labels_saika_v3*`).


## Step 10b — old-rule (v2) audit, corrected scoring (5 Nov)

- Rescored with Saika's real v2 labels (35, annotator "saika") + Mahdia's 35: **59 judged — 57 no risk, 1 real conflict,
  1 tracking error** (+ 1 can't tell) → **false-alarm rate 95.7%**. Agreement on the 10 shared clips 100% (kappa 1.0).
- **Rule v2 → rule v3:** false-alarm rate 95.7% → 85.2%, real conflicts found in the audited events 1 → 19. Too few real
  conflicts in v2 to judge the gate there; the gate result rests on the v3 audit.


## Step 10 — test-dev check: decisions (5 Nov, fixed before running)

| # | Decision | Why |
|---|---|---|
| D1 | **Exactly the val settings of rule v3**, only the split changed (`configs/risk_v3_testdev.yaml`, written from `risk_v3.yaml` by the notebook, which prints the differences); camera motion for test-dev computed new | no tuning on test-dev |
| D2 | **The gate setting is fixed in advance: gate v2, UniK3D, g = 0.10** (val result); the report still lists all settings, but only g 0.10 is the confirmation | prevents choosing the best setting on test-dev |
| D3 | **Audit: 110 events, 60 per person, 10 shared;** sample split half / half between events the gate **keeps** (difference ≤ 0.10) and events it **removes** (> 0.10), weighted back to all events | both groups need enough clips: the kept group tells the false-alarm rate, the removed group whether real conflicts are lost |
| D4 | Label files `labels_saika_td.csv`, `labels_mahdia_td.csv` (own saved progress); scoring cell reads them by exact prefix, also as `.csv.xls` | avoids the v2 label mix-up (v42) |
| D5 | Report title now shows the real split and TTC threshold (fixes the cosmetic bug noted in v41) | — |
| D6 | **Success criterion (stated in advance):** at g = 0.10 the gate removes clearly more false alarms than real conflicts (point above the diagonal), and the share of real conflicts removed stays small (≤ ~15%) | defined before seeing the result |

Notebook `step10_testdev.ipynb`; results `results/step10_v3/test-dev/`. Mahdia's instructions extended with batch 3.


## Step 10 — test-dev run of rule v3 (5 Nov)

- Vehicle-involved events, TTC ≤ 1.5 s: **364 pipeline, 591 reference** (val: 130 / 275 on 7 videos — consistent per video).
- Pipeline vs reference: precision 0.453 (val 0.654), recall 0.279, timing error 0.10 s — more pipeline-only events on
  test-dev.
- **Note for the audit:** the fixed gate (UniK3D, g 0.10) flags **64%** of the pipeline events on test-dev (val: 43%) — it
  acts on more events here, so the audit must show whether the extra removed events are false alarms or real conflicts.
  The setting stays fixed (D2).


## Observation during the test-dev labelling (5 Nov)

- **Two stopped cars flagged as a conflict** (seen more than once). By design two standing objects are never paired
  ("standing" = slower than 0.5 own size / s, per frame). Likely cause: imperfect camera-motion correction makes parked cars
  appear to drift faster than that threshold. **Not changed now** (test-dev settings are fixed); after the audit: measure the
  speed of both objects in the events labelled "no risk" and, if confirmed, use a stricter / longer-window standing test
  (e.g. median speed over 1 s, threshold ~1 size / s) — to be chosen on val, then re-checked.


## Step 10 — test-dev audit, PRELIMINARY (Saika's 60 labels; Mahdia's pending) (5 Nov)

- **7 real conflicts, 42 no risk, 11 tracking errors** → false-alarm rate without gate **89%** (val 85%). Tracking errors are
  more frequent than on val (11 / 60 vs 0 / 70 for Saika on val) — test-dev scenes are harder for the tracker.
- **Fixed gate (UniK3D, g 0.10): removes 55% of the false alarms but also ~37% of the real conflicts** (weighted; roughly
  2–3 of the 7) → **the pre-stated success criterion (D6: ≤ ~15% of real conflicts lost) is NOT met** in this preview. The point
  is still above the diagonal (it removes more false alarms than real conflicts), but the loss of real conflicts is too high.
- Looser gates lose no real conflicts here: UniK3D g 0.20 removes 21% of the false alarms (val: 20%, also 0 lost); DA3 Mono
  g 0.30 18% (val 17%, 0 lost). **These are sensitivity results, not a re-choice:** picking g after seeing test-dev would be
  tuning on test-dev.
- **Caveats:** only 7 real conflicts and one annotator so far → very uncertain; final reading after Mahdia's labels.
- **Interpretation so far:** the val-chosen g 0.10 sits at the edge where real conflicts start to be removed; on new videos
  (where the gate flags 64% vs 43% of events) it crosses that edge. A more conservative gate looks safe on both splits but
  removes fewer false alarms (~20%).


## Step 10 — test-dev audit, FINAL (both annotators) (6 Nov)

- **106 judged events: 17 real conflicts, 79 no risk, 10 tracking errors** (+ 4 disagreements) → false-alarm rate without
  gate **85.2%** (val 85.2%) — the rule itself transfers.
- **Agreement on the 10 shared clips: 60%, Cohen's kappa 0.15 ("slight")** — much lower than on val (80%, 0.55). On test-dev
  the two annotators often judged the same clip differently → the labels are noisy; every number below is uncertain.
- **Fixed gate (UniK3D, g 0.10): removes 62% of the false alarms but 38% of the real conflicts** → the pre-stated criterion
  (≤ ~15% real conflicts lost, D6) is **not met**.
- Other settings (sensitivity only): UniK3D g 0.20 removes 25% false / 23% real; g 0.30 9% / 8%; DA3 Mono g 0.10 68% / 51%,
  g 0.20 32% / 28% — **looser gates remove false alarms and real conflicts in about the same proportion** (on the diagonal =
  no filtering value). The preview's "g 0.20 loses nothing" did not hold with Mahdia's labels.
- Events also on ground-truth tracks: 77% false alarms; pipeline-only events: 96%.

### Conclusion of step 10 (val + test-dev)

- **Rule v3 (image-plane, camera-compensated TTC / DCA) works as a candidate detector but is ~85% false alarms** on both
  splits; most false alarms are close passes, waiting / parked objects and (on test-dev) tracking errors.
- **The depth gate does not reliably filter those false alarms on new videos.** On val the chosen gate removed 47% of the
  false alarms and none of 19 real conflicts; on test-dev the same gate removed 62% of the false alarms but also 38% of the
  real conflicts, and looser gates showed no filtering value. The val result was most likely partly chance (setting chosen on
  the same labels) and partly scene-dependent.
- **Label reliability is a limitation:** kappa 0.55 on val, 0.15 on test-dev — "real conflict" is hard to judge from drone
  video, even for humans.
- **Overall depth finding of the project:** monocular depth does not improve association for ByteTrack + camera-motion
  correction (steps 7, 9); it gives a small, statistically supported IDF1 gain only without camera-motion correction
  (step 8a); and as a gate for image-plane collision-risk events it did not generalise from val to test-dev (step 10).


---

# Step 11 + final output (6 Nov): what and why

**Decision:** option 1 — write up and finish. The depth gate did not generalise (step 10), so the final output shows risk
**without** a depth filter; depth is displayed as information only.

| # | Decision | Why |
|---|---|---|
| F7 | **One summary built only from saved results** (`scripts/24_summary_tables.py` → `results/final/summary.md`, `tables/`, `figures/`) | Training Guide: tables / figures from saved results; nothing is re-run or re-tuned |
| F8 | Tables: tracking on val (best setting per design × depth model, with / without camera-motion correction); **tracking 2 × 2 on test-dev**; **collision-risk audits** (rule v2 val, rule v3 val, rule v3 test-dev; fixed gate UniK3D g 0.10) | the paper's main comparisons in one place |
| F9 | Figures: `final_fig1_tracking_2x2` (change vs no depth on test-dev, with / without GMC); `final_fig2_gate_val_vs_testdev` (false alarms vs real conflicts removed by the gate — val solid, test-dev dashed) | the two key messages: GMC vs depth for tracking; the gate's failure to generalise |
| F10 | **Output video:** boxes with ID + class (green pedestrian, cyan vehicle, yellow cyclist); **red line = conflict** (rule v3, TTC ≤ 1.5 s); **orange line = close interaction** (same rule, 1.5 s < TTC ≤ 3 s); TTC label on each line; vehicle-involved pairs | the two-level display the user and her supervisor liked (O1); orange = the close passes seen while labelling |
| F11 | **Depth (UniK3D, metres) shown next to each box as information, not used to remove events** | the gate failed on test-dev; showing depth keeps the depth model visible without claiming a benefit |
| F12 | Videos for 2 dense test-dev sequences (uav0000355_00001_v, uav0000161_00000_v) and 1 val sequence (uav0000137_00458_v); per video also a snapshot PNG (frame with the most lines) and the CSV of the drawn events | snapshots for slides / paper; CSV = the figure's numbers |

Known limitation of the orange level: it is defined by TTC only (same DCA rule as red); it was **not** validated by a
separate audit (O4) — to be stated as "close interactions by rule", not as verified near-misses.
Notebook `final_summary_and_videos.ipynb`. Tested on fake data (summary tables + both figures; a video with red lines, IDs,
depth labels, legend, snapshot).


---

# Training Guide compliance of the outputs (6 Nov)

Checked against the Training Guide (§6–8, §10–11, §14–15, §18). Fixed by `scripts/26_paper_outputs.py` (notebook
`paper_outputs.ipynb`), built only from saved results — no experiment re-run:

| Guide rule | Before | Fix |
|---|---|---|
| §18 column widths, serif 8 pt, embedded TrueType, one colour / marker per system, greyscale-readable | matplotlib defaults, changing colours | `viz/paper_style.py` (guide rcParams, Okabe-Ito colours + markers + hatches); all paper figures redrawn |
| §18 no figure titles; panels (a), (b), (c) | titles, no panel letters | removed titles; panel letters |
| §18 PDF + PNG ≥ 300 dpi | PNG 200 dpi | 300 dpi |
| §15 plotted numbers in `results/figures/data/<figure>.csv` | CSV next to the figure | `results/figures/data/` |
| §18 LaTeX booktabs tables, best bold / second underlined, CI column | CSV / Markdown only | `results/tables/*.tex` (+ .csv, .md) |
| §14 uncertainty with every headline number | no CI for the risk audits | 95% bootstrap intervals over events (weighted) for every audit number; tracking: paired bootstrap over videos |
| §7 / §14 results ledger | none | `results/LEDGER.md` (every figure / table → source files) |
| §14 environment / versions | not saved per run in steps 7–10 | `results/summary/environment.json` (pip freeze of both environments, GPU, host) — marked "recorded afterwards" |
| §11 videos in `results/animations/` | `results/final/videos/` | copied |

**Known deviations kept (to fix at packaging, step 14):** §6 paths from step 7 on are written in YAML configs / notebook
cells instead of `.env`; §8 step 7–10 log lines have no timestamps; §10 smoke-test runs were written next to real runs
(since deleted); §14 per-run metadata (git commit, command line, start / end time) not saved by the step 7–10 scripts.


## Output video — problems seen by the user (6 Nov)

| What the user saw | Cause (in the code) | Status |
|---|---|---|
| **Red lines between objects that look far apart** | rule v3 measures "close now" and DCA in units of the **larger** object of the pair (R20). With a bus / truck / tricycle, one "size" is 80–150 px, so "within 3 sizes" covers 250–450 px — far apart in the image. The fix for tiny objects (R20) over-corrected for large ones | limitation of rule v3; consistent with its 85% false-alarm rate |
| **No alerts where many motorcycles crowd together** | by design (R17): only pairs **with a vehicle** are used; motorcycles, bicycles and tricycles all belong to the class "cyclist" (VisDrone 3, 7, 8, 10), so motorcycle–motorcycle pairs are never shown | design choice — documented, not a bug |
| **"TTC 0.0s" on lines** | the label shows the event's **smallest** t\* (often 0 = already at closest approach), not the current one | cosmetic; label to read "min TTC" |
| Some three-wheelers labelled "cyc" | class mapping of the detector (tricycle / awning-tricycle = cyclist class) | as trained by Mahdia |

Possible rule v4 (not done): distance as the **gap between the two boxes' edges** in units of the **smaller** object, plus an
absolute pixel cap, and two-wheeler–two-wheeler pairs as their own class. Any new rule needs new audits on val and test-dev.


## Output video rebuilt with rule v4, following the user's old pipeline test (6 Nov)

The user's earlier test notebook (`test_pipeline1.ipynb`) gave a better-looking risk video. Differences found and adopted
for the **video**:

| Old pipeline test | Rule v3 video | Rule v4 video (now) |
|---|---|---|
| distances in the **mean** size of the two objects | larger object's size (far-apart pairs with big vehicles) | **mean size** (`rule_v3.scale: mean`) |
| **all** pairs incl. motorcycle–motorcycle | vehicle-involved only | **all pairs** (`video.pairs: all`) |
| colour from the **current** frame (t\*, gap) | colour from the event's minimum TTC | **current t\* and gap per frame**; red = t\* ≤ 1.5 s and gap ≤ 0.5 size, orange = t\* ≤ 3 s and gap ≤ 1 size; only inside events lasting ≥ 5 frames |
| depth gate on normalised depth | no depth filter | no depth filter (gate failed on test-dev); depth shown as label |

Kept from v3: camera-motion compensation, clean-up, interaction filters, track-quality filter. **Rule v4 is not audited**
— the video is a demonstration of the rule, not an accuracy claim; the reported numbers stay those of rule v3.
Computed only for the 3 video sequences, without depth (`use_depth: false`), results in `results/step10_v4/`.

**Figure layout fixed (guide §18 "legends do not cover data"):** one legend per figure above the panels; panel names next
to (a) / (b) instead of inside the plot.


## Mistake: two-wheeler pairs left out of the risk audits (6 Nov)

- **Problem (pointed out by the user):** R17 restricted the main risk analysis and all audits to vehicle-involved pairs. In
  VisDrone, motorcycles, bicycles and tricycles are the class "cyclist", so **motorcycle–motorcycle and motorcycle–pedestrian
  conflicts — very common in this traffic — were never audited.** The audit numbers (85% false alarms, depth gate result) say
  nothing about them. Tracking results, depth maps and the computed risk events are not affected (two-wheeler events were
  computed and saved all along); the v4 video already shows all pairs.
- **Fix:** an extra audit of **two-wheeler pairs** (cyclist–cyclist, cyclist–pedestrian), rule v3 unchanged, TTC ≤ 1.5 s,
  up to 40 clips each on val and test-dev, labelled **by Saika alone** (Mahdia has no time) → no agreement measure for this
  batch (limitation). Sample split half kept / half removed by the fixed gate (UniK3D, g 0.10). Own folders
  `audit_twowheeler`, label files `labels_saika_tw.csv` / `labels_saika_twtd.csv`. Notebook `two_wheeler_audit.ipynb`.


## Two-wheeler audit — result (Saika only) (7 Nov)

| | Val (all 62 events) | Test-dev (40 sampled) | Vehicle pairs, for comparison (val / test-dev) |
|---|---|---|---|
| Real conflicts | **18** | **8** | 19 / 17 |
| False alarms, no gate | **71%** | **80%** | 85% / 85% |
| Gate UniK3D g 0.10 (fixed): false alarms removed / real removed | 9% / 0% | 38% / 13% | 47% / 0% ; 62% / 38% |
| Gate DA3 Mono g 0.10 | 18% / 22% | 31% / 25% | — |

- **Rule v3 works better for two-wheeler pairs** (71–80% false alarms vs 85%) — these pairs are, per event, more often real
  conflicts; leaving them out (R17) was a real loss, now corrected.
- **Depth gate for two-wheelers: weak and inconsistent** — almost no effect on val (9% of false alarms removed), some effect
  on test-dev (38% vs 13% real) but with only 8 real conflicts; DA3 Mono removes real and false alarms about equally.
  Plausible reason: two-wheelers in a crowd are at nearly the same depth; their boxes are small (noisy depth).
- One annotator only, no agreement measure; small numbers of real conflicts → indicative only.
- **The overall conclusion of step 10 stands:** the depth gate does not give a reliable reduction of false alarms without
  losing real conflicts, for vehicle pairs or for two-wheeler pairs.


# Step 10c — ignore far objects (range filter): decisions, fixed before running (7 Nov)

**Why:** far-away / tiny objects and pairs across the road caused many false alarms (seen in labelling and in the videos);
the user and Mahdia decided far objects should not be considered.

| # | Decision | Why |
|---|---|---|
| RF1 | **Nothing is re-run except the risk analysis;** depth maps, step 6 and tracking stay as they are (tracking must keep all objects to stay comparable with Mahdia's baseline) | only the risk stage is affected |
| RF2 | **Tested on the existing audit labels** (val: 128 vehicle + 62 two-wheeler events; test-dev: 106 + 40) — no new labelling | the labels are saved; the filter only removes events |
| RF3 | **Main measure: distance in metres from MoGe-2-Aerial** (best metre scale on AerialMetric, ≈ 1.01); UniK3D as a second metric model; **box size** (no depth) as the comparison | gives depth a coarse job ("near enough to matter?") where its ~13% error is small; the size rule shows whether depth adds anything |
| RF4 | Object distance = median whole-box depth over the event frames; an event is ignored if **either** object is beyond the limit / smaller than the size limit; missing depth → kept | a pair with a far object is not a near conflict |
| RF5 | Limits: 20, 30, 40, 60, 80, 100 m; sizes 10, 15, 20, 30 px | covers near-field to almost everything |
| RF6 | **Selection rule (fixed in advance):** on val, per method, the limit removing the most false alarms with ≤ 10% of the real conflicts lost; then **one check on test-dev** | same discipline as before |
| RF7 | Caveat: the test-dev labels have been seen before → a weaker check than fresh data; final confirmation on UAVDT (Mahdia's plan) | honest |
| RF8 | Outputs: `results/step10_range/` (per-event distances, scores, report, figure in paper style + data); notebook `step10c_range_filter.ipynb` | guide §14–15 |


## Step 10c — result (7 Nov)

| Method (limit chosen on val) | Val: false alarms removed / real lost | Test-dev: false alarms removed / real lost | False alarms left (val → test-dev) |
|---|---|---|---|
| **MoGe-2-Aerial, 60 m** | **26% / 5.4%** (2 of 37) | **58% / 11.1%** (2 of 25) | 76% / 72% (no filter: 81% / 85%) |
| UniK3D, 60 m | 23% / 5.4% | 58% / 11.1% | 77% / 72% |
| Box size ≥ 30 px (no depth) | 8.5% / 8.1% | 29% / 3.3% | 81% / 80% |

- **First use of depth that holds on both splits:** the distance limit removes about a quarter (val) to more than half
  (test-dev) of the false alarms while losing about 5–11% of the real conflicts (2 events each). Test-dev is at the 10%
  boundary of the pre-set rule (2 of 25 real conflicts; very uncertain).
- **Depth beats the depth-free size rule** clearly (26% vs 8.5% on val, 58% vs 29% on test-dev, at similar real-conflict loss).
- 80 m loses **no** real conflict on either split (12% / 45% of false alarms removed) — a more conservative alternative.
- By pair type (60 m): vehicle pairs gain most (val 30%, test-dev 64% of false alarms removed; 1 / 2 real lost);
  two-wheelers little (16% / 9%; 1 / 0 lost) — two-wheeler conflicts happen mostly near the camera anyway.
- **Caveats:** test-dev labels had been seen before (weaker check); two-wheeler labels from one annotator; the limit is
  scene / altitude dependent — confirm on UAVDT (altitude labels).
- **Revised depth conclusion:** monocular depth does not work as a fine filter (gate on depth difference) but **does work as
  a coarse range filter** ("is it near enough to matter?"), where its ~10–15% metre error is small.

## Rule v5 video (7 Nov)

v4 display (mean size, all pairs, per-frame colours) + **objects farther than 60 m (MoGe-2-Aerial) drawn grey, without
labels and without risk lines**; boxes labelled with MoGe-2-Aerial metres. Notebook `video_v5_range.ipynb`; videos
`*_v5.mp4`. Not audited as a whole (the 60 m filter itself is audited above; the v4 display rule is not).


## Video rule v5 audited + folders moved to C: (decisions fixed before labelling)

**Why:** the reported numbers came from rule v3 + 60 m, while the final video uses rule v5 (mean object size, all pairs, red
line = t\* ≤ 1.5 s and gap ≤ 0.5 size in the same frame, objects beyond 60 m ignored) — never labelled. The user chose to
label v5 so the video's rule has its own numbers.

| # | Decision | Why |
|---|---|---|
| V5-1 | **Folders moved** from D: to `C:\Users\User\Downloads\UAV Download\` (UAV_Tracking, VisDrone Dataset, VisDrone_Depth, AerialMetric_*, UAV_Handover). Python environments (`D:\envs`) and the GitHub clone (`D:\UAVExperimentsResults`) stay on D:. All D:\ paths in configs and scripts rewritten to the new location (a `.bak` copy of each changed file kept) | the code had absolute paths (Training Guide §6 deviation — this is exactly why .env paths are recommended) |
| V5-2 | The v4 settings run on **all** val and test-dev videos (not only the 3 video sequences), without depth: `results/step10_v5raw/` | candidates for labelling |
| V5-3 | **v5 event** = an event with at least one frame where t\* ≤ 1.5 s **and** gap ≤ 0.5 size (= a red line in the video), and neither object beyond 60 m by MoGe-2-Aerial (`scripts/30_v5_events.py` → `results/step10_v5/`) | exactly what the video shows in red |
| V5-4 | Labelled by Saika alone: all events if ≤ 60 per split, otherwise a random 60 (seed 0); own folders `audit_v5`, label files `labels_saika_v5.csv` / `labels_saika_v5td.csv` | same kit and keys as before |
| V5-5 | **Decision rule, fixed in advance:** v5 replaces rule v3 for the numbers (and then numbers and video use one rule) only if its false-alarm rate is **at most 5 points worse than rule v3 + 60 m on both val and test-dev**; otherwise rule v3 stays for the numbers and v5 only for the video | the labels decide, not us |
| V5-6 | Caveat: test-dev has been used before for the risk rules; one annotator | stated with the result |


## Video rule v5 — audit result and decision (15 Nov)

Batch v5b (person–person pairs removed before the clips were chosen; Saika + Mahdia, 35 clips each per split, 10 shared):

| | Val | Test-dev |
|---|---|---|
| Clips judged (disagreements left out) | 59 | 56 |
| Real conflicts | 16 | 13 |
| **False alarms, rule v5** | **72.9%** | **76.8%** |
| False alarms, rule v3 + 60 m (same pair types) | 76.4% | 72.1% |
| Agreement on the 10 shared clips | 90% | 60% |

- **Decision rule (fixed in advance, V5-5): met on both splits** — val 3.5 points better, test-dev 4.7 points worse (limit 5).
  → **Rule v5 replaces rule v3 for the reported numbers and the video; numbers and video now come from one rule.**
- **Honest reading:** v5 is **about as good as** rule v3 + 60 m, not clearly better: one split better, one worse, both
  within a few points, and the test-dev margin (4.7) is close to the limit. Its advantages are practical: one rule for
  numbers and video, and all relevant pair types (vehicles, two-wheelers, pedestrian–vehicle / two-wheeler) in one audit.
- Caveats: few real conflicts (16 / 13); test-dev agreement only 60%; test-dev used before for the risk rules.

**Final rule v5 (what "stage 4" now means):** camera-compensated time to closest approach t\* and gap at closest approach,
distances in the **mean** size of the two objects; interaction filters and track-quality checks as in rule v3; **all pairs
except pedestrian–pedestrian**; an event = ≥ 5 frames; **conflict (red)** = at least one frame with t\* ≤ 1.5 s and gap ≤ 0.5
size; **objects beyond 60 m (MoGe-2-Aerial) ignored**. Settings: `configs/risk_v4_<split>.yaml` (event detection) +
`configs/risk_v5b_<split>.yaml` (`v5:` block: red thresholds, 60 m, excluded pairs); code `21_risk.py` + `30_v5_events.py`;
video `25_risk_video.py` with `configs/final.yaml` (`exclude_pairs: [pedestrian-pedestrian]`). Results:
`results/step10_v5b/<split>/audit_v5b/`.


---

## Version history

*Every change: which problem it fixed, what changed, and why. Newest first.*

| Version | Date | Problem | Change |
|---|---|---|---|
| v70 | 15 Nov | v5b audit finished (Saika + Mahdia) | v5: 72.9% / 76.8% false alarms vs 76.4% / 72.1% for rule v3 + 60 m; pre-set rule met → **rule v5 becomes the rule for numbers and video**; read as 'about as good', not better; final rule v5 written down with its settings | |
| v69 | 10 Nov | v5 batch was dominated by person–person pairs (thousands in crowded scenes, incl. the official VisDrone basketball-court video); clips were chosen before those pairs were removed (my mistake) — Saika's v5 labels: val 6 real / 29 no risk, test-dev 35 no risk | new batch v5b: person–person pairs removed before choosing clips (`exclude_pairs`), Saika + Mahdia 35 clips per split each, 10 shared; same rule, same decision rule; the v5 video also without person–person lines; the old v5 batch is not used for the decision | |
| v68 | 10 Nov | folders moved to C:\...\UAV Download; the video rule v5 was never labelled | path fix (configs + scripts, .bak kept); v5 audit built (V5-1 … V5-6): v4 settings on all videos, red-line events minus > 60 m, Saika labels ≤ 60 per split, replacement rule fixed in advance | |
| v67 | 8 Nov | supervisor report had good structure but few tables; FULL_REPORT had all tables but no step-by-step explanation | `29_supervisor_report.py`: supervisor-report structure (step 5 → 10c → videos, why each version, every figure with 'what it shows / what it means', main figures ⭐) + tables embedded automatically from the saved reports and paper tables; output results/supervisor_report/ | |
| v66 | 8 Nov | many folders / versions — the user needs to find every result quickly in front of the supervisor | 'Where to find everything' section added at the top: start-here table + one row per step / version with notebook, local results folder and GitHub path; rule v1 marked 'not kept' (overwritten); not-on-GitHub items listed | |
| v65 | 8 Nov | user needs one report with ALL results, tables and figures for writing the paper (after the AerialMetric choice) | `28_full_report.py` → results/FULL_REPORT.md: narrative per step + every saved report embedded (all tables) + every PNG figure copied into results/report_assets/ and shown, PDFs / data CSVs linked, full CSVs linked; index of figure / table counts; missing items listed | |
| v64 | 7 Nov | Mahdia asked for the depth-stage parts not in handover B (FYP loader, AerialMetric repo, weights, pip freezes, step-5 cells) | handover B2 builder: packs run_depth.py, D:\repos\AerialMetric (files > 200 MB listed, optional), AerialMetric_Bench depth code + settings, the step-5 notebook, pip freeze of both depth environments, Hugging Face model names, README with path / GPU notes | |
| v63 | 7 Nov | packaging question: the depth stage imports loaders from D:\AerialMetric_Bench that were not in the zip; three Python environments | zip builder adds config.py, common.py, models/*.py, models.yaml, pinned_revisions.yaml; handover lists external code (FYP loaders, AerialMetric repo) and the three environments | |
| v62 | 7 Nov | the handover zip left out the step 5 / step 6 results (they live in D:\VisDrone_Depth, not in UAV_Tracking) | zip builder now also packs D:\VisDrone_Depth\qc and \step6 (reports, tables, figures; no box-depth cache) into results_depth/ | |
| v61 | 7 Nov | Saika's steps 4–11 finished; v5 video accepted | handover B to Mahdia written (HANDOVER_B_SAIKA_TO_MAHDIA.md: results, zip contents, what steps 12–14 need, fixed settings for UAVDT, packaging deviations, limitations) + zip builder with SHA-256 sums | |
| v60 | 7 Nov | step 10c and the v5 videos were not yet in the paper outputs (guide §11, §14, §15, §18) | `26_paper_outputs.py` extended: LaTeX / CSV / MD table `risk_range_filter`, figure `fig_range_filter` (paper style, made by 27_range_filter.py) copied into results/figures + data, ledger entries; ledger explains the video versions (no suffix = v3 superseded, _v4, _v5 = final) | |
| v59 | 7 Nov | the supervisor needs the story (problem → decision → why → result) quickly | one-page supervisor summary added at the top of this file | |
| v58 | 7 Nov | step 10c result | 60 m range filter (MoGe-2-Aerial) removes 26% / 58% of false alarms, loses 5% / 11% of real conflicts; beats box size; first depth use that generalises; v5 video built | |
| v57 | 7 Nov | user + Mahdia: ignore far objects | step 10c built (RF1–RF8): range filter by MoGe-2-Aerial / UniK3D metres and by box size, on existing labels, chosen on val, checked on test-dev | |
| v56 | 7 Nov | paper table showed '0.0 [0.0, 0.0]' when no real conflict was removed — a bootstrap cannot give an interval when nothing was observed | replaced by the exact 95% upper bound (Clopper–Pearson, 0 of n): e.g. 0 of 19 → ≤ 17.6% | |
| v55 | 7 Nov | two-wheeler audit labelled (val 62, test-dev 40) | result recorded: 71–80% false alarms (better than vehicle pairs); depth gate weak / inconsistent; overall conclusion unchanged; paper table extended | |
| v54 | 6 Nov | two-wheeler pairs had been excluded from all risk audits (my mistake, R17) | extra two-wheeler audit built (val + test-dev, Saika only, ≤ 40 clips each) | |
| v53 | 6 Nov | video looked worse than the user's old pipeline test; legends covered data in paper figures | rule v4 for the video (mean size, all pairs, per-frame t* / gap colours), not audited; legends moved above panels | |
| v52 | 6 Nov | output video: far-apart pairs flagged, motorcycle crowds not flagged | causes found (larger-object scale over-corrects for big vehicles; two-wheeler pairs excluded by design; TTC label = event minimum); rule v4 sketched, not done | |
| v51 | 6 Nov | outputs did not follow the Training Guide (§11, §14, §15, §18) | paper outputs rebuilt: guide style, panel letters, 300 dpi, figures/data, booktabs tables with CIs, ledger, environment record, animations; remaining deviations listed | |
| v50 | 6 Nov | final summary built on the real results | summary.md + 2 figures checked: all numbers match the earlier step reports; cosmetic: ID-switch changes printed with decimals (604 → '0.000'), the v2_val audit row has only 1 real conflict (its '0% real removed' means nothing) — to be noted in the paper table | |
| v49 | 6 Nov | user chose: write up and finish | step 11 summary (tables + 2 figures from saved results) and output videos (red / orange, depth as info only) built (F7–F12) | |
| v48 | 6 Nov | test-dev audit complete | final: fixed gate removes 62% false / 38% real (criterion not met), looser gates ≈ diagonal; kappa 0.15; step-10 and overall depth conclusions written | |
| v47 | 5 Nov | test-dev audit preview (Saika only) | fixed gate g 0.10 removes 55% of false alarms but ~37% of real conflicts → pre-stated criterion not met (preliminary); looser gates (0.2–0.3) lose none — sensitivity only | |
| v46 | 5 Nov | stopped-vs-stopped pairs seen as conflicts during labelling | logged; fix planned after the audit (longer-window standing test, chosen on val) | |
| v45 | 5 Nov | test-dev run finished | 364 / 591 vehicle events; fixed gate flags 64% (val 43%) — audit decides; setting unchanged | |
| v44 | 5 Nov | test-dev check requested | built with fixed settings (D1–D6): val rule v3 unchanged, gate UniK3D g 0.10 fixed in advance, 110-event audit split kept / removed, success criterion stated in advance | |
| v43 | 5 Nov | v2 audit rescored with the correct labels | 95.7% false alarms (57 / 59 no risk), agreement 100%; documents why rule v3 was needed | |
| v42 | 5 Nov | both annotators' labels in | v3 audit: 19 real / 109 no risk, kappa 0.55; UniK3D gate g 0.10 removes 47% of false alarms, 0 of 19 real conflicts; chosen for test-dev. Bug: v2 audit cell copied Saika's v3 labels (pattern too wide) → v2 scores invalid, fix = exact file name | |
| v41 | 2 Nov | Saika's audit of rule v3 (70 events) | result recorded: 8 real / 62 no risk; UniK3D gate g 0.10 removes 45% of false alarms and 0 of 8 real conflicts; caveats (small n, one annotator, chosen on val → test-dev check needed) | |
| v40 | 2 Nov | labelling observations (stopped vehicles, missing cyclist pairs, many close passes) | explained and planned (stricter standing rule after the audit; vehicle-pairs only by design; orange level from labels) | |
| v39 | 2 Nov | user wants a looser 'close pass' level shown as well (orange vs red, like an early test video) | planned for the final output (O1–O4); current audit unchanged | |
| v38 | 2 Nov | rule v3 on val: 130 pipeline / 275 reference vehicle events (TTC ≤ 1.5 s) | result recorded; audit changed to ALL 130 events, 70 per person incl. 10 shared (`events_per_person: 70`) | |
| v37 | 2 Nov | rule v2 ~100% false alarms; duplicate filter removed a real rear-end conflict in the test | rule v3 built (R20–R27): larger-object scale, close-now, real motion, track quality, TTC 1.5 s, label all events, duplicate filter needs common motion, single-label shared clips count | |
| v36 | 2 Nov | audit preview: all 25 of Saika's events 'no risk' (also those on ground-truth tracks) | rule v2 shown to be far too loose; failure types recorded; rule v3 planned (R20–R25) | |
| v35 | 2 Nov | labelling is hard and tiring for the user | audit kit built (A6–A10): 60 events, 35 per person incl. 10 shared, zoomed slow GIFs, keyboard page with auto-save, blind; scoring script; looser gates (A1) | |
| v34 | 2 Nov | step 10a v2 finished | result recorded: filters worked, gate v2 better than v1 but F1 still below no gate, unconfirmed events dominate above 0.5; step 10b planned (A1–A5: looser gates, blind manual audit) | |
| v33 | 2 Nov | version 1 of step 10a measured closeness, gate rejected real conflicts | version 2 built and tested (R16–R19 implemented: interaction filters, vehicle-involved scoring, gate v2 at closest approach, filter counts, fig 4); cell 4 checks cell 3 ran | |
| v32 | 2 Nov | step 10a first result: far too many events, gate does not help, gate design flaw (conflicts along the viewing direction) | result recorded critically; second version proposed (R16–R19): interaction filters, vehicle-involved pairs, depth at closest approach, audit decides | |
| v31 | 2 Nov | cell 4 started before cell 3 (no settings file) → crash; after the restart cell 5 still said ERROR | cell 5 read the whole log, which keeps the old Traceback; it now reads only from the latest start ('step 10a on'); restart confirmed running. First counts: hundreds of events per video (pipeline 307–874, reference 252–1,427) — possibly many car-following pairs (not yet filtered; SinD 2.0 filters them) — to check in the report | |
| v30 | 2 Nov | step 10 started | step 10a built (R7–R15): camera-compensated t* / DCA events, clean-up, depth gate, scoring against ground-truth events, limitation stated; manual audit = step 10b | |
| v29 | 2 Nov | step 8a test-dev finished | result recorded: v2 small gain without GMC holds (IDF1 significant), v3 significantly worse; 2 × 2 table; OC-SORT add-on moved after step 10 | |
| v28 | 2 Nov | per-video check on val | K9 met for v1 and v2 (5 of 7 videos better), not for v3; her v2T11 test-dev numbers recorded; test-dev run started | |
| v27 | 2 Nov | step 8a grids finished | val result recorded: v2 small but consistent gain without GMC (+0.18 HOTA, −21 ID switches), v1 narrow, v3 none; per-video check + test-dev once prepared (step8a_testdev.ipynb) | |
| v26 | 1 Nov | step 8a checks | v2T11 baseline reproduced exactly; both smoke tests passed; grids started | |
| v25 | 1 Nov | step 8a requested | built (K5–K10): baseline v2T11 reproduction, same three designs without GMC, smoke tests, decision rule set in advance; tested on fake data | |
| v24 | 1 Nov | step 9 finished | test-dev result recorded: baseline reproduced exactly; no HOTA/IDF1 gain; v1/v2 −10/−12 ID switches within noise; v3 +32 ID switches (significant); one outlier video noted, not removed | |
| v23 | 1 Nov | step 8 of the plan was skipped without saying so | step 8 restored with a sharper question (K1–K4): depth on ByteTrack without GMC first, other trackers only if that shows a gain | |
| v22 | 1 Nov | Mahdia proposed UAVDT as the second dataset | UAVDT plan recorded (U1–U6): val-chosen settings unchanged, expectation stated in advance, per-altitude / weather breakdown, depth maps for 2 models, handover needs, agreement score for risk, order | |
| v21 | 1 Nov | v3 grid finished: one run +0.056 HOTA, carried by one video | v3 result read critically (likely noise); step 9 built (F1–F6): each design's val choice once on test-dev, baseline reproduction, paired bootstrap; tested on fake data | |
| v20 | 31 Oct | v3 smoke test passed | result logged; v3 grid started | |
| v19 | 31 Oct | user: do not follow papers blindly | rule written into the step-10 section: every idea from a paper is tested on our data or recorded as an assumption; known weaknesses of the papers listed | |
| v18 | 31 Oct | 5 collision-risk papers received | literature checked in the papers (table replaces the unchecked summary); plan extended: R2b clean-up, R2c vehicle-size scale, R2d threshold sensitivity; R4/R5 tied to Zong & Chen and Steinmaßl et al. | |
| v17 | 31 Oct | collision-risk literature needed before step 10 | Perplexity summary recorded (marked unchecked); step-10 draft plan R1–R6 written | |
| v16 | 31 Oct | v1 and v2 gave no gain; the published method had not been tested | design v3 built (T21–T27): depth cascade matching with bottom-edge depth, 3 depth sources incl. SparseTrack pseudo-depth, 5 level counts; notebook step7_v3_clean.ipynb | |
| v15 | 31 Oct | v2 grid finished: no setting beats the baseline (best −0.003 HOTA, +10 ID switches) | result recorded; steps-7 conclusion written; next step to be decided (v3 published cascade, step 9 test-dev report, step 10) | |
| v14 | 31 Oct | v2 smoke test passed | result logged; grid v2 started (cell 8) | |
| v13 | 31 Oct | DepthMOT paper and Perplexity summary received | literature section added: DepthMOT's own VisDrone ablation shows no gain from depth matching over ByteTrack (more ID switches) — consistent with our result; 3 errors in the Perplexity summary corrected; possible v3 = published depth cascade matching | |
| v12 | 31 Oct | first design made tracking slightly worse | second design built (T17–T20): ambiguous-only depth, frame-normalised depth, track depth from the matched detection, gentler grid; notebook cells V1–V4; tested on fake data (v2 smoke + grid run; first design still identical) | |
| v11 | 30 Oct | grid result: no depth setting beats the baseline (best −0.002 HOTA, +13 ID switches) | result and likely reasons recorded; second design proposed (not yet run) | |
| v10 | 30 Oct | grid finished but figures / report crashed (notebook plotting backend passed to the background program) | `MPLBACKEND=Agg` set in `18_depth_grid.py` and in the G1 cell | figures must work when started from the notebook |
| v9 | 30 Oct | S1 / G2 printed nothing in the notebook (output went to the background console) | S1 and G2 capture and print the output; B2 baseline match and smoke-test result recorded | |
| v8 | 30 Oct | step 7 code built | depth tracker wrapping her ByteTrackGMC, runner, grid (smoke / grid / status), notebook B0–G2; decisions T10–T16. Tested on fake data with BoxMOT 25.0.0 + TrackEval: λ = 0 byte-identical to her ByteTrackGMC, depth term active for λ > 0, grid + both evaluations + report + 5 figures run end to end |
| v7 | 30 Oct | step 7 planned | plan + decisions T1–T9 recorded; code waits for Mahdia's tracker files (her exact association code must be wrapped, not rewritten) |
| v6 | 30 Oct | step 6 on train finished | train results recorded; final step-6 choice: DA3 Mono + whole box (main), UniK3D + whole box (second) |
| v5 | 30 Oct | per-class results empty on val (class rows were only written per distance band) | per-class rows added (all distances); rerun R1 (stage 1 is cached, takes minutes); val results recorded |
| v4 | 30 Oct | step 6 added (depth-only analysis on ground-truth boxes) | `visdrone/step6.py`, `configs/step6.yaml`, notebook `visdrone_step6_depth_analysis.ipynb`; every comparison saved as CSV + figure (6 figures) + `OUTPUTS.md`; tested end to end on fake data |
| v3 | 30 Oct | train smoke test: MoGe-2-Aerial left 2% of one frame's pixels empty (98.0% finite < 99% rule). MoGe marks pixels it cannot place (sky, far haze) as invalid - model behaviour, not a bug; UniK3D / DA3 Mono 100% | smoke rule lowered to **95% finite**; saved maps store such pixels as 0, so steps 6+ treat depth 0 as "no depth" (never as a distance) |
| v2 | 30 Oct | more videos wanted for the depth-only checks | train unpacked, checked (T8) and added to the depth run (T9 changes `splits`); val / test-dev results are untouched (already done, skipped) |
| v1 | 30 Oct | — | first version: config, worker, runner, quality checks, notebook S0–S6, T1–T6; tested end to end on fake data (smoke, resume, full, status, quality checks; a broken frame is recorded as failed and retried) |
