# Step 7 - depth in ByteTrack + GMC, val grid (D8a1: mode all, norm raw, track depth from box)

## Sanity checks

| check | result |
|---|---|
| lambda 0 tracks identical to baseline (all sequences) | True |
| HOTA main: lambda 0 = baseline | True |
| IDF1 main: lambda 0 = baseline | True |
| IDSW main: lambda 0 = baseline | True |
| HOTA standard: lambda 0 = baseline | True |

## Best setting on val (by HOTA main, ties -> fewer ID switches)

**D8a1_da3_mono_l0.1_t0.1**: model da3_mono, lambda 0.1, tau 0.1 -> HOTA 48.469 (+0.150 vs lambda 0), IDF1 61.139 (+0.165), ID switches 542 (-17).

## Top 12 runs (main protocol; d = change vs lambda 0)

| run_id | model | lam | tau | k | HOTA main | dHOTA main | AssA main | IDF1 main | dIDF1 main | IDSW main | dIDSW main | HOTA standard | IDSW standard |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| D8a1_da3_mono_l0.1_t0.1 | da3_mono | 0.100 | 0.100 | 1.000 | 48.469 | 0.150 | 57.387 | 61.139 | 0.165 | 542 | -17 | 50.010 | 396 |
| D8a1_unik3d_l0.1_t0.1 | unik3d | 0.100 | 0.100 | 1.000 | 48.423 | 0.104 | 57.252 | 61.089 | 0.115 | 525 | -34 | 49.948 | 383 |
| D8a_L0 | da3_mono | 0.000 | 0.100 | 1.000 | 48.319 | 0.000 | 57.219 | 60.974 | 0.000 | 559 | 0 | 49.837 | 414 |
| baseline_v2T11 | - | nan | nan | nan | 48.319 | 0.000 | 57.219 | 60.974 | 0.000 | 559 | 0 | 49.837 | 414 |
| D8a1_unik3d_l0.3_t0.1 | unik3d | 0.300 | 0.100 | 1.000 | 48.278 | -0.041 | 56.735 | 60.712 | -0.262 | 644 | 85 | 49.675 | 464 |
| D8a1_da3_mono_l0.1_t0.02 | da3_mono | 0.100 | 0.020 | 1.000 | 48.270 | -0.049 | 57.061 | 60.842 | -0.132 | 541 | -18 | 49.797 | 391 |
| D8a1_unik3d_l0.1_t0.05 | unik3d | 0.100 | 0.050 | 1.000 | 48.267 | -0.052 | 56.974 | 60.836 | -0.138 | 533 | -26 | 49.758 | 391 |
| D8a1_unik3d_l0.2_t0.02 | unik3d | 0.200 | 0.020 | 1.000 | 48.249 | -0.070 | 56.896 | 60.709 | -0.265 | 586 | 27 | 49.690 | 435 |
| D8a1_unik3d_l0.2_t0.1 | unik3d | 0.200 | 0.100 | 1.000 | 48.243 | -0.076 | 56.728 | 60.729 | -0.245 | 587 | 28 | 49.653 | 426 |
| D8a1_da3_mono_l0.2_t0.1 | da3_mono | 0.200 | 0.100 | 1.000 | 48.220 | -0.099 | 56.674 | 60.661 | -0.313 | 612 | 53 | 49.618 | 447 |
| D8a1_unik3d_l0.1_t0.02 | unik3d | 0.100 | 0.020 | 1.000 | 48.210 | -0.109 | 56.929 | 60.743 | -0.231 | 541 | -18 | 49.698 | 398 |
| D8a1_da3_mono_l0.1_t0.05 | da3_mono | 0.100 | 0.050 | 1.000 | 48.205 | -0.114 | 56.851 | 60.699 | -0.275 | 542 | -17 | 49.695 | 395 |

All runs: `grid_val.csv`; per sequence: `per_sequence_val.csv`; figures: `figures/`; list: `OUTPUTS.md`.