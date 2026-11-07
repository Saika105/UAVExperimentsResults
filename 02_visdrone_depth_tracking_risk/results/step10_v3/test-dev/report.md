# Step 10a (rule v3) - collision-risk events, test-dev

Rule v3: distances in the larger object's size, DCA <= 0.5, pair close now (<= 3 sizes), someone moving >= 1.0 sizes/s, slow movers standing, tracks >= 15 frames old, no box jumps. Main threshold TTC <= 1.5 s.

Image-plane proxies: time to closest approach t* (camera-compensated, constant velocity) and distance at closest approach (in object sizes, <= 1.0); an event lasts >= 5 frames. New in version 2: following / parallel pairs and slowly closing pairs are removed; main analysis on vehicle-involved pairs; depth gate v2 compares the depths extrapolated to the moment of closest approach (v1 = depths now, for comparison). Reference = the same rules on the ground-truth tracks; this measures agreement with ground-truth trajectories, not true danger.

## Removed by the interaction filters (pair-frames, all videos)

| index | candidate pair-frames removed |
|---|---|
| pipeline_following_or_parallel | 1544 |
| pipeline_slow_closing | 6211 |
| reference_following_or_parallel | 4892 |
| reference_slow_closing | 16059 |

## Without depth gate - vehicle-involved pairs (main)

| threshold_s | pipeline_events | reference_events | matched | precision | recall | f1 | timing_error_s |
|---|---|---|---|---|---|---|---|
| 1.500 | 364 | 591 | 165 | 0.453 | 0.279 | 0.346 | 0.100 |
| 2.000 | 427 | 650 | 187 | 0.438 | 0.288 | 0.347 | 0.100 |
| 2.500 | 448 | 671 | 196 | 0.438 | 0.292 | 0.350 | 0.100 |
| 3.000 | 452 | 674 | 198 | 0.438 | 0.294 | 0.352 | 0.100 |

## Without depth gate - all pairs

| threshold_s | pipeline_events | reference_events | matched | precision | recall | f1 | timing_error_s |
|---|---|---|---|---|---|---|---|
| 1.500 | 610 | 1518 | 287 | 0.470 | 0.189 | 0.270 | 0.133 |
| 2.000 | 677 | 1631 | 313 | 0.462 | 0.192 | 0.271 | 0.133 |
| 2.500 | 701 | 1662 | 323 | 0.461 | 0.194 | 0.273 | 0.133 |
| 3.000 | 705 | 1665 | 325 | 0.461 | 0.195 | 0.274 | 0.133 |

## With depth gate - vehicle-involved pairs (best 2 per threshold and gate version, by F1)

| threshold_s | gate_version | gate | g | pipeline_events | matched | precision | recall | f1 |
|---|---|---|---|---|---|---|---|---|
| 3.000 | v1 | unik3d | 1.000 | 452 | 198 | 0.438 | 0.294 | 0.352 |
| 3.000 | v1 | da3_mono | 1.000 | 447 | 197 | 0.441 | 0.292 | 0.351 |
| 3.000 | v2 | da3_mono | 1.000 | 442 | 196 | 0.443 | 0.291 | 0.351 |
| 2.500 | v1 | unik3d | 1.000 | 448 | 196 | 0.438 | 0.292 | 0.350 |
| 2.500 | v1 | da3_mono | 1.000 | 443 | 195 | 0.440 | 0.291 | 0.350 |
| 2.500 | v2 | da3_mono | 1.000 | 438 | 194 | 0.443 | 0.289 | 0.350 |
| 3.000 | v2 | unik3d | 1.000 | 448 | 196 | 0.438 | 0.291 | 0.349 |
| 2.500 | v2 | unik3d | 1.000 | 444 | 194 | 0.437 | 0.289 | 0.348 |
| 2.000 | v1 | unik3d | 1.000 | 427 | 187 | 0.438 | 0.288 | 0.347 |
| 2.000 | v2 | da3_mono | 1.000 | 417 | 185 | 0.444 | 0.285 | 0.347 |
| 2.000 | v1 | da3_mono | 1.000 | 423 | 186 | 0.440 | 0.286 | 0.347 |
| 1.500 | v2 | da3_mono | 1.000 | 357 | 164 | 0.459 | 0.277 | 0.346 |
| 1.500 | v1 | unik3d | 1.000 | 364 | 165 | 0.453 | 0.279 | 0.346 |
| 1.500 | v1 | unik3d | 0.750 | 360 | 164 | 0.456 | 0.277 | 0.345 |
| 2.000 | v2 | unik3d | 1.000 | 423 | 185 | 0.437 | 0.285 | 0.345 |
| 1.500 | v2 | unik3d | 1.000 | 362 | 164 | 0.453 | 0.277 | 0.344 |

## Share of vehicle-involved events the gate calls 'different depth' (all thresholds)

Whether these are false alarms is decided by the manual audit (step 10b).

| model | g | ref_flagged_v1 | ref_flagged_v2 | pipe_flagged_v1 | pipe_flagged_v2 |
|---|---|---|---|---|---|
| da3_mono | 0.050 | 0.859 | 0.877 | 0.892 | 0.878 |
| da3_mono | 0.100 | 0.737 | 0.672 | 0.810 | 0.701 |
| da3_mono | 0.200 | 0.491 | 0.374 | 0.615 | 0.358 |
| da3_mono | 0.300 | 0.364 | 0.233 | 0.469 | 0.179 |
| da3_mono | 0.500 | 0.184 | 0.117 | 0.190 | 0.073 |
| da3_mono | 0.750 | 0.067 | 0.073 | 0.060 | 0.044 |
| da3_mono | 1.000 | 0.025 | 0.047 | 0.011 | 0.022 |
| unik3d | 0.050 | 0.834 | 0.815 | 0.896 | 0.850 |
| unik3d | 0.100 | 0.677 | 0.580 | 0.770 | 0.639 |
| unik3d | 0.200 | 0.405 | 0.260 | 0.553 | 0.288 |
| unik3d | 0.300 | 0.295 | 0.162 | 0.369 | 0.135 |
| unik3d | 0.500 | 0.111 | 0.085 | 0.108 | 0.051 |
| unik3d | 0.750 | 0.025 | 0.047 | 0.020 | 0.013 |
| unik3d | 1.000 | 0.007 | 0.030 | 0.000 | 0.009 |

## Events by pair type (all thresholds)

| pair_type | pipeline | reference |
|---|---|---|
| cyclist-cyclist | 36 | 158 |
| cyclist-pedestrian | 8 | 82 |
| cyclist-vehicle | 108 | 239 |
| pedestrian-pedestrian | 209 | 751 |
| pedestrian-vehicle | 42 | 125 |
| vehicle-vehicle | 302 | 310 |

All numbers: `scores.csv`, `events_pipeline.csv`, `events_reference.csv`, `filtered_counts.csv`; figures: `figures/`.