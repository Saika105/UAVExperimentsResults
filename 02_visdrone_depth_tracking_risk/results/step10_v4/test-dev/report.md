# Step 10a (rule v3) - collision-risk events, test-dev

Rule v3: distances in the larger object's size, DCA <= 1.0, pair close now (<= 3 sizes), someone moving >= 1.0 sizes/s, slow movers standing, tracks >= 15 frames old, no box jumps. Main threshold TTC <= 1.5 s.

Image-plane proxies: time to closest approach t* (camera-compensated, constant velocity) and distance at closest approach (in object sizes, <= 1.0); an event lasts >= 5 frames. New in version 2: following / parallel pairs and slowly closing pairs are removed; main analysis on vehicle-involved pairs; depth gate v2 compares the depths extrapolated to the moment of closest approach (v1 = depths now, for comparison). Reference = the same rules on the ground-truth tracks; this measures agreement with ground-truth trajectories, not true danger.

## Removed by the interaction filters (pair-frames, all videos)

| index | candidate pair-frames removed |
|---|---|
| pipeline_following_or_parallel | 122 |
| pipeline_slow_closing | 1233 |
| reference_following_or_parallel | 329 |
| reference_slow_closing | 2717 |

## Without depth gate - vehicle-involved pairs (main)

| threshold_s | pipeline_events | reference_events | matched | precision | recall | f1 | timing_error_s |
|---|---|---|---|---|---|---|---|
| 1.500 | 209 | 302 | 110 | 0.526 | 0.364 | 0.431 | 0.067 |
| 2.000 | 219 | 312 | 113 | 0.516 | 0.362 | 0.426 | 0.067 |
| 2.500 | 222 | 317 | 113 | 0.509 | 0.356 | 0.419 | 0.067 |
| 3.000 | 222 | 317 | 113 | 0.509 | 0.356 | 0.419 | 0.067 |

## Without depth gate - all pairs

| threshold_s | pipeline_events | reference_events | matched | precision | recall | f1 | timing_error_s |
|---|---|---|---|---|---|---|---|
| 1.500 | 272 | 516 | 145 | 0.533 | 0.281 | 0.368 | 0.067 |
| 2.000 | 285 | 530 | 150 | 0.526 | 0.283 | 0.368 | 0.067 |
| 2.500 | 289 | 536 | 151 | 0.522 | 0.282 | 0.366 | 0.067 |
| 3.000 | 289 | 536 | 151 | 0.522 | 0.282 | 0.366 | 0.067 |

## With depth gate - vehicle-involved pairs (best 2 per threshold and gate version, by F1)

| threshold_s | gate_version | gate | g | pipeline_events | matched | precision | recall | f1 |
|---|---|---|---|---|---|---|---|---|
| 1.500 | v1 | da3_mono | 0.050 | 209 | 110 | 0.526 | 0.364 | 0.431 |
| 1.500 | v2 | da3_mono | 0.050 | 209 | 110 | 0.526 | 0.364 | 0.431 |
| 1.500 | v1 | da3_mono | 0.100 | 209 | 110 | 0.526 | 0.364 | 0.431 |
| 1.500 | v2 | da3_mono | 0.100 | 209 | 110 | 0.526 | 0.364 | 0.431 |
| 2.000 | v1 | da3_mono | 0.050 | 219 | 113 | 0.516 | 0.362 | 0.426 |
| 2.000 | v2 | da3_mono | 0.050 | 219 | 113 | 0.516 | 0.362 | 0.426 |
| 2.000 | v1 | da3_mono | 0.100 | 219 | 113 | 0.516 | 0.362 | 0.426 |
| 2.000 | v2 | da3_mono | 0.100 | 219 | 113 | 0.516 | 0.362 | 0.426 |
| 2.500 | v1 | da3_mono | 0.050 | 222 | 113 | 0.509 | 0.356 | 0.419 |
| 2.500 | v2 | da3_mono | 0.050 | 222 | 113 | 0.509 | 0.356 | 0.419 |
| 2.500 | v1 | da3_mono | 0.100 | 222 | 113 | 0.509 | 0.356 | 0.419 |
| 2.500 | v2 | da3_mono | 0.100 | 222 | 113 | 0.509 | 0.356 | 0.419 |
| 3.000 | v1 | da3_mono | 0.050 | 222 | 113 | 0.509 | 0.356 | 0.419 |
| 3.000 | v2 | da3_mono | 0.050 | 222 | 113 | 0.509 | 0.356 | 0.419 |
| 3.000 | v1 | da3_mono | 0.100 | 222 | 113 | 0.509 | 0.356 | 0.419 |
| 3.000 | v2 | da3_mono | 0.100 | 222 | 113 | 0.509 | 0.356 | 0.419 |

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
| cyclist-cyclist | 66.000 | 170 |
| cyclist-pedestrian | 1.000 | 42 |
| cyclist-vehicle | 96.000 | 199 |
| pedestrian-pedestrian | 0.000 | 7 |
| pedestrian-vehicle | 12.000 | 35 |
| vehicle-vehicle | 114.000 | 83 |

All numbers: `scores.csv`, `events_pipeline.csv`, `events_reference.csv`, `filtered_counts.csv`; figures: `figures/`.