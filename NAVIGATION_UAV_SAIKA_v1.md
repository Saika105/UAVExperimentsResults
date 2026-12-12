# NAVIGATION: UAV project (Saika's personal version) v1, 12 Dec 2026

**Project:** traffic videos filmed from drones (UAVs). We detect and track road users, then flag pairs that are about to collide
(collision risk), and we test whether **monocular depth** (distance estimated from one photo) helps. Side project given by the
supervisor; separate from the FYP. **Team:** Saika Mehnaz Khan (depth, depth in tracking, collision risk, paper outputs) and Mahdia
Hossain (detector, trackers, UAVDT, altitude split, speed, Python package). Bindu writes the paper's introduction and related work.

**Two files belong together:**
- this file: the story, in the order the work was done, with the problems met and how they were fixed, and where everything is;
- `NAVIGATION_MAP_UAV_SAIKA_v1.csv`: one row per notebook, in the same order, with its **full path on Saika's PC** (filled in by the
  scan cell of `uav_navigation_build_v1.ipynb`), status (FINAL / earlier version / helper), what it made, the MD to read, the results
  folder and who did it.

**Short names used below:**

| Short | Full path on Saika's PC | What it is |
|---|---|---|
| **ROOT** | `C:\Users\User\Downloads\UAV Download` | everything of the project (moved here from D: on 10 Nov) |
| **R** | `ROOT\UAV_Tracking\results` | all tracking and collision-risk results |
| **VD** | `ROOT\VisDrone_Depth` | VisDrone depth results (steps 5–6) |
| **AM** | `ROOT\AerialMetric_Bench` | AerialMetric depth benchmark: code + results |
| **GH** | GitHub `Saika105/UAVExperimentsResults` = `D:\UAVExperimentsResults` on Saika's PC | the copy of everything small (code, notebooks, results, reports) |
| **GH1** / **GH2** | `GH\01_aerialmetric_depth_benchmark` / `GH\02_visdrone_depth_tracking_risk` | the two stages in the repository |
| **DRIVE** | `H:\My Drive\UAV Results\UAV_Archive_zips.zip` (Google Drive) | the big data, archived (7 zips inside) |

---

## A. Instructions for an AI assistant reading this file

You are helping Saika (or a teammate) find things in this project. Use these facts (checked on 12 Dec 2026).

1. **Paths.** Everything is in ROOT (above). The GitHub clone is `D:\UAVExperimentsResults` (private repo
   `Saika105/UAVExperimentsResults`). Python environments stay on D: `D:\envs\track` (tracking, risk, figures) and `D:\envs\da3`
   (DA3 Mono only); MoGe-2-Aerial and UniK3D use the main Python 3.12. Saika wants **nothing new written to D:** except the GitHub clone.
2. **Paths inside old files.** Files written before 10 Nov say `D:\UAV_Tracking`, `D:\VisDrone_Depth`, `D:\AerialMetric_Bench`,
   `D:\UAV Project Codes`. These folders moved to ROOT; read `D:\X` as `ROOT\X`. The configs and scripts were rewritten to the new
   paths on 10 Nov (a `.bak` copy of each changed file was kept).
