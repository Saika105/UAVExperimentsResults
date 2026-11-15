# AerialMetric depth benchmark — decision log

*Started 24 Oct 2026. Every choice made for this benchmark is written here with its reason.
Update this file whenever a decision changes (see "Change log" at the bottom).*

---

## 0. COMPLETE MODEL LIST (start here)

This section is the single source of truth for which models are compared and which are not.
Sections 4–5 give the background. **"How we know"** says where each fact comes from:
FYP = tested in your FYP driving benchmark · paper / HF = checked on the official paper or Hugging Face page ·
memory = from Claude's knowledge, **to be confirmed** in the smoke test.

### 0a. Models we COMPARE (24, plus aerial candidates)

| # | Model | Type | Checkpoint | Why it is in | Status |
|---|---|---|---|---|---|
| 1 | MoGe-2-Aerial | metric, **aerial-trained** | AerialMetric hub, `moge2-aerial` (LoRA on MoGe-2) | the only released aerial-trained depth model | HF verified; new loader needed |
| 2 | Metric Anything (point map) | metric | `yjh001/metricanything_student_pointmap` | best model in the FYP | FYP loader works |
| 3 | FoundationGeo 1.1 | metric | `mxliu-hku/FoundationGeo-1.1` | 2nd in the FYP | FYP loader works |
| 4 | UniDepth V2 | metric | `lpiccinelli/unidepth-v2-vitl14` | 3rd in the FYP; also run **with** camera | FYP loader works |
| 5 | UniK3D | metric | `lpiccinelli/unik3d-vitl` | different camera model from UniDepth; also run **with** camera | FYP loader works |
| 6 | Depth Pro | metric | `apple/DepthPro-hf` | estimates its own focal length; sharp edges | FYP loader works |
| 7 | MoGe-2 | metric | `Ruicheng/moge-2-vitl-normal` | base of #1: 1 vs 7 = what aerial training adds | FYP loader works |
| 8 | MoGe-3 | metric | `Ruicheng/moge-3-vitl` | newer than MoGe-2 but did worse in the FYP, so both kept | FYP; Linux / Colab only |
| 9 | MapAnything | metric | `facebook/map-anything` | different (multi-view) design | FYP loader works |
| 10 | ZoeDepth NK | metric | `Intel/zoedepth-nyu-kitti` | only ZoeDepth version; short-range design (flagged) | FYP loader works |
| 11 | DA3 Nested | metric | `depth-anything/DA3NESTED-GIANT-LARGE` | Depth Anything 3's photo-only metric model | FYP; needs DA3 environment, > 8 GB (slow) |
| 12 | VDA Metric | metric, video | `depth-anything/Metric-Video-Depth-Anything-Large` | video model (single frame here; real test on VisDrone) | FYP; > 8 GB (slow) |
| 13 | Marigold v1.1 | relative | `prs-eth/marigold-depth-v1-1` | diffusion-based design | FYP loader works |
| 14 | DA3 Mono | relative | `depth-anything/DA3MONO-LARGE` | fast and strong relative model | FYP; DA3 environment |
| 15 | PXDepth | relative | `yuanzhy29/PXDepth` | different design (log-depth) | FYP loader works |
| 16 | Online VDA | relative, video | `FriedFeid/oVDA` (`oVDA_c16`) | very light video model | FYP loader works |
| 17 | VDA | relative, video | `depth-anything/Video-Depth-Anything-Large` | video model | FYP; > 8 GB (slow) |
| 18 | Pixel-Perfect Depth | relative | `gangweix/Pixel-Perfect-Depth` | pixel-space diffusion design | FYP loader works (slow) |
| 19 | MiDaS 3.1 | relative | `Intel/dpt-beit-large-512` | classic reference; newest MiDaS | FYP loader works |
| 20 | Monodepth2 | relative | `mono_640x192` | self-supervised; fastest (33 ms) | FYP loader works |
| 21 | Depth Anything V2 | relative | `depth-anything/Depth-Anything-V2-Large-hf` | baseline named in the team's project plan | FYP loader works |
| 22 | Metric3D v2 | metric, **needs camera** | official Metric3D v2 (ViT-L) | fair for a real drone with a known camera | memory; new loader needed |
| 23 | DA3 Metric | metric, **needs camera** | `depth-anything/DA3METRIC-LARGE` | same reason | memory; new loader needed |
| 24 | DepthART metric | metric, **needs camera** | to confirm | same reason | memory; checkpoint to confirm in smoke test |

**Aerial candidates — join only if weights can be downloaded (you are checking 1–3):**

| Model | Paper | What to check |
|---|---|---|
| DAPM | arXiv 2607.21438 (2026) | weights link in `github.com/ThisIsLT/DAPM` |
| RMTDepth | *Remote Sensing* 17(19):3372 (2025) | "Data Availability Statement" in the paper |
| AerialNet | PReMI 2025, LNCS 16357 | code link in the paper |
| GraphDepth (same author as AerialNet) | arXiv 2605.10251 | code link in the paper |
| Madhuanand et al. (oblique UAV video) | ISPRS J. 2021 | code link in the paper |

### 0b. Models we do NOT compare, and why

**Older version of a model we keep (successor rule, section 4b):**

| Model | Replaced by | Reason |
|---|---|---|
| Depth Anything V1 | Depth Anything V2 | same structure, V2 better | 
| Depth Anything V1 Metric | DA3 Nested / DA3 Metric | same structure line, newer versions kept |
| Depth Anything V2 Metric Outdoor | DA3 Nested / DA3 Metric | same network as DA2, only re-trained for ≤ 80 m driving scenes |
| MoGe-1 | MoGe-2 | same family; MoGe-2 adds metric scale and was better |
| Marigold v1.0 | Marigold v1.1 | same structure; v1.1 better and faster (FYP) |
| Metric Anything depth-map student | Metric Anything point map | same project and backbone; only adds a focal-length input |
| UniDepth V1 | UniDepth V2 | same structure, V2 better |
| Metric3D v1 | Metric3D v2 | same structure, v2 better |
| DPT | MiDaS 3.1 | DPT is the network inside MiDaS 3.x; MiDaS 3.1 is its newest version |
| AdaBins | ZoeDepth | same first author; ZoeDepth continues the bin design |
| Lotus-2 | — | successor of Lotus, but needs ≥ 40 GB GPU (FYP) |

**Cannot run (verified):**

| Model | Reason | How we know |
|---|---|---|
| ZoeDepth KITTI | broken checkpoint (output ~7× too small, reproduced with the official pipeline) | FYP |
| BokehDepth | needs a 12B gated model, does not fit 8 GB | FYP |
| StableDPT | no public code or weights | FYP |
| DVD | video-diffusion model, does not fit 8 GB | FYP |
| InfiniDepth | runs MoGe-2 inside itself, not an independent model | FYP |
| TanDepth | not a depth model: rescales another model using satellite elevation + GPS pose + camera | paper |
| AerialMetric-finetuned DA2 / UniDepth V2 / Depth Pro | not in the official release (only `moge2-aerial`) | HF |

**Not a monocular depth model (from the AI-generated list):**

| Model | Reason | How we know |
|---|---|---|
| DepthLab | fills in missing parts of a depth map: needs depth as input, not just a photo | memory |
| NeRF-Supervised Depth | trains **stereo** (two-camera) networks, not single-image depth | memory |
| 3D Ken Burns | depth for photo animation (2019); outdated for this task | memory |
| WildUAV | a dataset, not a model | paper / GitHub |

