# Step 7 - depth in ByteTrack + GMC, val grid (D8a3: mode cascade, norm raw, track depth from box)

## Sanity checks

| check | result |
|---|---|
| lambda 0 tracks identical to baseline (all sequences) | True |
| HOTA main: lambda 0 = baseline | True |
| IDF1 main: lambda 0 = baseline | True |
| IDSW main: lambda 0 = baseline | True |
| HOTA standard: lambda 0 = baseline | True |

## Best setting on val (by HOTA main, ties -> fewer ID switches)

**D8a3_unik3d_k8**: model unik3d, 8 depth levels -> HOTA 48.325 (+0.006 vs lambda 0), IDF1 61.011 (+0.037), ID switches 563 (+4).

## Top 12 runs (main protocol; d = change vs lambda 0)

| run_id | model | lam | tau | k | HOTA main | dHOTA main | AssA main | IDF1 main | dIDF1 main | IDSW main | dIDSW main | HOTA standard | IDSW standard |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| D8a3_unik3d_k8 | unik3d | 0.000 | 0.100 | 8.000 | 48.325 | 0.006 | 57.262 | 61.011 | 0.037 | 563 | 4 | 49.843 | 416 |
| baseline_v2T11 | - | nan | nan | nan | 48.319 | 0.000 | 57.219 | 60.974 | 0.000 | 559 | 0 | 49.837 | 414 |
| D8a_L0 | da3_mono | 0.000 | 0.100 | 1.000 | 48.319 | 0.000 | 57.219 | 60.974 | 0.000 | 559 | 0 | 49.837 | 414 |
| D8a3_da3_mono_k2 | da3_mono | 0.000 | 0.100 | 2.000 | 48.319 | 0.000 | 57.220 | 60.982 | 0.008 | 558 | -1 | 49.838 | 413 |
| D8a3_pseudo_k3 | pseudo | 0.000 | 0.100 | 3.000 | 48.318 | -0.001 | 57.219 | 60.972 | -0.002 | 560 | 1 | 49.836 | 415 |
| D8a3_unik3d_k2 | unik3d | 0.000 | 0.100 | 2.000 | 48.314 | -0.005 | 57.213 | 60.968 | -0.006 | 558 | -1 | 49.831 | 413 |
| D8a3_da3_mono_k4 | da3_mono | 0.000 | 0.100 | 4.000 | 48.295 | -0.024 | 57.172 | 60.946 | -0.028 | 559 | 0 | 49.812 | 413 |
| D8a3_unik3d_k3 | unik3d | 0.000 | 0.100 | 3.000 | 48.289 | -0.030 | 57.160 | 60.927 | -0.047 | 564 | 5 | 49.798 | 418 |
| D8a3_unik3d_k4 | unik3d | 0.000 | 0.100 | 4.000 | 48.268 | -0.051 | 57.126 | 60.919 | -0.055 | 560 | 1 | 49.775 | 414 |
| D8a3_da3_mono_k8 | da3_mono | 0.000 | 0.100 | 8.000 | 48.258 | -0.061 | 57.093 | 60.918 | -0.056 | 567 | 8 | 49.758 | 420 |
| D8a3_da3_mono_k3 | da3_mono | 0.000 | 0.100 | 3.000 | 48.242 | -0.077 | 57.041 | 60.889 | -0.085 | 568 | 9 | 49.738 | 421 |
| D8a3_unik3d_k6 | unik3d | 0.000 | 0.100 | 6.000 | 48.231 | -0.088 | 57.041 | 60.859 | -0.115 | 575 | 16 | 49.726 | 429 |

All runs: `grid_val.csv`; per sequence: `per_sequence_val.csv`; figures: `figures/`; list: `OUTPUTS.md`.