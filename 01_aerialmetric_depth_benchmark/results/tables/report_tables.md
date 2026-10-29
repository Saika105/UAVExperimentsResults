# AerialMetric depth benchmark - all result tables

*Generated 2026-10-27 15:42:42 by `analysis/report_tables.py` from `D:\AerialMetric_Bench\results\full`. Images with >= 10% valid ground truth. ss = scale + shift alignment (primary), s = scale-only (metric models), raw = metres as predicted (metric models). 95% intervals: bootstrap within scenes, 1,000 resamples.*

## 1. Main ranking — Oblique (AbsRel after scale + shift; lower is better)

Ranking score fair to every kind of model (relative models have an unknown scale and shift per image).

| Rank | Model | Type | AbsRel ss [95% CI] | δ1 ss | RMSE ss (m) | Images |
|---|---|---|---|---|---|---|
| 1 | MoGe-2-Aerial | metric | 0.030 [0.029–0.031] | 99.1% | 6.246 | 1201 |
| 2 | VDA (subset) | relative (disparity) | 0.032 [0.030–0.034] | 99.3% | 6.459 | 100 |
| 3 | UniK3D (with camera) | metric | 0.032 [0.031–0.033] | 99.2% | 6.643 | 1201 |
| 4 | UniK3D | metric | 0.032 [0.031–0.033] | 99.2% | 6.714 | 1201 |
| 5 | UniDepth V2 (with camera) | metric | 0.032 [0.031–0.034] | 99.2% | 6.696 | 1201 |
| 6 | UniDepth V2 | metric | 0.033 [0.032–0.034] | 99.1% | 6.827 | 1201 |
| 7 | MoGe-2 | metric | 0.034 [0.033–0.035] | 98.8% | 7.234 | 1201 |
| 8 | Metric Anything | metric | 0.035 [0.033–0.036] | 98.8% | 7.176 | 1201 |
| 9 | FoundationGeo 1.1 | metric | 0.038 [0.036–0.040] | 98.0% | 8.632 | 1201 |
| 10 | DA3 Mono | relative (depth) | 0.041 [0.039–0.043] | 97.8% | 9.130 | 1201 |
| 11 | MapAnything | metric | 0.043 [0.041–0.045] | 97.9% | 9.266 | 1201 |
| 12 | DA3 Nested | metric | 0.043 [0.041–0.044] | 98.2% | 8.967 | 1201 |
| 13 | Depth Anything V2 | relative (disparity) | 0.044 [0.042–0.045] | 98.0% | 10.250 | 1201 |
| 14 | Depth Pro | metric | 0.046 [0.044–0.048] | 98.1% | 9.733 | 1201 |
| 15 | Pixel-Perfect Depth | relative (log-depth) | 0.047 [0.045–0.048] | 98.3% | 10.109 | 1201 |
| 16 | PXDepth | relative (log-depth) | 0.048 [0.046–0.051] | 97.3% | 10.634 | 1201 |
| 17 | MiDaS 3.1 | relative (disparity) | 0.051 [0.049–0.052] | 97.3% | 11.484 | 1201 |
| 18 | Online VDA | relative (disparity) | 0.052 [0.050–0.054] | 97.2% | 11.838 | 1201 |
| 19 | VDA Metric (subset) | metric | 0.054 [0.050–0.057] | 97.9% | 9.698 | 100 |
| 20 | DA3 Metric | metric | 0.067 [0.065–0.069] | 95.3% | 12.904 | 1201 |
| 21 | Marigold v1.1 | relative (depth) | 0.070 [0.067–0.072] | 95.1% | 14.027 | 1201 |
| 22 | DepthART metric (outdoor L) | metric | 0.075 [0.073–0.077] | 94.6% | 15.202 | 1201 |
| 23 | ZoeDepth NK | metric | 0.075 [0.073–0.079] | 93.4% | 15.484 | 1201 |
| 24 | Metric3D v2 | metric | 0.084 [0.082–0.087] | 93.1% | 16.546 | 1201 |
| 25 | Monodepth2 | relative (disparity) | 0.114 [0.110–0.117] | 85.7% | 53.082 | 1201 |

## 1. Main ranking — Decoupled (AbsRel after scale + shift; lower is better)

Ranking score fair to every kind of model (relative models have an unknown scale and shift per image).

