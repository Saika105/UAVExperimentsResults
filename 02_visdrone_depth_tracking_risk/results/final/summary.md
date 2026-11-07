# Final summary - every main comparison (built from saved results only)

## Tracking on val - best setting per design and depth model (main protocol)

| split | camera_motion | design | depth_model | best_run | HOTA | dHOTA | IDF1 | dIDF1 | IDSW | dIDSW | baseline_HOTA | baseline_IDSW |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| val | GMC | v1 | da3_mono | D7_da3_mono_l0.1_t0.1 | 51.940 | -0.002 | 66.655 | -0.006 | 169 | 13 | 51.942 | 156 |
| val | GMC | v1 | unik3d | D7_unik3d_l0.1_t0.1 | 51.925 | -0.017 | 66.631 | -0.030 | 171 | 15 | 51.942 | 156 |
| val | GMC | v2 | da3_mono | D7b_da3_mono_l0.05_t0.1 | 51.939 | -0.003 | 66.652 | -0.009 | 166 | 10 | 51.942 | 156 |
| val | GMC | v2 | unik3d | D7b_unik3d_l0.05_t0.2 | 51.936 | -0.006 | 66.654 | -0.007 | 163 | 7 | 51.942 | 156 |
| val | GMC | v3 | da3_mono | D7c_da3_mono_k4 | 51.933 | -0.009 | 66.649 | -0.012 | 160 | 4 | 51.942 | 156 |
| val | GMC | v3 | pseudo | D7c_pseudo_k3 | 51.937 | -0.005 | 66.657 | -0.004 | 159 | 3 | 51.942 | 156 |
| val | GMC | v3 | unik3d | D7c_unik3d_k8 | 51.998 | 0.056 | 66.781 | 0.120 | 158 | 2 | 51.942 | 156 |
| val | none | v1 | da3_mono | D8a1_da3_mono_l0.1_t0.1 | 48.469 | 0.150 | 61.139 | 0.165 | 542 | -17 | 48.319 | 559 |
| val | none | v1 | unik3d | D8a1_unik3d_l0.1_t0.1 | 48.423 | 0.104 | 61.089 | 0.115 | 525 | -34 | 48.319 | 559 |
| val | none | v2 | da3_mono | D8a2_da3_mono_l0.2_t0.2 | 48.497 | 0.178 | 61.212 | 0.238 | 538 | -21 | 48.319 | 559 |
| val | none | v2 | unik3d | D8a2_unik3d_l0.2_t0.2 | 48.489 | 0.170 | 61.232 | 0.258 | 537 | -22 | 48.319 | 559 |
| val | none | v3 | da3_mono | D8a3_da3_mono_k2 | 48.319 | 0.000 | 60.982 | 0.008 | 558 | -1 | 48.319 | 559 |
| val | none | v3 | pseudo | D8a3_pseudo_k3 | 48.318 | -0.001 | 60.972 | -0.002 | 560 | 1 | 48.319 | 559 |
| val | none | v3 | unik3d | D8a3_unik3d_k8 | 48.325 | 0.006 | 61.011 | 0.037 | 563 | 4 | 48.319 | 559 |

## Tracking on test-dev - the 2 x 2 (with / without camera-motion correction x with / without depth)

| camera_motion | design | run | HOTA | dHOTA | IDF1 | dIDF1 | IDSW | dIDSW |
|---|---|---|---|---|---|---|---|---|
| GMC | baseline | baseline_v2G14 | 49.562 | 0.000 | 63.074 | 0.000 | 604 | 0.000 |
| GMC | v1 cost term | D7_da3_mono_l0.1_t0.1 | 49.528 | -0.034 | 63.040 | -0.034 | 594 | -10.000 |
| GMC | v2 ambiguous only | D7b_da3_mono_l0.05_t0.1 | 49.453 | -0.109 | 62.920 | -0.154 | 592 | -12.000 |
| GMC | v3 depth cascade | D7c_unik3d_k8 | 49.387 | -0.175 | 62.818 | -0.256 | 636 | 32.000 |
| none | baseline | baseline_v2T11 | 46.513 | 0.000 | 58.038 | 0.000 | 1671 | 0.000 |
| none | v1 cost term | D8a1_da3_mono_l0.1_t0.1 | 46.589 | 0.076 | 58.131 | 0.093 | 1673 | 2.000 |
| none | v2 ambiguous only | D8a2_da3_mono_l0.2_t0.2 | 46.611 | 0.098 | 58.232 | 0.194 | 1607 | -64.000 |
| none | v3 depth cascade | D8a3_unik3d_k8 | 46.395 | -0.118 | 57.763 | -0.275 | 1749 | 78.000 |

## Collision risk - manual audits

| audit | events_judged | false_alarm_rate_no_gate | gate | false_alarm_rate_with_gate | false_alarms_removed | real_conflicts_removed |
|---|---|---|---|---|---|---|
| v2_val | 59 | 0.957 | unik3d g=0.1 | 0.923 | 0.456 | 0.000 |
| v3_val | 128 | 0.852 | unik3d g=0.1 | 0.753 | 0.468 | 0.000 |
| v3_testdev | 106 | 0.852 | unik3d g=0.1 | 0.778 | 0.623 | 0.381 |

Figures: `figures/final_fig1_tracking_2x2`, `figures/final_fig2_gate_val_vs_testdev`