**Old models (choice, can be added back if the supervisor wants):**
DORN (2018), BTS (2019), FastDepth (2019), LeReS (2021), DiverseDepth (2020), GLPDepth (2022), PixelFormer (2023),
NeW CRFs (2022), P3Depth (2022). Each was trained on one dataset (KITTI or NYU), and the field moved to the large
zero-shot models above. Their "Metric" entries in the AI list are the same models, not separate ones.

**Possible additions, not decided (newer models that may fit; check before adding):**

| Model | Why it might be added | How we know |
|---|---|---|
| Lotus (v1) | diffusion-based; the successor Lotus-2 can't run, so v1 might be the usable version | memory |
| Marigold-E2E-FT | end-to-end fine-tuned Marigold, single step (fast) | memory |
| DepthFM | flow-matching (generative) relative model | memory |

**Names with a suggested source (sources supplied by the user on 24 Oct, from another AI; each is a "closest match", not the named model):**

| Name in the AI list | Suggested source | Decision |
|---|---|---|
| UAV-Depth / DroneDepth | Shimada et al., *Pix2Pix-Based Monocular Depth Estimation for Drones with Optical Flow on AirSim*, Sensors 2022 (doi 10.3390/s22062097) | **not used (checked 24 Oct)** — (1) input is the photo PLUS an optical-flow map from consecutive frames, so it is not single-image depth; (2) trained and tested only on the AirSim simulator; (3) no public code or weights found. Revisit only if a weights link turns up |
| Aerial-Anything | Depth Anything (CVPR 2024) | **already covered** — Depth Anything V2 and DA3 are compared; V1 dropped by the successor rule |
| Plade-Embed | P3Depth (CVPR 2022) | **already listed** under "old models" (single-dataset, can be added back) |
| Nerfies Depth | NeRF-inspired depth refinement for multi-view stereo (J. Imaging 2024) | **not used** — multi-view stereo, not single-image depth |
| NLDAS | North American Land Data Assimilation System (hydrology) | **not used** — soil-moisture depth, not image depth estimation |

---

## 1. Goal

Pick the depth models that will be plugged, **zero-shot**, into the locked UAV tracker (YOLO26s D04 → ByteTrack + GMC on VisDrone-MOT).
Deliverable for the tracking teammate: 3 models with AerialMetric scores (AbsRel, RMSE, δ1), FPS, exact checkpoint + revision,
metric vs relative, and whether camera intrinsics are needed.

This benchmark is **not** a copy of the FYP driving benchmark. It reuses the model runner (`run_depth.py`) but changes the
data loading, scoring, model list and depth range (see sections 4–6).

---

## 2. Disk space on D:

| Item | Size | Note |
|---|---|---|
| Archives (copy from Drive) | **≈ 13.1 GB** | Oblique-norm 2.34 + Decoupled-norm 10.43 + Decoupled metadata 0.31 + masks ≈ 0 |
| Unpacked Oblique (1,397 samples) | ≈ 5–9 GB (estimate) | dense float depth compresses well in .xz, so unpacked is ~2–3× bigger |
| Unpacked Decoupled (4,625 samples) | ≈ 20–35 GB (estimate) | same reason |
| Model weights for the shortlist | ≈ 15–20 GB | 0 extra if the existing `C:\Users\Saika\.cache\huggingface\hub` is reused / moved |
| Results | < 1 GB | per-image CSVs + small previews only; full-resolution predictions are NOT saved |
| **Plan for** | **≈ 55–70 GB free** | archives can be deleted after unpacking (Drive keeps the original) |

**Get the exact unpacked size before unpacking** (reads the archive index, takes seconds, unpacks nothing):

```
xz -l --verbose "D:\AerialMetric_Dataset\1_Oblique\AerialMetric-Oblique-norm.tar.xz"
xz -l --verbose "D:\AerialMetric_Dataset\2_Decoupled\AerialMetric-Decoupled-norm.tar.xz"
```

Look at the "Uncompressed" value. (Run in Ubuntu, Git Bash, or WSL; Windows `cmd` has no `xz`.) Replace the estimates
above with the real numbers.

**Space saver if needed:** Decoupled can be unpacked, scored, then deleted, since the archive stays on Drive.

---

## 3. Which subset is the main test (decided 24 Oct after checking the file list)

**What our copy contains** (from `checks/SUMMARY.csv` and the Oblique file list):

| Subset | Samples | Scenes | GT depth range | Masks | Notes |
|---|---|---|---|---|---|
| Oblique | 1,397 | 48 | 23 m to 1,000,000 m (!) | 459 mask files | some depth maps are a different size from their photo |
| Decoupled | 4,625 | controlled flights | 29–340 m | 758 mask files | all sizes match |

Layout per sample: `Oblique-norm/<scene>/<40-character id>/image.jpg`, `depth.npy`, `meta.json`.

**Is our Oblique the training data? Almost certainly not, but it's not fully "unseen" either.**
- It is too small to be the training set: 1,397 images, while the paper has 52K real training-scale pairs.
- It has 48 scene folders, while the dataset page describes the training Oblique set as 25 scenes.
- BUT several scene names (longhua, polytech, yingrenshi, lfls2, Artsci, ODM1/2/6) also appear in the dataset's demo and
  training scenes. So these are most likely **held-out images from places the aerial model has already seen**.

**Decision:**
- **Oblique = main test** (as the README says): its ground truth comes from LiDAR / meshes, which is the most trustworthy.
- **MoGe-2-Aerial is marked "seen these locations during training"** in every Oblique table. It can still be reported,
  but it must not be ranked against the zero-shot models as if conditions were equal.
- **Decoupled = second test and the fair test for MoGe-2-Aerial** (it is in the official Test-Split), plus the
  altitude / pitch / FOV breakdowns.

Both subsets are reported separately (different ground-truth sources: LiDAR / mesh vs photogrammetry).

---

## 4. Depth models we USE (expanded 24 Oct — previous 11-model list replaced)

**Rule change:** the benchmark now runs **every model that runs**. Speed, maximum range and "needs camera intrinsics"
are no longer reasons to drop a model; they are reported as columns. Filtering happens only at the end, when the
3 models for the tracker are picked (section 4f). Reason: the comparison itself should be broad; only the tracker needs
fast, photo-only models.

**Status words used below:**
- **verified** = checked against the official source (paper, repo or Hugging Face page)
- **NOT VERIFIED** = not checked properly yet; nothing is claimed about it until it is

### 4a. Aerial-trained models (checked 24 Oct, entry by entry)

| # | Model | Paper | Code / weights | Status |
|---|---|---|---|---|
| 1 | **MoGe-2-Aerial** | AerialMetric, ECCV 2026 (arXiv 2606.29716) | weights in the official dataset hub (`moge2-aerial`, LoRA) | **USE** — verified |
| 2 | **DAPM** (UAV depth from any height / pitch / roll / FOV) — *new candidate, not in the AI list* | arXiv 2607.21438, July 2026 | paper says code + data at `github.com/ThisIsLT/DAPM`; the author's Hugging Face page shows a dataset (UAPD) but **no public model yet** | **CHECK** — open the GitHub repo and look for a weights / checkpoint link |
| 3 | **RMTDepth** (oblique UAV video, self-supervised) | Zeng et al., *Remote Sensing* 17(19):3372, 2025 | no public repo found by search | **CHECK** — the paper's "Data Availability Statement" says whether code / weights are shared |
| 4 | **AerialNet** (ViT + GraphSAGE, UAV) | Narayan et al., PReMI 2025, Springer LNCS 16357 | no code found by search. Same first author also has **GraphDepth** (arXiv 2605.10251, trained / tested on WHU Aerial); no code found either | **CHECK** — look for a code link in the paper; otherwise ask the author |
| 5 | Self-supervised depth from oblique UAV videos — *new candidate* | Madhuanand, Nex, Yang, ISPRS J. 2021 (UAVid) | not checked yet | **CHECK** |
| 6 | "WildUAV-trained models" | WildUAV is a **dataset** (Florea et al., ICCP 2021; `github.com/hrflr/wuav`), not a model | no specific model identified | **not a model** — drop unless a specific model trained on it is named |
| 7 | "UAV-Depth", "DroneDepth", "Aerial-Anything" | no paper or repo found by two separate searches | — | **no source found** — drop unless someone provides a source |