| Rank | Model | Type | AbsRel ss [95% CI] | δ1 ss | RMSE ss (m) | Images |
|---|---|---|---|---|---|---|
| 1 | MoGe-2-Aerial | metric | 0.016 [0.016–0.016] | 99.9% | 2.385 | 4625 |
| 2 | MoGe-2 | metric | 0.017 [0.016–0.017] | 99.9% | 2.476 | 4625 |
| 3 | UniK3D | metric | 0.017 [0.017–0.017] | 99.9% | 2.594 | 4625 |
| 4 | UniK3D (with camera) | metric | 0.018 [0.017–0.018] | 99.9% | 2.635 | 4625 |
| 5 | UniDepth V2 (with camera) | metric | 0.018 [0.018–0.018] | 99.9% | 2.657 | 4625 |
| 6 | UniDepth V2 | metric | 0.018 [0.018–0.019] | 99.9% | 2.712 | 4625 |
| 7 | FoundationGeo 1.1 | metric | 0.019 [0.019–0.019] | 99.8% | 2.721 | 4625 |
| 8 | Metric Anything | metric | 0.019 [0.019–0.019] | 99.9% | 2.784 | 4625 |
| 9 | DA3 Mono | relative (depth) | 0.020 [0.019–0.020] | 99.8% | 2.860 | 4625 |
| 10 | DA3 Nested | metric | 0.021 [0.021–0.022] | 99.8% | 3.188 | 4625 |
| 11 | MapAnything | metric | 0.021 [0.021–0.022] | 99.9% | 3.145 | 4625 |
| 12 | Depth Anything V2 | relative (disparity) | 0.022 [0.022–0.022] | 99.6% | 3.181 | 4625 |
| 13 | PXDepth | relative (log-depth) | 0.023 [0.023–0.024] | 99.7% | 3.289 | 4625 |
| 14 | VDA (subset) | relative (disparity) | 0.024 [0.021–0.026] | 99.8% | 3.324 | 100 |
| 15 | Pixel-Perfect Depth | relative (log-depth) | 0.027 [0.026–0.027] | 99.5% | 3.746 | 4625 |
| 16 | Depth Pro | metric | 0.027 [0.027–0.028] | 99.6% | 3.849 | 4625 |
| 17 | MiDaS 3.1 | relative (disparity) | 0.030 [0.029–0.030] | 99.7% | 4.405 | 4625 |
| 18 | Online VDA | relative (disparity) | 0.031 [0.030–0.031] | 99.1% | 4.142 | 4625 |
| 19 | VDA Metric (subset) | metric | 0.038 [0.035–0.041] | 99.4% | 5.718 | 100 |
| 20 | ZoeDepth NK | metric | 0.040 [0.039–0.040] | 98.7% | 5.605 | 4625 |
| 21 | DA3 Metric | metric | 0.045 [0.044–0.046] | 99.1% | 6.484 | 4625 |
| 22 | Marigold v1.1 | relative (depth) | 0.046 [0.045–0.047] | 98.1% | 6.405 | 4625 |
| 23 | DepthART metric (outdoor L) | metric | 0.059 [0.058–0.060] | 96.8% | 7.966 | 4625 |
| 24 | Metric3D v2 | metric | 0.067 [0.065–0.068] | 96.5% | 8.971 | 4625 |
| 25 | Monodepth2 | relative (disparity) | 0.092 [0.091–0.094] | 90.3% | 13.111 | 4625 |

## 2. All accuracy metrics — Oblique (same order)

s and raw only for metric models (they predict metres); – = not defined for that model.

| Model | AbsRel ss | RMSE ss | δ1 ss | δ2 ss | δ3 ss | AbsRel s | δ1 s | AbsRel raw | RMSE raw (m) | δ1 raw |
|---|---|---|---|---|---|---|---|---|---|---|
| MoGe-2-Aerial | 0.030 | 6.246 | 99.1% | 99.9% | 100.0% | 0.035 | 98.4% | 0.124 | 18.905 | 84.3% |
| VDA (subset) | 0.032 | 6.459 | 99.3% | 99.9% | 100.0% | – | – | – | – | – |
| UniK3D (with camera) | 0.032 | 6.643 | 99.2% | 99.9% | 100.0% | 0.039 | 98.5% | 0.214 | 35.584 | 53.3% |
| UniK3D | 0.032 | 6.714 | 99.2% | 99.9% | 100.0% | 0.038 | 98.5% | 0.246 | 40.292 | 51.1% |
| UniDepth V2 (with camera) | 0.032 | 6.696 | 99.2% | 99.9% | 100.0% | 0.039 | 98.5% | 0.250 | 41.525 | 42.6% |
| UniDepth V2 | 0.033 | 6.827 | 99.1% | 99.9% | 100.0% | 0.038 | 98.6% | 0.286 | 46.380 | 39.5% |
| MoGe-2 | 0.034 | 7.234 | 98.8% | 99.8% | 99.9% | 0.042 | 97.8% | 0.480 | 76.210 | 9.2% |
| Metric Anything | 0.035 | 7.176 | 98.8% | 99.8% | 99.9% | 0.043 | 97.9% | 0.499 | 76.593 | 9.0% |
| FoundationGeo 1.1 | 0.038 | 8.632 | 98.0% | 99.6% | 99.9% | 0.042 | 98.0% | 0.205 | 35.196 | 57.3% |
| DA3 Mono | 0.041 | 9.130 | 97.8% | 99.6% | 99.9% | – | – | – | – | – |
| MapAnything | 0.043 | 9.266 | 97.9% | 99.6% | 99.9% | 0.048 | 97.6% | 0.939 | 141.830 | 0.0% |
| DA3 Nested | 0.043 | 8.967 | 98.2% | 99.8% | 99.9% | 0.048 | 97.4% | 0.945 | 143.817 | 0.0% |
| Depth Anything V2 | 0.044 | 10.250 | 98.0% | 99.8% | 99.9% | – | – | – | – | – |
| Depth Pro | 0.046 | 9.733 | 98.1% | 99.7% | 99.9% | 0.082 | 93.1% | 0.967 | 145.448 | 0.0% |
| Pixel-Perfect Depth | 0.047 | 10.109 | 98.3% | 99.8% | 99.9% | – | – | – | – | – |
| PXDepth | 0.048 | 10.634 | 97.3% | 99.5% | 99.9% | – | – | – | – | – |
| MiDaS 3.1 | 0.051 | 11.484 | 97.3% | 99.6% | 99.9% | – | – | – | – | – |
| Online VDA | 0.052 | 11.838 | 97.2% | 99.6% | 99.9% | – | – | – | – | – |
| VDA Metric (subset) | 0.054 | 9.698 | 97.9% | 99.9% | 100.0% | 0.095 | 92.3% | 0.856 | 105.228 | 0.0% |
| DA3 Metric | 0.067 | 12.904 | 95.3% | 99.3% | 99.8% | 0.086 | 92.8% | 0.930 | 141.885 | 0.0% |
| Marigold v1.1 | 0.070 | 14.027 | 95.1% | 99.2% | 99.8% | – | – | – | – | – |
| DepthART metric (outdoor L) | 0.075 | 15.202 | 94.6% | 99.1% | 99.8% | 0.202 | 67.2% | 0.864 | 133.134 | 0.5% |
| ZoeDepth NK | 0.075 | 15.484 | 93.4% | 98.9% | 99.7% | 0.108 | 88.4% | 0.958 | 144.184 | 0.0% |
| Metric3D v2 | 0.084 | 16.546 | 93.1% | 99.2% | 99.9% | 0.108 | 88.9% | 0.723 | 110.739 | 0.1% |
| Monodepth2 | 0.114 | 53.082 | 85.7% | 97.3% | 99.5% | – | – | – | – | – |

