# AerialMetric full benchmark - 2026-10-27 04:45:59

Main results: images with >= 10% valid ground truth. Mean over images (median for scale and ms).
med_* = scale-only alignment (strict), aligned_* = scale + shift, raw_* = metres as predicted (metric models).
Ranking by med_absrel (lower is better); log-depth models (PXDepth, Pixel-Perfect Depth) have no scale-only score and are ranked by aligned_absrel in a separate list.

## Oblique

| label                       |   images |   med_absrel |   med_delta1 |   aligned_absrel |   raw_absrel |   raw_delta1 |   scale_gt_over_pred |        ms |
|:----------------------------|---------:|-------------:|-------------:|-----------------:|-------------:|-------------:|---------------------:|----------:|
| MoGe-2-Aerial               |     1201 |        0.035 |       98.417 |            0.030 |        0.124 |       84.300 |                1.021 |   284.700 |
| UniDepth V2                 |     1201 |        0.038 |       98.566 |            0.033 |        0.286 |       39.489 |                1.299 |   185.100 |
| UniK3D                      |     1201 |        0.038 |       98.514 |            0.032 |        0.246 |       51.126 |                1.213 |   188.500 |
| UniDepth V2 (with camera)   |     1201 |        0.039 |       98.488 |            0.032 |        0.250 |       42.594 |                1.277 |   187.000 |
| UniK3D (with camera)        |     1201 |        0.039 |       98.463 |            0.032 |        0.214 |       53.316 |                1.216 |   191.700 |
| MoGe-2                      |     1201 |        0.042 |       97.823 |            0.034 |        0.480 |        9.221 |                2.036 |   242.300 |
| FoundationGeo 1.1           |     1201 |        0.042 |       97.979 |            0.038 |        0.205 |       57.299 |                1.197 |   203.100 |
| Metric Anything             |     1201 |        0.043 |       97.863 |            0.035 |        0.499 |        8.978 |                2.110 |   223.300 |
| MapAnything                 |     1201 |        0.048 |       97.616 |            0.043 |        0.939 |        0.000 |               20.093 |   165.300 |
| DA3 Nested                  |     1201 |        0.048 |       97.379 |            0.043 |        0.945 |        0.000 |               39.701 |  1082.700 |
| Depth Pro                   |     1201 |        0.082 |       93.103 |            0.046 |        0.967 |        0.000 |               44.133 |   768.900 |
| DA3 Metric                  |     1201 |        0.086 |       92.816 |            0.067 |        0.930 |        0.000 |               39.978 |    75.200 |
| VDA Metric (subset)         |      100 |        0.095 |       92.331 |            0.054 |        0.856 |        0.000 |                8.746 | 62941.400 |
| ZoeDepth NK                 |     1201 |        0.108 |       88.367 |            0.075 |        0.958 |        0.000 |               43.015 |   199.500 |
| Metric3D v2                 |     1201 |        0.108 |       88.930 |            0.084 |        0.723 |        0.095 |                3.795 |   761.900 |
| DA3 Mono                    |     1201 |        0.114 |       84.412 |            0.041 |      nan     |      nan     |              nan     |    75.500 |
| DepthART metric (outdoor L) |     1201 |        0.202 |       67.164 |            0.075 |        0.864 |        0.468 |                9.766 |   119.500 |
| VDA (subset)                |      100 |        0.291 |       61.128 |            0.032 |      nan     |      nan     |              nan     | 68868.100 |
| Marigold v1.1               |     1201 |        0.361 |       48.298 |            0.070 |      nan     |      nan     |              nan     |   539.900 |
| Monodepth2                  |     1201 |        0.413 |       46.125 |            0.114 |      nan     |      nan     |              nan     |    20.100 |
| Online VDA                  |     1201 |        0.863 |       56.487 |            0.052 |      nan     |      nan     |              nan     |   109.700 |
| MiDaS 3.1                   |     1201 |       18.158 |       45.504 |            0.051 |      nan     |      nan     |              nan     |   150.100 |
| Depth Anything V2           |     1201 |       76.472 |       48.064 |            0.044 |      nan     |      nan     |              nan     |   103.300 |

Log-depth models (ranked by aligned_absrel):

| label               |   images |   med_absrel |   med_delta1 |   aligned_absrel |   raw_absrel |   raw_delta1 |   scale_gt_over_pred |       ms |
|:--------------------|---------:|-------------:|-------------:|-----------------:|-------------:|-------------:|---------------------:|---------:|
| Pixel-Perfect Depth |     1201 |          nan |          nan |            0.047 |          nan |          nan |                  nan | 3183.500 |
| PXDepth             |     1201 |          nan |          nan |            0.048 |          nan |          nan |                  nan |  835.700 |