3. **Notebooks** only write the code files and start the stages; the real code is `.py` + `.yaml` files:
   - AerialMetric: code in AM (`run.py`, `configs\`, `eval\`, `analysis\`, …);
   - VisDrone depth stage: `AM\visdrone\` + `AM\vd.py`;
   - tracking and risk: `ROOT\UAV_Tracking\scripts\` (17–30), `configs\`, `viz\`.
   Every notebook's full path is in `NAVIGATION_MAP_UAV_SAIKA_v1.csv` (column `local_path`); a copy of every notebook is on GitHub
   (column `github_path`).
4. **Where results are written in words:** `VISDRONE_DEPTH_DECISIONS.md` (one file, all steps 5–11 + v5 audit, every decision /
   problem / fix, version history v1–v70) and `AERIALMETRIC_DEPTH_DECISIONS.md` (the depth benchmark, code versions v1–v23).
   Reports: `AERIALMETRIC_DEPTH_BENCHMARK_REPORT.md`, `R\FULL_REPORT.md`, `R\supervisor_report\UPDATE_REPORT.md`.
5. **Numbers:** take them from the result files (`R\tables\*.tex|csv`, `R\LEDGER.md`, the step `report.md` files, `AM\results\tables`),
   never from the MD logs (those were typed by hand). Section C.2 lists the headline numbers with their source.
6. **The final pipeline:** YOLO26s (D04) → ByteTrack + GMC (v2G14, no depth) → MoGe-2-Aerial depth → collision rule v5
   (red frame: time to closest approach t* ≤ 1.5 s and gap ≤ 0.5 mean object size; pedestrian–pedestrian pairs excluded) →
   ignore objects beyond 60 m → v5 video (red = conflict, orange = close interaction, grey = beyond 60 m).
7. **Rules Saika keeps:** follow the supervisor's Training Guide (YAML settings, `.env` paths, resumable notebooks, smoke tests,
   version in every file name, paper figures in Times New Roman, PDF + 300 dpi PNG, a CSV per figure); tune on val only and run
   test-dev once; never pick a number by judgement (measure it or cite peer-reviewed research); blind audits; never change a teammate's
   locked files; give Saika complete cells and explain each one; ask for full file paths of outputs; paper text follows the
   supervisor's RuleBook (third person, past tense, no code or file names, RQ1–RQn, a step-by-step story).
8. **Hardware:** Saika's PC, Windows, NVIDIA RTX 5060 (8 GB). Mahdia: laptop with RTX 3050 6 GB + Colab.

---

## B. Where the data and other files are

| What | Where on Saika's PC | Archived copy |
|---|---|---|
| VisDrone2019-MOT frames + annotations | was `ROOT\VisDrone Dataset` (deleted 4 Dec) | DRIVE → `06_datasets.zip`; also downloadable from the VisDrone site; a friend has them on Drive |
| VisDrone depth maps (3 models, val + test-dev + train, 33,682 frames each) | was `VD\depth\da3_mono`, `moge2_aerial`, `unik3d` (deleted 4 Dec) | DRIVE → `01_…`, `02_…`, `03_depth_maps_*.zip` |
| VisDrone depth checks (step 5) and step 6 results | `VD\qc`, `VD\step6`, `VD\records`, `VD\logs` | — (kept) |
| AerialMetric photos + ground truth | was `ROOT\AerialMetric_Data`, `ROOT\AerialMetric_Dataset` (deleted 4 Dec) | DRIVE → `06_datasets.zip` |
| AerialMetric results (per model, per image) | `AM\results\full`, `AM\results\analysis` (**restored 5 Dec** from DRIVE) | DRIVE → `04_aerialmetric_results.zip` |
| AerialMetric files needed for the paper (tables, figures, report) | `ROOT\AerialMetric_paper_files` (4,670 files) | GH1 `results\` |
| Tracking runs (all tracker outputs of steps 7, 8a, 9) | was `ROOT\UAV_Tracking\runs` (deleted 4 Dec) | DRIVE → `05_tracking_runs_handovers.zip` |
| Audit GIF clips, Mahdia's audit zips, risk caches | were in `R\step10*\…\gifs`, `…\cache` (deleted 4 Dec) | DRIVE → `07_audit_clips_caches.zip` |
| Handover zips B, B2, B3 | were in `ROOT\UAV_Tracking` (deleted 4 Dec) | DRIVE → `05_tracking_runs_handovers.zip` |
| Handover B3 fix zip (17 Nov) | `C:\Users\User\Downloads\handover_B3_fix.zip` (+ folder `handover_B3_fix`) | — |
| Mahdia's handover A (her locked trackers, boxes, evaluation code) | `ROOT\UAV_Handover` | — |
| Final v5 videos + snapshots | `R\animations\*_v5.*`, `R\final\videos\` | snapshots on GH2 |
| Audit label files (Saika + Mahdia) | inside each audit folder (`R\step10*\…\audit*\labels_*.csv`); originals also in `C:\Users\User\Downloads` | GH2 (same folders) |
| Depth models' own code | `D:\repos` (AerialMetric repo incl. `_aerial_deps`, DepthART, Video-Depth-Anything, …) | — |
| FYP depth loaders reused by AerialMetric | `D:\Depth_Algo_Comparison\100VD Depth Algo Comparison\run_depth.py` (copy in GH1 `code\external`) | GH1 |
| Model weights | `C:\Users\User\.cache\huggingface`, `C:\Users\User\.cache\torch` (keep: the FYP uses them too) | — |
| Mahdia's full record of her side | `MAHDIA_FULL_PROJECT_RECORD.md` (she sent it 25 Nov; put it in `ROOT\UAV_Tracking\docs`) | — |

**How to get archived data back:** download nothing big. Run the restore cell kept in this chat (it copies one inner zip out of
`UAV_Archive_zips.zip` and puts the files back in their old folders). Each inner zip has a `README.md` (original location) and
a `MANIFEST.csv` (every file with its original path). Unzipping an inner zip into ROOT puts every file back in its old place.

---

## C. Writing the paper: where every piece comes from

**Start with** `GH\PAPER_WRITING_GUIDE.md` (which file supports which part of the paper), then the two paper docs on claude.ai
("UAV Depth Paper: Structure and Writing Plan" = the shared plan with Mahdia; "UAV Depth Paper: Saika's Sections (Draft 1)" =
Saika's finished text). Offline copies: `SAIKA_PAPER_WRITING_TRACKER.md` (Saika's tracker) and `saika_sections.tex` (first LaTeX
draft). Numbers always from the files below.

### C.1 Paper section → sources

| Paper part | Read | Figures / tables to use | Must also say |
|---|---|---|---|
| III-A AerialMetric dataset | `AERIALMETRIC_DEPTH_BENCHMARK_REPORT.md` §2–3 | row of Table 1 | Decoupled = the fair test (not in MoGe-2-Aerial's training) |
| III-C depth metric, audit protocol | report §5–7; `VISDRONE_DEPTH_DECISIONS.md` step 10b (A1–A10) | – | blind labels; 10 shared clips; kappa |
| IV-C depth model choice + depth maps | report §11; decisions steps 5–6 | depth rows of Table 2 | 33,682 frames × 3 models, 0 failed |
| IV-D depth in tracking | decisions step 7 (T1–T27), step 8a (K1–K10) | Algorithm 2 | λ = 0 reproduces Mahdia's tracks exactly |
| IV-E collision rule + 60 m filter | decisions step 10 (R1–R27), 10c (RF1–RF8), "Video rule v5" (V5-1…V5-6) | Fig. 3 flowchart (to draw), Algorithm 3 | image plane; mean object size; 60 m chosen on val |
| V-D depth benchmark result | report §9, §10b | Table 7, Fig. 5 (`fig2_metric_scale` or `fig1_ranking`) | aerial training fixes the metres, not the shape |
| V-E depth in tracking | decisions steps 7, 9, 8a | `R\tables\tracking_testdev_2x2.tex`, `R\figures\fig_depth_weight_val.pdf` | no gain with GMC; small gain without |
| V-F collision risk | decisions step 10, 10c, v5 audit | `R\tables\risk_audits.tex`, `risk_range_filter.tex`, `R\figures\fig_gate_vs_range.pdf` | gate fails on test-dev; range filter works |
| V-G UAVDT (Mahdia) | `MAHDIA_FULL_PROJECT_RECORD.md` §9, §15, §17 | her `results\uavdt*` tables | rule v5: 96.6% false alarms on UAVDT |
| V-I qualitative | – | `R\animations\*_v5_snapshot.png` (pick one without pedestrian–pedestrian lines) | |
| Limitations | decisions "Supervisor summary" + step 10 conclusion; report §13 | – | few real conflicts; kappa 0.15 on test-dev; image plane |
| Related work | decisions step 10 "Literature — checked in the papers" table; step 7 "what the literature says" | – | DepthMOT's own table: depth gave no gain over ByteTrack |

### C.2 The headline numbers (with their source file)

| Number | Value | Source |
|---|---|---|
| Best depth model on AerialMetric (aligned AbsRel, Decoupled / Oblique) | MoGe-2-Aerial 0.016 / 0.030 | `AM\results\tables\main_decoupled.csv`, `main_oblique.csv` |
| MoGe-2-Aerial raw metres (Decoupled): AbsRel / δ1 / ground truth ÷ prediction | 0.127 / 84.8% / 1.01 | `AM\results\tables\report_tables.md`, `gt_closeness.md` |
| Depth separates neighbouring objects (step 6, val / train, best: DA3 Mono whole box) | 81.4% / 84.3% | `VD\step6\val\tables\summary.csv`, `VD\step6\train\…` |
| Tracking test-dev, ByteTrack + GMC, no depth (main protocol) | HOTA 49.56, IDF1 63.07, 604 ID switches | `R\tables\tracking_testdev_2x2.tex` |
| Same with depth (best design) | no gain; depth cascade +1.88 ID switches per video [+0.76, +3.12] | same + `R\step9\bootstrap_testdev.csv` |
| Without GMC, ambiguity-gated depth | +0.10 HOTA, IDF1 +0.33 per video [+0.01, +0.73], −64 ID switches | `R\step8a_testdev\` report + bootstrap |
| Rule v3 false alarms (vehicle pairs, val / test-dev) | 85.2% / 85.2% (kappa 0.55 / 0.15) | `R\tables\risk_audits.tex`; audit reports in `R\step10_v3\` |
| Depth gate (UniK3D, g 0.10): false alarms removed / real conflicts lost | val 46.8% / 0 of 19; test-dev 62% / 38% | `R\step10_v3\*\audit\audit_report.md` |
| 60 m range filter (MoGe-2-Aerial) | val 26% removed, 2 of 37 real lost; test-dev 58%, 2 of 25 | `R\step10_range\` report |
| Final rule v5 false alarms (val / test-dev) | 72.9% / 76.8% (16 / 13 real) | `R\step10_v5b\*\audit_v5b\` reports, `risk_audits.tex` |

### C.3 Every figure and table (use THESE files)

Each figure is a `.pdf` (paper) + `.png` (slides) with the same name; its numbers are a CSV in the `data` subfolder.

**A. AerialMetric** (folder `AM\results\figures` and `AM\results\tables`; copies in `ROOT\AerialMetric_paper_files` and GH1 `results\`)

| Figure / table | What it shows |
|---|---|
| `fig1_ranking` | aligned AbsRel per model, (a) Oblique (b) Decoupled, with 95% ranges |
| `fig2_metric_scale` | ground truth ÷ prediction per metric model (correct metres = on the dashed line) |
| `fig3_accuracy_vs_speed` | top 8 models: error vs time per image |
| `fig4_error_vs_distance` | error per distance band |
| `fig5_per_scene` | heat map model × scene |
| `fig6_qualitative`, `fig8_error_maps` | example photos, depth and error maps |
| `fig7_threshold_sensitivity` | ranking at 5 / 10 / 20% valid ground truth |
| `main_decoupled.tex|csv`, `main_oblique.tex|csv` | main tables |
| `report_tables.md` (+ CSVs) | 13 report tables (all metrics, scale, per scene, distance, runtime, …) |
| `gt_closeness.md` (+ CSVs) | how close MoGe-2-Aerial is to the ground truth |

**B. VisDrone depth checks** (`VD\qc`, `VD\step6\<split>\figures` and `tables`): `s6_fig1_separable_and_match_error`,
`s6_fig2_raw_vs_smoothed`, `s6_fig3_match_error_by_distance`, `s6_fig4_match_error_by_class`, `s6_fig5_separable_per_video`,
`s6_fig6_example_tracks`; table `summary.csv`.

**C. Paper figures and tables of steps 6–10c** (`R\figures`, `R\tables`; GH2 `results\figures`, `results\tables`; source of each in `R\LEDGER.md`)

| Figure / table | What it shows | Paper use |
|---|---|---|
| `fig_depth_separation` | step 6: depth tells neighbouring objects apart | supplementary |
| `fig_depth_weight_val` | depth weight vs HOTA / ID switches, with vs without GMC | main (Fig. 6) |
| `fig_tracking_2x2_testdev` | tracking 2 × 2 on test-dev | optional |
| `fig_gate_val_vs_testdev` | depth gate: val vs test-dev | supplementary |
| `fig_risk_false_alarms` | false-alarm rate per audit | supplementary |
| `fig_range_filter` | range filter at every limit | supplementary |
| `fig_gate_vs_range` | gate vs 60 m filter vs box size | main (Fig. 7) |
| `depth_quality_gt_tracks.tex` | step 6 table | supplementary |
| `tracking_val_best.tex` | best setting per design on val | optional |
| `tracking_testdev_2x2.tex` | the 2 × 2 on test-dev | main (Table 8) |
| `risk_audits.tex` | every audit incl. rule v5 | main (Table 9) |
| `risk_range_filter.tex` | range filter | main (part of Table 9) |

**D. Videos and snapshots:** `R\animations\*_v5.mp4` + `*_v5_snapshot.png` (final); `*_v4_*`, files without suffix = older (v4, v3).
The v5 videos made before 17 Nov may draw pedestrian–pedestrian lines (see step 11, problem "B3 video files").

**E. Reports:** `R\FULL_REPORT.md` (every table and figure in one place), `R\supervisor_report\UPDATE_REPORT.md` (step-by-step report
for the supervisor, with figures explained), `R\final\summary.md`.

---

## 0. Before you start

### 0.1 The three places everything lives

| Place | What is in it | On GitHub? |
|---|---|---|
| **ROOT** = `C:\Users\User\Downloads\UAV Download` | code, notebooks, results, reports, final videos | partly (everything small is copied to GH) |
| **GH** = `D:\UAVExperimentsResults` = GitHub `Saika105/UAVExperimentsResults` (private) | GH1 = AerialMetric stage (report as README, docs, code, notebooks, results); GH2 = VisDrone stage (code, notebooks, results, results_depth, docs, supervisor_report); root: `VISDRONE_DEPTH_DECISIONS.md`, `PAPER_WRITING_GUIDE.md`, README, FILE_STRUCTURE | yes |
| **DRIVE** = `H:\My Drive\UAV Results\UAV_Archive_zips.zip` | the big data: depth maps, frames, tracking runs, AerialMetric raw results, clips, handover zips | no (Google Drive) |

### 0.2 The confusing parts

- **The step numbers are the team's plan** (`HANDOVER_DEPTH_TRACKING.md`): 1–2 Mahdia (detector, trackers), 3–11 Saika, 12–14 Mahdia.
  Step 8 became "8a" (depth without camera-motion correction), and it was run **after** step 9.
- **Rule versions:** v1 → v2 → v3 are the collision rules that were audited; v4 is only the video display; v5 = v4 display + red frame
  + 60 m + no pedestrian–pedestrian, audited at the end and now the final rule.
- **Two copies of a notebook** (steps 5, 6, 7): the copy **without** a number (or "(2)") made the results; the numbered one is older.
- **Old paths** in files before 10 Nov: `D:\…` means `ROOT\…` now.

### 0.3 How to read one step

Every step below has: **What and why** · **Read** (MD and section) · **Notebook(s)** (★ = final; full path in the map CSV) ·
**Code / settings** · **Results in** · **Problems met → fix** · **Who**.

### 0.4 How to open or re-run a notebook

- Reading needs nothing: open the `.ipynb` in VS Code; the saved outputs show. Do not press Run.
- Re-running needs the archived data back (section B) and the right Python: `D:\envs\track\Scripts\python.exe` for steps 7–11.
- Every notebook is resumable (finished work is skipped) and writes its settings to a YAML first.
- Many notebooks call the scripts in `ROOT\UAV_Tracking\scripts` with `MPLBACKEND=Agg` (Jupyter's plot setting breaks the scripts).

### 0.5 If you only have one hour

Read in this order: `VISDRONE_DEPTH_DECISIONS.md` → "Supervisor summary" (top) → `R\supervisor_report\UPDATE_REPORT.md` →
`AERIALMETRIC_DEPTH_BENCHMARK_REPORT.md` §0 → `GH\PAPER_WRITING_GUIDE.md`. Then come back here for any step.

---

## PART 1: Detector and trackers (Mahdia, October) — only pointers

| Step | What | Read | Who |
|---|---|---|---|
| 1 | YOLO26s detector D01 → D04 (3 classes, 1280 px); boxes saved once as DET05_D04 | `MAHDIA_FULL_PROJECT_RECORD.md` §4 | Mahdia |
| 2 | 6 trackers tuned on val, locked; ByteTrack + GMC (v2G14) chosen; test-dev once | same, §5–8 | Mahdia |
| Handover A | her locked trackers, boxes, evaluation code → Saika | same, §11; `HANDOVER_DEPTH_TRACKING.md` Part A | Mahdia → Saika |

**Saika's check of handover A:** notebook `check_handover_A.ipynb` ★ (and `check_visdrone.ipynb`: VisDrone folders and sequence
lists). Her baseline was re-run on Saika's PC and matched exactly (val HOTA 51.942 / IDF1 66.661 / 156 ID switches).

---

## PART 2: Choosing the depth model on AerialMetric (Saika, 24–27 Oct) — steps 3–4

**Read first:** `AERIALMETRIC_DEPTH_BENCHMARK_REPORT.md` (§0 = the result in six sentences) and `AERIALMETRIC_DEPTH_DECISIONS.md`
(§16 = every code version v1–v23 with the problem and the change). Repository: GH1. Code: AM (written by the notebooks).
Notebooks were in `D:\UAV Project Codes\Depth Comparison Areial Metric\Smoke Test\` (moved with ROOT; exact path in the map CSV).

### Step 3a: data check + smoke test (24–25 Oct)
- **What and why:** 24 depth models (26 runs) must run on Saika's PC and give sensible depth on drone photos before the long run.
- **Notebook:** `aerial_depth_smoke_test.ipynb` ★ (cells A0–A17 write the code, B1–B7 check, verify, unpack, index, resume test,
  smoke test, status). An earlier one-file version was called `aerialmetric_depth_benchmark.ipynb` (v3).
- **Results in:** `AM\results\checks`, `AM\results\index`, `AM\scratch\smoke` (archived), GH1 `results\smoke`.
- **Problems met → fix (decisions §16):**
  - v1 broke the Training Guide (hard-coded paths, no YAML) → rebuilt with `run.py`, YAML configs, `.env` (v2).
  - Kill-and-resume test lost one image (half-written line) → `append_jsonl` starts a new line (v2 fix).
  - 98 Oblique masks not matched (folders `<scene>-mask`, ids repeat) → fixed matching (v7).
  - MoGe-2-Aerial failed (`utils3d.pt` missing; it needs a newer utils3d) → private install in `D:\repos\AerialMetric\_aerial_deps` (v8).
  - Camera models got a ~1-pixel focal length (AerialMetric intrinsics are normalised) → converted to pixels (v5).
  - DA3 environment missing → rebuilt in `D:\envs\da3` (v8). Result: 25 of 26 runs pass (MoGe-3 = Linux only).

### Step 3b: scale check (25 Oct)
- **What and why:** Depth Pro, Metric3D v2 and DA3 Metric gave metres 4–36× off: model behaviour or our loader mistake?
- **Notebook:** `aerial_depth_scale_check.ipynb` ★ (C0–C3). **Results in:** `AM\scratch\scale_check` (archived), GH1 `results\scale_check`.
- **Problem → fix:** DA3 Metric crashed (Jupyter's plot backend passed to the program) → `MPLBACKEND=Agg` (v10).
- **Result:** the loaders were right; these models are simply wrong in metres on drone photos.

### Step 3c: full benchmark (25–27 Oct)
- **What and why:** all models on 1,201 Oblique + 4,625 Decoupled images; the choice by a rule fixed in advance (aligned AbsRel,
  then metres, worst scene, speed).
- **Notebook:** `aerial_depth_full_benchmark.ipynb` ★ (F0–F6 write the code; R1 pin versions, R2 run in the background, K stop,
  R3–R5 status / report / log, R6 two online models).
- **Results in:** `AM\results\full` (per model; **restored 5 Dec**), `AM\results\per_image` (GH1).
- **Problems → fix:** stopping R2 left the runner hanging on the GPU lock → detached background runner (v12); a Command Prompt window
  opened per model → hidden console (v13); FoundationGeo + PXDepth need the internet → run online afterwards (R6, v14).

### Step 3d + 4: analysis and the choice of three models (27 Oct)
- **Notebook:** `aerial_depth_analysis.ipynb` ★ (X0–X11: figures, error maps, report tables, ground-truth closeness).
- **Results in:** `AM\results\figures` (fig1–fig8), `AM\results\tables`, `AM\results\analysis\summary.md`; GH1.
- **Problems → fix:** scale-only score exploded for relative models → ranking uses scale + shift for every model (v16); cluttered
  figures → top 8 only (v17); distance tables compared models unfairly → one alignment for all (v20) and the cache deleted (v21);
  the closeness script used too much memory → two-pass version (v22).
- **Result:** **MoGe-2-Aerial** #1 (best shape and correct metres); chosen for VisDrone: **MoGe-2-Aerial, UniK3D, DA3 Mono**
  (photo-only, because VisDrone has no camera data). Altitude question from the supervisor: decisions §21–22.
- **Handover to Mahdia:** B1 (benchmark result) inside handover B.

---

## PART 3: Depth on VisDrone (Saika, 30 Oct) — steps 5–6

**Read:** `VISDRONE_DEPTH_DECISIONS.md`, sections "Step 5" and "Step 6". Code: `AM\visdrone\`, `AM\vd.py`. Outputs: VD.

### Step 5: depth maps for every frame
- **Notebook:** `visdrone_depth_step5.ipynb` ★ (older copy `visdrone_depth_step5(2).ipynb`).
- **Results in:** depth maps (archived, DRIVE 01–03), quality checks `VD\qc` (GH2 `results_depth\qc`).
- **Decisions:** maps saved at 960 px, float16 (full size would need ~60 GB); val + test-dev first, train later for depth checks only.
- **Problems → fix:** one model left 2% of pixels empty (sky) → treated as "no depth".
- **Result:** 33,682 frames × 3 models, 0 failed; depth plausible in 24 of 24 videos.

### Step 6: does depth separate neighbouring objects? (on true boxes)
- **Notebook:** `visdrone_step6_depth_analysis.ipynb` ★ (older copy `…analysis2.ipynb`).
- **Results in:** `VD\step6\val`, `VD\step6\train` (report, tables, figures s6_fig1–6); GH2 `results_depth\step6`.
- **Result:** 70–81% of neighbouring pairs separable on val (84% on train); best DA3 Mono + whole box; MoGe-2-Aerial weakest for this.
  Decision: step 7 uses DA3 Mono (main) and UniK3D (second).

---

## PART 4: Depth in tracking (Saika, 30 Oct – 2 Nov) — steps 7, 9, 8a

**Read:** `VISDRONE_DEPTH_DECISIONS.md` sections "Step 7" (T1–T27), "Step 9" (F1–F6), "Step 8" (K1–K10). Code:
`ROOT\UAV_Tracking\scripts\` (Mahdia's files unchanged + `depth_trackers.py`, `17_track_depth.py`, `18_depth_grid.py`,
`19_testdev_final.py`, `20_run_grids.py`). Tracking runs archived (DRIVE 05).

### Step 7 v1: depth in every match (val)
- **Notebook:** `visdrone_step7_depth_tracking.ipynb` ★ (older copy `…tracking1.ipynb`). **Results in:** `R\step7`.
- **Checks:** Mahdia's baseline re-run on Saika's PC = identical; λ = 0 gives byte-identical tracks.
- **Problems → fix:** the smoke test printed nothing (output went to the background) → capture output; figures crashed (plot backend)
  → `MPLBACKEND=Agg`.
- **Result:** no setting beat the baseline; more depth = more ID switches.

### Step 7 v2: depth only in ambiguous matches (val)
- **Notebook:** `step7_v2_clean.ipynb` ★. **Results in:** `R\step7_v2`.
- **Why:** v1 let depth veto easy, correct matches; v2 uses depth only where there is a real choice, normalises by the frame's median
  depth, takes track depth from the matched box. **Result:** less damage, still no gain.
- Before v3: DepthMOT read in full — its own VisDrone table shows depth gave no gain over ByteTrack (decisions "what the literature says").

### Step 7 v3: the published depth cascade (DepthMOT / SparseTrack) (val)
- **Notebook:** `step7_v3_clean.ipynb` ★. **Results in:** `R\step7_v3`.
- **Result:** one setting looked +0.06 HOTA, but one video carried it and there was no trend → treated as chance (winner's curse).

### Step 9: test-dev once, with GMC (1 Nov)
- **Notebook:** `step9_testdev.ipynb` ★. **Results in:** `R\step9` (report, bootstrap). Code `19_testdev_final.py`, `configs\final_testdev.yaml`.
- **Result:** no design improves HOTA / IDF1; the cascade adds ID switches significantly.

### Step 8a: depth WITHOUT camera-motion correction (1–2 Nov)
- **Problem found:** step 8 had been skipped without saying so → restored with a sharper question: does depth help a tracker
  without GMC?
- **Notebooks:** `step8a_no_gmc.ipynb` ★ (val grids) → `step8a_testdev.ipynb` ★ (test-dev once).
- **Results in:** `R\step8a` (`summary.md`), `R\step8a_v1`, `R\step8a_v2`, `R\step8a_v3`, `R\step8a_testdev`.
- **Result:** small real gain (ambiguity-gated, DA3 Mono λ 0.2 τ 0.2: +0.10 HOTA, IDF1 significant, −64 ID switches) → GMC already
  does most of what depth could do.

---

## PART 5: Collision risk (Saika + Mahdia's labels, 2–15 Nov) — steps 10, 10b, 10c, v5

**Read:** `VISDRONE_DEPTH_DECISIONS.md` from "Step 10 — collision risk: literature input" to "Video rule v5 — audit result and
decision". Code: `21_risk.py` (rule), `22_audit_kit.py` (clips + labelling pages), `23_audit_score.py` (scores), `27_range_filter.py`,
`30_v5_events.py`. Settings: `configs\risk*.yaml`, `range_filter.yaml`. Labelling instructions for Mahdia: `MAHDIA_LABELLING_INSTRUCTIONS.md`.

| Step | What and why | Notebook (★ = final) | Results in | Problems met → fix |
|---|---|---|---|---|
| 10a rule v1 | first image-plane rule (t*, distance at closest approach) + depth gate, scored against the same rule on ground-truth tracks | `step10a_risk.ipynb` | **not kept** (overwritten by v2; numbers only in the decision file) | thousands of events = it measured closeness, not risk; the gate rejected real rear-end conflicts (different depth until they meet) |
| 10a rule v2 | interaction filters (parallel, slow), vehicle pairs, gate v2 (depth at closest approach) | `step10a_risk_v2.ipynb` | `R\step10\val` | still ~1,300 reference events on 7 videos |
| 10b audit of v2 | blind labelling kit: GIF clips + keyboard page; Saika + Mahdia | `step10b_audit.ipynb` | `R\step10\val\audit` | preview: ~100% false alarms; later the v2 audit was scored with the v3 labels by mistake → exact file names, rescored (95.7% false alarms) |
| 10 rule v3 | stricter: larger-object size, close now, real motion, track quality, TTC ≤ 1.5 s (SSAM); audit of all 130 val events | `step10_rule_v3.ipynb` ★ | `R\step10_v3\val` (+ `audit`) | the duplicate filter deleted a real rear-end conflict → duplicates must also move together (R26) |
| 10 test-dev | rule v3 + the fixed gate (UniK3D g 0.10) checked once; 110 events labelled | `step10_testdev.ipynb` ★ | `R\step10_v3\test-dev` (+ `audit`) | Mahdia's files arrived as `.csv.xls` → reader accepts both; result: the gate **fails** (38% of real conflicts lost) |
| two-wheelers | motorcycle / bicycle pairs had been left out of all audits → separate audit (Saika only) | `two_wheeler_audit.ipynb` ★ | `R\step10_v3\*\audit_twowheeler` | — (71% / 80% false alarms) |
| 10c range filter | idea of Saika + Mahdia: ignore objects beyond X m; limit chosen on val by a fixed rule, checked on test-dev | `step10c_range_filter.ipynb` ★ | `R\step10_range` | test-dev labels had been seen before (weaker check) → UAVDT as the clean check |
| video v3 | first output video (red / orange) | `final_summary_and_videos.ipynb` | `R\final`, `R\animations` (no suffix) | red lines between far objects, motorcycles missing |
| video v4 | display rule from Saika's old pipeline test: mean size, all pairs, per-frame colours; paper figures fixed | `fix_video_and_figures.ipynb` | `R\step10_v4`, `*_v4_*` | not audited (display only) |
| video v5 | v4 + objects beyond 60 m grey and ignored | `video_v5_range.ipynb` ★ | `R\animations\*_v5.*`, `R\final\videos` | the v5 rule had never been audited → audit below |
| v5 audit | label the video rule itself | `v5_audit.ipynb` (batch v5, replaced) → `v5b_audit.ipynb` ★ | `R\step10_v5raw`, `R\step10_v5`, **`R\step10_v5b`** | batch v5 was full of person–person pairs (a basketball-court video) → v5b with pedestrian–pedestrian removed before sampling |

**Result:** rule v5 72.9% / 76.8% false alarms vs 76.4% / 72.1% for rule v3 + 60 m → within the rule fixed in advance (at most 5
points worse) → **rule v5 is the final rule for numbers and video** (about as good, not better). Depth: fails as a fine gate,
works as a coarse range filter.

---

## PART 6: Paper outputs, reports, handovers, GitHub, archive (Saika, 6 Nov – 5 Dec)

| What | Notebook | Results in / file | Notes |
|---|---|---|---|
| Summary tables + figures (step 11) | `final_summary_and_videos.ipynb` | `R\final\summary.md`, `tables`, `figures` | |
| Paper outputs in Training-Guide style (fonts, sizes, panel letters, booktabs tables, CIs, ledger, environment) | `paper_outputs.ipynb` → `paper_outputs_update.ipynb` ★ | `R\figures`, `R\tables`, `R\LEDGER.md`, `R\summary\environment.json` | the guide had not been followed at first → all figures redrawn from saved results; v5 audits added to the tables on 3 Dec (plot backend fixed with `MPLBACKEND=Agg`) |
| Full report | `full_report.ipynb` ★ | `R\FULL_REPORT.md`, `R\report_assets` | |
| Supervisor report | `supervisor_report.ipynb` ★ | `R\supervisor_report\UPDATE_REPORT.md` (+ `img`) | renamed from SUPERVISOR_REPORT; no "whose idea" notes |
| Handover B (depth tracker, risk code, results) | `build_handover_B.ipynb` | `HANDOVER_B_SAIKA_TO_MAHDIA.md`; zip in DRIVE 05 | |
| Handover B2 (depth stage for UAVDT) | `build_handover_B2_depth.ipynb` | zip in DRIVE 05 | Mahdia asked for the depth code later |
| Handover B3 (rule v5) | built from a cell in the chat | `HANDOVER_B3_CONTENTS.md`; zip in DRIVE 05 | **problem:** the zip had the OLD `25_risk_video.py` + `final.yaml` (the pedestrian filter had only gone into `30_v5_events.py`) → fixed below |
| Handover B3 fix (17 Nov) | `fix_B3_video_files.ipynb` ★ | `C:\Users\User\Downloads\handover_B3_fix.zip`; logged in the decision file | v5 videos made before 17 Nov may show pedestrian–pedestrian lines |
| GitHub pushes | `push_paper_guide.ipynb`, `push_all_updates.ipynb` ★ | GH (last push: "Add AerialMetric reports/decisions, VisDrone decision file v70, rule v5 results", 27f48f1) | never push `.env` (the cell checks) |
| Archive to Google Drive (4–5 Dec) | `make_archive_zips.ipynb` | DRIVE (7 zips inside one zip) | **problem:** the zips were first written to D: (Saika keeps D: free) → folder deleted; the originals on C: were deleted after the upload; AerialMetric results were restored on 5 Dec; Google Drive's cache moved from D: to `C:\GoogleDriveCache` |
| Writing guide for the paper | — | `GH\PAPER_WRITING_GUIDE.md` | which file supports which paper part |

---

## PART 7: Mahdia's side after the handovers (Nov) — only pointers

Read `MAHDIA_FULL_PROJECT_RECORD.md`: altitude split (§13), hard cases + speed with depth (§14), UAVDT with depth (§15: no gain),
UAVDT rule v3 + 60 m (§16, superseded), UAVDT rule v5 + blind audit by Mahdia + Saika (§17: 96.6% false alarms, 2 real of 58),
the `uavrisk` package (§18: reproduces her tracker byte for byte), AU-AIR handover C (§19, planned). Her results are on her laptop
(`E:\UAV Project v2`) and her GitHub (`E:\UAV-Paper-Results\v2`), not on Saika's PC.

---

## PART 8: The paper (25 Nov – now)

1. `GH\PAPER_WRITING_GUIDE.md` → which file for which paper part.
2. claude.ai doc "UAV Depth Paper: Structure and Writing Plan" (shared with Mahdia): order, claims C1–C6, every figure / table with its
   file, the supervisor's RuleBook rules, paper names for the internal labels (rule v5 → "the conflict rule", etc.).
3. `SAIKA_PAPER_WRITING_TRACKER.md`: Saika's parts, status table, what to write where.
4. claude.ai doc "UAV Depth Paper: Saika's Sections (Draft 1)": the finished text of Saika's sections, every table written out, figure
   placeholders, a number check list.
5. Decisions with Mahdia (3 Dec): DepthMOT kept in her tracker table as a context row (1A); Algorithm 1 instead of a tracking flowchart (2A);
   sentences a–h answered; threshold sources: SSAM 1.5 s, FLUID 2.0 s, Zong & Chen 2.5 s, SinD 2.0 3.0 s (decision R2d / R24).

---

## EXTRA: If you only want to READ (no running code)

| # | Open | What you get |
|---|---|---|
| 1 | this file: sections 0.5 and C | the map |
| 2 | `VISDRONE_DEPTH_DECISIONS.md` → "Supervisor summary" | the whole story on one page |
| 3 | `R\supervisor_report\UPDATE_REPORT.md` | step-by-step report with figures explained |
| 4 | `AERIALMETRIC_DEPTH_BENCHMARK_REPORT.md` §0, §9, §11 | why MoGe-2-Aerial |
| 5 | `R\FULL_REPORT.md` | every table and figure |
| 6 | `GH\PAPER_WRITING_GUIDE.md` + the two paper docs | the paper |
| 7 | `MAHDIA_FULL_PROJECT_RECORD.md` | Mahdia's half |

On another computer: clone `Saika105/UAVExperimentsResults` — it holds every MD file, every notebook (with its saved outputs), the
code, the result tables and figures. Only the big data (DRIVE) is missing, and it is needed only to re-run.

## Version history
- v1 (12 Dec 2026): first version, written from `VISDRONE_DEPTH_DECISIONS.md` (v70 + B3 fix note), `AERIALMETRIC_DEPTH_DECISIONS.md`,
  `AERIALMETRIC_DEPTH_BENCHMARK_REPORT.md`, `FILE_STRUCTURE.md`, `MAHDIA_FULL_PROJECT_RECORD.md` and the chat history; modelled on the
  FYP's `NAVIGATION_SAIKA_v11.md`. Notebook paths on the PC are filled in by the scan cell of `uav_navigation_build_v1.ipynb`
  (map CSV v1).

## Z. Where each path is right now (checked automatically on 2026-12-12)

Made by cell 1 of `uav_navigation_build_v1.ipynb`. **on C: (here)** = on Saika's PC in the UAV Download folder; **Google Drive archive -> zip** = only inside `H:\My Drive\UAV Results\UAV_Archive_zips.zip`, in that inner zip; **GitHub clone (D:)** = in `D:\UAVExperimentsResults`; **NOT FOUND** = not on this PC and not archived.

| Path in this file | Where it is now |
|---|---|
| `C:\Users\User\Downloads\UAV Download` | on C: (here) |
| `ROOT\UAV_Tracking\results` | on C: (here) |
| `ROOT\VisDrone_Depth` | on C: (here) |
| `ROOT\AerialMetric_Bench` | on C: (here) |
| `D:\UAVExperimentsResults` | GitHub clone (D:) |
| `GH\01_aerialmetric_depth_benchmark` | GitHub clone (D:) |
| `GH\02_visdrone_depth_tracking_risk` | GitHub clone (D:) |
| `H:\My Drive\UAV Results\UAV_Archive_zips.zip` | Google Drive (H:) |
| `D:\envs\track` | on D: |
| `D:\envs\da3` | on D: |
| `D:\UAV_Tracking` | NOT FOUND |
| `D:\VisDrone_Depth` | NOT FOUND |
| `D:\AerialMetric_Bench` | NOT FOUND |
| `D:\UAV Project Codes` | on D: |
| `D:\X` | NOT FOUND |
| `ROOT\X` | NOT FOUND |
| `AM\visdrone\` | on C: (here) |
| `AM\vd.py` | on C: (here) |
| `ROOT\UAV_Tracking\scripts\` | on C: (here) |
| `R\FULL_REPORT.md` | on C: (here) |
| `R\supervisor_report\UPDATE_REPORT.md` | on C: (here) |
| `R\tables\*.tex` | on C: (here) |
| `R\LEDGER.md` | on C: (here) |
| `AM\results\tables` | on C: (here) |
| `ROOT\VisDrone Dataset` | Google Drive archive -> 06_datasets.zip |
| `VD\depth\da3_mono` | Google Drive archive -> 01_depth_maps_da3_mono.zip |
| `VD\qc` | on C: (here) |
| `VD\step6` | on C: (here) |
| `VD\records` | on C: (here) |
| `VD\logs` | on C: (here) |
| `ROOT\AerialMetric_Data` | Google Drive archive -> 06_datasets.zip |
| `ROOT\AerialMetric_Dataset` | Google Drive archive -> 06_datasets.zip |
| `AM\results\full` | on C: (here) |
| `AM\results\analysis` | on C: (here) |
| `ROOT\AerialMetric_paper_files` | on C: (here) |
| `ROOT\UAV_Tracking\runs` | Google Drive archive -> 05_tracking_runs_handovers.zip |
| `ROOT\UAV_Tracking` | on C: (here) |
| `C:\Users\User\Downloads\handover_B3_fix.zip` | NOT FOUND |
| `ROOT\UAV_Handover` | on C: (here) |
| `R\animations\*_v5.*` | on C: (here) |
| `R\final\videos\` | on C: (here) |
| `C:\Users\User\Downloads` | on C: (here) |
| `D:\repos` | on D: |
| `D:\Depth_Algo_Comparison\100VD Depth Algo Comparison\run_depth.py` | on D: |
| `C:\Users\User\.cache\huggingface` | on C: (here) |
| `C:\Users\User\.cache\torch` | on C: (here) |
| `ROOT\UAV_Tracking\docs` | on C: (here) |
| `GH\PAPER_WRITING_GUIDE.md` | NOT FOUND |
| `R\tables\tracking_testdev_2x2.tex` | on C: (here) |
| `R\figures\fig_depth_weight_val.pdf` | on C: (here) |
| `R\tables\risk_audits.tex` | on C: (here) |
| `R\figures\fig_gate_vs_range.pdf` | on C: (here) |
| `R\animations\*_v5_snapshot.png` | on C: (here) |
| `AM\results\tables\main_decoupled.csv` | on C: (here) |
| `AM\results\tables\report_tables.md` | on C: (here) |
| `VD\step6\val\tables\summary.csv` | on C: (here) |
| `R\step9\bootstrap_testdev.csv` | on C: (here) |
| `R\step8a_testdev\` | on C: (here) |
| `R\step10_v3\` | on C: (here) |
| `R\step10_v3\*\audit\audit_report.md` | on C: (here) |
| `R\step10_range\` | on C: (here) |
| `R\step10_v5b\*\audit_v5b\` | on C: (here) |
| `AM\results\figures` | on C: (here) |
| `R\figures` | on C: (here) |
| `R\tables` | on C: (here) |
| `R\animations\*_v5.mp4` | on C: (here) |
| `R\final\summary.md` | on C: (here) |
| `D:\envs\track\Scripts\python.exe` | on D: |
| `D:\UAV Project Codes\Depth Comparison Areial Metric\Smoke Test\` | on D: |
| `AM\results\checks` | on C: (here) |
| `AM\results\index` | on C: (here) |
| `AM\scratch\smoke` | Google Drive archive -> 04_aerialmetric_results.zip |
| `D:\repos\AerialMetric\_aerial_deps` | on D: |
| `AM\scratch\scale_check` | Google Drive archive -> 04_aerialmetric_results.zip |
| `AM\results\per_image` | NOT FOUND |
| `AM\results\analysis\summary.md` | on C: (here) |
| `VD\step6\val` | on C: (here) |
| `VD\step6\train` | on C: (here) |
| `R\step7` | on C: (here) |
| `R\step7_v2` | on C: (here) |
| `R\step7_v3` | on C: (here) |
| `R\step9` | on C: (here) |
| `R\step8a` | on C: (here) |
| `R\step8a_v1` | on C: (here) |
| `R\step8a_v2` | on C: (here) |
| `R\step8a_v3` | on C: (here) |
| `R\step10\val` | on C: (here) |
| `R\step10\val\audit` | on C: (here) |
| `R\step10_v3\val` | on C: (here) |
| `R\step10_v3\test-dev` | on C: (here) |
| `R\step10_v3\*\audit_twowheeler` | on C: (here) |
| `R\final` | on C: (here) |
| `R\animations` | on C: (here) |
| `R\step10_v4` | on C: (here) |
| `R\step10_v5raw` | on C: (here) |
| `R\step10_v5` | on C: (here) |
| `R\step10_v5b` | on C: (here) |
| `R\summary\environment.json` | on C: (here) |
| `R\report_assets` | on C: (here) |
| `C:\GoogleDriveCache` | on C: (here) |

### Notebooks (full list with paths: `NAVIGATION_MAP_UAV_SAIKA_v1.csv`)

| # | Notebook | Status | Where it is on this PC | Its results are |
|---|---|---|---|---|
| 1 | `check_handover_A.ipynb` | FINAL | `D:\UAV Project Codes\Checks\check_handover_A.ipynb` | on C: (here) |
| 2 | `check_visdrone.ipynb` | FINAL | `D:\UAV Project Codes\Checks\check_visdrone.ipynb` | Google Drive archive -> 06_datasets.zip |
| 3 | `aerialmetric_depth_benchmark.ipynb` | earlier version of the FINAL one | `NOT FOUND on this PC` | on C: (here) ; on C: (here) |
| 4 | `aerial_depth_smoke_test.ipynb` | FINAL | `D:\UAV Project Codes\Depth Comparison Areial Metric\Smoke Test\aerial_depth_smoke_test.ipynb` | on C: (here) ; on C: (here) ; Google Drive archive -> 04_aerialmetric_results.zip |
| 5 | `aerial_depth_scale_check.ipynb` | FINAL | `D:\UAV Project Codes\Depth Comparison Areial Metric\Smoke Test\aerial_depth_scale_check.ipynb` | Google Drive archive -> 04_aerialmetric_results.zip |
| 6 | `aerial_depth_full_benchmark.ipynb` | FINAL | `D:\UAV Project Codes\Depth Comparison Areial Metric\aerial_depth_full_benchmark.ipynb` | on C: (here) |
| 7 | `aerial_depth_analysis.ipynb` | FINAL | `NOT FOUND on this PC` | on C: (here) ; on C: (here) ; on C: (here) |
| 8 | `visdrone_depth_step5.ipynb` | FINAL | `D:\UAV Project Codes\Running Depth Algos on VisDrone\Step5\visdrone_depth_step5.ipynb` | on C: (here) ; NOT FOUND |
| 9 | `visdrone_depth_step5(2).ipynb` | earlier version of the FINAL one | `D:\UAV Project Codes\Running Depth Algos on VisDrone\Step5\visdrone_depth_step5(2).ipynb` | on C: (here) |
| 10 | `visdrone_step6_depth_analysis.ipynb` | FINAL | `D:\UAV Project Codes\Running Depth Algos on VisDrone\Step6\visdrone_step6_depth_analysis.ipynb` | on C: (here) ; on C: (here) |
| 11 | `visdrone_step6_depth_analysis2.ipynb` | earlier version of the FINAL one | `D:\UAV Project Codes\Running Depth Algos on VisDrone\Step6\visdrone_step6_depth_analysis2.ipynb` | on C: (here) |
| 12 | `visdrone_step7_depth_tracking.ipynb` | FINAL | `D:\UAV Project Codes\Running Depth Algos on VisDrone\Step7\visdrone_step7_depth_tracking.ipynb` | on C: (here) |
| 13 | `visdrone_step7_depth_tracking1.ipynb` | earlier version of the FINAL one | `D:\UAV Project Codes\Running Depth Algos on VisDrone\Step7\visdrone_step7_depth_tracking1.ipynb` | on C: (here) |
| 14 | `step7_v2_clean.ipynb` | FINAL | `D:\UAV Project Codes\Running Depth Algos on VisDrone\Step7\step7_v2_clean.ipynb` | on C: (here) |
| 15 | `step7_v3_clean.ipynb` | FINAL | `D:\UAV Project Codes\Running Depth Algos on VisDrone\Step7\step7_v3_clean.ipynb` | on C: (here) |
| 16 | `step9_testdev.ipynb` | FINAL | `D:\UAV Project Codes\Running Depth Algos on VisDrone\Step9\step9_testdev.ipynb` | on C: (here) |
| 17 | `step8a_no_gmc.ipynb` | FINAL | `D:\UAV Project Codes\Running Depth Algos on VisDrone\Step8\step8a_no_gmc.ipynb` | on C: (here) ; on C: (here) |
| 18 | `step8a_testdev.ipynb` | FINAL | `D:\UAV Project Codes\Running Depth Algos on VisDrone\Step8\step8a_testdev.ipynb` | on C: (here) |
| 19 | `step10a_risk.ipynb` | earlier version of the FINAL one | `D:\UAV Project Codes\Running Depth Algos on VisDrone\Step10\step10a_risk.ipynb` | - |
| 20 | `step10a_risk_v2.ipynb` | earlier version of the FINAL one | `D:\UAV Project Codes\Running Depth Algos on VisDrone\Step10\step10a_risk_v2.ipynb` | on C: (here) |
| 21 | `step10b_audit.ipynb` | earlier version of the FINAL one | `D:\UAV Project Codes\Running Depth Algos on VisDrone\Step10\step10b_audit.ipynb` | on C: (here) |
| 22 | `step10_rule_v3.ipynb` | FINAL | `D:\UAV Project Codes\Running Depth Algos on VisDrone\Step10\step10_rule_v3.ipynb` | on C: (here) |
| 23 | `step10_testdev.ipynb` | FINAL | `D:\UAV Project Codes\Running Depth Algos on VisDrone\Step10\step10_testdev.ipynb` | on C: (here) |
| 24 | `two_wheeler_audit.ipynb` | FINAL | `D:\UAV Project Codes\Running Depth Algos on VisDrone\Step10\two_wheeler_audit.ipynb` | on C: (here) |
| 25 | `step10c_range_filter.ipynb` | FINAL | `D:\UAV Project Codes\Running Depth Algos on VisDrone\Step10\step10c_range_filter.ipynb` | on C: (here) |
| 26 | `final_summary_and_videos.ipynb` | earlier version of the FINAL one | `D:\UAV Project Codes\Running Depth Algos on VisDrone\Step11\final_summary_and_videos.ipynb` | on C: (here) ; on C: (here) |
| 27 | `fix_video_and_figures.ipynb` | earlier version of the FINAL one | `D:\UAV Project Codes\Running Depth Algos on VisDrone\Step11\fix_video_and_figures.ipynb` | on C: (here) |
| 28 | `video_v5_range.ipynb` | FINAL | `D:\UAV Project Codes\Running Depth Algos on VisDrone\Step11\video_v5_range.ipynb` | on C: (here) ; on C: (here) |
| 29 | `v5_audit.ipynb` | earlier version of the FINAL one | `NOT FOUND on this PC` | on C: (here) ; on C: (here) |
| 30 | `v5b_audit.ipynb` | FINAL | `D:\UAV Project Codes\Running Depth Algos on VisDrone\Step10\v5b_audit.ipynb` | on C: (here) |
| 31 | `paper_outputs.ipynb` | earlier version of the FINAL one | `D:\UAV Project Codes\Running Depth Algos on VisDrone\Step11\paper_outputs.ipynb` | on C: (here) ; on C: (here) ; on C: (here) |
| 32 | `paper_outputs_update.ipynb` | FINAL | `D:\UAV Project Codes\Running Depth Algos on VisDrone\Step11\paper_outputs_update.ipynb` | on C: (here) ; on C: (here) |
| 33 | `full_report.ipynb` | FINAL | `D:\UAV Project Codes\full_report.ipynb` | on C: (here) ; on C: (here) |
| 34 | `supervisor_report.ipynb` | FINAL | `D:\UAV Project Codes\supervisor_report.ipynb` | on C: (here) |
| 35 | `build_handover_B.ipynb` | FINAL | `NOT FOUND on this PC` | - |
| 36 | `build_handover_B2_depth.ipynb` | FINAL | `D:\UAV Project Codes\build_handover_B2_depth.ipynb` | - |
| 37 | `fix_B3_video_files.ipynb` | FINAL | `D:\UAV Project Codes\fix_B3_video_files.ipynb` | NOT FOUND |
| 38 | `push_paper_guide.ipynb` | earlier version of the FINAL one | `NOT FOUND on this PC` | - |
| 39 | `push_all_updates.ipynb` | FINAL | `NOT FOUND on this PC` | - |
| 40 | `make_archive_zips.ipynb` | FINAL | `D:\UAV Project Codes\make_archive_zips.ipynb` | Google Drive (H:) |
| 41 | `uav_navigation_build_v1.ipynb` | FINAL | `D:\UAV Project Codes\uav_navigation_build_v1.ipynb` | on C: (here) |
| 42 | `test_pipeline1.ipynb` | helper (idea for the video display) | `C:\Users\User\Downloads\UAV Download\UAV Codes1\test_pipeline1.ipynb` | - |
| 43 | `aerial_depth_analysis3.ipynb` | unknown (ask Claude) | `D:\UAV Project Codes\Depth Comparison Areial Metric\aerial_depth_analysis3.ipynb` |  |
| 44 | `aerial_depth_smoke_test2.ipynb` | unknown (ask Claude) | `D:\UAV Project Codes\Depth Comparison Areial Metric\Smoke Test\aerial_depth_smoke_test2.ipynb` |  |
| 45 | `aerial_depth_smoke_test3.ipynb` | unknown (ask Claude) | `D:\UAV Project Codes\Depth Comparison Areial Metric\Smoke Test\aerial_depth_smoke_test3.ipynb` |  |
| 46 | `aerial_depth_smoke_test4.ipynb` | unknown (ask Claude) | `D:\UAV Project Codes\Depth Comparison Areial Metric\Smoke Test\aerial_depth_smoke_test4.ipynb` |  |
| 47 | `AV2.ipynb` | unknown (ask Claude) | `D:\Depth_Algo_Comparison\Make100VDataset\AV2.ipynb` |  |
| 48 | `bench67_depth_v1.ipynb` | unknown (ask Claude) | `D:\Capstone Code\Step 5\training_v2\bench67_depth_v1.ipynb` |  |
| 49 | `bench67_figures_v1.ipynb` | unknown (ask Claude) | `D:\Capstone Code\Step 5\training_v2\bench67_figures_v1.ipynb` |  |
| 50 | `bench67_fusion_v1.ipynb` | unknown (ask Claude) | `D:\Capstone Code\Step 5\training_v2\bench67_fusion_v1.ipynb` |  |
| 51 | `bench67_l8_v1.ipynb` | unknown (ask Claude) | `D:\Capstone Code\Step 5\training_v2\bench67_l8_v1.ipynb` |  |
| 52 | `bench67_l8_v2.ipynb` | unknown (ask Claude) | `D:\Capstone Code\Step 5\training_v2\bench67_l8_v2.ipynb` |  |
| 53 | `bench67_l8_v3.ipynb` | unknown (ask Claude) | `D:\Capstone Code\Step 5\training_v2\bench67_l8_v3.ipynb` |  |
| 54 | `bench67_labels_v1.ipynb` | unknown (ask Claude) | `D:\Capstone Code\Step 5\training_v2\bench67_labels_v1.ipynb` |  |
| 55 | `bench67_result_videos_v1.ipynb` | unknown (ask Claude) | `D:\Capstone Code\Step 5\training_v2\bench67_result_videos_v1.ipynb` |  |
| 56 | `bench67_result_videos_v2.ipynb` | unknown (ask Claude) | `D:\Capstone Code\Step 5\training_v2\bench67_result_videos_v2.ipynb` |  |
| 57 | `bench67_result_videos_v3.ipynb` | unknown (ask Claude) | `D:\Capstone Code\Step 5\training_v2\bench67_result_videos_v3.ipynb` |  |
| 58 | `bench67_score_v1.ipynb` | unknown (ask Claude) | `D:\Capstone Code\Step 5\training_v2\bench67_score_v1.ipynb` |  |
| 59 | `bench67_score_v2.ipynb` | unknown (ask Claude) | `D:\Capstone Code\Step 5\training_v2\bench67_score_v2.ipynb` |  |
| 60 | `check_anisha_seg_code_v1.ipynb` | unknown (ask Claude) | `D:\Capstone Code\Step 5\training_v2\check_anisha_seg_code_v1.ipynb` |  |
| 61 | `check_bench67_anisha_seg_v1.ipynb` | unknown (ask Claude) | `D:\Capstone Code\Step 5\training_v2\check_bench67_anisha_seg_v1.ipynb` |  |
| 62 | `check_bench67_mahdia_v1.ipynb` | unknown (ask Claude) | `D:\Capstone Code\Step 5\training_v2\check_bench67_mahdia_v1.ipynb` |  |
| 63 | `check_depth_revision_v1.ipynb` | unknown (ask Claude) | `D:\Capstone Code\Step 5\training_v2\check_depth_revision_v1.ipynb` |  |
| 64 | `check_mahdia_perception_v1.ipynb` | unknown (ask Claude) | `D:\Capstone Code\Step 5\training_v2\check_mahdia_perception_v1.ipynb` |  |
| 65 | `check_projection.ipynb` | unknown (ask Claude) | `D:\CapstoneExperimentsResults\00_dataset_creation\check_projection.ipynb ; D:\Depth_Algo_Comparison\Make100VDataset\check_projection.ipynb` |  |
| 66 | `dataset_review.ipynb` | unknown (ask Claude) | `D:\Depth_Algo_Comparison\Make100VDataset\dataset_review.ipynb` |  |
| 67 | `depth_benchmark_full.ipynb` | unknown (ask Claude) | `D:\CapstoneExperimentsResults\02_depth_benchmark_full\code\depth_benchmark_full.ipynb ; D:\Depth_Algo_Comparison\100VD Depth Algo Comparison\depth_benchmark_full.ipynb` |  |
| 68 | `depth_fig5_v2.ipynb` | unknown (ask Claude) | `D:\CapstoneExperimentsResults\03_depth_merge_MA_MoGe2\code\depth_fig5_v2.ipynb` |  |
| 69 | `depth_smoke_test.ipynb` | unknown (ask Claude) | `D:\CapstoneExperimentsResults\01_depth_smoke_test\code\depth_smoke_test.ipynb ; D:\Depth_Algo_Comparison\DepthAlgoCompare\SmokeTest\depth_smoke_test.ipynb` |  |
| 70 | `depth_smoke_test2.ipynb` | unknown (ask Claude) | `D:\CapstoneExperimentsResults\01_depth_smoke_test\code\depth_smoke_test2.ipynb ; D:\Depth_Algo_Comparison\DepthAlgoCompare\SmokeTest\depth_smoke_test2.ipynb` |  |
| 71 | `depth_smoke_test3.ipynb` | unknown (ask Claude) | `D:\CapstoneExperimentsResults\01_depth_smoke_test\code\depth_smoke_test3.ipynb ; D:\Depth_Algo_Comparison\DepthAlgoCompare\SmokeTest\depth_smoke_test3.ipynb` |  |
| 72 | `depth_smoke_test5.ipynb` | unknown (ask Claude) | `D:\CapstoneExperimentsResults\01_depth_smoke_test\code\depth_smoke_test5.ipynb ; D:\Depth_Algo_Comparison\DepthAlgoCompare\SmokeTest\depth_smoke_test5.ipynb` |  |
| 73 | `depth_smoke_test6.ipynb` | unknown (ask Claude) | `D:\Depth_Algo_Comparison\DepthAlgoCompare\SmokeTest\depth_smoke_test6.ipynb ; D:\CapstoneExperimentsResults\01_depth_smoke_test\code\depth_smoke_test6.ipynb` |  |
| 74 | `DepthModelComparison.ipynb` | unknown (ask Claude) | `D:\Capstone_Laptop\DepthModelComparison.ipynb` |  |
| 75 | `extra_figures_v2.ipynb` | unknown (ask Claude) | `D:\Capstone Code\Step 5\training_v2\extra_figures_v2.ipynb` |  |
| 76 | `final_model_inputs_figures_v2.ipynb` | unknown (ask Claude) | `D:\Capstone Code\Step 5\training_v2\final_model_inputs_figures_v2.ipynb` |  |
| 77 | `Fixed1.ipynb` | unknown (ask Claude) | `C:\Users\User\Downloads\UAV Download\UAV Codes1\Fixed1.ipynb` |  |
| 78 | `FYP_Benchmark_Check.ipynb` | unknown (ask Claude) | `D:\Capstone Code\checks\FYP_Benchmark_Check.ipynb` |  |
| 79 | `Kitti.ipynb` | unknown (ask Claude) | `D:\CapstoneExperimentsResults\00_dataset_creation\other_notebooks\Kitti.ipynb ; D:\Depth_Algo_Comparison\Make100VDataset\Kitti.ipynb` |  |
| 80 | `merge_benchmark.ipynb` | unknown (ask Claude) | `D:\CapstoneExperimentsResults\00_dataset_creation\merge_benchmark.ipynb ; D:\Depth_Algo_Comparison\Make100VDataset\merge_benchmark.ipynb` |  |
| 81 | `merge_MA_MoGe2.ipynb` | unknown (ask Claude) | `D:\CapstoneExperimentsResults\03_depth_merge_MA_MoGe2\code\merge_MA_MoGe2.ipynb ; D:\Depth_Algo_Comparison\100VD Depth Algo Comparison\merge_MA_MoGe2.ipynb` |  |
| 82 | `new_video_demo_v1.ipynb` | unknown (ask Claude) | `D:\Capstone Code\Step 5\training_v2\new_video_demo_v1.ipynb` |  |
| 83 | `notebook.ipynb` | unknown (ask Claude) | `D:\Capstone Code\notebook.ipynb ; D:\UAV Project Codes\notebook.ipynb ; D:\Depth_Algo_Comparison\notebook.ipynb ; D:\CapstoneExperimentsResults\00_dataset_creation\other_notebooks\notebook.ipynb` |  |
| 84 | `pack_for_colab.ipynb` | unknown (ask Claude) | `D:\CapstoneExperimentsResults\02_depth_benchmark_full\code\pack_for_colab.ipynb ; D:\Depth_Algo_Comparison\100VD Depth Algo Comparison\pack_for_colab.ipynb` |  |
| 85 | `pipeline_test.ipynb` | unknown (ask Claude) | `D:\Capstone Code\Pipeline Test\pipeline_test.ipynb` |  |
| 86 | `r_result_videos_kitti_v1.ipynb` | unknown (ask Claude) | `D:\Capstone Code\Step 5\training_v2\r_result_videos_kitti_v1.ipynb` |  |
| 87 | `result_videos_kitti_v1.ipynb` | unknown (ask Claude) | `D:\Capstone Code\Step 5\training_v2\result_videos_kitti_v1.ipynb` |  |
| 88 | `result_videos_kitti_v2.ipynb` | unknown (ask Claude) | `D:\Capstone Code\Step 5\training_v2\result_videos_kitti_v2.ipynb` |  |
| 89 | `result_videos_v1.ipynb` | unknown (ask Claude) | `D:\Capstone Code\Step 5\training_v2\result_videos_v1.ipynb` |  |
| 90 | `results_figures_v1.ipynb` | unknown (ask Claude) | `D:\Capstone Code\Step 5\training_v2\results_figures_v1.ipynb` |  |
| 91 | `results_figures_v2.ipynb` | unknown (ask Claude) | `D:\Capstone Code\Step 5\training_v2\results_figures_v2.ipynb` |  |
| 92 | `results_updates_tool_v1.ipynb` | unknown (ask Claude) | `D:\Capstone Code\records\00_project\results_updates_tool_v1.ipynb` |  |
| 93 | `rgb_tables_v2.ipynb` | unknown (ask Claude) | `D:\Capstone Code\Step 5\training_v2\rgb_tables_v2.ipynb` |  |
| 94 | `Space.ipynb` | unknown (ask Claude) | `D:\CapstoneExperimentsResults\00_dataset_creation\other_notebooks\Space.ipynb ; D:\Depth_Algo_Comparison\Space.ipynb` |  |
| 95 | `step03_shared_setup.ipynb` | unknown (ask Claude) | `D:\Capstone Code\Step 3\step03_shared_setup.ipynb` |  |
| 96 | `step03_split.ipynb` | unknown (ask Claude) | `D:\Capstone Code\Step 3\step03_split.ipynb` |  |
| 97 | `step04_depth_metric_anything.ipynb` | unknown (ask Claude) | `D:\Capstone Code\Step 4\step04_depth_metric_anything.ipynb` |  |
| 98 | `step04_smoke_check.ipynb` | unknown (ask Claude) | `D:\Capstone Code\Step 4\step04_smoke_check.ipynb` |  |
| 99 | `step05_12_dataset_figures_v2.ipynb` | unknown (ask Claude) | `D:\Capstone Code\Step 5\step05_12_dataset_figures_v2.ipynb` |  |
| 100 | `step05_12_dataset_grids_v1.ipynb` | unknown (ask Claude) | `D:\Capstone Code\Step 5\step05_12_dataset_grids_v1.ipynb` |  |
| 101 | `step05_1_seg_check_v1.ipynb` | unknown (ask Claude) | `D:\Capstone Code\Step 5\step05_1_seg_check_v1.ipynb` |  |
| 102 | `step05_3b_depth_gate_v1.ipynb` | unknown (ask Claude) | `D:\Capstone Code\Step 5\step05_3b_depth_gate_v1.ipynb` |  |
| 103 | `step05_3b_depth_gate_v2.ipynb` | unknown (ask Claude) | `D:\Capstone Code\Step 5\step05_3b_depth_gate_v2.ipynb` |  |
| 104 | `step05_5_distance_limit_v1.ipynb` | unknown (ask Claude) | `D:\Capstone Code\Step 5\step05_5_distance_limit_v1.ipynb` |  |
| 105 | `step05_7a_objects_gt_v1.ipynb` | unknown (ask Claude) | `D:\Capstone Code\Step 5\step05_7a_objects_gt_v1.ipynb` |  |
| 106 | `step05_7d_val_videos_v1.ipynb` | unknown (ask Claude) | `D:\Capstone Code\Step 5\training_v1\step05_7d_val_videos_v1.ipynb` |  |
| 107 | `step05_labels_v2.ipynb` | unknown (ask Claude) | `D:\Capstone Code\Step 5\Labels\step05_labels_v2.ipynb` |  |
| 108 | `step05_labels_v3.ipynb` | unknown (ask Claude) | `D:\Capstone Code\Step 5\Labels\step05_labels_v3.ipynb` |  |
| 109 | `step05_labels_v4.ipynb` | unknown (ask Claude) | `D:\Capstone Code\Step 5\Labels\step05_labels_v4.ipynb` |  |
| 110 | `step05_labels_v5.ipynb` | unknown (ask Claude) | `D:\Capstone Code\Step 5\Labels\step05_labels_v5.ipynb` |  |
| 111 | `step05_labels_v6.ipynb` | unknown (ask Claude) | `D:\Capstone Code\Step 5\Labels\step05_labels_v6.ipynb` |  |
| 112 | `step05_labels_v6_1.ipynb` | unknown (ask Claude) | `D:\Capstone Code\Step 5\Labels\step05_labels_v6_1.ipynb` |  |
| 113 | `step05_labels_v6_2.ipynb` | unknown (ask Claude) | `D:\Capstone Code\Step 5\Labels\step05_labels_v6_2.ipynb` |  |
| 114 | `step05b_label_variants.ipynb` | unknown (ask Claude) | `D:\Capstone Code\Step 5\Labels\step05b_label_variants.ipynb` |  |
| 115 | `step07_fusion_v1.ipynb` | unknown (ask Claude) | `D:\Capstone Code\Step 7\step07_fusion_v1.ipynb` |  |
| 116 | `step07_fusion_v2.ipynb` | unknown (ask Claude) | `D:\Capstone Code\Step 7\step07_fusion_v2.ipynb` |  |
| 117 | `step07_fusion_v3.ipynb` | unknown (ask Claude) | `D:\Capstone Code\Step 7\step07_fusion_v3.ipynb` |  |
| 118 | `step07_fusion_v4.ipynb` | unknown (ask Claude) | `D:\Capstone Code\Step 7\step07_fusion_v4.ipynb` |  |
| 119 | `step07_fusion_v5.ipynb` | unknown (ask Claude) | `D:\Capstone Code\Step 7\step07_fusion_v5.ipynb` |  |
| 120 | `step08_2_ground_audit_v1.ipynb` | unknown (ask Claude) | `D:\Capstone Code\Step 8\step08_2_ground_audit_v1.ipynb` |  |
| 121 | `step08_3b_graph_figures_v2.ipynb` | unknown (ask Claude) | `D:\Capstone Code\Step 8\Graph\step08_3b_graph_figures_v2.ipynb` |  |
| 122 | `step08_3b_graph_stats_v1.ipynb` | unknown (ask Claude) | `D:\Capstone Code\Step 8\Graph\step08_3b_graph_stats_v1.ipynb` |  |
| 123 | `step08_3c_dup_audit_v1.ipynb` | unknown (ask Claude) | `D:\Capstone Code\Step 8\step08_3c_dup_audit_v1.ipynb` |  |
| 124 | `step08_3d_graph_pilot_v1.ipynb` | unknown (ask Claude) | `D:\Capstone Code\Step 5\training_v2\step08_3d_graph_pilot_v1.ipynb` |  |
| 125 | `step08_4_pack_step9_v1.ipynb` | unknown (ask Claude) | `D:\Capstone Code\Step 8\step08_4_pack_step9_v1.ipynb` |  |
| 126 | `step08_4b_pack_step10_v1.ipynb` | unknown (ask Claude) | `D:\Capstone Code\Step 8\step08_4b_pack_step10_v1.ipynb` |  |
| 127 | `step08_5_l8_reaction_v1.ipynb` | unknown (ask Claude) | `D:\Capstone Code\Step 8\step08_5_l8_reaction_v1.ipynb` |  |
| 128 | `step08_5b_l8_picture_check_v1.ipynb` | unknown (ask Claude) | `D:\Capstone Code\Step 8\step08_5b_l8_picture_check_v1.ipynb` |  |
| 129 | `step08_5b_l8_picture_check_v2.ipynb` | unknown (ask Claude) | `D:\Capstone Code\Step 8\step08_5b_l8_picture_check_v2.ipynb` |  |
| 130 | `step08_feature_quality_v1.ipynb` | unknown (ask Claude) | `D:\Capstone Code\Step 8\step08_feature_quality_v1.ipynb` |  |
| 131 | `step08_features_v1.ipynb` | unknown (ask Claude) | `D:\Capstone Code\Step 8\step08_features_v1.ipynb` |  |
| 132 | `step08_features_v2.ipynb` | unknown (ask Claude) | `D:\Capstone Code\Step 8\step08_features_v2.ipynb` |  |
| 133 | `step08_features_v3.ipynb` | unknown (ask Claude) | `D:\Capstone Code\Step 8\step08_features_v3.ipynb` |  |
| 134 | `step08_features_v4.ipynb` | unknown (ask Claude) | `D:\Capstone Code\Step 8\step08_features_v4.ipynb` |  |
| 135 | `step08_features_v5.ipynb` | unknown (ask Claude) | `D:\Capstone Code\Step 8\step08_features_v5.ipynb` |  |
| 136 | `step08_features_v6.ipynb` | unknown (ask Claude) | `D:\Capstone Code\Step 8\step08_features_v6.ipynb` |  |
| 137 | `step09_check_v1.ipynb` | unknown (ask Claude) | `D:\Capstone Code\Step 9\step09_check_v1.ipynb` |  |
| 138 | `step10_11_1_graph_help_figures_v2.ipynb` | unknown (ask Claude) | `D:\Capstone Code\Step 5\training_v2\step10_11_1_graph_help_figures_v2.ipynb` |  |
| 139 | `step10_check_v1.ipynb` | unknown (ask Claude) | `D:\Capstone Code\Step 10\step10_check_v1.ipynb` |  |
| 140 | `step11_1_graph_why_v1.ipynb` | unknown (ask Claude) | `D:\Capstone Code\Step 5\training_v2\step11_1_graph_why_v1.ipynb` |  |
| 141 | `step11_1a_tables_v1.ipynb` | unknown (ask Claude) | `D:\Capstone Code\Step 5\training_v2\step11_1a_tables_v1.ipynb` |  |
| 142 | `step11_1c_graph_types_v1.ipynb` | unknown (ask Claude) | `D:\Capstone Code\Step 5\training_v2\step11_1c_graph_types_v1.ipynb` |  |
| 143 | `step11_2a_groups_v1.ipynb` | unknown (ask Claude) | `D:\Capstone Code\Step 5\training_v2\step11_2a_groups_v1.ipynb` |  |
| 144 | `step11_2b_v1.ipynb` | unknown (ask Claude) | `D:\Capstone Code\Step 5\training_v2\step11_2b_v1.ipynb` |  |
| 145 | `step11_5_v1.ipynb` | unknown (ask Claude) | `D:\Capstone Code\Step 5\training_v2\step11_5_v1.ipynb` |  |
| 146 | `step11_7_v1.ipynb` | unknown (ask Claude) | `D:\Capstone Code\Step 5\training_v2\step11_7_v1.ipynb` |  |
| 147 | `step11_what_matters_figures_v2.ipynb` | unknown (ask Claude) | `D:\Capstone Code\Step 5\training_v2\step11_what_matters_figures_v2.ipynb` |  |
| 148 | `step12_1a_l8_test_v1.ipynb` | unknown (ask Claude) | `D:\Capstone Code\Step 8\step12_1a_l8_test_v1.ipynb` |  |
| 149 | `step12_1b_l8_test_picture_v1.ipynb` | unknown (ask Claude) | `D:\Capstone Code\Step 8\step12_1b_l8_test_picture_v1.ipynb` |  |
| 150 | `step12_final_v1.ipynb` | unknown (ask Claude) | `D:\Capstone Code\Step 5\training_v2\step12_final_v1.ipynb` |  |
| 151 | `step12_main_result_figures_v2.ipynb` | unknown (ask Claude) | `D:\Capstone Code\Step 5\training_v2\step12_main_result_figures_v2.ipynb` |  |
| 152 | `step13_1_errors_v1.ipynb` | unknown (ask Claude) | `D:\Capstone Code\Step 5\training_v2\step13_1_errors_v1.ipynb` |  |
| 153 | `step13_1b_fa_recount_v1.ipynb` | unknown (ask Claude) | `D:\Capstone Code\Step 5\training_v2\step13_1b_fa_recount_v1.ipynb` |  |
| 154 | `step13_2_intersections_v1.ipynb` | unknown (ask Claude) | `D:\Capstone Code\Step 5\training_v2\step13_2_intersections_v1.ipynb` |  |
| 155 | `step13_3a_kitti_v1.ipynb` | unknown (ask Claude) | `D:\Capstone Code\Step 5\training_v2\step13_3a_kitti_v1.ipynb` |  |
| 156 | `step13_3b_horizon_figures_v2.ipynb` | unknown (ask Claude) | `D:\Capstone Code\Step 5\training_v2\step13_3b_horizon_figures_v2.ipynb` |  |
| 157 | `step13_3b_horizons_v1.ipynb` | unknown (ask Claude) | `D:\Capstone Code\Step 5\training_v2\step13_3b_horizons_v1.ipynb` |  |
| 158 | `step_cv_v2.ipynb` | unknown (ask Claude) | `D:\Capstone Code\Step 5\training_v2\step_cv_v2.ipynb` |  |
| 159 | `step_cv_v2_1.ipynb` | unknown (ask Claude) | `D:\Capstone Code\Step 5\training_v2\step_cv_v2_1.ipynb` |  |
| 160 | `step_cv_v2_2.ipynb` | unknown (ask Claude) | `D:\Capstone Code\Step 5\training_v2\step_cv_v2_2.ipynb` |  |
| 161 | `step_cv_v2_3.ipynb` | unknown (ask Claude) | `D:\Capstone Code\Step 5\training_v2\step_cv_v2_3.ipynb` |  |
| 162 | `step_cv_v2_4.ipynb` | unknown (ask Claude) | `D:\Capstone Code\Step 5\training_v2\step_cv_v2_4.ipynb` |  |
| 163 | `step_cv_v2_6.ipynb` | unknown (ask Claude) | `D:\Capstone Code\Step 5\training_v2\step_cv_v2_6.ipynb` |  |
| 164 | `step_R3_focal_est_v1.ipynb` | unknown (ask Claude) | `D:\Capstone Code\Step 5\training_v2\step_R3_focal_est_v1.ipynb` |  |
| 165 | `step_R4a_flow_install_check_v1.ipynb` | unknown (ask Claude) | `D:\Capstone Code\Step 5\training_v2\step_R4a_flow_install_check_v1.ipynb` |  |
| 166 | `step_R4a_flow_install_check_v2.ipynb` | unknown (ask Claude) | `D:\Capstone Code\Step 5\training_v2\step_R4a_flow_install_check_v2.ipynb` |  |
| 167 | `step_R4a_flow_install_check_v3.ipynb` | unknown (ask Claude) | `D:\Capstone Code\Step 5\training_v2\step_R4a_flow_install_check_v3.ipynb` |  |
| 168 | `step_R4b0_dfvo_defaults_v1.ipynb` | unknown (ask Claude) | `D:\Capstone Code\Step 5\training_v2\step_R4b0_dfvo_defaults_v1.ipynb` |  |
| 169 | `step_R4b_ego_motion_compare_v1.ipynb` | unknown (ask Claude) | `D:\Capstone Code\Step 5\training_v2\step_R4b_ego_motion_compare_v1.ipynb` |  |
| 170 | `step_R4b_ego_motion_compare_v2.ipynb` | unknown (ask Claude) | `D:\Capstone Code\Step 5\training_v2\step_R4b_ego_motion_compare_v2.ipynb` |  |
| 171 | `step_R4b_ego_motion_compare_v3.ipynb` | unknown (ask Claude) | `D:\Capstone Code\Step 5\training_v2\step_R4b_ego_motion_compare_v3.ipynb` |  |
| 172 | `step_R4b_ego_motion_compare_v3d.ipynb` | unknown (ask Claude) | `D:\Capstone Code\Step 5\training_v2\step_R4b_ego_motion_compare_v3d.ipynb` |  |
| 173 | `step_R4c1_nohood_dfvo_v1.ipynb` | unknown (ask Claude) | `D:\Capstone Code\Step 5\training_v2\step_R4c1_nohood_dfvo_v1.ipynb` |  |
| 174 | `step_R4c2_hood_per_video_v1.ipynb` | unknown (ask Claude) | `D:\Capstone Code\Step 5\training_v2\step_R4c2_hood_per_video_v1.ipynb` |  |
| 175 | `step_R4c3_hood_dfvo_pass_test_v1.ipynb` | unknown (ask Claude) | `D:\Capstone Code\Step 5\training_v2\step_R4c3_hood_dfvo_pass_test_v1.ipynb` |  |
| 176 | `step_R4d_bench67_v1.ipynb` | unknown (ask Claude) | `D:\Capstone Code\Step 5\training_v2\step_R4d_bench67_v1.ipynb` |  |
| 177 | `step_R4e_pastfocal_dfvo_v1.ipynb` | unknown (ask Claude) | `D:\Capstone Code\Step 5\training_v2\step_R4e_pastfocal_dfvo_v1.ipynb` |  |
| 178 | `step_R5_estimates_check_v1.ipynb` | unknown (ask Claude) | `D:\Capstone Code\Step 5\training_v2\step_R5_estimates_check_v1.ipynb` |  |
| 179 | `step_R6_rgb_features_v1.ipynb` | unknown (ask Claude) | `D:\Capstone Code\Step 5\training_v2\step_R6_rgb_features_v1.ipynb` |  |
| 180 | `step_R7_rgb_cv_v1.ipynb` | unknown (ask Claude) | `D:\Capstone Code\Step 5\training_v2\step_R7_rgb_cv_v1.ipynb` |  |
| 181 | `step_R7b_rgb_onoff_v1.ipynb` | unknown (ask Claude) | `D:\Capstone Code\Step 5\training_v2\step_R7b_rgb_onoff_v1.ipynb` |  |
| 182 | `step_R7c_rgb_horizons_v1.ipynb` | unknown (ask Claude) | `D:\Capstone Code\Step 5\training_v2\step_R7c_rgb_horizons_v1.ipynb` |  |
| 183 | `step_R7d_rgb_kitti_train_v1.ipynb` | unknown (ask Claude) | `D:\Capstone Code\Step 5\training_v2\step_R7d_rgb_kitti_train_v1.ipynb` |  |
| 184 | `step_R8_R9a_rgb_final_test_v1.ipynb` | unknown (ask Claude) | `D:\Capstone Code\Step 5\training_v2\step_R8_R9a_rgb_final_test_v1.ipynb` |  |
| 185 | `step_R9b_bench67_rgb_v1.ipynb` | unknown (ask Claude) | `D:\Capstone Code\Step 5\training_v2\step_R9b_bench67_rgb_v1.ipynb` |  |
| 186 | `step_R9c_kitti_rgb_v1.ipynb` | unknown (ask Claude) | `D:\Capstone Code\Step 5\training_v2\step_R9c_kitti_rgb_v1.ipynb` |  |
| 187 | `step_R9d_kitti_why_v1.ipynb` | unknown (ask Claude) | `D:\Capstone Code\Step 5\training_v2\step_R9d_kitti_why_v1.ipynb` |  |
| 188 | `step_R9e_rgb_error_analysis_v1.ipynb` | unknown (ask Claude) | `D:\Capstone Code\Step 5\training_v2\step_R9e_rgb_error_analysis_v1.ipynb` |  |
| 189 | `step_R9f_stopped_check_v1.ipynb` | unknown (ask Claude) | `D:\Capstone Code\Step 5\training_v2\step_R9f_stopped_check_v1.ipynb` |  |
| 190 | `step_train_v1.ipynb` | unknown (ask Claude) | `D:\Capstone Code\Step 5\training_v1\step_train_v1.ipynb` |  |
| 191 | `task_R_figures_v1.ipynb` | unknown (ask Claude) | `D:\Capstone Code\Step 5\training_v2\task_R_figures_v1.ipynb` |  |
| 192 | `task_R_figures_v2.ipynb` | unknown (ask Claude) | `D:\Capstone Code\Step 5\training_v2\task_R_figures_v2.ipynb` |  |
| 193 | `task_R_figures_v3.ipynb` | unknown (ask Claude) | `D:\Capstone Code\Step 5\training_v2\task_R_figures_v3.ipynb` |  |
| 194 | `task_R_result_videos_v1.ipynb` | unknown (ask Claude) | `D:\Capstone Code\Step 5\training_v2\task_R_result_videos_v1.ipynb` |  |
| 195 | `task_R_rgb_only_videos_v1.ipynb` | unknown (ask Claude) | `D:\Capstone Code\Step 5\training_v2\task_R_rgb_only_videos_v1.ipynb` |  |
| 196 | `taskB_bench67_figures_v2.ipynb` | unknown (ask Claude) | `D:\Capstone Code\Step 5\training_v2\taskB_bench67_figures_v2.ipynb` |  |
| 197 | `taskR_rgb_crossval_figures_v2.ipynb` | unknown (ask Claude) | `D:\Capstone Code\Step 5\training_v2\taskR_rgb_crossval_figures_v2.ipynb` |  |
| 198 | `taskR_rgb_final_test_figures_v2.ipynb` | unknown (ask Claude) | `D:\Capstone Code\Step 5\training_v2\taskR_rgb_final_test_figures_v2.ipynb` |  |
| 199 | `taskR_rgb_motion_figures_v2.ipynb` | unknown (ask Claude) | `D:\Capstone Code\Step 5\training_v2\taskR_rgb_motion_figures_v2.ipynb` |  |
| 200 | `Test.ipynb` | unknown (ask Claude) | `D:\Capstone Code\Test.ipynb ; D:\CapstoneExperimentsResults\00_dataset_creation\other_notebooks\Test.ipynb ; D:\Depth_Algo_Comparison\Make100VDataset\Test.ipynb` |  |
| 201 | `Test2.ipynb` | unknown (ask Claude) | `D:\CapstoneExperimentsResults\00_dataset_creation\other_notebooks\Test2.ipynb ; D:\Depth_Algo_Comparison\Make100VDataset\Test2.ipynb` |  |
| 202 | `test_datasets.ipynb` | unknown (ask Claude) | `D:\CapstoneExperimentsResults\00_dataset_creation\test_datasets.ipynb ; D:\Depth_Algo_Comparison\Help\test_datasets.ipynb` |  |
| 203 | `verify_dataset.ipynb` | unknown (ask Claude) | `D:\CapstoneExperimentsResults\00_dataset_creation\verify_dataset.ipynb ; D:\Depth_Algo_Comparison\Help\verify_dataset.ipynb` |  |
| 204 | `verify_numbers.ipynb` | unknown (ask Claude) | `D:\Depth_Algo_Comparison\Make100VDataset\verify_numbers.ipynb ; D:\CapstoneExperimentsResults\00_dataset_creation\verify_numbers.ipynb` |  |
| 205 | `Waymo.ipynb` | unknown (ask Claude) | `D:\Depth_Algo_Comparison\Make100VDataset\Waymo.ipynb` |  |
