# UAV Experiments — depth-aware tracking and collision risk on drone video

Private research repository: code, settings, results and reports of the UAV project (monocular depth + YOLO + ByteTrack
tracking + geometric collision risk on VisDrone drone video). Each stage of the project has its own numbered folder.

| Folder | Stage | Status |
|---|---|---|
| [`01_aerialmetric_depth_benchmark/`](01_aerialmetric_depth_benchmark/README.md) | choosing the monocular depth model: 24 models (25 runs) benchmarked zero-shot on AerialMetric (real drone images with metric depth ground truth) | ✅ done |
| `02_...` | depth on VisDrone, depth-aware tracking, collision risk | next |

**Files and how they connect:** [`FILE_STRUCTURE.md`](FILE_STRUCTURE.md).

## Stage 01 in short

- **Best model: MoGe-2-Aerial** — first on both AerialMetric subsets: AbsRel after scale + shift alignment **0.016**
  (Decoupled) and **0.030** (Oblique), and correct metric scale on average (ground truth / prediction 1.01).
- Aerial training mainly fixes the metric scale: raw metric AbsRel 0.370 → **0.127** on the held-out Decoupled flights.
- Most ground-trained metric models predict drone scenes 4–42× too close; all are systematically too close.
- Per-image metres stay uncertain (only about half of the images within ±10% scale), so depth is used for
  consistency between objects and frames in the tracker, not as exact distance.
- Proposed models for VisDrone: MoGe-2-Aerial, UniK3D, DA3 Mono.

Full method, settings, every decision and all results: [`01_aerialmetric_depth_benchmark/README.md`](01_aerialmetric_depth_benchmark/README.md).

## Rules followed

All experiment code follows the supervisor's Training Guide: modular code (notebooks only write and start the code),
YAML configs, machine paths in `.env`, resumable at item level, smoke test + kill-and-resume test before long runs,
per-image results saved, figures and tables generated from saved results, pinned model versions.

## Not in this repository (and why)

| What | Why | Where |
|---|---|---|
| AerialMetric images and depth maps | licence: academic use, do not re-upload | Hugging Face `Kuiee/AerialMetric-ECCV2026` |
| 256 px predictions, ground-truth cache (`*.npz`) | too large for git; regenerable | local PC (`D:\AerialMetric_Bench\results`) |
| Model weights | downloaded from each model's official source | Hugging Face / torch hub caches |
| `.env` | private paths of one PC | copy `code/.env.example` to `code/.env` and edit |

Figures 6 and 8 contain AerialMetric photos: fine in this private repository; check the dataset licence before making it public.
