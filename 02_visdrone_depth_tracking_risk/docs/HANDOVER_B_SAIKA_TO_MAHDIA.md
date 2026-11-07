# Handover B — Saika → Mahdia (7 Nov 2026)

Everything from my part (steps 4–11: depth on VisDrone, depth in tracking, collision risk) that you need for **step 12
(altitude split), step 13 (UAVDT, hard cases, speed) and step 14 (Python package)**.
The full story — every decision, problem and fix — is in **`VISDRONE_DEPTH_DECISIONS.md`** (start with the one-page
*Supervisor summary* at the top). The depth-model choice is in **`AERIALMETRIC_DEPTH_DECISIONS.md`**.

## 1. Main results in one table

| Question | Answer (VisDrone) |
|---|---|
| Depth in ByteTrack + GMC (your locked tracker) | **no gain** on val or test-dev (3 designs incl. the published DepthMOT / SparseTrack cascade) |
| Depth in ByteTrack **without** GMC | **small gain** on test-dev: v2 +0.10 HOTA, +0.19 IDF1 (significant), −64 ID switches |
| Collision risk (rule v3, image plane) | ~85% false alarms (vehicle pairs), 71–80% (two-wheeler pairs) — manual audits by both of us |
| Depth **gate** (depth difference of the two objects) | removes false alarms on val but **also 38% of real conflicts on test-dev → not used** |
| Depth **range filter** (ignore objects farther than 60 m, MoGe-2-Aerial) | **26% (val) / 58% (test-dev) of false alarms removed, 5% / 11% of real conflicts lost; better than a box-size rule → used in the final video (v5)** |

## 2. What is in the zip (`handover_B_saika.zip`)

| Folder | Contents |
|---|---|
| `code/scripts/` | depth tracker (`depth_trackers.py`), runners `17`–`27` (tracking with depth, grids, test-dev, risk rule, audit kit, audit scoring, summary, video, paper outputs, range filter) — your scripts (13, 14, custom_trackers, mot_common, runlog, gpu_guard) are included unchanged |
| `code/configs/` | every setting used (grids, risk rules v3 / v4, test-dev, range filter, final video, paper) |
| `code/viz/` | `paper_style.py` (Training Guide §18 style) |
| `code/depth_on_visdrone/` | how the depth maps were made (`vd.py`, `visdrone/*.py`, `configs/visdrone.yaml`) **plus the depth-model loaders it imports** (`config.py`, `common.py`, `models/*.py`, `configs/models.yaml`, `configs/pinned_revisions.yaml` from `D:\AerialMetric_Bench`) — reuse it for UAVDT |
| `results/` | paper tables (`.tex/.csv/.md`), figures (`.pdf/.png` + `data/`), `LEDGER.md` (every figure / table → its source), `summary/environment.json`, all step reports and grid / per-sequence CSVs, audit samples + labels (no clips) |
| `results_depth/` | step 5 quality checks (`qc/`) and step 6 depth-on-ground-truth results (`step6/val`, `step6/train`: reports, tables, figures) |
| `docs/` | `VISDRONE_DEPTH_DECISIONS.md`, this handover |

**Not in the zip (too large; ask me if you need them):** depth maps `D:\VisDrone_Depth\depth\` (val + test-dev ≈ 10 GB),
tracking runs `D:\UAV_Tracking\runs\` (≈ 1.5 GB), the videos (`results\animations\`, ≈ 200 MB), the audit clips.

## 3. What each of your steps needs

**Step 12 — altitude split (VisDrone)**
- Per-video results to split by altitude group:
  - tracking: `results/step9/per_sequence_testdev.csv` (with GMC) and `results/step8a_testdev/per_sequence_testdev.csv`
    (without GMC) — columns `sequence, HOTA, IDF1, IDSW, AssA, run, protocol`;
  - risk: `results/step10_range/events_with_distance_*.csv` (per event: video, label, distances, sizes) and the audit
    `sample.csv` + `labels_*.csv` files.
- The question to answer: does depth (tracking gain, range filter) help more at some altitudes? Use the same baselines.

**Step 13 — UAVDT (and hard cases)**
- **No re-tuning** — use exactly these settings:
  - tracking with depth: the val-chosen settings in `configs/final_testdev.yaml` (with GMC) and
    `configs/final_testdev_8a.yaml` (without GMC);
  - risk: rule v3 (`configs/risk_v3.yaml`) + range filter **60 m, MoGe-2-Aerial**; video = v5 settings
    (`configs/final.yaml`, `video:` section).
- Depth maps for UAVDT: only **MoGe-2-Aerial, UniK3D, DA3 Mono**, with `code/depth_on_visdrone/` (needs a UAVDT index like
  `visdrone_index.csv`); ≈ 2.5–3 h on the RTX 5060 for ~16,600 frames.
- UAVDT has real **altitude / weather labels** → report results per label (decided in advance).
- Risk on UAVDT: vehicles only; the same audit kit works (`22_audit_kit.py`, `23_audit_score.py`) for a small blind audit.
- Hard cases worth a look: `uav0000201_00000_v` (depth hurts tracking most), `uav0000305_00000_v` (neighbouring cars at the
  same depth), `uav0000088_00290_v` (biggest tracking gain without GMC).
- Speed: depth ms / frame from `D:\VisDrone_Depth\records\full\*.jsonl` (MoGe-2-Aerial ≈ 450 ms, UniK3D ≈ 340 ms, DA3 Mono
  ≈ 230 ms incl. reading / saving), tracker FPS in the evaluation summaries.

**Step 14 — Python package — known deviations from the Training Guide to fix while packaging**
- §6: from step 7 on, paths are written in YAML configs / notebook cells instead of `.env`;
- §8: step 7–10 scripts print log lines without timestamps;
- §14: the step 7–10 scripts do not save per-run metadata (git commit, command, start / end time) — `environment.json`
  was recorded afterwards.

## 4. For the package (step 14): two things outside the zip

- **External model code:** some loaders call code outside the project — the FYP loader file
  (`D:\Depth_Algo_Comparison\100VD Depth Algo Comparison\run_depth.py`) and the AerialMetric repository for MoGe-2-Aerial
  (`D:\repos\AerialMetric`, incl. `_aerial_deps`). Ask Saika for copies if the package must run the depth stage itself.
- **Three Python environments:** depth models run in the system Python 3.12 (MoGe-2-Aerial, UniK3D) and in `D:\envs\da3`
  (DA3 Mono); tracking / evaluation / risk run in `D:\envs\track` (BoxMOT 25.0.0, TrackEval). The package must either run
  each stage in its own environment (as `visdrone/runner.py` and the notebooks do) or merge them after checking versions.

## 5. Limitations to keep in every write-up
- Real conflicts are few (17–37 per split); annotator agreement kappa 0.55 (val) / 0.15 (test-dev); two-wheeler audit by one
  annotator only.
- The 60 m range filter was chosen on val and checked on test-dev labels that had been seen before → UAVDT is the real check.
- Risk is measured in the image plane (VisDrone has no calibration); the v4 / v5 video rule itself was not audited.
