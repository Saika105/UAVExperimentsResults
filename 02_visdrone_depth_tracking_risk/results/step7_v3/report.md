# Step 7 - depth in ByteTrack + GMC, val grid (D7c: mode cascade, norm raw, track depth from box)

## Sanity checks

| check | result |
|---|---|
| lambda 0 tracks identical to baseline (all sequences) | True |
| HOTA main: lambda 0 = baseline | True |
| IDF1 main: lambda 0 = baseline | True |
| IDSW main: lambda 0 = baseline | True |
| HOTA standard: lambda 0 = baseline | True |

## Best setting on val (by HOTA main, ties -> fewer ID switches)

**D7c_unik3d_k8**: model unik3d, 8 depth levels -> HOTA 51.998 (+0.056 vs lambda 0), IDF1 66.781 (+0.120), ID switches 158 (+2).

## Top 12 runs (main protocol; d = change vs lambda 0)

| run_id | model | lam | tau | k | HOTA main | dHOTA main | AssA main | IDF1 main | dIDF1 main | IDSW main | dIDSW main | HOTA standard | IDSW standard |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| D7c_unik3d_k8 | unik3d | 0.000 | 0.100 | 8.000 | 51.998 | 0.056 | 64.071 | 66.781 | 0.120 | 158 | 2 | 53.060 | 109 |
| baseline_v2G14 | - | nan | nan | nan | 51.942 | 0.000 | 63.932 | 66.661 | 0.000 | 156 | 0 | 52.989 | 107 |
| D7_L0 | da3_mono | 0.000 | 0.100 | 1.000 | 51.942 | 0.000 | 63.932 | 66.661 | 0.000 | 156 | 0 | 52.989 | 107 |
| D7c_pseudo_k3 | pseudo | 0.000 | 0.100 | 3.000 | 51.937 | -0.005 | 63.923 | 66.657 | -0.004 | 159 | 3 | 52.986 | 107 |
| D7c_unik3d_k2 | unik3d | 0.000 | 0.100 | 2.000 | 51.935 | -0.007 | 63.919 | 66.655 | -0.006 | 157 | 1 | 52.981 | 108 |
| D7c_da3_mono_k4 | da3_mono | 0.000 | 0.100 | 4.000 | 51.933 | -0.009 | 63.902 | 66.649 | -0.012 | 160 | 4 | 52.978 | 111 |
| D7c_unik3d_k4 | unik3d | 0.000 | 0.100 | 4.000 | 51.931 | -0.011 | 63.915 | 66.647 | -0.014 | 157 | 1 | 52.976 | 108 |
| D7c_da3_mono_k2 | da3_mono | 0.000 | 0.100 | 2.000 | 51.929 | -0.013 | 63.903 | 66.648 | -0.013 | 158 | 2 | 52.973 | 109 |
| D7c_da3_mono_k8 | da3_mono | 0.000 | 0.100 | 8.000 | 51.908 | -0.034 | 63.857 | 66.592 | -0.069 | 162 | 6 | 52.969 | 109 |
| D7c_da3_mono_k3 | da3_mono | 0.000 | 0.100 | 3.000 | 51.877 | -0.065 | 63.768 | 66.504 | -0.157 | 159 | 3 | 52.908 | 110 |
| D7c_da3_mono_k6 | da3_mono | 0.000 | 0.100 | 6.000 | 51.865 | -0.077 | 63.737 | 66.491 | -0.170 | 162 | 6 | 52.890 | 113 |
| D7c_unik3d_k3 | unik3d | 0.000 | 0.100 | 3.000 | 51.861 | -0.081 | 63.756 | 66.555 | -0.106 | 157 | 1 | 52.982 | 105 |

All runs: `grid_val.csv`; per sequence: `per_sequence_val.csv`; figures: `figures/`; list: `OUTPUTS.md`.