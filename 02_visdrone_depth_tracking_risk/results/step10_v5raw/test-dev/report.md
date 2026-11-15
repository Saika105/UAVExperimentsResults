# Step 10a (rule v3) - collision-risk events, test-dev

Rule v3: distances in the larger object's size, DCA <= 1.0, pair close now (<= 3 sizes), someone moving >= 1.0 sizes/s, slow movers standing, tracks >= 15 frames old, no box jumps. Main threshold TTC <= 1.5 s.

Image-plane proxies: time to closest approach t* (camera-compensated, constant velocity) and distance at closest approach (in object sizes, <= 1.0); an event lasts >= 5 frames. New in version 2: following / parallel pairs and slowly closing pairs are removed; main analysis on vehicle-involved pairs; depth gate v2 compares the depths extrapolated to the moment of closest approach (v1 = depths now, for comparison). Reference = the same rules on the ground-truth tracks; this measures agreement with ground-truth trajectories, not true danger.

## Removed by the interaction filters (pair-frames, all videos)

| index | candidate pair-frames removed |
|---|---|
| pipeline_following_or_parallel | 3136 |
| pipeline_slow_closing | 9983 |
| reference_following_or_parallel | 8037 |
| reference_slow_closing | 26083 |

## Without depth gate - vehicle-involved pairs (main)

| threshold_s | pipeline_events | reference_events | matched | precision | recall | f1 | timing_error_s |
|---|---|---|---|---|---|---|---|
| 1.500 | 590 | 1055 | 333 | 0.564 | 0.316 | 0.405 | 0.100 |
| 2.000 | 655 | 1126 | 373 | 0.569 | 0.331 | 0.419 | 0.100 |
| 2.500 | 670 | 1144 | 378 | 0.564 | 0.330 | 0.417 | 0.100 |
| 3.000 | 671 | 1146 | 378 | 0.563 | 0.330 | 0.416 | 0.100 |

## Without depth gate - all pairs

| threshold_s | pipeline_events | reference_events | matched | precision | recall | f1 | timing_error_s |
|---|---|---|---|---|---|---|---|
| 1.500 | 1072 | 2651 | 592 | 0.552 | 0.223 | 0.318 | 0.100 |
| 2.000 | 1148 | 2785 | 641 | 0.558 | 0.230 | 0.326 | 0.100 |
| 2.500 | 1165 | 2816 | 649 | 0.557 | 0.230 | 0.326 | 0.100 |
| 3.000 | 1166 | 2818 | 649 | 0.557 | 0.230 | 0.326 | 0.100 |

## With depth gate - vehicle-involved pairs (best 2 per threshold and gate version, by F1)

| threshold_s | gate_version | gate | g | pipeline_events | matched | precision | recall | f1 |
|---|---|---|---|---|---|---|---|---|
| 2.000 | v1 | da3_mono | 0.200 | 655 | 373 | 0.569 | 0.331 | 0.419 |
| 2.000 | v2 | da3_mono | 0.200 | 655 | 373 | 0.569 | 0.331 | 0.419 |
| 2.000 | v1 | da3_mono | 0.300 | 655 | 373 | 0.569 | 0.331 | 0.419 |
| 2.000 | v2 | da3_mono | 0.300 | 655 | 373 | 0.569 | 0.331 | 0.419 |
| 2.500 | v2 | unik3d | 0.200 | 670 | 378 | 0.564 | 0.330 | 0.417 |
| 2.500 | v1 | unik3d | 0.200 | 670 | 378 | 0.564 | 0.330 | 0.417 |
| 2.500 | v2 | unik3d | 0.100 | 670 | 378 | 0.564 | 0.330 | 0.417 |
| 2.500 | v1 | unik3d | 0.100 | 670 | 378 | 0.564 | 0.330 | 0.417 |
| 3.000 | v1 | da3_mono | 0.200 | 671 | 378 | 0.563 | 0.330 | 0.416 |
| 3.000 | v2 | da3_mono | 0.200 | 671 | 378 | 0.563 | 0.330 | 0.416 |
| 3.000 | v1 | da3_mono | 0.300 | 671 | 378 | 0.563 | 0.330 | 0.416 |
| 3.000 | v2 | da3_mono | 0.300 | 671 | 378 | 0.563 | 0.330 | 0.416 |
| 1.500 | v2 | unik3d | 0.500 | 590 | 333 | 0.564 | 0.316 | 0.405 |
| 1.500 | v1 | unik3d | 0.500 | 590 | 333 | 0.564 | 0.316 | 0.405 |
| 1.500 | v2 | unik3d | 0.300 | 590 | 333 | 0.564 | 0.316 | 0.405 |
| 1.500 | v1 | unik3d | 0.300 | 590 | 333 | 0.564 | 0.316 | 0.405 |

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
| cyclist-cyclist | 77 | 264 |
| cyclist-pedestrian | 20 | 123 |
| cyclist-vehicle | 148 | 412 |
| pedestrian-pedestrian | 398 | 1285 |
| pedestrian-vehicle | 84 | 220 |
| vehicle-vehicle | 439 | 514 |

All numbers: `scores.csv`, `events_pipeline.csv`, `events_reference.csv`, `filtered_counts.csv`; figures: `figures/`.