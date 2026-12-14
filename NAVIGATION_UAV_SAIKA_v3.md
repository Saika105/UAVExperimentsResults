# NAVIGATION: UAV project (Saika's personal version) v3, 14 Dec 2026

**Project:** traffic videos filmed from drones (UAVs). We detect and track road users, then flag pairs that are about to collide
(collision risk), and we test whether **monocular depth** (distance estimated from one photo) helps. Side project given by the
supervisor; separate from the FYP. **Team:** Saika Mehnaz Khan (depth, depth in tracking, collision risk, paper outputs) and Mahdia
Hossain (detector, trackers, UAVDT, altitude split, speed, Python package). Bindu writes the paper's introduction and related work.

**Two files belong together:**
- this file: the story, in the order the work was done, with the problems met and how they were fixed, and where everything is;
- `NAVIGATION_MAP_UAV_SAIKA_v3.csv`: one row per notebook, in the same order, with its **full path on Saika's PC**, its copy on
  GitHub, status (FINAL / earlier version / helper), what it made, the MD to read, the results folder and who did it.

**Every path in this file was checked on Saika's PC on 12 Dec 2026** (location scan `UAV_LOCATIONS_v1.txt`).

**Main places (full paths):**

| What | Full path |
|---|---|
| Everything of the project (data, code, results, reports) | `C:\Users\User\Downloads\UAV Download` |
| All results of tracking and collision risk | `C:\Users\User\Downloads\UAV Download\UAV_Tracking\results` |
| VisDrone depth results (steps 5–6) | `C:\Users\User\Downloads\UAV Download\VisDrone_Depth` |
| AerialMetric depth benchmark (code + results) | `C:\Users\User\Downloads\UAV Download\AerialMetric_Bench` |
| All the notebooks | `D:\UAV Project Codes` |
| GitHub copy (Saika105/UAVExperimentsResults) | `D:\UAVExperimentsResults` |
| GitHub, AerialMetric stage | `D:\UAVExperimentsResults\01_aerialmetric_depth_benchmark` |
| GitHub, VisDrone stage | `D:\UAVExperimentsResults\02_visdrone_depth_tracking_risk` |
| Big data archive (Google Drive, 7 zips inside) | `H:\My Drive\UAV Results\UAV_Archive_zips.zip` |

---

## A. Instructions for an AI assistant reading this file

You are helping Saika (or a teammate) find things in this project. Use these facts (checked on 12 Dec 2026).

1. **Paths.** Everything is in `C:\Users\User\Downloads\UAV Download` (above). The GitHub clone is `D:\UAVExperimentsResults` (private repo
   `Saika105/UAVExperimentsResults`). Python environments stay on D: `D:\envs\track` (tracking, risk, figures) and `D:\envs\da3`
   (DA3 Mono only); MoGe-2-Aerial and UniK3D use the main Python 3.12. Saika wants **nothing new written to D:** except the GitHub clone.
2. **Paths inside old files.** Files written before 10 Nov say `D:\UAV_Tracking`, `D:\VisDrone_Depth`, `D:\AerialMetric_Bench`.
   These folders moved to `C:\Users\User\Downloads\UAV Download`; read `D:\X` as `C:\Users\User\Downloads\UAV Download\X`. **Exception: the notebooks did not move** — they are still in
   `D:\UAV Project Codes`. The configs and scripts were rewritten to the new
   paths on 10 Nov (a `.bak` copy of each changed file was kept).
