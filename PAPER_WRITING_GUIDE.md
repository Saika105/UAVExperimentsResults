# Paper-writing guide — which file to use for what

*For writing the UAV paper from any computer. All paths are inside this GitHub repo
(`github.com/Saika105/UAVExperimentsResults`). **VD** = `02_visdrone_depth_tracking_risk/`.*

## Golden rules

1. **Numbers for the paper come from generated files only:** `VD/results/tables/`, `VD/results/FULL_REPORT.md` and the
   step `report.md` files. Never copy numbers from the decision file — those were typed by hand.
2. **The decision file is for the story:** why each step was done, what went wrong, what changed.
3. **Figures for the paper:** the PDFs in `VD/results/figures/` (paper style, vector). Each has its plotted numbers in
   `VD/results/figures/data/<figure>.csv` and its source in `VD/results/LEDGER.md`.
4. **The final collision-risk rule is rule v5** (decision of 15 Nov). Rule v3 numbers are the earlier step.

## Start here

| Need | File |
|---|---|
| The whole story, every decision / problem / fix, supervisor summary at the top | `VISDRONE_DEPTH_DECISIONS.md` (repo root; also `VD/docs/`) |
| Every table and every figure in one place | `VD/results/FULL_REPORT.md` |
| Step-by-step report with each figure explained | `VD/results/supervisor_report/UPDATE_REPORT.md` |
| Which file made which figure / table | `VD/results/LEDGER.md` |
| Depth-model benchmark (AerialMetric) | `01_aerialmetric_depth_benchmark/` — its report `AERIALMETRIC_DEPTH_BENCHMARK_REPORT.md`, tables and figures |

## Paper section → files

### Introduction and related work

| Content | File |
|---|---|
| Papers read and what we took from them (DepthMOT, SparseTrack, Steinmaßl et al., FLUID, SinD 2.0, Liu et al., Zong & Chen) | `VISDRONE_DEPTH_DECISIONS.md`, sections "Literature" and step 10 |
| Key gap claim ("we found no study that gates UAV risk events with monocular depth") | same file — phrase carefully, it cannot be proven |

### Method

| Content | File |
|---|---|
| Choosing the depth models (24 models, AerialMetric Oblique + Decoupled, MoGe-2-Aerial #1) | `01_aerialmetric_depth_benchmark/` report |
| Depth maps on VisDrone (step 5) | `VD/results_depth/qc/` |
| Baseline (Mahdia's YOLO D04 + ByteTrack + GMC) | decision file, "Setting" in the supervisor summary; `VD/results/FULL_REPORT.md` §1 |
| Depth in the tracker: designs v1 / v2 / v3 | decision file, step 7 sections |
| Collision-risk rule (image plane, t\*, gap) and the final **rule v5** | decision file, sections "Step 10" and **"Video rule v5 — audit result and decision"** |
| Blind manual audit protocol | decision file, step 10b (A1–A10) |
| Range filter (ignore objects beyond 60 m) | decision file, step 10c (RF1–RF8) |
| Exact settings | `VD/code/configs/` (`risk_v4_*.yaml`, `risk_v5b_*.yaml`, `range_filter.yaml`, `final_testdev*.yaml`) |

### Results — tables (LaTeX, ready to `\input`)

| Table | File | Claim it supports |
|---|---|---|
| Depth quality on ground-truth boxes | `VD/results/tables/depth_quality_gt_tracks.tex` | depth separates ~75–85% of neighbouring objects |
| Tracking on val, best per design / model | `VD/results/tables/tracking_val_best.tex` | no gain with GMC; gain without GMC |
| Tracking 2 × 2 on test-dev, with 95% CIs | `VD/results/tables/tracking_testdev_2x2.tex` | depth helps only without camera-motion correction |
| Collision-risk audits (all rules incl. v5), with 95% CIs | `VD/results/tables/risk_audits.tex` | false-alarm rates; depth gate does not generalise |
| Range filter | `VD/results/tables/risk_range_filter.tex` | 60 m filter removes false alarms, beats box size |

### Results — figures (PDF for the paper)

| Figure | File | Message |
|---|---|---|
| Depth separation of neighbours | `VD/results/figures/fig_depth_separation.pdf` | step 6: depth carries usable information |
| Depth weight vs HOTA / ID switches, with vs without GMC | `VD/results/figures/fig_depth_weight_val.pdf` | depth only has room without GMC |
| Tracking 2 × 2 on test-dev | `VD/results/figures/fig_tracking_2x2_testdev.pdf` | main tracking result |
| Depth gate, val vs test-dev | `VD/results/figures/fig_gate_val_vs_testdev.pdf` | gate fails on new videos |
| False-alarm rate per audit | `VD/results/figures/fig_risk_false_alarms.pdf` | risk rules ~73–96% false alarms |
| Range filter | `VD/results/figures/fig_range_filter.pdf` | 60 m filter works |
| **Depth gate vs range filter vs box size** | `VD/results/figures/fig_gate_vs_range.pdf` | "is it far?" works, "same depth?" does not |
| Video snapshots v3 → v5 | `VD/results/animations/*_snapshot.png` | qualitative example / teaser |

### Results — details and per-step numbers

| Step | Folder (under `VD/results/`) |
|---|---|
| 7 (with GMC, val) | `step7/`, `step7_v2/`, `step7_v3/` |
| 9 (test-dev, with GMC) | `step9/` |
| 8a (without GMC) | `step8a/`, `step8a_v1/`, `step8a_v2/`, `step8a_v3/`, `step8a_testdev/` |
| 10, rule v2 | `step10/val/` |
| 10, rule v3 + audits + two-wheeler audits | `step10_v3/val/`, `step10_v3/test-dev/` |
| 10c range filter | `step10_range/` |
| **Final rule v5 audit** | `step10_v5b/val/audit_v5b/`, `step10_v5b/test-dev/audit_v5b/` |
| Steps 5–6 | `VD/results_depth/qc/`, `VD/results_depth/step6/` |

### Discussion and limitations

| Content | File |
|---|---|
| Limitations list | decision file (supervisor summary) and `UPDATE_REPORT.md`, last section |
| Annotator agreement (kappa / % per audit) | the `audit_report.md` files in each audit folder |
| Why MoGe-2-Aerial is used for the range filter and DA3 Mono / UniK3D for tracking | decision file, steps 6 and 10c |

## Not on GitHub (too big) — in Google Drive `UAV_Archive/`

Depth maps, VisDrone frames, tracking runs, risk caches, audit clips and old videos, AerialMetric raw results, handover
zips. Only needed to **re-run** experiments, not to write the paper. To restore: download the zip and unzip it into
`C:\Users\User\Downloads\UAV Download\`.
