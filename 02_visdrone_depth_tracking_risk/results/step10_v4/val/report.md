# Step 10a (rule v3) - collision-risk events, val

Rule v3: distances in the larger object's size, DCA <= 1.0, pair close now (<= 3 sizes), someone moving >= 1.0 sizes/s, slow movers standing, tracks >= 15 frames old, no box jumps. Main threshold TTC <= 1.5 s.

Image-plane proxies: time to closest approach t* (camera-compensated, constant velocity) and distance at closest approach (in object sizes, <= 1.0); an event lasts >= 5 frames. New in version 2: following / parallel pairs and slowly closing pairs are removed; main analysis on vehicle-involved pairs; depth gate v2 compares the depths extrapolated to the moment of closest approach (v1 = depths now, for comparison). Reference = the same rules on the ground-truth tracks; this measures agreement with ground-truth trajectories, not true danger.

## Removed by the interaction filters (pair-frames, all videos)

| index | candidate pair-frames removed |
|---|---|
| pipeline_following_or_parallel | 295 |
| pipeline_slow_closing | 1731 |
| reference_following_or_parallel | 588 |
| reference_slow_closing | 3057 |

## Without depth gate - vehicle-involved pairs (main)

| threshold_s | pipeline_events | reference_events | matched | precision | recall | f1 | timing_error_s |
|---|---|---|---|---|---|---|---|
| 1.500 | 135 | 278 | 91 | 0.674 | 0.327 | 0.441 | 0.067 |
| 2.000 | 150 | 290 | 99 | 0.660 | 0.341 | 0.450 | 0.067 |
| 2.500 | 155 | 294 | 103 | 0.665 | 0.350 | 0.459 | 0.067 |
| 3.000 | 155 | 294 | 103 | 0.665 | 0.350 | 0.459 | 0.067 |

## Without depth gate - all pairs

| threshold_s | pipeline_events | reference_events | matched | precision | recall | f1 | timing_error_s |
|---|---|---|---|---|---|---|---|
| 1.500 | 208 | 418 | 138 | 0.663 | 0.330 | 0.441 | 0.067 |
| 2.000 | 224 | 432 | 148 | 0.661 | 0.343 | 0.451 | 0.067 |
| 2.500 | 230 | 437 | 152 | 0.661 | 0.348 | 0.456 | 0.083 |
| 3.000 | 230 | 437 | 152 | 0.661 | 0.348 | 0.456 | 0.083 |

## With depth gate - vehicle-involved pairs (best 2 per threshold and gate version, by F1)

| threshold_s | gate_version | gate | g | pipeline_events | matched | precision | recall | f1 |
|---|---|---|---|---|---|---|---|---|
| 3.000 | v2 | da3_mono | 0.750 | 155 | 103 | 0.665 | 0.350 | 0.459 |
| 3.000 | v1 | da3_mono | 0.750 | 155 | 103 | 0.665 | 0.350 | 0.459 |
| 3.000 | v2 | da3_mono | 0.500 | 155 | 103 | 0.665 | 0.350 | 0.459 |
| 3.000 | v1 | da3_mono | 0.500 | 155 | 103 | 0.665 | 0.350 | 0.459 |
| 2.500 | v1 | unik3d | 0.750 | 155 | 103 | 0.665 | 0.350 | 0.459 |
| 2.500 | v2 | unik3d | 0.750 | 155 | 103 | 0.665 | 0.350 | 0.459 |
| 2.500 | v1 | unik3d | 1.000 | 155 | 103 | 0.665 | 0.350 | 0.459 |
| 2.500 | v2 | unik3d | 1.000 | 155 | 103 | 0.665 | 0.350 | 0.459 |
| 2.000 | v2 | da3_mono | 0.750 | 150 | 99 | 0.660 | 0.341 | 0.450 |
| 2.000 | v1 | da3_mono | 0.750 | 150 | 99 | 0.660 | 0.341 | 0.450 |
| 2.000 | v2 | da3_mono | 0.500 | 150 | 99 | 0.660 | 0.341 | 0.450 |
| 2.000 | v1 | da3_mono | 0.500 | 150 | 99 | 0.660 | 0.341 | 0.450 |
| 1.500 | v2 | unik3d | 0.500 | 135 | 91 | 0.674 | 0.327 | 0.441 |
| 1.500 | v1 | unik3d | 0.500 | 135 | 91 | 0.674 | 0.327 | 0.441 |
| 1.500 | v2 | unik3d | 0.300 | 135 | 91 | 0.674 | 0.327 | 0.441 |
| 1.500 | v1 | unik3d | 0.300 | 135 | 91 | 0.674 | 0.327 | 0.441 |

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
| cyclist-cyclist | 49 | 82 |
| cyclist-pedestrian | 23 | 49 |
| cyclist-vehicle | 61 | 109 |
| pedestrian-pedestrian | 3 | 12 |
| pedestrian-vehicle | 9 | 27 |
| vehicle-vehicle | 85 | 158 |

All numbers: `scores.csv`, `events_pipeline.csv`, `events_reference.csv`, `filtered_counts.csv`; figures: `figures/`.