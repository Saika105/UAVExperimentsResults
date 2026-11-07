# Step 7 - depth in ByteTrack + GMC, val grid (D8a2: mode ambiguous, norm frame, track depth from detection)

## Sanity checks

| check | result |
|---|---|
| lambda 0 tracks identical to baseline (all sequences) | True |
| HOTA main: lambda 0 = baseline | True |
| IDF1 main: lambda 0 = baseline | True |
| IDSW main: lambda 0 = baseline | True |
| HOTA standard: lambda 0 = baseline | True |

## Best setting on val (by HOTA main, ties -> fewer ID switches)

**D8a2_da3_mono_l0.2_t0.2**: model da3_mono, lambda 0.2, tau 0.2 -> HOTA 48.497 (+0.178 vs lambda 0), IDF1 61.212 (+0.238), ID switches 538 (-21).

## Top 12 runs (main protocol; d = change vs lambda 0)

| run_id | model | lam | tau | k | HOTA main | dHOTA main | AssA main | IDF1 main | dIDF1 main | IDSW main | dIDSW main | HOTA standard | IDSW standard |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| D8a2_da3_mono_l0.2_t0.2 | da3_mono | 0.200 | 0.200 | 1.000 | 48.497 | 0.178 | 57.553 | 61.212 | 0.238 | 538 | -21 | 50.051 | 395 |
| D8a2_unik3d_l0.2_t0.2 | unik3d | 0.200 | 0.200 | 1.000 | 48.489 | 0.170 | 57.561 | 61.232 | 0.258 | 537 | -22 | 50.067 | 392 |
| D8a2_da3_mono_l0.2_t0.3 | da3_mono | 0.200 | 0.300 | 1.000 | 48.456 | 0.137 | 57.447 | 61.129 | 0.155 | 550 | -9 | 50.001 | 404 |
| D8a2_unik3d_l0.2_t0.3 | unik3d | 0.200 | 0.300 | 1.000 | 48.447 | 0.128 | 57.464 | 61.110 | 0.136 | 553 | -6 | 49.989 | 407 |
| D8a2_da3_mono_l0.1_t0.2 | da3_mono | 0.100 | 0.200 | 1.000 | 48.434 | 0.115 | 57.460 | 61.129 | 0.155 | 535 | -24 | 49.981 | 390 |
| D8a2_da3_mono_l0.1_t0.1 | da3_mono | 0.100 | 0.100 | 1.000 | 48.428 | 0.109 | 57.456 | 61.124 | 0.150 | 532 | -27 | 49.971 | 388 |
| D8a2_unik3d_l0.2_t0.1 | unik3d | 0.200 | 0.100 | 1.000 | 48.424 | 0.105 | 57.421 | 61.172 | 0.198 | 534 | -25 | 49.999 | 388 |
| D8a2_da3_mono_l0.1_t0.3 | da3_mono | 0.100 | 0.300 | 1.000 | 48.410 | 0.091 | 57.404 | 61.075 | 0.101 | 547 | -12 | 49.951 | 401 |
| D8a2_da3_mono_l0.05_t0.1 | da3_mono | 0.050 | 0.100 | 1.000 | 48.409 | 0.090 | 57.406 | 61.118 | 0.144 | 538 | -21 | 49.950 | 392 |
| D8a2_unik3d_l0.1_t0.2 | unik3d | 0.100 | 0.200 | 1.000 | 48.408 | 0.089 | 57.440 | 61.062 | 0.088 | 536 | -23 | 49.949 | 392 |
| D8a2_unik3d_l0.1_t0.3 | unik3d | 0.100 | 0.300 | 1.000 | 48.402 | 0.083 | 57.418 | 61.051 | 0.077 | 546 | -13 | 49.942 | 400 |
| D8a2_unik3d_l0.1_t0.1 | unik3d | 0.100 | 0.100 | 1.000 | 48.401 | 0.082 | 57.415 | 61.067 | 0.093 | 538 | -21 | 49.965 | 394 |

All runs: `grid_val.csv`; per sequence: `per_sequence_val.csv`; figures: `figures/`; list: `OUTPUTS.md`.