## 2. All accuracy metrics — Decoupled (same order)

s and raw only for metric models (they predict metres); – = not defined for that model.

| Model | AbsRel ss | RMSE ss | δ1 ss | δ2 ss | δ3 ss | AbsRel s | δ1 s | AbsRel raw | RMSE raw (m) | δ1 raw |
|---|---|---|---|---|---|---|---|---|---|---|
| MoGe-2-Aerial | 0.016 | 2.385 | 99.9% | 100.0% | 100.0% | 0.022 | 99.4% | 0.127 | 14.963 | 84.8% |
| MoGe-2 | 0.017 | 2.476 | 99.9% | 100.0% | 100.0% | 0.025 | 99.3% | 0.370 | 44.383 | 25.3% |
| UniK3D | 0.017 | 2.594 | 99.9% | 100.0% | 100.0% | 0.025 | 99.6% | 0.189 | 22.615 | 55.5% |
| UniK3D (with camera) | 0.018 | 2.635 | 99.9% | 100.0% | 100.0% | 0.023 | 99.6% | 0.137 | 16.828 | 80.4% |
| UniDepth V2 (with camera) | 0.018 | 2.657 | 99.9% | 100.0% | 100.0% | 0.025 | 99.4% | 0.173 | 21.043 | 62.4% |
| UniDepth V2 | 0.018 | 2.712 | 99.9% | 100.0% | 100.0% | 0.027 | 99.4% | 0.224 | 26.515 | 41.6% |
| FoundationGeo 1.1 | 0.019 | 2.721 | 99.8% | 100.0% | 100.0% | 0.027 | 99.3% | 0.205 | 23.796 | 47.8% |
| Metric Anything | 0.019 | 2.784 | 99.9% | 100.0% | 100.0% | 0.026 | 99.3% | 0.354 | 41.371 | 34.1% |
| DA3 Mono | 0.020 | 2.860 | 99.8% | 100.0% | 100.0% | – | – | – | – | – |
| DA3 Nested | 0.021 | 3.188 | 99.8% | 100.0% | 100.0% | 0.030 | 99.3% | 0.929 | 108.750 | 0.0% |
| MapAnything | 0.021 | 3.145 | 99.9% | 100.0% | 100.0% | 0.029 | 99.5% | 0.929 | 107.993 | 0.0% |
| Depth Anything V2 | 0.022 | 3.181 | 99.6% | 100.0% | 100.0% | – | – | – | – | – |
| PXDepth | 0.023 | 3.289 | 99.7% | 100.0% | 100.0% | – | – | – | – | – |
| VDA (subset) | 0.024 | 3.324 | 99.8% | 100.0% | 100.0% | – | – | – | – | – |
| Pixel-Perfect Depth | 0.027 | 3.746 | 99.5% | 100.0% | 100.0% | – | – | – | – | – |
| Depth Pro | 0.027 | 3.849 | 99.6% | 100.0% | 100.0% | 0.071 | 94.6% | 0.972 | 112.862 | 0.0% |
| MiDaS 3.1 | 0.030 | 4.405 | 99.7% | 100.0% | 100.0% | – | – | – | – | – |
| Online VDA | 0.031 | 4.142 | 99.1% | 100.0% | 100.0% | – | – | – | – | – |
| VDA Metric (subset) | 0.038 | 5.718 | 99.4% | 100.0% | 100.0% | 0.099 | 91.4% | 0.866 | 97.041 | 0.0% |
| ZoeDepth NK | 0.040 | 5.605 | 98.7% | 99.9% | 100.0% | 0.090 | 92.6% | 0.957 | 111.029 | 0.0% |
| DA3 Metric | 0.045 | 6.484 | 99.1% | 100.0% | 100.0% | 0.072 | 95.6% | 0.924 | 108.081 | 0.0% |
| Marigold v1.1 | 0.046 | 6.405 | 98.1% | 99.9% | 100.0% | – | – | – | – | – |
| DepthART metric (outdoor L) | 0.059 | 7.966 | 96.8% | 99.8% | 100.0% | 0.214 | 64.2% | 0.868 | 100.680 | 0.0% |
| Metric3D v2 | 0.067 | 8.971 | 96.5% | 99.9% | 100.0% | 0.096 | 91.7% | 0.720 | 84.817 | 0.0% |
| Monodepth2 | 0.092 | 13.111 | 90.3% | 99.0% | 99.9% | – | – | – | – | – |

## 3. Metric or relative? (best of each group, scale + shift)

| Subset | Group | Model | AbsRel ss [95% CI] |
|---|---|---|---|
| oblique | best metric | MoGe-2-Aerial | 0.030 [0.029–0.031] |
| oblique | best relative | VDA (subset) | 0.032 [0.030–0.034] |
| decoupled | best metric | MoGe-2-Aerial | 0.016 [0.016–0.016] |
| decoupled | best relative | DA3 Mono | 0.020 [0.019–0.020] |

## 4. Metric models: raw metres vs scale-only vs scale + shift (AbsRel)

raw = no correction; s = one scale factor per image; ss = scale and shift per image. The gap raw -> s is the scale error; s -> ss is what a shift adds.