Ranking sensitivity to the minimum valid-GT share:

- 5%: rank correlation with the 10% ranking = 1.000 (identical order)
- 20%: rank correlation with the 10% ranking = 0.999

## Decoupled

| label                       |   images |   med_absrel |   med_delta1 |   aligned_absrel |   raw_absrel |   raw_delta1 |   scale_gt_over_pred |        ms |
|:----------------------------|---------:|-------------:|-------------:|-----------------:|-------------:|-------------:|---------------------:|----------:|
| MoGe-2-Aerial               |     4625 |        0.022 |       99.447 |            0.016 |        0.127 |       84.779 |                1.012 |   285.800 |
| UniK3D (with camera)        |     4625 |        0.023 |       99.592 |            0.018 |        0.137 |       80.398 |                1.152 |   191.000 |
| UniK3D                      |     4625 |        0.025 |       99.591 |            0.017 |        0.189 |       55.480 |                1.226 |   187.200 |
| UniDepth V2 (with camera)   |     4625 |        0.025 |       99.384 |            0.018 |        0.173 |       62.377 |                1.205 |   185.700 |
| MoGe-2                      |     4625 |        0.025 |       99.266 |            0.017 |        0.370 |       25.268 |                1.500 |   243.500 |
| Metric Anything             |     4625 |        0.026 |       99.297 |            0.019 |        0.354 |       34.054 |                1.467 |   224.700 |
| UniDepth V2                 |     4625 |        0.027 |       99.437 |            0.018 |        0.224 |       41.585 |                1.283 |   183.700 |
| FoundationGeo 1.1           |     4625 |        0.027 |       99.292 |            0.019 |        0.205 |       47.828 |                1.256 |   199.700 |
| MapAnything                 |     4625 |        0.029 |       99.480 |            0.021 |        0.929 |        0.000 |               15.148 |   153.700 |
| DA3 Nested                  |     4625 |        0.030 |       99.282 |            0.021 |        0.929 |        0.000 |               18.889 |  1081.500 |
| Depth Pro                   |     4625 |        0.071 |       94.637 |            0.027 |        0.972 |        0.000 |               42.378 |   769.300 |
| DA3 Metric                  |     4625 |        0.072 |       95.612 |            0.045 |        0.924 |        0.000 |               17.595 |    71.800 |
| ZoeDepth NK                 |     4625 |        0.090 |       92.615 |            0.040 |        0.957 |        0.000 |               40.398 |   203.400 |
| Metric3D v2                 |     4625 |        0.096 |       91.688 |            0.067 |        0.720 |        0.010 |                3.765 |   762.000 |
| VDA Metric (subset)         |      100 |        0.099 |       91.352 |            0.038 |        0.866 |        0.000 |                7.887 | 69337.800 |
| DA3 Mono                    |     4625 |        0.122 |       81.258 |            0.020 |      nan     |      nan     |              nan     |    73.600 |
| DepthART metric (outdoor L) |     4625 |        0.214 |       64.219 |            0.059 |        0.868 |        0.000 |                8.312 |   118.500 |
| Online VDA                  |     4625 |        0.325 |       59.997 |            0.031 |      nan     |      nan     |              nan     |   109.500 |
| VDA (subset)                |      100 |        0.365 |       51.943 |            0.024 |      nan     |      nan     |              nan     | 71884.050 |
| Marigold v1.1               |     4625 |        0.374 |       43.279 |            0.046 |      nan     |      nan     |              nan     |   509.300 |
| Monodepth2                  |     4625 |        0.421 |       43.692 |            0.092 |      nan     |      nan     |              nan     |    21.500 |
| Depth Anything V2           |     4625 |        1.165 |       47.182 |            0.022 |      nan     |      nan     |              nan     |   105.400 |
| MiDaS 3.1                   |     4625 |       16.337 |       43.505 |            0.030 |      nan     |      nan     |              nan     |   149.800 |

Log-depth models (ranked by aligned_absrel):

| label               |   images |   med_absrel |   med_delta1 |   aligned_absrel |   raw_absrel |   raw_delta1 |   scale_gt_over_pred |       ms |
|:--------------------|---------:|-------------:|-------------:|-----------------:|-------------:|-------------:|---------------------:|---------:|
| PXDepth             |     4625 |          nan |          nan |            0.023 |          nan |          nan |                  nan |  824.700 |
| Pixel-Perfect Depth |     4625 |          nan |          nan |            0.027 |          nan |          nan |                  nan | 3200.300 |

Ranking sensitivity to the minimum valid-GT share:

- 5%: rank correlation with the 10% ranking = 1.000 (identical order)
- 20%: rank correlation with the 10% ranking = 1.000 (identical order)
