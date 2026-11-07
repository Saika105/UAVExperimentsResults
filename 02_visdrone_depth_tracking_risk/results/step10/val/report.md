# Step 10a (version 2) - collision-risk events, val

Image-plane proxies: time to closest approach t* (camera-compensated, constant velocity) and distance at closest approach (in object sizes, <= 1.0); an event lasts >= 5 frames. New in version 2: following / parallel pairs and slowly closing pairs are removed; main analysis on vehicle-involved pairs; depth gate v2 compares the depths extrapolated to the moment of closest approach (v1 = depths now, for comparison). Reference = the same rules on the ground-truth tracks; this measures agreement with ground-truth trajectories, not true danger.

## Removed by the interaction filters (pair-frames, all videos)

| index | candidate pair-frames removed |
|---|---|
| pipeline_following_or_parallel | 1833 |
| pipeline_slow_closing | 4540 |
| reference_following_or_parallel | 3539 |
| reference_slow_closing | 6932 |

## Without depth gate - vehicle-involved pairs (main)

| threshold_s | pipeline_events | reference_events | matched | precision | recall | f1 | timing_error_s |
|---|---|---|---|---|---|---|---|
| 1.500 | 581 | 1100 | 352 | 0.606 | 0.320 | 0.419 | 0.133 |
| 2.000 | 755 | 1325 | 450 | 0.596 | 0.340 | 0.433 | 0.133 |
| 2.500 | 887 | 1442 | 516 | 0.582 | 0.358 | 0.443 | 0.133 |
| 3.000 | 917 | 1474 | 533 | 0.581 | 0.362 | 0.446 | 0.133 |

## Without depth gate - all pairs

| threshold_s | pipeline_events | reference_events | matched | precision | recall | f1 | timing_error_s |
|---|---|---|---|---|---|---|---|
| 1.500 | 1110 | 1964 | 601 | 0.541 | 0.306 | 0.391 | 0.167 |
| 2.000 | 1402 | 2327 | 763 | 0.544 | 0.328 | 0.409 | 0.167 |
| 2.500 | 1608 | 2532 | 863 | 0.537 | 0.341 | 0.417 | 0.167 |
| 3.000 | 1651 | 2608 | 891 | 0.540 | 0.342 | 0.418 | 0.167 |

## With depth gate - vehicle-involved pairs (best 2 per threshold and gate version, by F1)

| threshold_s | gate_version | gate | g | pipeline_events | matched | precision | recall | f1 |
|---|---|---|---|---|---|---|---|---|
| 3.000 | v2 | unik3d | 1.000 | 901 | 533 | 0.592 | 0.362 | 0.449 |
| 2.500 | v2 | unik3d | 1.000 | 871 | 516 | 0.592 | 0.358 | 0.446 |
| 3.000 | v2 | da3_mono | 1.000 | 898 | 529 | 0.589 | 0.359 | 0.446 |
| 2.500 | v2 | da3_mono | 1.000 | 869 | 512 | 0.589 | 0.355 | 0.443 |
| 3.000 | v1 | unik3d | 1.000 | 875 | 520 | 0.594 | 0.353 | 0.443 |
| 2.500 | v1 | unik3d | 1.000 | 845 | 503 | 0.595 | 0.349 | 0.440 |
| 2.000 | v2 | unik3d | 1.000 | 740 | 450 | 0.608 | 0.340 | 0.436 |
| 3.000 | v1 | unik3d | 0.750 | 841 | 503 | 0.598 | 0.341 | 0.435 |
| 2.000 | v2 | da3_mono | 1.000 | 738 | 446 | 0.604 | 0.337 | 0.432 |
| 2.500 | v1 | unik3d | 0.750 | 812 | 486 | 0.599 | 0.337 | 0.431 |
| 2.000 | v1 | unik3d | 1.000 | 721 | 436 | 0.605 | 0.329 | 0.426 |
| 1.500 | v2 | unik3d | 1.000 | 569 | 352 | 0.619 | 0.320 | 0.422 |
| 1.500 | v2 | da3_mono | 1.000 | 567 | 349 | 0.616 | 0.317 | 0.419 |
| 2.000 | v1 | unik3d | 0.750 | 697 | 420 | 0.603 | 0.317 | 0.415 |
| 1.500 | v1 | unik3d | 1.000 | 553 | 340 | 0.615 | 0.309 | 0.411 |
| 1.500 | v1 | unik3d | 0.750 | 538 | 328 | 0.610 | 0.298 | 0.400 |

## Share of vehicle-involved events the gate calls 'different depth' (all thresholds)

Whether these are false alarms is decided by the manual audit (step 10b).

| model | g | ref_flagged_v1 | ref_flagged_v2 | pipe_flagged_v1 | pipe_flagged_v2 |
|---|---|---|---|---|---|
| da3_mono | 0.050 | 0.825 | 0.879 | 0.871 | 0.908 |
| da3_mono | 0.100 | 0.691 | 0.682 | 0.770 | 0.739 |
| da3_mono | 0.200 | 0.465 | 0.372 | 0.587 | 0.418 |
| da3_mono | 0.300 | 0.332 | 0.197 | 0.441 | 0.222 |
| da3_mono | 0.500 | 0.178 | 0.082 | 0.257 | 0.092 |
| da3_mono | 0.750 | 0.096 | 0.040 | 0.130 | 0.045 |
| da3_mono | 1.000 | 0.057 | 0.017 | 0.075 | 0.021 |
| unik3d | 0.050 | 0.810 | 0.835 | 0.841 | 0.850 |
| unik3d | 0.100 | 0.668 | 0.607 | 0.747 | 0.653 |
| unik3d | 0.200 | 0.408 | 0.273 | 0.534 | 0.294 |
| unik3d | 0.300 | 0.271 | 0.150 | 0.363 | 0.143 |
| unik3d | 0.500 | 0.138 | 0.066 | 0.195 | 0.065 |
| unik3d | 0.750 | 0.070 | 0.030 | 0.083 | 0.032 |
| unik3d | 1.000 | 0.033 | 0.016 | 0.046 | 0.017 |

## Events by pair type (all thresholds)

| pair_type | pipeline | reference |
|---|---|---|
| cyclist-cyclist | 233 | 439 |
| cyclist-pedestrian | 159 | 277 |
| cyclist-vehicle | 340 | 588 |
| pedestrian-pedestrian | 342 | 418 |
| pedestrian-vehicle | 136 | 237 |
| vehicle-vehicle | 441 | 649 |

All numbers: `scores.csv`, `events_pipeline.csv`, `events_reference.csv`, `filtered_counts.csv`; figures: `figures/`.