| Model | obl raw | obl s | obl ss | dec raw | dec s | dec ss |
|---|---|---|---|---|---|---|
| MoGe-2-Aerial | 0.124 | 0.035 | 0.030 | 0.127 | 0.022 | 0.016 |
| UniK3D (with camera) | 0.214 | 0.039 | 0.032 | 0.137 | 0.023 | 0.018 |
| UniDepth V2 (with camera) | 0.250 | 0.039 | 0.032 | 0.173 | 0.025 | 0.018 |
| UniK3D | 0.246 | 0.038 | 0.032 | 0.189 | 0.025 | 0.017 |
| FoundationGeo 1.1 | 0.205 | 0.042 | 0.038 | 0.205 | 0.027 | 0.019 |
| UniDepth V2 | 0.286 | 0.038 | 0.033 | 0.224 | 0.027 | 0.018 |
| Metric Anything | 0.499 | 0.043 | 0.035 | 0.354 | 0.026 | 0.019 |
| MoGe-2 | 0.480 | 0.042 | 0.034 | 0.370 | 0.025 | 0.017 |
| Metric3D v2 | 0.723 | 0.108 | 0.084 | 0.720 | 0.096 | 0.067 |
| VDA Metric (subset) | 0.856 | 0.095 | 0.054 | 0.866 | 0.099 | 0.038 |
| DepthART metric (outdoor L) | 0.864 | 0.202 | 0.075 | 0.868 | 0.214 | 0.059 |
| DA3 Metric | 0.930 | 0.086 | 0.067 | 0.924 | 0.072 | 0.045 |
| DA3 Nested | 0.945 | 0.048 | 0.043 | 0.929 | 0.030 | 0.021 |
| MapAnything | 0.939 | 0.048 | 0.043 | 0.929 | 0.029 | 0.021 |
| ZoeDepth NK | 0.958 | 0.108 | 0.075 | 0.957 | 0.090 | 0.040 |
| Depth Pro | 0.967 | 0.082 | 0.046 | 0.972 | 0.071 | 0.027 |

## 5. Metric scale on drone images (ground truth / prediction; 1 = correct metres)

within ±10% = share of images whose median scale is between 0.9 and 1.1; scene spread = largest / smallest per-scene median scale (1 = the same scale everywhere).

| Model | GT/pred obl | IQR obl | within ±10% obl | GT/pred dec | IQR dec | within ±10% dec | scene spread (max/min) |
|---|---|---|---|---|---|---|---|
| MoGe-2-Aerial | 1.02 | 0.16 | 58.9% | 1.01 | 0.20 | 49.1% | 2.54 |
| UniK3D (with camera) | 1.22 | 0.32 | 18.7% | 1.15 | 0.14 | 28.9% | 2.07 |
| UniDepth V2 (with camera) | 1.28 | 0.35 | 10.6% | 1.21 | 0.16 | 15.9% | 2.38 |
| UniK3D | 1.21 | 0.51 | 21.1% | 1.23 | 0.19 | 15.0% | 2.64 |
| FoundationGeo 1.1 | 1.20 | 0.33 | 25.5% | 1.26 | 0.17 | 10.4% | 2.05 |
| UniDepth V2 | 1.30 | 0.52 | 11.1% | 1.28 | 0.23 | 9.4% | 3.33 |
| Metric Anything | 2.11 | 1.20 | 2.4% | 1.47 | 1.01 | 17.4% | 7.12 |
| MoGe-2 | 2.04 | 1.00 | 3.7% | 1.50 | 0.74 | 9.6% | 5.58 |
| Metric3D v2 | 3.80 | 1.56 | 0.0% | 3.77 | 1.51 | 0.0% | 7.07 |
| VDA Metric (subset) | 8.75 | 4.08 | 0.0% | 7.89 | 2.82 | 0.0% | 4.59 |
| DepthART metric (outdoor L) | 9.77 | 5.94 | 0.0% | 8.31 | 3.65 | 0.0% | 8.18 |
| MapAnything | 20.09 | 12.87 | 0.0% | 15.15 | 7.25 | 0.0% | 5.34 |
| DA3 Metric | 39.98 | 68.38 | 0.0% | 17.60 | 20.91 | 0.0% | 28.32 |
| DA3 Nested | 39.70 | 61.13 | 0.0% | 18.89 | 20.87 | 0.0% | 24.20 |
| ZoeDepth NK | 43.02 | 52.14 | 0.0% | 40.40 | 43.01 | 0.0% | 9.21 |
| Depth Pro | 44.13 | 46.83 | 0.0% | 42.38 | 31.30 | 0.0% | 12.93 |

## 6. Consistency over scenes (scale + shift AbsRel per scene)

Sorted by the worst scene: a low value means the model never fails badly.