Rule: a model joins the benchmark only when its weights can actually be downloaded. If weights are not public, it is listed
in the paper's related work with that reason, not run.

### 4b. Successor rule (set by the user, 24 Oct)
- If a newer version has **the same structure** and is just an improvement, keep **only the newest** version.
- If the structure is **clearly different**, or the older version **might do better** (e.g. it did better in the FYP benchmark), keep both.

| Family | Kept | Dropped | Reason |
|---|---|---|---|
| Depth Anything | V2 (relative), DA3 Mono, DA3 Nested, DA3 Metric (camera) | **V1**, **V2 Metric Outdoor** | V1 → V2: same structure, V2 better. V2 Metric Outdoor: same network as V2, only re-trained for ≤ 80 m driving scenes; the metric line continues in DA3. DA2 vs DA3 kept both: DA3 is a different design, and DA2 is the baseline named in the project plan |
| MoGe | MoGe-2, MoGe-3 | **MoGe-1** | MoGe-1 → MoGe-2: same family, MoGe-2 adds metric scale and was better. MoGe-3 kept despite being newer: it did **worse** than MoGe-2 in the FYP (0.183 vs 0.171), so both stay. MoGe-2 is also the base of MoGe-2-Aerial |
| Marigold | v1.1 | **v1.0** | same structure; v1.1 better (0.276 vs 0.285) and faster in the FYP |
| Metric Anything | point-map student | **depth-map student** | same project and backbone; the depth-map version only adds a focal-length input |
| UniDepth | V2 | V1 (already dropped) | same structure, V2 better |
| UniDepth V2 vs UniK3D | both | — | same authors, but UniK3D uses a different camera model (built for unusual lenses / angles) |
| Video Depth Anything | VDA (relative) + VDA Metric | — | not versions: two output types of the same release |
| Metric3D | v2 (camera) | v1 (already dropped) | same structure, v2 better |

### 4c. Final list: 24 models (+2 extra camera runs, + aerial candidates if weights are public)

**Aerial-trained (1):** MoGe-2-Aerial

**Metric, photo-only (11):** Metric Anything (point map), FoundationGeo 1.1, UniDepth V2, UniK3D, Depth Pro, MoGe-2, MoGe-3,
MapAnything, ZoeDepth NK, DA3 Nested, VDA Metric

**Relative, photo-only (9):** Marigold v1.1, DA3 Mono, PXDepth, Online VDA, VDA, Pixel-Perfect Depth, MiDaS 3.1, Monodepth2,
Depth Anything V2

**Need camera intrinsics (3):** Metric3D v2, DA3 Metric, DepthART metric
**Extra runs (not extra models):** UniDepth V2 *with* camera, UniK3D *with* camera

**Aerial candidates (0–4):** DAPM, RMTDepth, AerialNet / GraphDepth, Madhuanand 2021 — only if weights are public (section 4a)

Notes:
- MoGe-2 vs MoGe-2-Aerial shows exactly what aerial training adds.
- Video models (VDA, VDA Metric, Online VDA) run on single photos here, marked "video model, single frame";
  their real test is on VisDrone video (section 7).
- ZoeDepth NK is built for short range (≤ 80 m); kept as the only ZoeDepth version, flagged in results.

### 4d. Totals
**24 models** (1 aerial + 20 photo-only + 3 camera), up to 28 with aerial candidates.

### 4e. Run time
Most models take 0.1–0.8 s per image (~10–80 min for all 6,022 images). Very slow ones (VDA, DA3 Nested, MoGe-3,
Pixel-Perfect Depth: 3–6 s per image) would take 5–10 h each, so they run on all of Oblique plus a fixed, balanced subset
of Decoupled, stated in the results.

### 4f. Picking the 3 models for the tracker (after the benchmark)
Only here are the tracker rules applied: photo-only (no intrinsics), fast enough, fits 8 GB, and best aligned accuracy.

---

## 5. Depth models we do NOT use, and why (only verified reasons)

| Model | Reason | How it was verified |
|---|---|---|
| TanDepth | not a depth model: rescales another model's output using satellite elevation data + GPS pose + intrinsics | paper (arXiv 2409.05142) |
| AerialMetric-finetuned DA2 / Depth Pro / UniDepth V2 | not in the official release (only `moge2-aerial` weights are listed); can ask the authors | official dataset hub page |
| ZoeDepth KITTI | broken checkpoint (output ~7× too small, reproduced with the official pipeline) | FYP smoke test |
| BokehDepth, Lotus-2 | hardware: need 12B gated model / ≥ 40 GB GPU | FYP smoke test |
| StableDPT | no public code or weights | FYP smoke test |
| DVD | video-diffusion model unlikely to fit 8 GB | FYP decision |
| InfiniDepth | runs MoGe-2 internally (not independent) | FYP decision |
| Old models: DORN, BTS, AdaBins, FastDepth, GLPDepth, PixelFormer, NeW CRFs, LeReS, DiverseDepth, DPT, UniDepth V1, Metric3D v1 | **choice, not a technical block:** each was replaced by a newer model from the same group that is in the list. Can be added if the supervisor wants them | FYP decision |
| "Plade-Embed", "Nerfies Depth" (from the AI-generated list) | **NOT VERIFIED** — need a source before deciding | — |

---

## 6. How models are scored