3. **Notebooks** only write the code files and start the stages; the real code is `.py` + `.yaml` files:
   - AerialMetric: code in `C:\Users\User\Downloads\UAV Download\AerialMetric_Bench` (`run.py`, `configs\`, `eval\`, `analysis\`, …);
   - VisDrone depth stage: `C:\Users\User\Downloads\UAV Download\AerialMetric_Bench\visdrone\` + `C:\Users\User\Downloads\UAV Download\AerialMetric_Bench\vd.py`;
   - tracking and risk: `C:\Users\User\Downloads\UAV Download\UAV_Tracking\scripts\` (17–30), `configs\`, `viz\`.
   Notebooks: `D:\UAV Project Codes` = `D:\UAV Project Codes`, sorted like this (checked 12 Dec):
   - `D:\UAV Project Codes\Checks\` — handover A and VisDrone checks;
   - `D:\UAV Project Codes\Depth Comparison Areial Metric\` — AerialMetric full benchmark + analysis; its `Smoke Test\` subfolder — smoke test + scale check;
   - `D:\UAV Project Codes\Running Depth Algos on VisDrone\Step5\`, `Step6\`, `Step7\`, `Step8\`, `Step9\`, `Step10\`, `Step11\` — steps 5–11;
   - `D:\UAV Project Codes\` itself — reports, handovers, archive, navigation.
   Every notebook's full path is in `NAVIGATION_MAP_UAV_SAIKA_v3.csv` (column `local_path`). Copies on GitHub:
   `D:\UAVExperimentsResults\01_aerialmetric_depth_benchmark\notebooks\` and `D:\UAVExperimentsResults\02_visdrone_depth_tracking_risk\notebooks\` (not every notebook has a copy there; see the `github_path` column).
4. **Where the MD files are (checked 12 Dec):**

   | MD file | On Saika's PC | On GitHub |
   |---|---|---|
   | `VISDRONE_DEPTH_DECISIONS.md` | `C:\Users\User\Downloads\UAV Download\UAV_Tracking\docs\` | `D:\UAVExperimentsResults` root and `D:\UAVExperimentsResults\02_visdrone_depth_tracking_risk\docs\` |
   | `AERIALMETRIC_DEPTH_DECISIONS.md`, `AERIALMETRIC_DEPTH_BENCHMARK_REPORT.md` | `C:\Users\User\Downloads\UAV Download\` (top level) | `D:\UAVExperimentsResults\01_aerialmetric_depth_benchmark\` |
   | `HANDOVER_DEPTH_TRACKING.md`, `VISDRONE_ALTITUDE_SPLIT_GUIDE.md` | `C:\Users\User\Downloads\UAV Download\` (top level) | `D:\UAVExperimentsResults\01_aerialmetric_depth_benchmark\docs\` |
   | `HANDOVER_B_SAIKA_TO_MAHDIA.md` | `C:\Users\User\Downloads\UAV Download\UAV_Tracking\docs\` | `D:\UAVExperimentsResults\02_visdrone_depth_tracking_risk\docs\` |
   | `MAHDIA_FULL_PROJECT_RECORD.md` | `C:\Users\User\Downloads\UAV Download\UAV_Tracking\docs\` (+ a copy in Downloads) | – (her own record) |
   | `UAV_Project_Progress_for_Depth_Team.md`, `EXPERIMENT_MATRIX.md` (Mahdia's notes) | `C:\Users\User\Downloads\UAV Download\` (top level); also in `C:\Users\User\Downloads\UAV Download\UAV_Handover\…\A10_notes\` | – |
   | `handover_A_check_report.md` | `C:\Users\User\Downloads\UAV Download\UAV_Handover\` | – |
   | `FULL_REPORT.md`, `LEDGER.md` | `C:\Users\User\Downloads\UAV Download\UAV_Tracking\results\` | `D:\UAVExperimentsResults\02_visdrone_depth_tracking_risk\results\` |
   | `UPDATE_REPORT.md` (supervisor report) | `C:\Users\User\Downloads\UAV Download\UAV_Tracking\results\supervisor_report\` | `D:\UAVExperimentsResults\02_visdrone_depth_tracking_risk\results\supervisor_report\` |
   | every step's `report.md` / `OUTPUTS.md` | in its results folder (`C:\Users\User\Downloads\UAV Download\UAV_Tracking\results`, `C:\Users\User\Downloads\UAV Download\VisDrone_Depth`) | same folders in `D:\UAVExperimentsResults\02_visdrone_depth_tracking_risk\results\`, `D:\UAVExperimentsResults\02_visdrone_depth_tracking_risk\results_depth\` |
   | `PAPER_WRITING_GUIDE.md` | `C:\Users\User\Downloads\UAV Download\UAV_Tracking\docs\` (put there on 12 Dec) | `D:\UAVExperimentsResults` root (pushed 12 Dec) |
   | `RuleBook.md` (supervisor's writing rules) | `C:\Users\User\Downloads\` | – |
   | `SAIKA_PAPER_WRITING_TRACKER.md`, `HANDOVER_B3_CONTENTS.md`, `MAHDIA_LABELLING_INSTRUCTIONS.md` | **not on the PC** (only in the claude.ai chat downloads) | – |

5. **Where results are written in words:** `VISDRONE_DEPTH_DECISIONS.md` (one file, all steps 5–11 + v5 audit, every decision /
   problem / fix, version history v1–v70) and `AERIALMETRIC_DEPTH_DECISIONS.md` (the depth benchmark, code versions v1–v23).
   Reports: `AERIALMETRIC_DEPTH_BENCHMARK_REPORT.md`, `C:\Users\User\Downloads\UAV Download\UAV_Tracking\results\FULL_REPORT.md`, `C:\Users\User\Downloads\UAV Download\UAV_Tracking\results\supervisor_report\UPDATE_REPORT.md`.
6. **Numbers:** take them from the result files (`C:\Users\User\Downloads\UAV Download\UAV_Tracking\results\tables\*.tex|csv`, `C:\Users\User\Downloads\UAV Download\UAV_Tracking\results\LEDGER.md`, the step `report.md` files, `C:\Users\User\Downloads\UAV Download\AerialMetric_Bench\results\tables`),
   never from the MD logs (those were typed by hand). Section C.2 lists the headline numbers with their source.
7. **The final pipeline:** YOLO26s (D04) → ByteTrack + GMC (v2G14, no depth) → MoGe-2-Aerial depth → collision rule v5
   (red frame: time to closest approach t* ≤ 1.5 s and gap ≤ 0.5 mean object size; pedestrian–pedestrian pairs excluded) →
   ignore objects beyond 60 m → v5 video (red = conflict, orange = close interaction, grey = beyond 60 m).
8. **Rules Saika keeps:** follow the supervisor's Training Guide (YAML settings, `.env` paths, resumable notebooks, smoke tests,
   version in every file name, paper figures in Times New Roman, PDF + 300 dpi PNG, a CSV per figure); tune on val only and run
   test-dev once; never pick a number by judgement (measure it or cite peer-reviewed research); blind audits; never change a teammate's
   locked files; give Saika complete cells and explain each one; ask for full file paths of outputs; paper text follows the
   supervisor's RuleBook (third person, past tense, no code or file names, RQ1–RQn, a step-by-step story).
9. **Hardware:** Saika's PC, Windows, NVIDIA RTX 5060 (8 GB). Mahdia: laptop with RTX 3050 6 GB + Colab.

---

## B. Where the data and other files are

| What | Where on Saika's PC | Archived copy |
|---|---|---|
| VisDrone2019-MOT frames + annotations | was `C:\Users\User\Downloads\UAV Download\VisDrone Dataset` (deleted 4 Dec) | the Google Drive archive (`H:\My Drive\UAV Results\UAV_Archive_zips.zip`) → `06_datasets.zip`; also downloadable from the VisDrone site; a friend has them on Drive |
| VisDrone depth maps (3 models, val + test-dev + train, 33,682 frames each) | was `C:\Users\User\Downloads\UAV Download\VisDrone_Depth\depth\da3_mono`, `moge2_aerial`, `unik3d` (deleted 4 Dec) | the Google Drive archive (`H:\My Drive\UAV Results\UAV_Archive_zips.zip`) → `01_…`, `02_…`, `03_depth_maps_*.zip` |
| VisDrone depth checks (step 5) and step 6 results | `C:\Users\User\Downloads\UAV Download\VisDrone_Depth\qc`, `C:\Users\User\Downloads\UAV Download\VisDrone_Depth\step6`, `C:\Users\User\Downloads\UAV Download\VisDrone_Depth\records`, `C:\Users\User\Downloads\UAV Download\VisDrone_Depth\logs` | — (kept) |
| AerialMetric photos + ground truth | was `C:\Users\User\Downloads\UAV Download\AerialMetric_Data`, `C:\Users\User\Downloads\UAV Download\AerialMetric_Dataset` (deleted 4 Dec) | the Google Drive archive (`H:\My Drive\UAV Results\UAV_Archive_zips.zip`) → `06_datasets.zip` |
| AerialMetric results (per model, per image) | `C:\Users\User\Downloads\UAV Download\AerialMetric_Bench\results\full`, `C:\Users\User\Downloads\UAV Download\AerialMetric_Bench\results\analysis` (**restored 5 Dec** from the Google Drive archive (`H:\My Drive\UAV Results\UAV_Archive_zips.zip`)) | the Google Drive archive (`H:\My Drive\UAV Results\UAV_Archive_zips.zip`) → `04_aerialmetric_results.zip` |
| AerialMetric files needed for the paper (tables, figures, report) | `C:\Users\User\Downloads\UAV Download\AerialMetric_paper_files` (4,670 files) | `D:\UAVExperimentsResults\01_aerialmetric_depth_benchmark\results\` |
| Tracking runs (all tracker outputs of steps 7, 8a, 9) | was `C:\Users\User\Downloads\UAV Download\UAV_Tracking\runs` (deleted 4 Dec) | the Google Drive archive (`H:\My Drive\UAV Results\UAV_Archive_zips.zip`) → `05_tracking_runs_handovers.zip` |
| Audit GIF clips, Mahdia's audit zips, risk caches | were in `C:\Users\User\Downloads\UAV Download\UAV_Tracking\results\step10*\…\gifs`, `…\cache` (deleted 4 Dec) | the Google Drive archive (`H:\My Drive\UAV Results\UAV_Archive_zips.zip`) → `07_audit_clips_caches.zip` |
| Handover zips B, B2, B3 | were in `C:\Users\User\Downloads\UAV Download\UAV_Tracking` (deleted 4 Dec) | the Google Drive archive (`H:\My Drive\UAV Results\UAV_Archive_zips.zip`) → `05_tracking_runs_handovers.zip` |
| Handover B3 fix zip (17 Nov) | **not on the PC any more** (sent to Mahdia); the fixed files themselves are in `C:\Users\User\Downloads\UAV Download\UAV_Tracking\scripts\25_risk_video.py` and `configs\final.yaml` | — |
| AerialMetric smoke-test leftovers | `C:\Users\User\Downloads\UAV Download\New folder\AerialMetric_Bench\scratch\smoke` (120 files) and `C:\Users\User\Downloads\UAV Download\New folder\AerialMetric_Bench\results\meta_backup` | the full `scratch` is in the Google Drive archive (`H:\My Drive\UAV Results\UAV_Archive_zips.zip`) → `04_aerialmetric_results.zip` |
| Research papers read for the project (PDFs, by topic A–E) | `C:\Users\User\Downloads\UAV Download\UAV Project\Papers\Papers\` (A aerial depth, B aerial tracking, C depth-aware association, D trajectory prediction, E metrics) | — |
| Paper drafts | `C:\Users\User\Downloads\UAV Download\paper\` (5 files) | — |
| Saika's early pipeline test (idea for the v4 video display) | `C:\Users\User\Downloads\UAV Download\UAV Codes1\test_pipeline1.ipynb`, `Fixed1.ipynb` | — |
| Train / val / test-dev lists | `C:\Users\User\Downloads\UAV Download\UAV_Tracking\data\splits\` | `D:\UAVExperimentsResults\02_visdrone_depth_tracking_risk` |
| Mahdia's handover A (her locked trackers, boxes, evaluation code) | `C:\Users\User\Downloads\UAV Download\UAV_Handover` | — |
| Final v5 videos + snapshots | `C:\Users\User\Downloads\UAV Download\UAV_Tracking\results\animations\*_v5.*` (21 files), `C:\Users\User\Downloads\UAV Download\UAV_Tracking\results\final\videos\` (21 files) | snapshots on `D:\UAVExperimentsResults\02_visdrone_depth_tracking_risk` |
| Audit label files (Saika + Mahdia) | inside each audit folder (`C:\Users\User\Downloads\UAV Download\UAV_Tracking\results\step10*\…\audit*\labels_*.csv`); originals also in `C:\Users\User\Downloads` | `D:\UAVExperimentsResults\02_visdrone_depth_tracking_risk` (same folders) |
| Depth models' own code | `D:\repos` (AerialMetric repo incl. `_aerial_deps`, DepthART, Video-Depth-Anything, …) | — |
| FYP depth loaders reused by AerialMetric | `D:\Depth_Algo_Comparison\100VD Depth Algo Comparison\run_depth.py` (copy in `D:\UAVExperimentsResults\01_aerialmetric_depth_benchmark\code\external`) | `D:\UAVExperimentsResults\01_aerialmetric_depth_benchmark` |
| Model weights | `C:\Users\User\.cache\huggingface`, `C:\Users\User\.cache\torch` (keep: the FYP uses them too) | — |
| Mahdia's full record of her side | `MAHDIA_FULL_PROJECT_RECORD.md` (she sent it 25 Nov; put it in `C:\Users\User\Downloads\UAV Download\UAV_Tracking\docs`) | — |

**How to get archived data back:** download nothing big. Run the restore cell kept in this chat (it copies one inner zip out of
`UAV_Archive_zips.zip` and puts the files back in their old folders). Each inner zip has a `README.md` (original location) and
a `MANIFEST.csv` (every file with its original path). Unzipping an inner zip into `C:\Users\User\Downloads\UAV Download` puts every file back in its old place.

---

## C. Writing the paper: where every piece comes from

**Start with** `PAPER_WRITING_GUIDE.md` (`D:\UAVExperimentsResults` root, and `C:\Users\User\Downloads\UAV Download\UAV_Tracking\docs\`) (which file supports which part of the paper), then the two paper docs on claude.ai
("UAV Depth Paper: Structure and Writing Plan" = the shared plan with Mahdia; "UAV Depth Paper: Saika's Sections (Draft 1)" =
Saika's finished text). Offline copies: `SAIKA_PAPER_WRITING_TRACKER.md` (Saika's tracker) and `saika_sections.tex` (first LaTeX
draft) — both only in the claude.ai chat downloads, not on the PC (download them into `C:\Users\User\Downloads\UAV Download\paper\` to keep them). Numbers always from the files below.

### C.1 Paper section → sources

| Paper part | Read | Figures / tables to use | Must also say |
|---|---|---|---|
| III-A AerialMetric dataset | `AERIALMETRIC_DEPTH_BENCHMARK_REPORT.md` §2–3 | row of Table 1 | Decoupled = the fair test (not in MoGe-2-Aerial's training) |
| III-C depth metric, audit protocol | report §5–7; `VISDRONE_DEPTH_DECISIONS.md` step 10b (A1–A10) | – | blind labels; 10 shared clips; kappa |
| IV-C depth model choice + depth maps | report §11; decisions steps 5–6 | depth rows of Table 2 | 33,682 frames × 3 models, 0 failed |
| IV-D depth in tracking | decisions step 7 (T1–T27), step 8a (K1–K10) | Algorithm 2 | λ = 0 reproduces Mahdia's tracks exactly |
| IV-E collision rule + 60 m filter | decisions step 10 (R1–R27), 10c (RF1–RF8), "Video rule v5" (V5-1…V5-6) | Fig. 3 flowchart (to draw), Algorithm 3 | image plane; mean object size; 60 m chosen on val |
| V-D depth benchmark result | report §9, §10b | Table 7, Fig. 5 (`fig2_metric_scale` or `fig1_ranking`) | aerial training fixes the metres, not the shape |
| V-E depth in tracking | decisions steps 7, 9, 8a | `C:\Users\User\Downloads\UAV Download\UAV_Tracking\results\tables\tracking_testdev_2x2.tex`, `C:\Users\User\Downloads\UAV Download\UAV_Tracking\results\figures\fig_depth_weight_val.pdf` | no gain with GMC; small gain without |
| V-F collision risk | decisions step 10, 10c, v5 audit | `C:\Users\User\Downloads\UAV Download\UAV_Tracking\results\tables\risk_audits.tex`, `risk_range_filter.tex`, `C:\Users\User\Downloads\UAV Download\UAV_Tracking\results\figures\fig_gate_vs_range.pdf` | gate fails on test-dev; range filter works |
| V-G UAVDT (Mahdia) | `MAHDIA_FULL_PROJECT_RECORD.md` §9, §15, §17 | her `results\uavdt*` tables | rule v5: 96.6% false alarms on UAVDT |
| V-I qualitative | – | `C:\Users\User\Downloads\UAV Download\UAV_Tracking\results\animations\*_v5_snapshot.png` (pick one without pedestrian–pedestrian lines) | |
| Limitations | decisions "Supervisor summary" + step 10 conclusion; report §13 | – | few real conflicts; kappa 0.15 on test-dev; image plane |
| Related work | decisions step 10 "Literature — checked in the papers" table; step 7 "what the literature says" | – | DepthMOT's own table: depth gave no gain over ByteTrack |

### C.2 The headline numbers (with their source file)

| Number | Value | Source |
|---|---|---|
| Best depth model on AerialMetric (aligned AbsRel, Decoupled / Oblique) | MoGe-2-Aerial 0.016 / 0.030 | `C:\Users\User\Downloads\UAV Download\AerialMetric_Bench\results\tables\main_decoupled.csv`, `main_oblique.csv` |
| MoGe-2-Aerial raw metres (Decoupled): AbsRel / δ1 / ground truth ÷ prediction | 0.127 / 84.8% / 1.01 | `C:\Users\User\Downloads\UAV Download\AerialMetric_Bench\results\tables\report_tables.md`, `gt_closeness.md` |
| Depth separates neighbouring objects (step 6, val / train, best: DA3 Mono whole box) | 81.4% / 84.3% | `C:\Users\User\Downloads\UAV Download\VisDrone_Depth\step6\val\tables\`, `C:\Users\User\Downloads\UAV Download\VisDrone_Depth\step6\train\tables\` |
| Tracking test-dev, ByteTrack + GMC, no depth (main protocol) | HOTA 49.56, IDF1 63.07, 604 ID switches | `C:\Users\User\Downloads\UAV Download\UAV_Tracking\results\tables\tracking_testdev_2x2.tex` |
| Same with depth (best design) | no gain; depth cascade +1.88 ID switches per video [+0.76, +3.12] | same + `C:\Users\User\Downloads\UAV Download\UAV_Tracking\results\step9\` (report.md + bootstrap file) |
| Without GMC, ambiguity-gated depth | +0.10 HOTA, IDF1 +0.33 per video [+0.01, +0.73], −64 ID switches | `C:\Users\User\Downloads\UAV Download\UAV_Tracking\results\step8a_testdev\report.md` |
| Rule v3 false alarms (vehicle pairs, val / test-dev) | 85.2% / 85.2% (kappa 0.55 / 0.15) | `C:\Users\User\Downloads\UAV Download\UAV_Tracking\results\tables\risk_audits.tex`; audit reports in `C:\Users\User\Downloads\UAV Download\UAV_Tracking\results\step10_v3\` |
| Depth gate (UniK3D, g 0.10): false alarms removed / real conflicts lost | val 46.8% / 0 of 19; test-dev 62% / 38% | `C:\Users\User\Downloads\UAV Download\UAV_Tracking\results\step10_v3\*\audit\audit_report.md` |
| 60 m range filter (MoGe-2-Aerial) | val 26% removed, 2 of 37 real lost; test-dev 58%, 2 of 25 | `C:\Users\User\Downloads\UAV Download\UAV_Tracking\results\step10_range\report.md` |
| Final rule v5 false alarms (val / test-dev) | 72.9% / 76.8% (16 / 13 real) | `C:\Users\User\Downloads\UAV Download\UAV_Tracking\results\step10_v5b\val\`, `C:\Users\User\Downloads\UAV Download\UAV_Tracking\results\step10_v5b\test-dev\`, `C:\Users\User\Downloads\UAV Download\UAV_Tracking\results\tables\risk_audits.tex` |

### C.3 Every figure and table (use THESE files)

Each figure is a `.pdf` (paper) + `.png` (slides) with the same name; its numbers are a CSV in the `data` subfolder.

**A. AerialMetric** (folder `C:\Users\User\Downloads\UAV Download\AerialMetric_Bench\results\figures` and `C:\Users\User\Downloads\UAV Download\AerialMetric_Bench\results\tables`; copies in `C:\Users\User\Downloads\UAV Download\AerialMetric_paper_files` and `D:\UAVExperimentsResults\01_aerialmetric_depth_benchmark\results\`)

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

**B. VisDrone depth checks** (`C:\Users\User\Downloads\UAV Download\VisDrone_Depth\qc`, `C:\Users\User\Downloads\UAV Download\VisDrone_Depth\step6\<split>\figures` and `tables`): `s6_fig1_separable_and_match_error`,
`s6_fig2_raw_vs_smoothed`, `s6_fig3_match_error_by_distance`, `s6_fig4_match_error_by_class`, `s6_fig5_separable_per_video`,
`s6_fig6_example_tracks`; tables in the `tables` folder next to `figures`.

**C. Paper figures and tables of steps 6–10c** (`C:\Users\User\Downloads\UAV Download\UAV_Tracking\results\figures`, `C:\Users\User\Downloads\UAV Download\UAV_Tracking\results\tables`; `D:\UAVExperimentsResults\02_visdrone_depth_tracking_risk\results\figures`, `results\tables`; source of each in `C:\Users\User\Downloads\UAV Download\UAV_Tracking\results\LEDGER.md`)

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

**D. Videos and snapshots:** `C:\Users\User\Downloads\UAV Download\UAV_Tracking\results\animations\*_v5.mp4` + `*_v5_snapshot.png` (final); `*_v4_*`, files without suffix = older (v4, v3).
The v5 videos made before 17 Nov may draw pedestrian–pedestrian lines (see step 11, problem "B3 video files").

**E. Reports:** `C:\Users\User\Downloads\UAV Download\UAV_Tracking\results\FULL_REPORT.md` (every table and figure in one place), `C:\Users\User\Downloads\UAV Download\UAV_Tracking\results\supervisor_report\UPDATE_REPORT.md` (step-by-step report
for the supervisor, with figures explained), `C:\Users\User\Downloads\UAV Download\UAV_Tracking\results\final\summary.md`.

---

## 0. Before you start

### 0.1 The four places everything lives

| Place | What is in it | On GitHub? |
|---|---|---|
| **`C:\Users\User\Downloads\UAV Download`** = `C:\Users\User\Downloads\UAV Download` | code, results, reports, final videos, Mahdia's handover A, papers | partly (everything small is copied to `D:\UAVExperimentsResults`) |
| **`D:\UAV Project Codes`** = `D:\UAV Project Codes` | every notebook of the project | most of them (`D:\UAVExperimentsResults\01_aerialmetric_depth_benchmark\notebooks`, `D:\UAVExperimentsResults\02_visdrone_depth_tracking_risk\notebooks`) |
| **`D:\UAVExperimentsResults`** = `D:\UAVExperimentsResults` = GitHub `Saika105/UAVExperimentsResults` (private) | `D:\UAVExperimentsResults\01_aerialmetric_depth_benchmark` = AerialMetric stage (report as README, docs, code, notebooks, results); `D:\UAVExperimentsResults\02_visdrone_depth_tracking_risk` = VisDrone stage (code, notebooks, results, results_depth, docs, supervisor_report); root: `VISDRONE_DEPTH_DECISIONS.md`, `PAPER_WRITING_GUIDE.md`, README, FILE_STRUCTURE | yes |
| **the Google Drive archive (`H:\My Drive\UAV Results\UAV_Archive_zips.zip`)** = `H:\My Drive\UAV Results\UAV_Archive_zips.zip` | the big data: depth maps, frames, tracking runs, AerialMetric raw results, clips, handover zips | no (Google Drive) |

### 0.2 The confusing parts

- **The step numbers are the team's plan** (`HANDOVER_DEPTH_TRACKING.md`): 1–2 Mahdia (detector, trackers), 3–11 Saika, 12–14 Mahdia.
  Step 8 became "8a" (depth without camera-motion correction), and it was run **after** step 9.
- **Rule versions:** v1 → v2 → v3 are the collision rules that were audited; v4 is only the video display; v5 = v4 display + red frame
  + 60 m + no pedestrian–pedestrian, audited at the end and now the final rule.
- **Two copies of a notebook** (steps 5, 6, 7): the copy **without** a number (or "(2)") made the results; the numbered one is older.
  Exception: AerialMetric. There `aerial_depth_smoke_test.ipynb` … `aerial_depth_smoke_test4.ipynb` are four saves of the same
  notebook on 25 Oct (the code changed v4 → v9 that day), and `aerial_depth_analysis3.ipynb` is the analysis notebook.
- **Old paths:** files before 10 Nov say `D:\UAV_Tracking` etc. = `C:\Users\User\Downloads\UAV Download\…` now. The notebooks really are on D: (`D:\UAV Project Codes`).

### 0.3 How to read one step

Every step below has: **What and why** · **Read** (MD and section) · **Notebook(s)** (★ = final; path as written, `D:\UAV Project Codes` = `D:\UAV Project Codes`) ·
**Code / settings** · **Results in** · **Problems met → fix** · **Who**.

### 0.4 How to open or re-run a notebook

- Reading needs nothing: open the `.ipynb` in VS Code; the saved outputs show. Do not press Run.
- Re-running needs the archived data back (section B) and the right Python: `D:\envs\track\Scripts\python.exe` for steps 7–11.
- Every notebook is resumable (finished work is skipped) and writes its settings to a YAML first.
- Many notebooks call the scripts in `C:\Users\User\Downloads\UAV Download\UAV_Tracking\scripts` with `MPLBACKEND=Agg` (Jupyter's plot setting breaks the scripts).

### 0.5 If you only have one hour

Read in this order: `VISDRONE_DEPTH_DECISIONS.md` → "Supervisor summary" (top) → `C:\Users\User\Downloads\UAV Download\UAV_Tracking\results\supervisor_report\UPDATE_REPORT.md` →
`AERIALMETRIC_DEPTH_BENCHMARK_REPORT.md` §0 → `PAPER_WRITING_GUIDE.md`. Then come back here for any step.

---

## PART 1: Detector and trackers (Mahdia, October) — only pointers

| Step | What | Read | Who |
|---|---|---|---|
| 1 | YOLO26s detector D01 → D04 (3 classes, 1280 px); boxes saved once as DET05_D04 | `MAHDIA_FULL_PROJECT_RECORD.md` §4 | Mahdia |
| 2 | 6 trackers tuned on val, locked; ByteTrack + GMC (v2G14) chosen; test-dev once | same, §5–8 | Mahdia |
| Handover A | her locked trackers, boxes, evaluation code → Saika | same, §11; `HANDOVER_DEPTH_TRACKING.md` Part A | Mahdia → Saika |

**Saika's check of handover A:** `D:\UAV Project Codes\Checks\check_handover_A.ipynb` ★ (report: `C:\Users\User\Downloads\UAV Download\UAV_Handover\handover_A_check_report.md`)
and `D:\UAV Project Codes\Checks\check_visdrone.ipynb` (VisDrone folders and sequence lists). Mahdia's handover A itself:
`C:\Users\User\Downloads\UAV Download\UAV_Handover\handover_A_2026-10-27\handover_A_2026-10-27\` (A1 detections … A10 notes). Her baseline was re-run on Saika's PC and matched exactly (val HOTA 51.942 / IDF1 66.661 / 156 ID switches).

---

## PART 2: Choosing the depth model on AerialMetric (Saika, 24–27 Oct) — steps 3–4

**Read first:** `AERIALMETRIC_DEPTH_BENCHMARK_REPORT.md` (§0 = the result in six sentences) and `AERIALMETRIC_DEPTH_DECISIONS.md`
(§16 = every code version v1–v23 with the problem and the change). Repository: `D:\UAVExperimentsResults\01_aerialmetric_depth_benchmark`. Code: `C:\Users\User\Downloads\UAV Download\AerialMetric_Bench` (written by the notebooks).
Notebooks: `D:\UAV Project Codes\Depth Comparison Areial Metric\` (full benchmark, analysis) and its `Smoke Test\` subfolder
(smoke test, scale check). GitHub copies: `D:\UAVExperimentsResults\01_aerialmetric_depth_benchmark\notebooks\` and `D:\UAVExperimentsResults\01_aerialmetric_depth_benchmark\notebooks\smoke_test\`.

### Step 3a: data check + smoke test (24–25 Oct)
- **What and why:** 24 depth models (26 runs) must run on Saika's PC and give sensible depth on drone photos before the long run.
- **Notebook:** `D:\UAV Project Codes\Depth Comparison Areial Metric\Smoke Test\aerial_depth_smoke_test.ipynb` (cells A0–A17 write the code,
  B1–B7 check, verify, unpack, index, resume test, smoke test, status) + `aerial_depth_smoke_test2/3/4.ipynb` = later saves of the
  same day; ★ = `aerial_depth_smoke_test4.ipynb` (the last save; open it to see the final outputs). The first one-file version
  (`aerialmetric_depth_benchmark.ipynb`, v3) is not on the PC any more.
- **Results in:** `C:\Users\User\Downloads\UAV Download\AerialMetric_Bench\results\checks`, `C:\Users\User\Downloads\UAV Download\AerialMetric_Bench\results\index`, `C:\Users\User\Downloads\UAV Download\AerialMetric_Bench\logs\smoke`, `C:\Users\User\Downloads\UAV Download\VisDrone_Depth\smoke_report.md`; smoke outputs in the Google Drive archive (`H:\My Drive\UAV Results\UAV_Archive_zips.zip`)
  (`04_…`, folder `scratch\smoke`) and partly in `C:\Users\User\Downloads\UAV Download\New folder\AerialMetric_Bench\scratch\smoke`; `D:\UAVExperimentsResults\01_aerialmetric_depth_benchmark\results\smoke`.
- **Problems met → fix (decisions §16):**
  - v1 broke the Training Guide (hard-coded paths, no YAML) → rebuilt with `run.py`, YAML configs, `.env` (v2).
  - Kill-and-resume test lost one image (half-written line) → `append_jsonl` starts a new line (v2 fix).
  - 98 Oblique masks not matched (folders `<scene>-mask`, ids repeat) → fixed matching (v7).
  - MoGe-2-Aerial failed (`utils3d.pt` missing; it needs a newer utils3d) → private install in `D:\repos\AerialMetric\_aerial_deps` (v8).
  - Camera models got a ~1-pixel focal length (AerialMetric intrinsics are normalised) → converted to pixels (v5).
  - DA3 environment missing → rebuilt in `D:\envs\da3` (v8). Result: 25 of 26 runs pass (MoGe-3 = Linux only).

### Step 3b: scale check (25 Oct)
- **What and why:** Depth Pro, Metric3D v2 and DA3 Metric gave metres 4–36× off: model behaviour or our loader mistake?
- **Notebook:** `D:\UAV Project Codes\Depth Comparison Areial Metric\Smoke Test\aerial_depth_scale_check.ipynb` ★ (C0–C3).
  **Results in:** the Google Drive archive (`H:\My Drive\UAV Results\UAV_Archive_zips.zip`) (`04_…`, folder `scratch\scale_check`), `D:\UAVExperimentsResults\01_aerialmetric_depth_benchmark\results\scale_check`.
- **Problem → fix:** DA3 Metric crashed (Jupyter's plot backend passed to the program) → `MPLBACKEND=Agg` (v10).
- **Result:** the loaders were right; these models are simply wrong in metres on drone photos.

### Step 3c: full benchmark (25–27 Oct)
- **What and why:** all models on 1,201 Oblique + 4,625 Decoupled images; the choice by a rule fixed in advance (aligned AbsRel,
  then metres, worst scene, speed).
- **Notebook:** `D:\UAV Project Codes\Depth Comparison Areial Metric\aerial_depth_full_benchmark.ipynb` ★ (F0–F6 write the code; R1 pin versions, R2 run in the background, K stop,
  R3–R5 status / report / log, R6 two online models).
- **Results in:** `C:\Users\User\Downloads\UAV Download\AerialMetric_Bench\results\full` (one folder per model, 5,848 files each; **restored 5 Dec**), `C:\Users\User\Downloads\UAV Download\AerialMetric_Bench\logs\full`; `D:\UAVExperimentsResults\01_aerialmetric_depth_benchmark\results\`.
- **Problems → fix:** stopping R2 left the runner hanging on the GPU lock → detached background runner (v12); a Command Prompt window
  opened per model → hidden console (v13); FoundationGeo + PXDepth need the internet → run online afterwards (R6, v14).

### Step 3d + 4: analysis and the choice of three models (27 Oct)
- **Notebook:** `D:\UAV Project Codes\Depth Comparison Areial Metric\aerial_depth_analysis3.ipynb` ★ (X0–X11: figures, error maps, report tables, ground-truth closeness).
- **Results in:** `C:\Users\User\Downloads\UAV Download\AerialMetric_Bench\results\figures` (fig1–fig8 + `data`), `C:\Users\User\Downloads\UAV Download\AerialMetric_Bench\results\tables`, `C:\Users\User\Downloads\UAV Download\AerialMetric_Bench\results\analysis\summary.md`
  (+ `distance`, `gt_cache`); paper copy in `C:\Users\User\Downloads\UAV Download\AerialMetric_paper_files\`; `D:\UAVExperimentsResults\01_aerialmetric_depth_benchmark\results\`.
- **Problems → fix:** scale-only score exploded for relative models → ranking uses scale + shift for every model (v16); cluttered
  figures → top 8 only (v17); distance tables compared models unfairly → one alignment for all (v20) and the cache deleted (v21);
  the closeness script used too much memory → two-pass version (v22).
- **Result:** **MoGe-2-Aerial** #1 (best shape and correct metres); chosen for VisDrone: **MoGe-2-Aerial, UniK3D, DA3 Mono**
  (photo-only, because VisDrone has no camera data). Altitude question from the supervisor: decisions §21–22.
- **Handover to Mahdia:** B1 (benchmark result) inside handover B.

---

## PART 3: Depth on VisDrone (Saika, 30 Oct) — steps 5–6

**Read:** `VISDRONE_DEPTH_DECISIONS.md`, sections "Step 5" and "Step 6". Code: `C:\Users\User\Downloads\UAV Download\AerialMetric_Bench\visdrone\`, `C:\Users\User\Downloads\UAV Download\AerialMetric_Bench\vd.py`. Outputs: `C:\Users\User\Downloads\UAV Download\VisDrone_Depth`.

### Step 5: depth maps for every frame
- **Notebook:** `D:\UAV Project Codes\Running Depth Algos on VisDrone\Step5\visdrone_depth_step5.ipynb` ★ (older copy `visdrone_depth_step5(2).ipynb`).
- **Results in:** depth maps (archived, the Google Drive archive (`H:\My Drive\UAV Results\UAV_Archive_zips.zip`) 01–03), quality checks `C:\Users\User\Downloads\UAV Download\VisDrone_Depth\qc` (report `qc_report.md`), `C:\Users\User\Downloads\UAV Download\VisDrone_Depth\records\full`, `C:\Users\User\Downloads\UAV Download\VisDrone_Depth\logs` (`D:\UAVExperimentsResults\02_visdrone_depth_tracking_risk\results_depth\qc`).
- **Decisions:** maps saved at 960 px, float16 (full size would need ~60 GB); val + test-dev first, train later for depth checks only.
- **Problems → fix:** one model left 2% of pixels empty (sky) → treated as "no depth".
- **Result:** 33,682 frames × 3 models, 0 failed; depth plausible in 24 of 24 videos.

### Step 6: does depth separate neighbouring objects? (on true boxes)
- **Notebook:** `D:\UAV Project Codes\Running Depth Algos on VisDrone\Step6\visdrone_step6_depth_analysis.ipynb` ★ (older copy `…analysis2.ipynb`).
- **Results in:** `C:\Users\User\Downloads\UAV Download\VisDrone_Depth\step6\val`, `C:\Users\User\Downloads\UAV Download\VisDrone_Depth\step6\train` (report.md, `tables`, `figures` s6_fig1–6, `boxdepth`); `D:\UAVExperimentsResults\02_visdrone_depth_tracking_risk\results_depth\step6`.
- **Result:** 70–81% of neighbouring pairs separable on val (84% on train); best DA3 Mono + whole box; MoGe-2-Aerial weakest for this.
  Decision: step 7 uses DA3 Mono (main) and UniK3D (second).

---

## PART 4: Depth in tracking (Saika, 30 Oct – 2 Nov) — steps 7, 9, 8a

**Read:** `VISDRONE_DEPTH_DECISIONS.md` sections "Step 7" (T1–T27), "Step 9" (F1–F6), "Step 8" (K1–K10). Code:
`C:\Users\User\Downloads\UAV Download\UAV_Tracking\scripts\` (Mahdia's files unchanged + `depth_trackers.py`, `17_track_depth.py`, `18_depth_grid.py`,
`19_testdev_final.py`, `20_run_grids.py`). Tracking runs archived (the Google Drive archive (`H:\My Drive\UAV Results\UAV_Archive_zips.zip`) 05).

### Step 7 v1: depth in every match (val)
- **Notebook:** `D:\UAV Project Codes\Running Depth Algos on VisDrone\Step7\visdrone_step7_depth_tracking.ipynb` ★ (older copy `…tracking1.ipynb`). **Results in:** `C:\Users\User\Downloads\UAV Download\UAV_Tracking\results\step7`.
- **Checks:** Mahdia's baseline re-run on Saika's PC = identical; λ = 0 gives byte-identical tracks.
- **Problems → fix:** the smoke test printed nothing (output went to the background) → capture output; figures crashed (plot backend)
  → `MPLBACKEND=Agg`.
- **Result:** no setting beat the baseline; more depth = more ID switches.

### Step 7 v2: depth only in ambiguous matches (val)
- **Notebook:** `D:\UAV Project Codes\Running Depth Algos on VisDrone\Step7\step7_v2_clean.ipynb` ★. **Results in:** `C:\Users\User\Downloads\UAV Download\UAV_Tracking\results\step7_v2`.
- **Why:** v1 let depth veto easy, correct matches; v2 uses depth only where there is a real choice, normalises by the frame's median
  depth, takes track depth from the matched box. **Result:** less damage, still no gain.
- Before v3: DepthMOT read in full — its own VisDrone table shows depth gave no gain over ByteTrack (decisions "what the literature says").

### Step 7 v3: the published depth cascade (DepthMOT / SparseTrack) (val)
- **Notebook:** `D:\UAV Project Codes\Running Depth Algos on VisDrone\Step7\step7_v3_clean.ipynb` ★. **Results in:** `C:\Users\User\Downloads\UAV Download\UAV_Tracking\results\step7_v3`.
- **Result:** one setting looked +0.06 HOTA, but one video carried it and there was no trend → treated as chance (winner's curse).

### Step 9: test-dev once, with GMC (1 Nov)
- **Notebook:** `D:\UAV Project Codes\Running Depth Algos on VisDrone\Step9\step9_testdev.ipynb` ★. **Results in:** `C:\Users\User\Downloads\UAV Download\UAV_Tracking\results\step9` (report, bootstrap). Code `19_testdev_final.py`, `configs\final_testdev.yaml`.
- **Result:** no design improves HOTA / IDF1; the cascade adds ID switches significantly.

### Step 8a: depth WITHOUT camera-motion correction (1–2 Nov)
- **Problem found:** step 8 had been skipped without saying so → restored with a sharper question: does depth help a tracker
  without GMC?
- **Notebooks:** `D:\UAV Project Codes\Running Depth Algos on VisDrone\Step8\step8a_no_gmc.ipynb` ★ (val grids) → `…\Step8\step8a_testdev.ipynb` ★ (test-dev once).
- **Results in:** `C:\Users\User\Downloads\UAV Download\UAV_Tracking\results\step8a` (`summary.md`), `C:\Users\User\Downloads\UAV Download\UAV_Tracking\results\step8a_v1`, `C:\Users\User\Downloads\UAV Download\UAV_Tracking\results\step8a_v2`, `C:\Users\User\Downloads\UAV Download\UAV_Tracking\results\step8a_v3`, `C:\Users\User\Downloads\UAV Download\UAV_Tracking\results\step8a_testdev`.
- **Result:** small real gain (ambiguity-gated, DA3 Mono λ 0.2 τ 0.2: +0.10 HOTA, IDF1 significant, −64 ID switches) → GMC already
  does most of what depth could do.

---

## PART 5: Collision risk (Saika + Mahdia's labels, 2–15 Nov) — steps 10, 10b, 10c, v5

Notebooks: `D:\UAV Project Codes\Running Depth Algos on VisDrone\Step10\` (rules, audits, range filter) and `…\Step11\` (videos, paper outputs).

**Read:** `VISDRONE_DEPTH_DECISIONS.md` from "Step 10 — collision risk: literature input" to "Video rule v5 — audit result and
decision". Code: `21_risk.py` (rule), `22_audit_kit.py` (clips + labelling pages), `23_audit_score.py` (scores), `27_range_filter.py`,
`30_v5_events.py`. Settings: `configs\risk*.yaml`, `range_filter.yaml`. Labelling instructions for Mahdia: `MAHDIA_LABELLING_INSTRUCTIONS.md`.

| Step | What and why | Notebook (★ = final) | Results in | Problems met → fix |
|---|---|---|---|---|
| 10a rule v1 | first image-plane rule (t*, distance at closest approach) + depth gate, scored against the same rule on ground-truth tracks | `Step10\step10a_risk.ipynb` | **not kept** (overwritten by v2; numbers only in the decision file) | thousands of events = it measured closeness, not risk; the gate rejected real rear-end conflicts (different depth until they meet) |
| 10a rule v2 | interaction filters (parallel, slow), vehicle pairs, gate v2 (depth at closest approach) | `Step10\step10a_risk_v2.ipynb` | `C:\Users\User\Downloads\UAV Download\UAV_Tracking\results\step10\val` | still ~1,300 reference events on 7 videos |
| 10b audit of v2 | blind labelling kit: GIF clips + keyboard page; Saika + Mahdia | `Step10\step10b_audit.ipynb` | `C:\Users\User\Downloads\UAV Download\UAV_Tracking\results\step10\val\audit` | preview: ~100% false alarms; later the v2 audit was scored with the v3 labels by mistake → exact file names, rescored (95.7% false alarms) |
| 10 rule v3 | stricter: larger-object size, close now, real motion, track quality, TTC ≤ 1.5 s (SSAM); audit of all 130 val events | `Step10\step10_rule_v3.ipynb` ★ | `C:\Users\User\Downloads\UAV Download\UAV_Tracking\results\step10_v3\val` (+ `audit`) | the duplicate filter deleted a real rear-end conflict → duplicates must also move together (R26) |
| 10 test-dev | rule v3 + the fixed gate (UniK3D g 0.10) checked once; 110 events labelled | `Step10\step10_testdev.ipynb` ★ | `C:\Users\User\Downloads\UAV Download\UAV_Tracking\results\step10_v3\test-dev` (+ `audit`) | Mahdia's files arrived as `.csv.xls` → reader accepts both; result: the gate **fails** (38% of real conflicts lost) |
| two-wheelers | motorcycle / bicycle pairs had been left out of all audits → separate audit (Saika only) | `Step10\two_wheeler_audit.ipynb` ★ | `C:\Users\User\Downloads\UAV Download\UAV_Tracking\results\step10_v3\*\audit_twowheeler` | — (71% / 80% false alarms) |
| 10c range filter | idea of Saika + Mahdia: ignore objects beyond X m; limit chosen on val by a fixed rule, checked on test-dev | `Step10\step10c_range_filter.ipynb` ★ | `C:\Users\User\Downloads\UAV Download\UAV_Tracking\results\step10_range` (report.md, `figures`) | test-dev labels had been seen before (weaker check) → UAVDT as the clean check |
| video v3 | first output video (red / orange) | `Step11\final_summary_and_videos.ipynb` | `C:\Users\User\Downloads\UAV Download\UAV_Tracking\results\final`, `C:\Users\User\Downloads\UAV Download\UAV_Tracking\results\animations` (no suffix) | red lines between far objects, motorcycles missing |
| video v4 | display rule from Saika's old pipeline test: mean size, all pairs, per-frame colours; paper figures fixed | `Step11\fix_video_and_figures.ipynb` | `C:\Users\User\Downloads\UAV Download\UAV_Tracking\results\step10_v4`, `*_v4_*` | not audited (display only) |
| video v5 | v4 + objects beyond 60 m grey and ignored | `Step11\video_v5_range.ipynb` ★ | `C:\Users\User\Downloads\UAV Download\UAV_Tracking\results\animations\*_v5.*`, `C:\Users\User\Downloads\UAV Download\UAV_Tracking\results\final\videos` | the v5 rule had never been audited → audit below |
| v5 audit | label the video rule itself | `v5_audit.ipynb` (batch v5; **not on the PC any more**) → `Step10\v5b_audit.ipynb` ★ | `C:\Users\User\Downloads\UAV Download\UAV_Tracking\results\step10_v5raw` (events), `C:\Users\User\Downloads\UAV Download\UAV_Tracking\results\step10_v5\<split>\audit_v5` (batch v5), **`C:\Users\User\Downloads\UAV Download\UAV_Tracking\results\step10_v5b`** (batch v5b) | batch v5 was full of person–person pairs (a basketball-court video) → v5b with pedestrian–pedestrian removed before sampling |

**Result:** rule v5 72.9% / 76.8% false alarms vs 76.4% / 72.1% for rule v3 + 60 m → within the rule fixed in advance (at most 5
points worse) → **rule v5 is the final rule for numbers and video** (about as good, not better). Depth: fails as a fine gate,
works as a coarse range filter.

---

## PART 6: Paper outputs, reports, handovers, GitHub, archive (Saika, 6 Nov – 5 Dec)

| What | Notebook | Results in / file | Notes |
|---|---|---|---|
| Summary tables + figures (step 11) | `D:\UAV Project Codes\Running Depth Algos on VisDrone\Step11\final_summary_and_videos.ipynb` | `C:\Users\User\Downloads\UAV Download\UAV_Tracking\results\final\summary.md`, `tables`, `figures` | |
| Paper outputs in Training-Guide style (fonts, sizes, panel letters, booktabs tables, CIs, ledger, environment) | `…\Step11\paper_outputs.ipynb` → `…\Step11\paper_outputs_update.ipynb` ★ | `C:\Users\User\Downloads\UAV Download\UAV_Tracking\results\figures`, `C:\Users\User\Downloads\UAV Download\UAV_Tracking\results\tables`, `C:\Users\User\Downloads\UAV Download\UAV_Tracking\results\LEDGER.md`, `C:\Users\User\Downloads\UAV Download\UAV_Tracking\results\summary\environment.json` | the guide had not been followed at first → all figures redrawn from saved results; v5 audits added to the tables on 3 Dec (plot backend fixed with `MPLBACKEND=Agg`) |
| Full report | `D:\UAV Project Codes\full_report.ipynb` ★ | `C:\Users\User\Downloads\UAV Download\UAV_Tracking\results\FULL_REPORT.md`, `C:\Users\User\Downloads\UAV Download\UAV_Tracking\results\report_assets` | |
| Supervisor report | `D:\UAV Project Codes\supervisor_report.ipynb` ★ | `C:\Users\User\Downloads\UAV Download\UAV_Tracking\results\supervisor_report\UPDATE_REPORT.md` (+ `img`) | renamed from SUPERVISOR_REPORT; no "whose idea" notes |
| Handover B (depth tracker, risk code, results) | `build_handover_B.ipynb` (**not on the PC any more**) | `HANDOVER_B_SAIKA_TO_MAHDIA.md`; zip in the Google Drive archive (`H:\My Drive\UAV Results\UAV_Archive_zips.zip`) 05 | |
| Handover B2 (depth stage for UAVDT) | `D:\UAV Project Codes\build_handover_B2_depth.ipynb` | zip in the Google Drive archive (`H:\My Drive\UAV Results\UAV_Archive_zips.zip`) 05 | Mahdia asked for the depth code later |
| Handover B3 (rule v5) | built from a cell in the chat | `HANDOVER_B3_CONTENTS.md`; zip in the Google Drive archive (`H:\My Drive\UAV Results\UAV_Archive_zips.zip`) 05 | **problem:** the zip had the OLD `25_risk_video.py` + `final.yaml` (the pedestrian filter had only gone into `30_v5_events.py`) → fixed below |
| Handover B3 fix (17 Nov) | `D:\UAV Project Codes\fix_B3_video_files.ipynb` ★ | zip sent to Mahdia (not on the PC any more); fixed files in `C:\Users\User\Downloads\UAV Download\UAV_Tracking\scripts\25_risk_video.py` + `configs\final.yaml`; logged in the decision file | v5 videos made before 17 Nov may show pedestrian–pedestrian lines |
| GitHub pushes | `push_paper_guide.ipynb`, `push_all_updates.ipynb` (both **not on the PC any more**) | `D:\UAVExperimentsResults` (last push: "Add AerialMetric reports/decisions, VisDrone decision file v70, rule v5 results", 27f48f1) | never push `.env` (the cell checks) |
| Archive to Google Drive (4–5 Dec) | `D:\UAV Project Codes\make_archive_zips.ipynb` | the Google Drive archive (`H:\My Drive\UAV Results\UAV_Archive_zips.zip`) (7 zips inside one zip) | **problem:** the zips were first written to D: (Saika keeps D: free) → folder deleted; the originals on C: were deleted after the upload; AerialMetric results were restored on 5 Dec; Google Drive's cache moved from D: to `C:\GoogleDriveCache` |
| Navigation (this file) | `D:\UAV Project Codes\uav_navigation_build_v1.ipynb` (first scan; replaced by the location scan cell, not needed any more) | `C:\Users\User\Downloads\UAV Download\UAV_Tracking\docs\`, `D:\UAVExperimentsResults` root | |
| Writing guide for the paper | — | `PAPER_WRITING_GUIDE.md` (`D:\UAVExperimentsResults` root; was missing from the GitHub clone until 12 Dec) | which file supports which paper part |

---

## PART 7: Mahdia's side after the handovers (Nov) — only pointers

Read `MAHDIA_FULL_PROJECT_RECORD.md`: altitude split (§13), hard cases + speed with depth (§14), UAVDT with depth (§15: no gain),
UAVDT rule v3 + 60 m (§16, superseded), UAVDT rule v5 + blind audit by Mahdia + Saika (§17: 96.6% false alarms, 2 real of 58),
the `uavrisk` package (§18: reproduces her tracker byte for byte), AU-AIR handover C (§19, planned). Her results are on her laptop
(`E:\UAV Project v2`) and her GitHub (`E:\UAV-Paper-Results\v2`), not on Saika's PC.

---

## PART 8: The paper (25 Nov – now)

1. `PAPER_WRITING_GUIDE.md` (`D:\UAVExperimentsResults` root) → which file for which paper part.
2. claude.ai doc "UAV Depth Paper: Structure and Writing Plan" (shared with Mahdia): order, claims C1–C6, every figure / table with its
   file, the supervisor's RuleBook rules, paper names for the internal labels (rule v5 → "the conflict rule", etc.).
3. `SAIKA_PAPER_WRITING_TRACKER.md`: Saika's parts, status table, what to write where.
4. claude.ai doc "UAV Depth Paper: Saika's Sections (Draft 1)": the finished text of Saika's sections, every table written out, figure
   placeholders, a number check list.
5. Decisions with Mahdia (3 Dec): DepthMOT kept in her tracker table as a context row (1A); Algorithm 1 instead of a tracking flowchart (2A);
   sentences a–h answered; threshold sources: SSAM 1.5 s, FLUID 2.0 s, Zong & Chen 2.5 s, SinD 2.0 3.0 s (decision R2d / R24).

---

## Notebooks on the PC that are not part of the story

| Notebook | What it is |
|---|---|
| `D:\UAV Project Codes\notebook.ipynb` (16 Nov) | a scratch notebook (open it to see; not used for any result) |
| `C:\Users\User\Downloads\UAV Download\UAV Codes1\test_pipeline1.ipynb`, `Fixed1.ipynb` (6 Oct) | Saika's early pipeline test before the project plan; its video display was reused for video v4 |

## EXTRA: If you only want to READ (no running code)

| # | Open | What you get |
|---|---|---|
| 1 | this file: sections 0.5 and C | the map |
| 2 | `VISDRONE_DEPTH_DECISIONS.md` → "Supervisor summary" | the whole story on one page |
| 3 | `C:\Users\User\Downloads\UAV Download\UAV_Tracking\results\supervisor_report\UPDATE_REPORT.md` | step-by-step report with figures explained |
| 4 | `AERIALMETRIC_DEPTH_BENCHMARK_REPORT.md` §0, §9, §11 | why MoGe-2-Aerial |
| 5 | `C:\Users\User\Downloads\UAV Download\UAV_Tracking\results\FULL_REPORT.md` | every table and figure |
| 6 | `PAPER_WRITING_GUIDE.md` + the two paper docs | the paper |
| 7 | `MAHDIA_FULL_PROJECT_RECORD.md` | Mahdia's half |

On another computer: clone `Saika105/UAVExperimentsResults` — it holds every MD file, every notebook (with its saved outputs), the
code, the result tables and figures. Only the big data (the Google Drive archive (`H:\My Drive\UAV Results\UAV_Archive_zips.zip`)) is missing, and it is needed only to re-run.

## Version history
- v3 (14 Dec 2026): every short name (ROOT, R, VD, AM, NB, GH, GH1, GH2, DRIVE) replaced by the full path; map CSV v3 the same.
- v2 (12 Dec 2026): every path checked against the location scan of Saika's PC (`UAV_LOCATIONS_v1.txt`). Fixed: notebooks are in
  `D:\UAV Project Codes` (they did not move); MD file locations table added; AerialMetric notebook names (`aerial_depth_analysis3`,
  `smoke_test` … `smoke_test4`); notebooks no longer on the PC marked (`aerialmetric_depth_benchmark`, `v5_audit`, `build_handover_B`,
  `push_paper_guide`, `push_all_updates`); `handover_B3_fix.zip` not on the PC; `PAPER_WRITING_GUIDE.md` was missing from the GitHub
  clone (added); extra places added (papers PDFs, `paper`, `New folder`, `UAV Codes1`, splits). Map CSV v2 written by hand from the scan.
- v1 (12 Dec 2026): first version, written from `VISDRONE_DEPTH_DECISIONS.md` (v70 + B3 fix note), `AERIALMETRIC_DEPTH_DECISIONS.md`,
  `AERIALMETRIC_DEPTH_BENCHMARK_REPORT.md`, `FILE_STRUCTURE.md`, `MAHDIA_FULL_PROJECT_RECORD.md` and the chat history; modelled on the
  FYP's `NAVIGATION_SAIKA_v11.md`.