| Model | mean over scenes | worst scene | worst-scene AbsRel | best scene |
|---|---|---|---|---|
| UniK3D | 0.029 | lewis-output | 0.068 | Cleaned_Dataset_Farm |
| UniK3D (with camera) | 0.028 | lewis-output | 0.070 | park0 |
| Metric Anything | 0.030 | lewis-output | 0.073 | BC2 |
| PXDepth | 0.037 | polytech | 0.076 | park0 |
| Depth Anything V2 | 0.032 | polytech | 0.078 | Cleaned_Dataset_Farm |
| DA3 Nested | 0.035 | polytech | 0.081 | park0 |
| Pixel-Perfect Depth | 0.037 | polytech | 0.083 | park0 |
| MoGe-2-Aerial | 0.028 | lewis-output | 0.084 | BC2 |
| MiDaS 3.1 | 0.039 | polytech | 0.084 | park0 |
| Online VDA | 0.040 | polytech | 0.084 | park0 |
| UniDepth V2 | 0.030 | lewis-output | 0.085 | park0 |
| UniDepth V2 (with camera) | 0.030 | lewis-output | 0.085 | park0 |
| MoGe-2 | 0.029 | lewis-output | 0.087 | park14 |
| DA3 Mono | 0.032 | L1 | 0.089 | park0 |
| VDA (subset) | 0.032 | L1 | 0.090 | park14 |
| FoundationGeo 1.1 | 0.031 | lewis-output | 0.091 | Cleaned_Dataset_Farm |
| Depth Pro | 0.038 | lewis-output | 0.101 | park0 |
| MapAnything | 0.033 | L1 | 0.103 | park14 |
| VDA Metric (subset) | 0.052 | lewis-output | 0.132 | park0 |
| Marigold v1.1 | 0.057 | lewis-output | 0.166 | park0 |
| DA3 Metric | 0.060 | lewis-output | 0.169 | park0 |
| DepthART metric (outdoor L) | 0.064 | lewis-output | 0.171 | park0 |
| Metric3D v2 | 0.074 | L1 | 0.171 | park0 |
| ZoeDepth NK | 0.059 | lewis-output | 0.189 | park0 |
| Monodepth2 | 0.092 | yingrenshi | 0.197 | park0 |

## 7. Per scene: best and worst model

| Scene | Subset | Images | Best | Best AbsRel | Median of models | Worst | Worst AbsRel |
|---|---|---|---|---|---|---|---|
| Cleaned_Dataset_Campus | decoupled | 811 | MoGe-2-Aerial | 0.029 | 0.050 | Monodepth2 | 0.172 |
| Cleaned_Dataset_Factory | decoupled | 874 | UniK3D | 0.017 | 0.024 | Monodepth2 | 0.104 |
| Cleaned_Dataset_Farm | decoupled | 872 | MoGe-2-Aerial | 0.009 | 0.013 | Monodepth2 | 0.058 |
| Cleaned_Dataset_Gress | decoupled | 1704 | MoGe-2-Aerial | 0.011 | 0.015 | Monodepth2 | 0.066 |
| Artsci | oblique | 55 | MoGe-2-Aerial | 0.029 | 0.056 | Monodepth2 | 0.110 |
| BC1 | oblique | 24 | MoGe-2-Aerial | 0.010 | 0.015 | Monodepth2 | 0.025 |
| BC2 | oblique | 22 | MoGe-2-Aerial | 0.009 | 0.014 | Monodepth2 | 0.026 |
| L1 | oblique | 27 | MoGe-2-Aerial | 0.043 | 0.074 | Metric3D v2 | 0.171 |
| ODM1-output | oblique | 27 | MoGe-2 | 0.027 | 0.044 | Monodepth2 | 0.086 |
| ODM2-output | oblique | 27 | MoGe-2 | 0.028 | 0.042 | Monodepth2 | 0.093 |
| ODM6-output | oblique | 27 | FoundationGeo 1.1 | 0.033 | 0.048 | Monodepth2 | 0.106 |
| R-PHD-output | oblique | 27 | VDA (subset) | 0.011 | 0.016 | Monodepth2 | 0.026 |
| SMBU | oblique | 32 | MoGe-2 | 0.023 | 0.027 | Metric3D v2 | 0.103 |
| bellus-output | oblique | 18 | DA3 Mono | 0.039 | 0.049 | Metric3D v2 | 0.075 |
| hav | oblique | 23 | PXDepth | 0.017 | 0.023 | Monodepth2 | 0.101 |
| lewis-output | oblique | 18 | Depth Anything V2 | 0.044 | 0.084 | ZoeDepth NK | 0.189 |
| lfls | oblique | 47 | MoGe-2 | 0.021 | 0.028 | Monodepth2 | 0.103 |
| lfls2 | oblique | 63 | MoGe-2 | 0.018 | 0.026 | Monodepth2 | 0.088 |
| longhua | oblique | 217 | VDA (subset) | 0.027 | 0.061 | Monodepth2 | 0.147 |
| park0 | oblique | 2 | DA3 Nested | 0.007 | 0.011 | Metric Anything | 0.013 |
| park10 | oblique | 10 | VDA (subset) | 0.014 | 0.030 | Metric3D v2 | 0.061 |
| park13 | oblique | 26 | Depth Anything V2 | 0.039 | 0.049 | VDA Metric (subset) | 0.094 |
| park14 | oblique | 9 | MoGe-2 | 0.009 | 0.014 | Monodepth2 | 0.026 |
| park5 | oblique | 1 | MiDaS 3.1 | 0.040 | 0.055 | Monodepth2 | 0.100 |
| park8 | oblique | 35 | VDA (subset) | 0.027 | 0.045 | Monodepth2 | 0.106 |
| park9 | oblique | 27 | DA3 Nested | 0.014 | 0.021 | Monodepth2 | 0.055 |
| polytech | oblique | 122 | VDA (subset) | 0.037 | 0.067 | Monodepth2 | 0.152 |
| sceneca-output | oblique | 18 | Depth Anything V2 | 0.019 | 0.026 | Monodepth2 | 0.039 |
| sziit | oblique | 80 | UniDepth V2 | 0.020 | 0.026 | Monodepth2 | 0.125 |
| sztu | oblique | 24 | MoGe-2 | 0.014 | 0.021 | Monodepth2 | 0.121 |
| upper | oblique | 46 | UniK3D | 0.025 | 0.033 | Monodepth2 | 0.100 |
| yingrenshi | oblique | 45 | MoGe-2-Aerial | 0.030 | 0.041 | Monodepth2 | 0.197 |

## 8. Error by distance — Oblique (aligned AbsRel per ground-truth distance band)

Computed on the 256 px saved predictions; scale + shift alignment for every model, as in the ranking.