| Setting | Decision | Why |
|---|---|---|
| Pixels scored | valid GT (`finite`, `> 0`, **`< 1,000 m`**) and NOT under the moving-object mask | README rule; GT on moving objects is unreliable |
| Fake "1,000,000 m" values | treated as **no ground truth** | Oblique's max of 1,000,000 m is a placeholder for sky / empty pixels, not a real distance; keeping it would wreck RMSE |
| Depth map ≠ photo size | the model's prediction is resized (bilinear) to the **ground-truth** size before scoring | some Oblique samples differ in size; the GT grid is the reference, never the other way round |
| Images without a mask file | scored with no pixels masked, and counted in the results | only 459 of 1,397 Oblique (758 of 4,625 Decoupled) images have a mask; most likely the others contain no moving objects — to be confirmed when unpacked |
| Depth range | clip predictions and GT to **1,000 m** | drones at 80–120 m see far beyond the 80 m driving limit |
| Metrics | AbsRel, RMSE, δ1 (+ δ2, δ3) | AerialMetric standard |
| **Raw score** | metric models as they come out | "is the scale right?" |
| **Aligned score** | every model, after per-image least-squares scale + shift fit to GT (in the model's own output space; disparity models fitted in inverse depth) | "is the shape right?" — this is what the tracker actually uses, because it normalises depth to 0–1 |
| Camera | metric models scored **without** intrinsics (main); UniDepth V2 and UniK3D also **with** intrinsics (extra column) | VisDrone has no intrinsics, so the no-camera score is the one that predicts VisDrone performance |
| Input size | each model's own default processing resolution, recorded in the results | forcing one size hurts some models unfairly |
| Breakdowns (Decoupled) | altitude 80 / 120 m, pitch −90 / −75 / −60 / −45°, FOV 63 / 83° | tells whether a model breaks in top-down shots (common in VisDrone) |
| Speed | median ms per image, batch 1, first 5 images dropped as warm-up, GPU-synchronised, on the RTX 5060 | teammate's FPS numbers come from an RTX 3050; mark ours as a different GPU |
| Ranking | aligned AbsRel on the main subset first, then δ1, with speed as a tie-breaker | the tracker uses depth shape, not metres |

---

## 7. Deferred to the VisDrone stage (not part of AerialMetric)

These need real video and real boxes, which AerialMetric can't provide:
- Video models (Video Depth Anything Small, Online VDA) vs the 3 picked models.
- Where to read depth in a box: bottom-centre vs centre vs bottom strip vs whole-box median.
- Raw vs smoothed depth (EMA strengths, rolling median).
- Measured on VisDrone val **GT** boxes/IDs: frame-to-frame stability and separation of nearby objects.

---

## 8. Open items

- [ ] Run `xz -l` and replace the size estimates in section 2.
- [x] Check whether our Oblique copy is train or test data (section 3): held-out images, but from partly seen locations.
- [x] Confirm the real file layout (section 3).
- [ ] Check how the mask files are named and matched to images (after unpacking).
- [ ] Check what the Oblique size mismatches look like (how many samples, which scenes).
- [ ] Download MoGe-2-Aerial base weights and record the exact file + revision.
- [ ] Set `HF_HOME=D:\hf_cache` and `TORCH_HOME=D:\torch_cache` before any new download.

---

## 9. Download check and smoke test (decided 24 Oct)

**Download check:** every archive's SHA-256 is compared with the official manifest your friend saved (`proof\_download_manifest.json`).
Matching size alone is not enough; a fingerprint match proves the file is identical to the official one.

**Unpack layout:** each archive goes to its own folder (`D:\AerialMetric_Data\<archive short name>\`), so the code always knows
which subset a file came from, whatever the folder names inside the archive are.

**Smoke test: yes, before any full run.** Reason: lesson 2 of the FYP benchmark — a wrong wrapper rarely crashes, it gives wrong numbers.
- **Unit = images, not videos.** AerialMetric has single photos, not videos.
- **12 images:** 6 Oblique from 6 different scenes (mixing the big UrbanScene-style scenes, an ODM scene and a
  HK / AM `interval5` scene) + 6 Decoupled covering pitch −90° and −45° at both altitudes.
- **Per model it checks:** loads; runs on all 12; output size; ms per image and peak GPU memory; and four automatic flags:
  depth upside-down (negative correlation with GT), very low correlation (resize / crop bug),
  raw scale far from 1 (metric models only — expected to be large on aerial images, so it is reported, not failed), NaN / inf share.
- Only models that pass go into the full run. Failures are written down with their reason (section 5).
- The smoke test is written **after** the data check report, because it depends on the mask naming and size mismatches found there.

---

## 10. Supervisor's Training Guide is the rulebook (from 24 Oct)

All code for this benchmark follows the supervisor's *Training Guide — Engineering Rules for ML / CV Experiments*.
Where a guide rule and an earlier choice differ, the guide wins. What it changes:

| Guide rule | What it means here | Change from before |
|---|---|---|
| §1 Modularity | code split into modules: `config.py`, `data/` (index, loading), `models/` (one registry of all depth loaders), `eval/` (run, score), `scripts/` (runner, figures) | Cells 0–3 were all-in-notebook; the notebook now **writes** these modules with `%%writefile` (as the FYP Cell 2 did), so code is still given cell by cell |
| §5 YAML configs | every model = one entry in `configs/models.yaml` (checkpoint, **pinned revision**, type, needs-camera); every run = a YAML file; resolved config + git commit + versions saved with each result | settings were in Cell 0 |
| §6 Paths | all paths from `.env` → `config.py`; data and HF cache on the big disk | paths were hard-coded in Cell 0 |
| §3 Resumability | per image: one JSON line per finished image in `*.partial.jsonl`, final file written atomically, failed images recorded not fatal; queue runner, one process per model, lock file, retries, `--status` | Cell 3 used a partial CSV |
| §10 Smoke test | **~20 seeded-random images per model** (not 12), known checkpoint reproduces its FYP number, kill-and-resume test | smoke test was 12 images |
| §14 Result saving | per-image records (all metrics, scale fit, latency, errors) in Parquet + metadata block; one shared `compute_metrics()` | — |
| §20 Hugging Face | every checkpoint pinned to a commit hash; pre-download, then run offline (`HF_HUB_OFFLINE=1`) | revisions were not pinned |
| §2/§4 Cron + dashboard | `@reboot` hook + read-only status dashboard for the multi-hour run | none |
| §18 Paper figures | figures from saved results by script, CSV of plotted numbers, one style module, LaTeX booktabs tables | — |
| §23 Verify data on real files | data-check results written with the date into the code comments | partly done (Cell 3) |
| §28 Document decisions | this file | already in place |

**Open question that decides the setup:** run on Ubuntu or Windows? Cron, `setsid nohup`, `flock` and `make` are Linux tools;
MoGe-3 is Linux-only too. On Windows, Task Scheduler and other equivalents would replace them.

---

## 11. Smoke test as built (24 Oct)

- **Runs on Windows.** Ubuntu is not needed for 25 of the 26 runs. MoGe-3 is Linux-only (FlexGEMM / Triton), so on Windows
  it is marked `skipped` and gets its smoke test in Colab (as in the FYP) or Ubuntu later.
- **26 runs:** all 24 models of section 0a + UniDepth V2 and UniK3D *with* the camera. Nothing from section 0a is left out.
- **20 images per model** (10 Oblique + 10 Decoupled), seeded random, one per scene folder where possible, pinned in
  `scratch\smoke\smoke_items.json`. Training Guide §10 asks for ~20 items; the user asked for 10 → 10 per subset.
- **Reuse, not copy (§1):** the 20 FYP loaders are imported from the FYP `run_depth.py`; only the 6 new loaders are new code.
- **Checks per model:** loads, runs, 2-D output, ms per image, peak GPU memory; flags: inverted, correlation < 0.3,
  NaN / inf > 1%; metric scale outside 0.5–2 is reported, not failed.
- **Kill-and-resume test (§10):** `run.py resume-test` passed on fake data — and it caught a real bug first (a half-written
  line after a crash glued itself to the next record, so one image was lost). Fixed in `common.append_jsonl`.
- **Known-checkpoint check (§10):** no AerialMetric result of a known checkpoint exists yet to reproduce. Candidate for
  later: compare MoGe-2-Aerial with the numbers in the AerialMetric paper once it runs.
- **Revisions (§20):** the smoke test records the exact Hugging Face commit of every checkpoint; these get pinned in
  `models.yaml` before the full run.

---

## 12. Relative depth models stay in (decided 24 Oct)

**Decision:** keep all 9 relative models in the benchmark next to the 15 metric ones. Nothing is dropped before the data is in.

**Why keep them:**
- Zero-shot metric models often get the *scale* badly wrong on drone images (AerialMetric paper). If that happens here too,
  relative models may give the better depth *shape*, which is what the tracker mainly uses.
- The comparison itself is a finding: "does metric scale survive the aerial domain shift, or is relative shape the safer choice?"
- Cost is small: about 10–15 extra minutes in the smoke test.

**The argument for metric-only (kept on record, not applied):** a relative model's scale and shift can change from frame to
frame, so one object's depth is not directly comparable across frames, and on VisDrone there is no ground truth to align it.
If the benchmark shows metric models with a reasonable scale on aerial images, this becomes the reason to prefer them
**as the tracker's depth model** (section 4f) — the benchmark still reports both.

**Caution about two AI-written answers the user consulted (24 Oct):** both refer to "your AerialMetric benchmark results"
and to fine-tuned metric models. Neither exists yet (the 24-model results are from the driving benchmark; nothing was
fine-tuned), and one suggests depth-based TTC, which the project plan deliberately avoids. Their numbers and claims
are not to be cited.

---

## 13. Model caches stay on C: (decided 24 Oct)

`HF_HOME = C:\Users\Saika\.cache\huggingface`, `TORCH_HOME = C:\Users\Saika\.cache\torch` (set in notebook cell A1).
**Why:** the 20 FYP models are already downloaded there (~40 GB), so nothing is downloaded again; D: holds the data and results.
This deviates from Training Guide §6 / §20 (caches on the big data disk); can be moved later by changing cell A1 only.
Notebook renamed to `aerial_depth_smoke_test.ipynb`.

---

## 14. Code / weights search results (user's search + repo check, 24 Oct)

| Model | Result | Decision |
|---|---|---|
| MoGe-2-Aerial | weights `Moge2-Aerial.pt` in `Kuiee/AerialMetric-ECCV2026` (dataset repo, `weights/`); MoGe-2 ViT-L + LoRA rank 96; loader = `MogeLoRAEngine` in the repo's own MoGe fork | **in** — loader rewritten to use the official code; needs `pip install peft` |
| DepthART metric | code `github.com/xuefeng-cvr/DepthART`, weights `Fengxue93/DepthART` (`metric/depthart_metric_outdoor_l_448.pth`) | **in** — official loader; **outdoor model is built with a maximum depth of 80 m**, so it will saturate on most drone pixels (flag in results). Pins timm 0.6.12 — may need its own environment if it fails in `depth_hf` |
| DAPM | code public, **no released weights** found | **out** (would need training) |
| RMTDepth, AerialNet, GraphDepth, Madhuanand 2021, Shimada 2022 | no public code or weights | **out** |

**Final list: 24 models (26 runs), no aerial candidates left to add.**

**Bug found while reading the AerialMetric code:** AerialMetric's `meta.json` intrinsics are **normalized**
(fx/W, fy/H, cx/W, cy/H; its own code computes fov_x = 2·atan(0.5/fx)). The camera-using loaders expect pixels, so they
would have received a camera with a ~1-pixel focal length. Fixed in `eval/smoke.py`: normalized intrinsics are converted
to pixels before any model sees them.

---

## 15. Data check results on the real files (25 Oct)

- All 5 archives match the official SHA-256; unpacked: Oblique 5.97 GB, Decoupled 19.77 GB; all file counts as expected.
- 1,397 Oblique (48 scenes) + 4,625 Decoupled (4 scenes) samples, all with intrinsics.
- Oblique: 90 samples (ODM1/2/6) have a depth map 1 pixel larger than the photo -> handled by resizing the prediction to the GT size.
- Oblique: 342 samples contain "no depth" placeholders (up to 53.7% of an image); the worst sample has only 0.5% valid GT.
  **Open decision for the full run:** minimum valid-GT share per image (e.g. 10%) so a few pixels can't decide a score.
- GT range 14.8–627.8 m (Oblique), 28.3–395.1 m (Decoupled): the 1,000 m cap removes nothing.
- **Bug fixed:** 98 Oblique masks were not matched. Their folders are named `<scene>-mask` and their sample ids are numbers
  that repeat across scenes, so neither matching rule worked. The index now strips the `-mask` suffix; samples whose mask
  changed are re-checked, and the pinned smoke images take their masks from the new index.
- 13 Oblique masks differ in size from their depth map -> resized (nearest) to the depth map before use.

---

## 16. Notebook / code versions: problem found -> what changed

| Version | Date | Problem found | What changed | Cells |
|---|---|---|---|---|
| v1 | 24 Oct | — (first version) | Cells 0–3 written directly in the notebook: download check, unpack, data check | old 0–3 |
| v2 | 24 Oct | v1 broke the supervisor's Training Guide: paths hard-coded, settings not in YAML, progress saved as CSV, no smoke test | Rebuilt to follow the guide: cells A0–A17 write modules + YAML configs, cells B1–B7 run stages through `run.py`; all 24 models (26 runs) in `models.yaml`; 20 FYP loaders imported from `run_depth.py`, 6 new loaders | all (A0–A17, B1–B7) |
| v2 (fix) | 24 Oct | The kill-and-resume test lost 1 image: after a crash, the half-written last line was glued to the next record | `append_jsonl` starts a new line if the file does not end with one | A3 `common.py` |
| v2 (fix) | 24 Oct | Report crashed without the `tabulate` package; Windows lock wrote into the locked file | report falls back to plain text; the PID goes into a separate `.pid` file | A3, A15 |
| v3 | 24 Oct | User wanted one notebook file instead of copying cells | Delivered as `aerialmetric_depth_benchmark.ipynb` (same code) | — |
| v4 | 24 Oct | User keeps the model cache on C: (D: is for data and results); `.env` was only created once, so later path changes needed manual edits | `HF_HOME` / `TORCH_HOME` point to C:; A17 always rebuilds `.env` from A1 (A1 = the one place for paths); notebook renamed to `aerial_depth_smoke_test.ipynb` | A1, A2, A17 |
| v5 | 24 Oct | MoGe-2-Aerial and DepthART loaders were guesses; reading AerialMetric's code showed its intrinsics are **normalized**, so camera models would get a ~1-pixel focal length | MoGe-2-Aerial uses the official `MogeLoRAEngine` (LoRA rank 96); DepthART uses its official metric code (outdoor L); normalized intrinsics converted to pixels before any model | A6, A11, A14 |
| v6 | 24 Oct | Paths were for another setup: PC has no conda (system Python 3.12), user folder is `C:\Users\User`, not `Saika`; `peft` had gone to the system Python (which is the right one); `D:\envs\da3` no longer exists | A1/A2 use the real Python and cache paths; the 3 DA3 models fail cleanly until the DA3 environment is rebuilt | A1, A2 |
| v7 | 25 Oct | (1) B2 said "PROBLEMS" only because the README text file was missing; (2) **98 Oblique masks unmatched**: folders are named `<scene>-mask` and ids repeat across scenes; (3) the 20 smoke images had been pinned before the mask fix | (1) only the manifest is required; (2) `-mask` stripped before matching, and samples whose mask changed are re-checked; (3) pinned smoke images keep their identity but take masks from the new index | A7, A9, A15 |
| v8 | 25 Oct | MoGe-2-Aerial loaded but every image failed: `No module named 'utils3d.pt'`. AerialMetric's MoGe fork needs a newer utils3d (commit 3fab839) than the one the FYP models use; Metric3D v2 also needed `mmengine` + `mmcv` 1.7.2 (lite, no CUDA ops) | utils3d 3fab839 is installed into a private folder (`D:\repos\AerialMetric\_aerial_deps`) used only by the MoGe-2-Aerial process, so MoGe-2 / Metric Anything keep their own version; `mmengine` + `mmcv==1.7.2` installed in the main Python (torch unchanged); DA3 environment rebuilt (worked: torch 2.11 + CUDA, numpy 1.26.4, DA3 import OK) in `D:\envs\da3` (numpy < 2, no xformers) | A11 |
| v9 | 25 Oct | Depth Pro, Metric3D v2 and DA3 Metric gave scales 4x–36x off in the smoke test: model behaviour or loader mistake? | New stage `run.py scale-check` (`eval/scale_check.py`): on 5 smoke images, compares the loader's conversion to metres with the other plausible conversions (Depth Pro with the true focal length; Metric3D v2 and DA3 Metric with the focal length at photo resolution, and DA3 with mean(fx, fy) as in its README); also prints the true field of view to verify the normalized-intrinsics conversion. Separate notebook `aerial_depth_scale_check.ipynb` | new C0–C3; A16 `run.py` |
| v10 | 25 Oct | Scale check: DA3 Metric crashed before loading (`MPLBACKEND` = Jupyter's inline backend, unknown outside the notebook) | `run.py scale-check` starts each process with `MPLBACKEND=Agg`, like the smoke runner already did | A16 / C2 `run.py` |
| v11 | 25 Oct | User said "go" for the full benchmark | New: `configs/full.yaml`, `eval/full.py`, `scripts/full_runner.py`; `run.py` stages `pin`, `full`, `report`; metrics add δ2, δ3 and the scale-only score; MoGe-2-Aerial loads offline. Runs offline (only the cached, smoke-tested versions). Tested end to end on fake data, incl. a crash-and-resume; a crashed model now keeps its reason. Notebook `aerial_depth_full_benchmark.ipynb` | F0–F6, R1–R4 |
| v12 | 26 Oct | User stopped R2 to run R3 (same notebook = one cell at a time); the runner kept living in the background, its output pipe was no longer read, so it hung while still holding the GPU lock: R2 then refused to start ("another runner holds the lock") and nothing ran | R2 now starts the benchmark **detached** from the notebook (output to `logs/full/_runner.log`, Training Guide §2), so stopping/closing the notebook cannot hang it and R3/R4 can run in the same notebook; new cell K stops a stuck benchmark; new cell R5 shows the live log | K, R2, R5 |
| v13 | 26 Oct | With `DETACHED_PROCESS` the background runner has no console, so Windows opens a new Command Prompt window for every model it starts | R2 uses `CREATE_NO_WINDOW` instead (hidden console, inherited by the model processes). Takes effect the next time R2 is started; the running benchmark is unaffected | R2 |
| v14 | 26 Oct | FoundationGeo and PXDepth: `load_failed` in the offline full run (their loaders contact Hugging Face at start-up) | Cell R6: a background waiter runs just these two with `--online` after the main run ends (version change risk noted; checked afterwards) | R6 |
| v15 | 26 Oct | Results needed figures and tables like the FYP benchmark | New `viz/style.py` + `analysis/figures.py`, stage `run.py analysis`, notebook `aerial_depth_analysis.ipynb`: main tables (LaTeX booktabs, best bold / second underlined, 95% bootstrap intervals within scenes), fig1 ranking, fig2 metric scale, fig3 accuracy vs speed, fig4 error vs distance (from the 256 px predictions), fig5 per-scene heat map, fig6 qualitative grid (seeded picks), fig7 threshold sensitivity. Altitude / pitch / lens breakdown waits for the Decoupled metadata format (cell X4). Tested on fake data | X0–X5 |
| v16 | 27 Oct | Results check (FAIL 0, all 25 runs complete): Depth Anything V2 and MiDaS 3.1 showed a mean scale-only AbsRel of ~16.6. Their output is *affine-invariant* disparity (unknown scale AND shift); a scale-only fit cannot remove the shift, so far pixels with near-zero predicted disparity explode. The scale-only score is not meaningful for such models (it was already undefined for the log-depth ones) | **Ranking now uses scale + shift alignment (aligned_absrel) for every model** — the one protocol fair to all kinds; the scale-only score is shown for metric models only, the raw-metre score for metric models (`analysis/figures.py`, `run.py report`). Changes nothing in the saved results; only how they are summarised | X2, F5 |

**Which smoke run used which version:** the first full B6 run (25 Oct) used **v6** code, i.e. the old mask matching
(some Oblique images scored with moving objects included, ~1.4% of an image on average). Accepted for the smoke test
(it only checks that models load and run sensibly); the full benchmark will use v7 or later.

---

## 17. First smoke-test result (25 Oct, 20 images, code v6/v7)

**19 of 26 runs passed.** Not run yet: MoGe-3 (Linux only), DA3 Nested / DA3 Mono / DA3 Metric (DA3 environment missing),
Metric3D v2 (`mmengine` not installed), MoGe-2-Aerial (loaded, but every image failed — log needed).

Observations (20 images only — not results, only signals for the full run):
- **Metric scale on drone images:** close for UniDepth V2 (GT/pred 1.16), UniK3D (1.12), FoundationGeo (1.12); off for MoGe-2 (1.75),
  Metric Anything (2.01), VDA Metric (7.7), DepthART (7.2, expected: 80 m cap), MapAnything (15.6), ZoeDepth NK (26, 80 m design),
  **Depth Pro (35.9 — suspiciously large; check its focal estimate on aerial photos before trusting it)**.
- **Giving the camera barely changed UniDepth V2 / UniK3D** (1.16 -> 1.16, 1.12 -> 1.11). Either their own camera guess is already
  good, or the camera is not taking effect — to verify in the full run.
- **Aligned AbsRel is very low for almost everyone (0.018–0.073):** a per-image scale + shift fit is very forgiving on aerial
  scenes, whose depth is close to a tilted plane. **Decision for the full run:** also report a stricter scale-only (median)
  alignment, so the "shape" ranking actually separates models.
- **VDA and VDA Metric take ~53–64 s per image** (vs ~5 s in the FYP; larger aerial photos, >8 GB GPU memory spill).
  6,022 images would take ~100 h each, so in the full run they get a fixed subset, and they are judged mainly on VisDrone video.
- Lowest correlations: Monodepth2 (0.51), DepthART (0.75), Marigold v1.1 (0.78).

---

## 18. Smoke test complete (25 Oct): 25 of 26 runs pass

Only **MoGe-3** is left (Linux only -> Colab or Ubuntu). DA3 environment rebuilt; MoGe-2-Aerial passes after the utils3d fix.

**Metric scale on drone photos (GT / prediction, 1.00 = perfect; 20 images, signals only):**
MoGe-2-Aerial **0.96** · UniK3D 1.11–1.12 · FoundationGeo 1.12 · UniDepth V2 1.16 · MoGe-2 1.75 · Metric Anything 2.01 ·
Metric3D v2 4.19 · DepthART 7.23 · VDA Metric 7.67 · DA3 Nested 13.17 · MapAnything 15.60 · DA3 Metric 16.66 · ZoeDepth NK 26.21 ·
Depth Pro 35.92

- **MoGe-2 -> MoGe-2-Aerial: 1.75 -> 0.96.** Aerial training fixes the scale almost completely. Caution: 10 of the 20 smoke
  images are Oblique, and MoGe-2-Aerial has seen several Oblique locations in training (section 3) -> the full run must report
  Oblique and Decoupled separately and judge it on Decoupled.
- **Checks before trusting two numbers:** DA3 Metric (16.66) and Metric3D v2 (4.19) both receive the true camera, yet are far
  off; Depth Pro (35.92) estimates its own focal length. Before the full run, verify on 2–3 images that each loader's scaling
  formula is applied correctly (camera units, resolution of the output) — a loader error must not be reported as a model result.

**To decide / do before the full run:**
1. Minimum valid-GT share per image (section 15), e.g. 10%.
2. Add the stricter scale-only (median) alignment next to scale + shift (section 17).
3. Fixed subset for VDA / VDA Metric (~1 min per image).
4. Pin every checkpoint to the commit recorded in the smoke results (Training Guide §20).
5. Verify the DA3 Metric / Metric3D v2 / Depth Pro scaling (above).
6. MoGe-3 in Colab or Ubuntu.

---

## 19. Scale check results (25 Oct, 5 images)

- **Camera conversion is correct.** True horizontal fields of view came out 53.6° and 72.8° on Decoupled: these match the
  lenses' stated 63° / 83° when those are read as *diagonal* angles on a 4:3 sensor (52° / 71° horizontal). Depth Pro's own
  field-of-view guesses (50–71°) are in the same range.
- **Depth Pro: model behaviour, not our loader.** With its own focal guess: GT/pred 34.2; with the TRUE focal length: 30.9.
  The focal length is not the problem: its raw depth output is ~30x too close on drone photos (the scene is read as a
  small, near scene). Same loader scored well on driving data in the FYP. Reported as a model result.
- **Metric3D v2: model behaviour.** Official recipe (fx of the resized input): 3.25; fx of the original photo: 2.20.
  Both far from 1. **Decision: keep the official recipe** — switching to the variant that happens to look better would be
  cherry-picking, and it is still 2x off.
- **DA3 Metric: model behaviour.** Focal at DA3's working resolution (loader): 8.33; at photo resolution: 4.11; mean(fx, fy)
  changes nothing (fx = fy here). All far from 1, and it varies a lot between images (5.7 to 20.8), so the scale is
  unstable, not just shifted. **Decision: keep the loader** (the network output is in working-resolution pixels, so that
  is the consistent focal length; the README does not say which resolution).
- **Conclusion: the three far-off scales are the models' behaviour on drone photos, not loader mistakes.** They are
  reported as results. Step 1 of the pre-full-run list (section 18) is done.
- Note: `expandable_segments` (Training Guide §29) is not supported by PyTorch on Windows; the warning is harmless.

---

## 20. Full-benchmark settings and why (agreed 25 Oct; built in v11)

| # | Setting | Why this setting | Why this value |
|---|---|---|---|
| 1 | **Skip images with < 10% usable ground truth** (valid, unmasked pixels) | On images that are mostly sky / "no depth" placeholders, the score is decided by a small, unrepresentative patch, and one such image can move a model's average. The data check found images with only 0.5% valid pixels (median image: 98%) | 10% of a ~1.2-megapixel depth map is still ~120,000 pixels, far more than a stable median or mean needs, so we only drop images that are genuinely mostly empty. **10% is a judgement call**, so the run also reports how many images were dropped, and the ranking is recomputed at 5% and 20%: if it does not change, the choice does not matter. (Per-image valid shares are in the sample index, so this costs no extra GPU time) |
| 2 | **Two "shape" scores:** scale + shift alignment (current) **and** scale-only alignment (median ratio) | Scale + shift is the standard for relative models, but drone scenes are close to a tilted plane, so a free shift absorbs most errors: in the smoke test almost every model scored 0.02–0.07, which does not separate them | Scale-only median alignment is the long-standing standard in monocular depth evaluation (e.g. KITTI, Monodepth) and cannot hide errors in a shift. Both are reported; neither replaces the other |
| 3 | **Raw metric score** (no alignment) for metric models | Shows whether the metres are right, which matters if the tracker ever uses metres | — |
| 4 | **VDA and VDA Metric on a fixed 200-image subset** | They take 53–64 s per image on the 8 GB GPU (memory spills to RAM): all 6,022 images would take ~100 h each | 200 images = ~3.3 h each; chosen seeded and spread over all scenes (100 Oblique + 100 Decoupled), enough for a stable median. Marked "subset" in every table. These two are video models anyway: their real test is on VisDrone video |
| 5 | **Pin every model to the exact version** (Hugging Face commit) recorded in the smoke test | Training Guide §20: if an author updates a model online, a rerun would silently give different numbers | The smoke test recorded the commit of every checkpoint, so the full run uses exactly the versions that passed |
| 6 | **Oblique and Decoupled reported separately** | Different ground-truth sources (LiDAR / mesh vs photogrammetry), and MoGe-2-Aerial has seen several Oblique locations in training (section 3) | Decoupled is MoGe-2-Aerial's fair test; Decoupled also gives the altitude / pitch / field-of-view breakdown |
| 7 | **Ground truth capped at 1,000 m; moving objects masked out; prediction resized to the ground-truth grid** | Same rules as the smoke test (sections 6, 15) | The data check showed the cap removes nothing (max 628 m) |
| 8 | **Metrics:** AbsRel, RMSE, δ1, δ2, δ3 | AerialMetric's standard set, so numbers are comparable with the paper | — |
| 9 | **Predictions saved at 256 px (float16)**, metrics per image | Training Guide §14: any new analysis must be possible without re-running the models | Full-size predictions for 26 runs x 6,022 images would need ~800 GB; 256 px needs ~6 GB |
| 10 | **Run order: fast models first, slow ones last** | Most results are available after the first hours; a stop near the end only delays the slowest models | — |
| 11 | **Speed recorded per image**, marked "not comparable" for models that exceed 8 GB (VDA, VDA Metric, DA3 Nested) | Their time includes memory spilling to RAM, which says more about the GPU than about the model | Same rule as the FYP benchmark |
| 12 | **Full-size photos, each model's own processing resolution, seed 0** | Same as the smoke test, so smoke and full results are consistent | — |

**Expected run time:** ~30–35 h on the RTX 5060, resumable at image level (any stop continues where it left off).

---

## 21. Altitude: are AerialMetric and VisDrone low-altitude? (26 Oct, raised by the supervisor)

Supervisor's point: depth is not useful unless the drone flies low.

- **AerialMetric is NOT low altitude.** Decoupled flights at 80 m and 120 m; Oblique ground-truth depths 15–628 m
  (median ~129 m). It is a medium / high-altitude depth benchmark.
- **VisDrone has no altitude labels.** It was filmed at different altitudes with arbitrary viewpoints (sources: VisDrone
  paper; MONET dataset survey: "VisDrone provides object trajectory annotations, but no altitude information").
  So it is a mix of low and higher sequences, not a low-altitude dataset.
- **UAVDT has official altitude labels:** low 10–30 m, medium 30–70 m, high > 70 m (UAVDT paper, ECCV 2018), plus
  camera view (front / side / bird). It is already Step 21 of the experiment matrix (cross-dataset test).
- **"Low altitude" has two meanings (clarified 26 Oct).** In the broad sense used across the drone literature, every
  drone dataset is "low-altitude" compared with aircraft and satellite imagery, and VisDrone is often described that way
  (this is what Perplexity reported). In the narrow sense the supervisor means (and UAVDT defines), low = roughly 10–30 m.
  VisDrone is low-altitude in the broad sense, and a mix in the narrow sense. Using VisDrone is not a mistake: it is the
  standard UAV tracking benchmark, and DepthMOT, the work this pipeline builds on, was also evaluated on VisDrone-MOT.
- **Why the supervisor is right in principle:** two neighbouring vehicles are a few metres apart. At 10–30 m that is a
  large share of their distance, so their depths differ clearly; at 100+ m it is only a few percent, below the error of
  monocular depth, so depth cannot tell them apart. Top-down views flatten depth further.
- **What this means:** depth is most likely to help on low-altitude, oblique sequences. To be discussed with the
  supervisor and the tracking teammate (not decided here). Options: (a) tag the 24 VisDrone val + test-dev sequences by
  altitude / view by eye; (b) use UAVDT's low-altitude sequences; (c) measure it directly: the planned VisDrone
  GT-track separability test shows per sequence whether depth separates neighbouring objects. The AerialMetric benchmark
  stays valid for choosing the depth model, with the limitation that it has no low-altitude images.

---

## 22. After the benchmark: freeing disk space, and how altitude is handled in the paper (26 Oct)

**Deleting the AerialMetric images.** Safe only after (1) every model's full result exists and (2) the analysis has
been run, because figure 4 (error vs distance) and figure 6 (picture grid) read the photos and ground truth. The cleanup
cell checks both and refuses otherwise; it is a dry run until APPLY = True (Training Guide §19), and logs to logs/gc.log.
- Deleted (~39 GB): unpacked Oblique / Decoupled images, depth and masks, and the downloaded archives
  (the original archives stay on Google Drive and can be downloaded and unpacked again).
- Kept: results/ (all per-image scores, 256 px predictions, figures, tables), configs/ (incl. pinned versions),
  the Decoupled flight metadata (needed for the altitude / pitch breakdown), checks/ and proof/.
- Consequence: re-running the benchmark or the index needs a fresh download; re-running the analysis does not
  (it uses the saved results and the ground-truth cache).

**Altitude in the paper: numbers, not "by eye".** The user is right that a visual check cannot be the evidence.
- Do not call VisDrone "low-altitude" in the narrow sense. Describe it as the source does: drone video captured at
  different altitudes and viewpoints, without altitude labels.
- Any altitude split of VisDrone must rest on a measured, reproducible proxy, stated with its thresholds: apparent
  vehicle size (median ground-truth box size in pixels) for altitude, and the change of box size from image top to
  bottom for viewing angle. A visual check is only a sanity check of that measure (like any manual verification),
  never the result itself.
- The citable altitude evidence comes from (a) UAVDT's official altitude labels (low 10–30 m / medium / high) and
  (b) AerialMetric Decoupled (80 m vs 120 m, controlled pitch), and (c) the separability test (measured per sequence).

**Decision (26 Oct): follow the original pipeline; no separate altitude experiment up front.** The main with / without
depth comparison on VisDrone is the core result. Altitude is handled cheaply inside it: the per-sequence tracking scores
(which TrackEval already produces) are reported next to the measured altitude / view proxy, as part of experiment-matrix
Step 25 ("scores per condition"). The separability test and UAVDT are only added if depth gives little or no gain overall
(to explain where and why), or if the supervisor asks for them.

**Decision (26 Oct): original pipeline first, altitude analysis afterwards.** The altitude split is not a gate before the
tracking experiments. Run the planned pipeline on VisDrone first. If depth clearly improves tracking / risk overall, the
altitude split (measured proxy from ground-truth boxes, no GPU) is a short supporting analysis, done mainly because the
supervisor raised the question. If the gain is small or mixed, the split becomes necessary to explain where depth helps.
UAVDT and the separability test only if those results call for them.

---

## 23. Full results check (27 Oct)

**FAIL 0: all 25 runs complete** — 5,847 images each (1,222 Oblique + 4,625 Decoupled; 175 Oblique images below 5% valid
ground truth were not run), VDA / VDA Metric on the 200-image subset (100 + 100); no failed images; every model scored the
same images; MoGe-3 not run (Linux only).

Warnings explained:
- **Depth Anything V2 / MiDaS 3.1 "very large AbsRel ~16.6":** scale-only score on affine-invariant disparity -> v16 (ranking
  switched to scale + shift for all models).
- **DA3 Nested 20.2 vs 13.2 and ZoeDepth NK 40.6 vs 26.2 (scale vs smoke test):** the smoke test was 50% Oblique / 50%
  Decoupled, the full run is 21% / 79%, and scale differs between the subsets. Both ran offline with the pinned version, so
  this is the image mix, not a version change; figure 2 shows the scale per subset.
- **FoundationGeo / PXDepth "ran online":** expected (v14). Their numbers match the smoke test (FoundationGeo scale 1.25 vs
  1.12), so no sign of a different version.

First signal: MoGe-2-Aerial scale 1.02 on all images (MoGe-2: 1.58).

---

## Change log

| Date | Change |
|---|---|
| 2026-10-24 | File created: storage estimate, Decoupled as main test, 11-model shortlist, exclusions, scoring protocol |
| 2026-10-24 | Checked SUMMARY.csv + Oblique file list: Oblique back as main test (held-out images, partly seen locations), MoGe-2-Aerial flagged on Oblique; rules added for 1,000,000 m placeholders, size mismatches, images without masks |
| 2026-10-24 | Notebook Cells 0–3 (download check, unpack, data check). Smoke-test design added (section 9) |
| 2026-10-24 | Sections 4–5 rewritten: used vs not-used models with reasons, aerial entries checked one by one, video models (4b), possible additions (4c) |
| 2026-10-24 | List expanded to every model that runs (29 now). Speed / range / intrinsics are reported, not used to drop models. Unchecked aerial entries marked NOT VERIFIED instead of dismissed |
| 2026-10-24 | Section 4a: each aerial entry checked with its source; DAPM and Madhuanand 2021 added as candidates; WildUAV = dataset; 3 names with no source found |
| 2026-10-24 | Successor rule applied (section 4b): dropped DA1, DA2 Metric Outdoor, MoGe-1, Marigold v1.0, Metric Anything depth-map. Final list 24 models (+ aerial candidates) |
| 2026-10-24 | Section 0 added: complete list of the 24 compared models (with checkpoints) and every model not compared, with reasons and source of each fact |
| 2026-10-24 | Section 10: supervisor's Training Guide adopted as the rulebook; Cells 0–3 to be rewritten to follow it |
| 2026-10-24 | Section 11: smoke test built (Windows, 26 runs, 20 images, resume test, FYP loaders imported) |
| 2026-10-24 | Sources for the 5 unexplained names resolved: Shimada 2022 added as aerial candidate; others covered or not depth-from-image |
| 2026-10-24 | Section 12: relative models kept (with the metric-only argument on record). Section 13: model caches stay on C:; notebook renamed |
| 2026-10-24 | Shimada 2022 (UAV-Depth / DroneDepth) checked: needs optical flow, simulator-only, no weights found -> not used |
| 2026-10-24 | Section 14: DepthART + MoGe-2-Aerial loaders from official code; all other aerial candidates out; normalized-intrinsics bug fixed |
| 2026-10-25 | Section 15: real data check results; mask-matching bug fixed; min-valid-GT decision opened |
| 2026-10-25 | Section 16: version history of the notebook/code (problem -> change -> cells) |
| 2026-10-25 | Section 17: first smoke-test results and what they change for the full run |
| 2026-10-25 | v8: MoGe-2-Aerial utils3d fix, Metric3D packages, DA3 environment |
| 2026-10-25 | Section 18: smoke test complete (25/26); to-do list before the full run |
| 2026-10-25 | v9: scale-check stage + notebook |
| 2026-10-25 | Section 19: scale check results (Depth Pro, Metric3D v2 = model behaviour); v10 MPLBACKEND fix |
| 2026-10-25 | Section 19: DA3 Metric checked; all three scales confirmed as model behaviour |
| 2026-10-25 | Section 20: full-benchmark settings, each with its reason and why its value |
| 2026-10-25 | v11: full benchmark built (settings of section 20) |
| 2026-10-26 | v12: benchmark runs detached; stuck-runner fix |
| 2026-10-26 | v13: no console windows for the background benchmark |
| 2026-10-26 | v14 (two models online), v15 (analysis), section 21 (altitude question) |
| 2026-10-26 | Section 21: broad vs narrow meaning of 'low altitude'; VisDrone stays |
| 2026-10-26 | Section 22: cleanup rules (what is deleted / kept) and altitude evidence for the paper |
| 2026-10-26 | Section 22: original pipeline first; altitude only as a per-sequence breakdown unless needed |
| 2026-10-26 | Section 22: altitude split comes after the tracking results, not before |
| 2026-10-27 | v16 ranking protocol; section 23 results check |
