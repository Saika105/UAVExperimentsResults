# Step 10a (rule v3) - collision-risk events, val

Rule v3: distances in the larger object's size, DCA <= 1.0, pair close now (<= 3 sizes), someone moving >= 1.0 sizes/s, slow movers standing, tracks >= 15 frames old, no box jumps. Main threshold TTC <= 1.5 s.

Image-plane proxies: time to closest approach t* (camera-compensated, constant velocity) and distance at closest approach (in object sizes, <= 1.0); an event lasts >= 5 frames. New in version 2: following / parallel pairs and slowly closing pairs are removed; main analysis on vehicle-involved pairs; depth gate v2 compares the depths extrapolated to the moment of closest approach (v1 = depths now, for comparison). Reference = the same rules on the ground-truth tracks; this measures agreement with ground-truth trajectories, not true danger.

## Removed by the interaction filters (pair-frames, all videos)

| index | candidate pair-frames removed |
|---|---|
| pipeline_following_or_parallel | 1375 |
| pipeline_slow_closing | 4401 |
| reference_following_or_parallel | 2752 |
| reference_slow_closing | 7296 |

## Without depth gate - vehicle-involved pairs (main)

| threshold_s | pipeline_events | reference_events | matched | precision | recall | f1 | timing_error_s |
|---|---|---|---|---|---|---|---|
| 1.500 | 221 | 474 | 147 | 0.665 | 0.310 | 0.423 | 0.067 |
| 2.000 | 243 | 494 | 158 | 0.650 | 0.320 | 0.429 | 0.083 |
| 2.500 | 250 | 502 | 162 | 0.648 | 0.323 | 0.431 | 0.083 |
| 3.000 | 250 | 503 | 163 | 0.652 | 0.324 | 0.433 | 0.100 |

## Without depth gate - all pairs

| threshold_s | pipeline_events | reference_events | matched | precision | recall | f1 | timing_error_s |
|---|---|---|---|---|---|---|---|
| 1.500 | 468 | 827 | 262 | 0.560 | 0.317 | 0.405 | 0.100 |
| 2.000 | 495 | 857 | 279 | 0.564 | 0.326 | 0.413 | 0.100 |
| 2.500 | 504 | 870 | 283 | 0.562 | 0.325 | 0.412 | 0.100 |
| 3.000 | 504 | 871 | 284 | 0.563 | 0.326 | 0.413 | 0.100 |

## With depth gate - vehicle-involved pairs (best 2 per threshold and gate version, by F1)

| threshold_s | gate_version | gate | g | pipeline_events | matched | precision | recall | f1 |
|---|---|---|---|---|---|---|---|---|
| 3.000 | v1 | unik3d | 0.300 | 250 | 163 | 0.652 | 0.324 | 0.433 |
| 3.000 | v2 | unik3d | 0.300 | 250 | 163 | 0.652 | 0.324 | 0.433 |
| 3.000 | v1 | unik3d | 0.500 | 250 | 163 | 0.652 | 0.324 | 0.433 |
| 3.000 | v2 | unik3d | 0.500 | 250 | 163 | 0.652 | 0.324 | 0.433 |
| 2.500 | v1 | da3_mono | 0.200 | 250 | 162 | 0.648 | 0.323 | 0.431 |
| 2.500 | v2 | da3_mono | 0.200 | 250 | 162 | 0.648 | 0.323 | 0.431 |
| 2.500 | v1 | da3_mono | 0.300 | 250 | 162 | 0.648 | 0.323 | 0.431 |
| 2.500 | v2 | da3_mono | 0.300 | 250 | 162 | 0.648 | 0.323 | 0.431 |
| 2.000 | v2 | da3_mono | 0.750 | 243 | 158 | 0.650 | 0.320 | 0.429 |
| 2.000 | v1 | da3_mono | 0.750 | 243 | 158 | 0.650 | 0.320 | 0.429 |
| 2.000 | v2 | da3_mono | 0.500 | 243 | 158 | 0.650 | 0.320 | 0.429 |
| 2.000 | v1 | da3_mono | 0.500 | 243 | 158 | 0.650 | 0.320 | 0.429 |
| 1.500 | v2 | unik3d | 0.500 | 221 | 147 | 0.665 | 0.310 | 0.423 |
| 1.500 | v1 | unik3d | 0.500 | 221 | 147 | 0.665 | 0.310 | 0.423 |
| 1.500 | v2 | unik3d | 0.300 | 221 | 147 | 0.665 | 0.310 | 0.423 |
| 1.500 | v1 | unik3d | 0.300 | 221 | 147 | 0.665 | 0.310 | 0.423 |

## Share of vehicle-involved events the gate calls 'different depth' (all thresholds)

Whether these are false alarms is decided by the manual audit (step 10b).

| model | g | ref_flagged_v1 | ref_flagged_v2 | pipe_flagged_v1 | pipe_flagged_v2 |
|---|---|---|---|---|---|
| da3_mono | 0.050 | 0.000 | 0.000 | 0.000 | 0.000 |
| da3_mono | 0.100 | 0.000 | 0.000 | 0.000 | 0.000 |
| da3_mono | 0.200 | 0.000 | 0.000 | 0.000 | 0.000 |
| da3_mono | 0.300 | 0.000 | 0.000 | 0.000 | 0.000 |
| da3_mono | 0.500 | 0.000 | 0.000 | 0.000 | 0.000 |
| da3_mono | 0.750 | 0.000 | 0.000 | 0.000 | 0.000 |
| da3_mono | 1.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| unik3d | 0.050 | 0.000 | 0.000 | 0.000 | 0.000 |
| unik3d | 0.100 | 0.000 | 0.000 | 0.000 | 0.000 |
| unik3d | 0.200 | 0.000 | 0.000 | 0.000 | 0.000 |
| unik3d | 0.300 | 0.000 | 0.000 | 0.000 | 0.000 |
| unik3d | 0.500 | 0.000 | 0.000 | 0.000 | 0.000 |
| unik3d | 0.750 | 0.000 | 0.000 | 0.000 | 0.000 |
| unik3d | 1.000 | 0.000 | 0.000 | 0.000 | 0.000 |

## Events by pair type (all thresholds)

| pair_type | pipeline | reference |
|---|---|---|
| cyclist-cyclist | 66 | 138 |
| cyclist-pedestrian | 56 | 86 |
| cyclist-vehicle | 80 | 166 |
| pedestrian-pedestrian | 132 | 144 |
| pedestrian-vehicle | 32 | 56 |
| vehicle-vehicle | 138 | 281 |

All numbers: `scores.csv`, `events_pipeline.csv`, `events_reference.csv`, `filtered_counts.csv`; figures: `figures/`.