| Model | 0–50 m | 50–100 m | 100–150 m | 150–200 m | 200–300 m | 300–1000 m |
|---|---|---|---|---|---|---|
| MoGe-2-Aerial | 0.036 | 0.040 | 0.035 | 0.033 | 0.035 | 0.080 |
| Metric Anything | 0.038 | 0.045 | 0.040 | 0.044 | 0.051 | 0.115 |
| FoundationGeo 1.1 | 0.035 | 0.037 | 0.039 | 0.045 | 0.055 | 0.152 |
| UniDepth V2 | 0.039 | 0.038 | 0.037 | 0.041 | 0.044 | 0.076 |
| UniK3D | 0.037 | 0.040 | 0.037 | 0.042 | 0.045 | 0.070 |
| Depth Pro | 0.042 | 0.068 | 0.086 | 0.091 | 0.092 | 0.179 |
| MoGe-2 | 0.036 | 0.044 | 0.038 | 0.043 | 0.050 | 0.120 |
| MapAnything | 0.035 | 0.045 | 0.045 | 0.052 | 0.061 | 0.135 |
| ZoeDepth NK | 0.106 | 0.107 | 0.106 | 0.108 | 0.127 | 0.249 |
| DA3 Nested | 0.035 | 0.047 | 0.049 | 0.053 | 0.060 | 0.091 |
| VDA Metric (subset) | 0.065 | 0.086 | 0.102 | 0.101 | 0.130 | 0.154 |
| Marigold v1.1 | 0.058 | 0.069 | 0.072 | 0.075 | 0.077 | 0.105 |
| DA3 Mono | 0.032 | 0.038 | 0.041 | 0.047 | 0.049 | 0.088 |
| PXDepth | 0.050 | 0.042 | 0.049 | 0.056 | 0.059 | 0.120 |
| Online VDA | 0.039 | 0.042 | 0.051 | 0.059 | 0.073 | 0.123 |
| VDA (subset) | 0.025 | 0.025 | 0.037 | 0.037 | 0.062 | 0.143 |
| Pixel-Perfect Depth | 0.040 | 0.041 | 0.047 | 0.055 | 0.063 | 0.085 |
| MiDaS 3.1 | 0.036 | 0.040 | 0.049 | 0.060 | 0.076 | 0.114 |
| Monodepth2 | 0.085 | 0.103 | 0.100 | 0.118 | 0.132 | 0.269 |
| Depth Anything V2 | 0.029 | 0.033 | 0.042 | 0.055 | 0.067 | 0.112 |
| Metric3D v2 | 0.114 | 0.097 | 0.110 | 0.100 | 0.111 | 0.121 |
| DA3 Metric | 0.099 | 0.088 | 0.081 | 0.083 | 0.090 | 0.145 |
| DepthART metric (outdoor L) | 0.281 | 0.184 | 0.187 | 0.204 | 0.216 | 0.377 |
| UniDepth V2 (with camera) | 0.040 | 0.038 | 0.037 | 0.042 | 0.046 | 0.079 |
| UniK3D (with camera) | 0.037 | 0.040 | 0.037 | 0.043 | 0.047 | 0.072 |

## 8. Error by distance — Decoupled (aligned AbsRel per ground-truth distance band)

Computed on the 256 px saved predictions; scale + shift alignment for every model, as in the ranking.

| Model | 0–50 m | 50–100 m | 100–150 m | 150–200 m | 200–300 m | 300–1000 m |
|---|---|---|---|---|---|---|
| MoGe-2-Aerial | 0.077 | 0.027 | 0.017 | 0.018 | 0.022 | 0.027 |
| Metric Anything | 0.093 | 0.030 | 0.021 | 0.022 | 0.031 | 0.043 |
| FoundationGeo 1.1 | 0.084 | 0.032 | 0.022 | 0.022 | 0.030 | 0.028 |
| UniDepth V2 | 0.080 | 0.030 | 0.022 | 0.026 | 0.033 | 0.031 |
| UniK3D | 0.072 | 0.027 | 0.020 | 0.023 | 0.032 | 0.042 |
| Depth Pro | 0.108 | 0.064 | 0.055 | 0.104 | 0.214 | 0.428 |
| MoGe-2 | 0.095 | 0.029 | 0.019 | 0.022 | 0.032 | 0.040 |
| MapAnything | 0.072 | 0.033 | 0.024 | 0.025 | 0.032 | 0.048 |
| ZoeDepth NK | 0.125 | 0.085 | 0.084 | 0.111 | 0.139 | 0.094 |
| DA3 Nested | 0.099 | 0.033 | 0.024 | 0.027 | 0.038 | 0.067 |
| VDA Metric (subset) | 0.082 | 0.093 | 0.098 | 0.127 | 0.139 | 0.120 |
| Marigold v1.1 | 0.178 | 0.051 | 0.037 | 0.042 | 0.049 | 0.074 |
| DA3 Mono | 0.060 | 0.023 | 0.016 | 0.015 | 0.017 | 0.020 |
| PXDepth | 0.076 | 0.028 | 0.018 | 0.020 | 0.024 | 0.027 |
| Online VDA | 0.098 | 0.038 | 0.023 | 0.022 | 0.026 | 0.054 |
| VDA (subset) | 0.052 | 0.026 | 0.020 | 0.022 | 0.025 | 0.030 |
| Pixel-Perfect Depth | 0.081 | 0.031 | 0.021 | 0.024 | 0.028 | 0.038 |
| MiDaS 3.1 | 0.052 | 0.034 | 0.027 | 0.026 | 0.029 | 0.045 |
| Monodepth2 | 0.278 | 0.094 | 0.073 | 0.108 | 0.152 | 0.261 |
| Depth Anything V2 | 0.056 | 0.026 | 0.018 | 0.019 | 0.021 | 0.030 |
| Metric3D v2 | 0.220 | 0.092 | 0.086 | 0.114 | 0.147 | 0.174 |
| DA3 Metric | 0.116 | 0.079 | 0.064 | 0.066 | 0.084 | 0.142 |
| DepthART metric (outdoor L) | 0.163 | 0.176 | 0.206 | 0.307 | 0.471 | 0.681 |
| UniDepth V2 (with camera) | 0.084 | 0.028 | 0.020 | 0.022 | 0.029 | 0.035 |
| UniK3D (with camera) | 0.075 | 0.027 | 0.019 | 0.020 | 0.026 | 0.034 |

