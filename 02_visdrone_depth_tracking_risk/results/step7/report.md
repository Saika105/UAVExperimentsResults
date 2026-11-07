# Step 7 - depth in ByteTrack + GMC, val grid

## Sanity checks

| check | result |
|---|---|
| lambda 0 tracks identical to baseline (all sequences) | True |
| HOTA main: lambda 0 = baseline | True |
| IDF1 main: lambda 0 = baseline | True |
| IDSW main: lambda 0 = baseline | True |
| HOTA standard: lambda 0 = baseline | True |

## Best setting on val (by HOTA main, ties -> fewer ID switches)

**D7_da3_mono_l0.1_t0.1**: model da3_mono, lambda 0.1, tau 0.1 -> HOTA 51.940 (-0.002 vs lambda 0), IDF1 66.655 (-0.006), ID switches 169 (+13).

## Top 12 runs (main protocol; d = change vs lambda 0)

| run_id | model | lam | tau | HOTA main | dHOTA main | AssA main | IDF1 main | dIDF1 main | IDSW main | dIDSW main | HOTA standard | IDSW standard |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| baseline_v2G14 | - | nan | nan | 51.942 | 0.000 | 63.932 | 66.661 | 0.000 | 156 | 0 | 52.989 | 107 |
| D7_L0 | da3_mono | 0.000 | 0.020 | 51.942 | 0.000 | 63.932 | 66.661 | 0.000 | 156 | 0 | 52.989 | 107 |
| D7_da3_mono_l0.1_t0.1 | da3_mono | 0.100 | 0.100 | 51.940 | -0.002 | 63.892 | 66.655 | -0.006 | 169 | 13 | 52.992 | 113 |
| D7_unik3d_l0.1_t0.1 | unik3d | 0.100 | 0.100 | 51.925 | -0.017 | 63.839 | 66.631 | -0.030 | 171 | 15 | 52.967 | 115 |
| D7_unik3d_l0.2_t0.02 | unik3d | 0.200 | 0.020 | 51.871 | -0.071 | 63.649 | 66.304 | -0.357 | 190 | 34 | 52.894 | 134 |
| D7_unik3d_l0.1_t0.02 | unik3d | 0.100 | 0.020 | 51.790 | -0.152 | 63.545 | 66.374 | -0.287 | 169 | 13 | 52.805 | 118 |
| D7_unik3d_l0.2_t0.1 | unik3d | 0.200 | 0.100 | 51.752 | -0.190 | 63.424 | 66.297 | -0.364 | 202 | 46 | 52.727 | 144 |
| D7_unik3d_l0.1_t0.05 | unik3d | 0.100 | 0.050 | 51.738 | -0.204 | 63.423 | 66.326 | -0.335 | 168 | 12 | 52.736 | 114 |
| D7_da3_mono_l0.1_t0.05 | da3_mono | 0.100 | 0.050 | 51.731 | -0.211 | 63.437 | 66.296 | -0.365 | 174 | 18 | 52.734 | 118 |
| D7_da3_mono_l0.1_t0.02 | da3_mono | 0.100 | 0.020 | 51.727 | -0.215 | 63.427 | 66.322 | -0.339 | 176 | 20 | 52.714 | 122 |
| D7_unik3d_l0.2_t0.05 | unik3d | 0.200 | 0.050 | 51.716 | -0.226 | 63.279 | 66.051 | -0.610 | 196 | 40 | 52.693 | 138 |
| D7_da3_mono_l0.2_t0.1 | da3_mono | 0.200 | 0.100 | 51.637 | -0.305 | 63.131 | 66.022 | -0.639 | 222 | 66 | 52.619 | 156 |

All runs: `grid_val.csv`; per sequence: `per_sequence_val.csv`; figures: `figures/`; list: `OUTPUTS.md`.