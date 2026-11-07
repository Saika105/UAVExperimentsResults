# Step 7 - depth in ByteTrack + GMC, val grid (D7b: mode ambiguous, norm frame, track depth from detection)

## Sanity checks

| check | result |
|---|---|
| lambda 0 tracks identical to baseline (all sequences) | True |
| HOTA main: lambda 0 = baseline | True |
| IDF1 main: lambda 0 = baseline | True |
| IDSW main: lambda 0 = baseline | True |
| HOTA standard: lambda 0 = baseline | True |

## Best setting on val (by HOTA main, ties -> fewer ID switches)

**D7b_da3_mono_l0.05_t0.1**: model da3_mono, lambda 0.05, tau 0.1 -> HOTA 51.939 (-0.003 vs lambda 0), IDF1 66.652 (-0.009), ID switches 166 (+10).

## Top 12 runs (main protocol; d = change vs lambda 0)

| run_id | model | lam | tau | HOTA main | dHOTA main | AssA main | IDF1 main | dIDF1 main | IDSW main | dIDSW main | HOTA standard | IDSW standard |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| baseline_v2G14 | - | nan | nan | 51.942 | 0.000 | 63.932 | 66.661 | 0.000 | 156 | 0 | 52.989 | 107 |
| D7_L0 | da3_mono | 0.000 | 0.100 | 51.942 | 0.000 | 63.932 | 66.661 | 0.000 | 156 | 0 | 52.989 | 107 |
| D7b_da3_mono_l0.05_t0.1 | da3_mono | 0.050 | 0.100 | 51.939 | -0.003 | 63.929 | 66.652 | -0.009 | 166 | 10 | 52.987 | 114 |
| D7b_da3_mono_l0.05_t0.2 | da3_mono | 0.050 | 0.200 | 51.936 | -0.006 | 63.918 | 66.653 | -0.008 | 163 | 7 | 52.983 | 111 |
| D7b_da3_mono_l0.05_t0.3 | da3_mono | 0.050 | 0.300 | 51.936 | -0.006 | 63.918 | 66.653 | -0.008 | 163 | 7 | 52.983 | 111 |
| D7b_unik3d_l0.05_t0.2 | unik3d | 0.050 | 0.200 | 51.936 | -0.006 | 63.919 | 66.654 | -0.007 | 163 | 7 | 52.984 | 111 |
| D7b_unik3d_l0.05_t0.3 | unik3d | 0.050 | 0.300 | 51.936 | -0.006 | 63.919 | 66.654 | -0.007 | 163 | 7 | 52.984 | 111 |
| D7b_da3_mono_l0.1_t0.2 | da3_mono | 0.100 | 0.200 | 51.933 | -0.009 | 63.911 | 66.650 | -0.011 | 168 | 12 | 52.982 | 116 |
| D7b_da3_mono_l0.1_t0.3 | da3_mono | 0.100 | 0.300 | 51.933 | -0.009 | 63.911 | 66.650 | -0.011 | 168 | 12 | 52.982 | 116 |
| D7b_da3_mono_l0.1_t0.1 | da3_mono | 0.100 | 0.100 | 51.932 | -0.010 | 63.913 | 66.645 | -0.016 | 166 | 10 | 52.980 | 114 |
| D7b_unik3d_l0.1_t0.3 | unik3d | 0.100 | 0.300 | 51.931 | -0.011 | 63.907 | 66.647 | -0.014 | 164 | 8 | 52.979 | 112 |
| D7b_da3_mono_l0.2_t0.3 | da3_mono | 0.200 | 0.300 | 51.930 | -0.012 | 63.889 | 66.641 | -0.020 | 177 | 21 | 52.975 | 122 |

All runs: `grid_val.csv`; per sequence: `per_sequence_val.csv`; figures: `figures/`; list: `OUTPUTS.md`.