## 9. Runtime (RTX 5060, batch 1, model time only)

| Model | ms P50 | ms P90 | images / s | peak GPU memory (GB) | load time (s) | note |
|---|---|---|---|---|---|---|
| Monodepth2 | 20.70 | 23.90 | 48.31 | 0.12 | 2.60 |  |
| DA3 Metric | 73.80 | 76.50 | 13.55 | 1.76 | 7.60 |  |
| DA3 Mono | 74.40 | 78.70 | 13.44 | 1.76 | 12.30 |  |
| Depth Anything V2 | 105.10 | 106.80 | 9.51 | 2.74 | 21.70 |  |
| Online VDA | 109.50 | 114.30 | 9.13 | 0.35 | 2.80 |  |
| DepthART metric (outdoor L) | 119.00 | 123.60 | 8.40 | 0.36 | 6.60 |  |
| MiDaS 3.1 | 149.90 | 151.70 | 6.67 | 2.54 | 20.00 |  |
| MapAnything | 164.10 | 169.30 | 6.09 | 5.57 | 24.00 |  |
| UniDepth V2 | 184.90 | 186.10 | 5.41 | 3.37 | 10.40 |  |
| UniDepth V2 (with camera) | 186.80 | 188.00 | 5.35 | 3.37 | 9.90 |  |
| UniK3D | 188.40 | 189.60 | 5.31 | 3.45 | 10.20 |  |
| UniK3D (with camera) | 191.40 | 192.50 | 5.22 | 3.70 | 10.20 |  |
| FoundationGeo 1.1 | 201.50 | 206.00 | 4.96 | 1.95 | 10.90 |  |
| ZoeDepth NK | 201.75 | 206.60 | 4.96 | 2.04 | 19.40 |  |
| Metric Anything | 224.30 | 227.90 | 4.46 | 2.40 | 6.50 |  |
| MoGe-2 | 243.30 | 247.20 | 4.11 | 2.43 | 6.00 |  |
| MoGe-2-Aerial | 285.60 | 288.70 | 3.50 | 2.59 | 12.50 |  |
| Marigold v1.1 | 537.65 | 542.00 | 1.86 | 4.04 | 12.50 |  |
| Metric3D v2 | 762.00 | 764.00 | 1.31 | 3.20 | 11.50 |  |
| Depth Pro | 769.20 | 774.40 | 1.30 | 3.96 | 9.30 |  |
| PXDepth | 834.50 | 838.60 | 1.20 | 4.41 | 10.80 |  |
| DA3 Nested | 1081.70 | 1099.25 | 0.92 | 7.46 | 25.10 | exceeds 8 GB: not comparable |
| Pixel-Perfect Depth | 3200.00 | 3206.40 | 0.31 | 4.84 | 15.10 |  |
| VDA Metric (subset) | 65949.60 | 75330.05 | 0.02 | 11.15 | 7.90 | exceeds 8 GB: not comparable |
| VDA (subset) | 71269.85 | 74809.01 | 0.01 | 11.15 | 7.70 | exceeds 8 GB: not comparable |

## 10. Does giving the camera help? (UniDepth V2, UniK3D)

Camera = AerialMetric's true intrinsics (converted to pixels). VisDrone has none, so only the without-camera versions can be used there.

| Model | Subset | Metric | without camera | with camera | change |
|---|---|---|---|---|---|
| UniDepth V2 | oblique | AbsRel raw | 0.286 | 0.250 | -0.037 |
| UniDepth V2 | oblique | δ1 raw (%) | 39.489 | 42.594 | 3.105 |
| UniDepth V2 | oblique | GT/pred | 1.299 | 1.277 | -0.022 |
| UniDepth V2 | oblique | AbsRel ss | 0.033 | 0.032 | -0.001 |
| UniDepth V2 | decoupled | AbsRel raw | 0.224 | 0.173 | -0.051 |
| UniDepth V2 | decoupled | δ1 raw (%) | 41.585 | 62.377 | 20.791 |
| UniDepth V2 | decoupled | GT/pred | 1.283 | 1.205 | -0.078 |
| UniDepth V2 | decoupled | AbsRel ss | 0.018 | 0.018 | -0.000 |
| UniK3D | oblique | AbsRel raw | 0.246 | 0.214 | -0.032 |
| UniK3D | oblique | δ1 raw (%) | 51.126 | 53.316 | 2.191 |
| UniK3D | oblique | GT/pred | 1.213 | 1.216 | 0.002 |
| UniK3D | oblique | AbsRel ss | 0.032 | 0.032 | -0.000 |
| UniK3D | decoupled | AbsRel raw | 0.189 | 0.137 | -0.052 |
| UniK3D | decoupled | δ1 raw (%) | 55.480 | 80.398 | 24.918 |
| UniK3D | decoupled | GT/pred | 1.226 | 1.152 | -0.074 |
| UniK3D | decoupled | AbsRel ss | 0.017 | 0.018 | 0.000 |

## 11. What aerial training changes (MoGe-2 -> MoGe-2-Aerial, same network)

Decoupled is the fair comparison: MoGe-2-Aerial has seen several Oblique locations in training.

