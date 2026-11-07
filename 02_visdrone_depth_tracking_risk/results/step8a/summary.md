# Step 8a - depth on ByteTrack WITHOUT camera-motion correction (val)

| grid | best_run | HOTA | dHOTA | IDF1 | dIDF1 | IDSW | dIDSW | baseline_HOTA | baseline_IDSW | runs |
|---|---|---|---|---|---|---|---|---|---|---|
| depth_grid_8a_v1 | D8a1_da3_mono_l0.1_t0.1 | 48.469 | 0.150 | 61.139 | 0.165 | 542 | -17 | 48.319 | 559 | 24 |
| depth_grid_8a_v2 | D8a2_da3_mono_l0.2_t0.2 | 48.497 | 0.178 | 61.212 | 0.238 | 538 | -21 | 48.319 | 559 | 18 |
| depth_grid_8a_v3 | D8a3_unik3d_k8 | 48.325 | 0.006 | 61.011 | 0.037 | 563 | 4 | 48.319 | 559 | 15 |

Each grid's full report: its own results folder (report.md, grid_val.csv, per_sequence_val.csv, figures/).