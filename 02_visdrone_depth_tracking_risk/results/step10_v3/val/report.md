# Step 10a (rule v3) - collision-risk events, val

Rule v3: distances in the larger object's size, DCA <= 0.5, pair close now (<= 3 sizes), someone moving >= 1.0 sizes/s, slow movers standing, tracks >= 15 frames old, no box jumps. Main threshold TTC <= 1.5 s.

Image-plane proxies: time to closest approach t* (camera-compensated, constant velocity) and distance at closest approach (in object sizes, <= 1.0); an event lasts >= 5 frames. New in version 2: following / parallel pairs and slowly closing pairs are removed; main analysis on vehicle-involved pairs; depth gate v2 compares the depths extrapolated to the moment of closest approach (v1 = depths now, for comparison). Reference = the same rules on the ground-truth tracks; this measures agreement with ground-truth trajectories, not true danger.

## Removed by the interaction filters (pair-frames, all videos)

| index | candidate pair-frames removed |
|---|---|
| pipeline_following_or_parallel | 644 |
| pipeline_slow_closing | 2556 |
| reference_following_or_parallel | 1606 |
| reference_slow_closing | 4080 |

## Without depth gate - vehicle-involved pairs (main)

| threshold_s | pipeline_events | reference_events | matched | precision | recall | f1 | timing_error_s |
|---|---|---|---|---|---|---|---|
| 1.500 | 130 | 275 | 85 | 0.654 | 0.309 | 0.420 | 0.133 |
| 2.000 | 147 | 296 | 94 | 0.639 | 0.318 | 0.424 | 0.100 |
| 2.500 | 150 | 299 | 97 | 0.647 | 0.324 | 0.432 | 0.100 |
| 3.000 | 152 | 300 | 97 | 0.638 | 0.323 | 0.429 | 0.100 |

## Without depth gate - all pairs

| threshold_s | pipeline_events | reference_events | matched | precision | recall | f1 | timing_error_s |
|---|---|---|---|---|---|---|---|
| 1.500 | 259 | 472 | 140 | 0.541 | 0.297 | 0.383 | 0.133 |
| 2.000 | 282 | 504 | 154 | 0.546 | 0.306 | 0.392 | 0.133 |
| 2.500 | 286 | 511 | 157 | 0.549 | 0.307 | 0.394 | 0.133 |
| 3.000 | 288 | 512 | 157 | 0.545 | 0.307 | 0.392 | 0.133 |

## With depth gate - vehicle-involved pairs (best 2 per threshold and gate version, by F1)

| threshold_s | gate_version | gate | g | pipeline_events | matched | precision | recall | f1 |
|---|---|---|---|---|---|---|---|---|
| 2.500 | v2 | unik3d | 0.750 | 149 | 97 | 0.651 | 0.324 | 0.433 |
| 2.500 | v1 | unik3d | 1.000 | 149 | 97 | 0.651 | 0.324 | 0.433 |
| 2.500 | v2 | unik3d | 1.000 | 150 | 97 | 0.647 | 0.324 | 0.432 |
| 2.500 | v1 | unik3d | 0.750 | 147 | 96 | 0.653 | 0.321 | 0.430 |
| 3.000 | v1 | unik3d | 1.000 | 151 | 97 | 0.642 | 0.323 | 0.430 |
| 3.000 | v2 | unik3d | 0.750 | 151 | 97 | 0.642 | 0.323 | 0.430 |
| 3.000 | v2 | unik3d | 1.000 | 152 | 97 | 0.638 | 0.323 | 0.429 |
| 3.000 | v1 | unik3d | 0.750 | 149 | 96 | 0.644 | 0.320 | 0.428 |
| 2.000 | v1 | unik3d | 1.000 | 146 | 94 | 0.644 | 0.318 | 0.425 |
| 2.000 | v2 | unik3d | 0.750 | 146 | 94 | 0.644 | 0.318 | 0.425 |
| 2.000 | v2 | unik3d | 1.000 | 147 | 94 | 0.639 | 0.318 | 0.424 |
| 2.000 | v1 | unik3d | 0.750 | 144 | 93 | 0.646 | 0.314 | 0.423 |
| 1.500 | v2 | unik3d | 0.750 | 129 | 85 | 0.659 | 0.309 | 0.421 |
| 1.500 | v1 | unik3d | 1.000 | 129 | 85 | 0.659 | 0.309 | 0.421 |
| 1.500 | v2 | da3_mono | 0.500 | 125 | 84 | 0.672 | 0.305 | 0.420 |
| 1.500 | v1 | unik3d | 0.750 | 127 | 84 | 0.661 | 0.305 | 0.418 |

## Share of vehicle-involved events the gate calls 'different depth' (all thresholds)

Whether these are false alarms is decided by the manual audit (step 10b).

| model | g | ref_flagged_v1 | ref_flagged_v2 | pipe_flagged_v1 | pipe_flagged_v2 |
|---|---|---|---|---|---|
| da3_mono | 0.050 | 0.717 | 0.767 | 0.855 | 0.842 |
| da3_mono | 0.100 | 0.553 | 0.507 | 0.691 | 0.566 |
| da3_mono | 0.200 | 0.323 | 0.220 | 0.507 | 0.257 |
| da3_mono | 0.300 | 0.220 | 0.117 | 0.382 | 0.164 |
| da3_mono | 0.500 | 0.097 | 0.043 | 0.151 | 0.053 |
| da3_mono | 0.750 | 0.023 | 0.027 | 0.059 | 0.033 |
| da3_mono | 1.000 | 0.003 | 0.013 | 0.026 | 0.020 |
| unik3d | 0.050 | 0.710 | 0.720 | 0.822 | 0.737 |
| unik3d | 0.100 | 0.513 | 0.417 | 0.671 | 0.434 |
| unik3d | 0.200 | 0.297 | 0.153 | 0.461 | 0.191 |
| unik3d | 0.300 | 0.203 | 0.040 | 0.270 | 0.079 |
| unik3d | 0.500 | 0.030 | 0.010 | 0.066 | 0.020 |
| unik3d | 0.750 | 0.003 | 0.003 | 0.020 | 0.007 |
| unik3d | 1.000 | 0.000 | 0.003 | 0.007 | 0.000 |

## Events by pair type (all thresholds)

| pair_type | pipeline | reference |
|---|---|---|
| cyclist-cyclist | 37 | 82 |
| cyclist-pedestrian | 29 | 46 |
| cyclist-vehicle | 66 | 110 |
| pedestrian-pedestrian | 70 | 84 |
| pedestrian-vehicle | 20 | 39 |
| vehicle-vehicle | 66 | 151 |

All numbers: `scores.csv`, `events_pipeline.csv`, `events_reference.csv`, `filtered_counts.csv`; figures: `figures/`.