| Subset | Metric | MoGe-2 | MoGe-2-Aerial | change |
|---|---|---|---|---|
| oblique | AbsRel raw | 0.480 | 0.124 | -74% |
| oblique | δ1 raw (%) | 9.221 | 84.300 | +814% |
| oblique | RMSE raw (m) | 76.210 | 18.905 | -75% |
| oblique | GT/pred | 2.036 | 1.021 | -50% |
| oblique | AbsRel s | 0.042 | 0.035 | -16% |
| oblique | AbsRel ss | 0.034 | 0.030 | -13% |
| oblique | δ1 ss (%) | 98.832 | 99.148 | +0% |
| decoupled | AbsRel raw | 0.370 | 0.127 | -66% |
| decoupled | δ1 raw (%) | 25.268 | 84.779 | +236% |
| decoupled | RMSE raw (m) | 44.383 | 14.963 | -66% |
| decoupled | GT/pred | 1.500 | 1.012 | -33% |
| decoupled | AbsRel s | 0.025 | 0.022 | -12% |
| decoupled | AbsRel ss | 0.017 | 0.016 | -6% |
| decoupled | δ1 ss (%) | 99.860 | 99.910 | +0% |

## 12. Who is best at what

| Subset | Group | Metric | Best | 2nd | MoGe-2-Aerial |
|---|---|---|---|---|---|
| oblique | ranking | AbsRel ss (primary) | MoGe-2-Aerial (0.030) | VDA (subset) (0.032) | #1 of 25 (0.030) |
| oblique | ranking | δ1 ss | VDA (subset) (99.3%) | UniK3D (with camera) (99.2%) | #6 of 25 (99.1%) |
| oblique | ranking | RMSE ss | MoGe-2-Aerial (6.246) | VDA (subset) (6.459) | #1 of 25 (6.246) |
| oblique | metres | AbsRel raw | MoGe-2-Aerial (0.124) | FoundationGeo 1.1 (0.205) | #1 of 16 (0.124) |
| oblique | metres | δ1 raw | MoGe-2-Aerial (84.3%) | FoundationGeo 1.1 (57.3%) | #1 of 16 (84.3%) |
| oblique | metres | RMSE raw | MoGe-2-Aerial (18.905) | FoundationGeo 1.1 (35.196) | #1 of 16 (18.905) |
| oblique | metres | scale closest to 1 | MoGe-2-Aerial (1.021) | FoundationGeo 1.1 (1.197) | #1 of 16 (1.021) |
| oblique | metres | images within ±10% scale | MoGe-2-Aerial (58.9%) | FoundationGeo 1.1 (25.5%) | #1 of 16 (58.9%) |
| oblique | shape | AbsRel s (scale-only) | MoGe-2-Aerial (0.035) | UniDepth V2 (0.038) | #1 of 16 (0.035) |
| oblique | ordering | rank correlation with GT | MoGe-2-Aerial (0.975) | UniK3D (with camera) (0.964) | #1 of 25 (0.975) |
| oblique | speed | time per image (ms) | Monodepth2 (20.100) | DA3 Metric (75.200) | #17 of 25 (284.700) |
| decoupled | ranking | AbsRel ss (primary) | MoGe-2-Aerial (0.016) | MoGe-2 (0.017) | #1 of 25 (0.016) |
| decoupled | ranking | δ1 ss | MoGe-2-Aerial (99.9%) | UniK3D (with camera) (99.9%) | #1 of 25 (99.9%) |
| decoupled | ranking | RMSE ss | MoGe-2-Aerial (2.385) | MoGe-2 (2.476) | #1 of 25 (2.385) |
| decoupled | metres | AbsRel raw | MoGe-2-Aerial (0.127) | UniK3D (with camera) (0.137) | #1 of 16 (0.127) |
| decoupled | metres | δ1 raw | MoGe-2-Aerial (84.8%) | UniK3D (with camera) (80.4%) | #1 of 16 (84.8%) |
| decoupled | metres | RMSE raw | MoGe-2-Aerial (14.963) | UniK3D (with camera) (16.828) | #1 of 16 (14.963) |
| decoupled | metres | scale closest to 1 | MoGe-2-Aerial (1.012) | UniK3D (with camera) (1.152) | #1 of 16 (1.012) |
| decoupled | metres | images within ±10% scale | MoGe-2-Aerial (49.1%) | UniK3D (with camera) (28.9%) | #1 of 16 (49.1%) |
| decoupled | shape | AbsRel s (scale-only) | MoGe-2-Aerial (0.022) | UniK3D (with camera) (0.023) | #1 of 16 (0.022) |
| decoupled | ordering | rank correlation with GT | MoGe-2-Aerial (0.989) | MoGe-2 (0.988) | #1 of 25 (0.989) |
| decoupled | speed | time per image (ms) | Monodepth2 (21.500) | DA3 Metric (71.800) | #17 of 25 (285.800) |

## 13. Does the 10% valid-ground-truth rule change the ranking?

Rank correlation 1.000 = identical order.

| Subset | Threshold | rank correlation | models changing rank |
|---|---|---|---|
| oblique | 5% vs 10% | 0.998 | 4 |
| oblique | 20% vs 10% | 0.999 | 2 |
| decoupled | 5% vs 10% | 1.000 | 0 |
| decoupled | 20% vs 10% | 1.000 | 0 |

## Not measured here (and why)

- **Object-level accuracy:** AerialMetric has no ground truth on moving objects (cars / people are masked out of the 3D reconstruction), so object depth cannot be scored here. It is tested on VisDrone through tracking.
- **Temporal stability:** AerialMetric images are single photos, not videos; stability is tested on VisDrone.
- **Altitude / pitch / lens breakdown:** waits for the Decoupled metadata format (notebook cell X4).