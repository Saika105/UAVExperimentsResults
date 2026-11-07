# Step 8a - test-dev, ByteTrack without GMC, each design's val-selected setting run once

Baseline check: compare with her handover A6 rows (printed by the notebook) -> this PC: HOTA 48.087, IDF1 59.948, IDSW 1576, main HOTA 46.513, main IDF1 58.038, main IDSW 1671

## Overall (d = change vs baseline)

| run | HOTA main | dHOTA main | IDF1 main | dIDF1 main | IDSW main | dIDSW main | HOTA standard | dHOTA standard | IDF1 standard | IDSW standard | dIDSW standard |
|---|---|---|---|---|---|---|---|---|---|---|---|
| baseline_v2T11 | 46.513 | 0.000 | 58.038 | 0.000 | 1671 | 0 | 48.087 | 0.000 | 59.948 | 1576 | 0 |
| D8a1_da3_mono_l0.1_t0.1 | 46.589 | 0.076 | 58.131 | 0.093 | 1673 | 2 | 48.150 | 0.063 | 60.026 | 1567 | -9 |
| D8a2_da3_mono_l0.2_t0.2 | 46.611 | 0.098 | 58.232 | 0.194 | 1607 | -64 | 48.196 | 0.109 | 60.164 | 1512 | -64 |
| D8a3_unik3d_k8 | 46.395 | -0.118 | 57.763 | -0.275 | 1749 | 78 | 47.957 | -0.130 | 59.639 | 1654 | 78 |

## Paired bootstrap over the 17 videos (mean per-video change, 95% range; videos better / worse)

| run | protocol | metric | mean_per_video_change | ci95_low | ci95_high | videos_better | videos_worse |
|---|---|---|---|---|---|---|---|
| D8a1_da3_mono_l0.1_t0.1 | main | HOTA | 0.118 | -0.131 | 0.397 | 10 | 6 |
| D8a1_da3_mono_l0.1_t0.1 | main | IDF1 | 0.220 | -0.175 | 0.640 | 9 | 6 |
| D8a1_da3_mono_l0.1_t0.1 | main | IDSW | 0.118 | -3.235 | 3.176 | 5 | 8 |
| D8a2_da3_mono_l0.2_t0.2 | main | HOTA | 0.150 | -0.048 | 0.400 | 9 | 5 |
| D8a2_da3_mono_l0.2_t0.2 | main | IDF1 | 0.330 | 0.011 | 0.726 | 10 | 4 |
| D8a2_da3_mono_l0.2_t0.2 | main | IDSW | -3.765 | -9.941 | 0.529 | 7 | 6 |
| D8a3_unik3d_k8 | main | HOTA | -0.109 | -0.221 | -0.015 | 3 | 12 |
| D8a3_unik3d_k8 | main | IDF1 | -0.230 | -0.462 | -0.027 | 3 | 12 |
| D8a3_unik3d_k8 | main | IDSW | 4.588 | 2.235 | 7.471 | 0 | 14 |
| D8a1_da3_mono_l0.1_t0.1 | standard | HOTA | 0.079 | -0.191 | 0.383 | 9 | 7 |
| D8a1_da3_mono_l0.1_t0.1 | standard | IDF1 | 0.144 | -0.277 | 0.608 | 7 | 9 |
| D8a1_da3_mono_l0.1_t0.1 | standard | IDSW | -0.529 | -3.706 | 2.235 | 5 | 7 |
| D8a2_da3_mono_l0.2_t0.2 | standard | HOTA | 0.157 | -0.046 | 0.414 | 8 | 6 |
| D8a2_da3_mono_l0.2_t0.2 | standard | IDF1 | 0.340 | 0.005 | 0.744 | 10 | 4 |
| D8a2_da3_mono_l0.2_t0.2 | standard | IDSW | -3.765 | -10.000 | 0.412 | 7 | 6 |
| D8a3_unik3d_k8 | standard | HOTA | -0.118 | -0.235 | -0.014 | 3 | 12 |
| D8a3_unik3d_k8 | standard | IDF1 | -0.252 | -0.510 | -0.023 | 3 | 12 |
| D8a3_unik3d_k8 | standard | IDSW | 4.588 | 2.176 | 7.588 | 0 | 14 |

A 95% range that contains 0 means the change is not distinguishable from video-to-video noise.

All numbers: `final_testdev.csv`, `per_sequence_testdev.csv`, `bootstrap_testdev.csv`; figures: `figures/`.