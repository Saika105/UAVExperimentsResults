# Step 9 - test-dev, each design's val-selected setting run once

Baseline check: her handover test-dev numbers (standard) HOTA 51.46, IDF1 65.47, IDSW 572, main HOTA 49.56 -> this PC: HOTA 51.458, IDF1 65.474, IDSW 572, main HOTA 49.562

## Overall (d = change vs baseline)

| run | HOTA main | dHOTA main | IDF1 main | dIDF1 main | IDSW main | dIDSW main | HOTA standard | dHOTA standard | IDF1 standard | IDSW standard | dIDSW standard |
|---|---|---|---|---|---|---|---|---|---|---|---|
| baseline_v2G14 | 49.562 | 0.000 | 63.074 | 0.000 | 604 | 0 | 51.458 | 0.000 | 65.474 | 572 | 0 |
| D7_da3_mono_l0.1_t0.1 | 49.528 | -0.034 | 63.040 | -0.034 | 594 | -10 | 51.407 | -0.051 | 65.421 | 559 | -13 |
| D7b_da3_mono_l0.05_t0.1 | 49.453 | -0.109 | 62.920 | -0.154 | 592 | -12 | 51.337 | -0.121 | 65.299 | 560 | -12 |
| D7c_unik3d_k8 | 49.387 | -0.175 | 62.818 | -0.256 | 636 | 32 | 51.289 | -0.169 | 65.238 | 600 | 28 |

## Paired bootstrap over the 17 videos (mean per-video change, 95% range; videos better / worse)

| run | protocol | metric | mean_per_video_change | ci95_low | ci95_high | videos_better | videos_worse |
|---|---|---|---|---|---|---|---|
| D7_da3_mono_l0.1_t0.1 | main | HOTA | -0.071 | -0.399 | 0.165 | 10 | 5 |
| D7_da3_mono_l0.1_t0.1 | main | IDF1 | -0.065 | -0.518 | 0.280 | 10 | 5 |
| D7_da3_mono_l0.1_t0.1 | main | IDSW | -0.588 | -2.235 | 0.882 | 8 | 4 |
| D7b_da3_mono_l0.05_t0.1 | main | HOTA | -0.091 | -0.362 | 0.067 | 6 | 4 |
| D7b_da3_mono_l0.05_t0.1 | main | IDF1 | -0.104 | -0.454 | 0.110 | 4 | 5 |
| D7b_da3_mono_l0.05_t0.1 | main | IDSW | -0.706 | -1.706 | 0.118 | 5 | 2 |
| D7c_unik3d_k8 | main | HOTA | -0.131 | -0.323 | 0.033 | 3 | 6 |
| D7c_unik3d_k8 | main | IDF1 | -0.205 | -0.539 | 0.060 | 4 | 5 |
| D7c_unik3d_k8 | main | IDSW | 1.882 | 0.765 | 3.118 | 0 | 8 |
| D7_da3_mono_l0.1_t0.1 | standard | HOTA | -0.100 | -0.482 | 0.166 | 8 | 6 |
| D7_da3_mono_l0.1_t0.1 | standard | IDF1 | -0.109 | -0.643 | 0.284 | 8 | 6 |
| D7_da3_mono_l0.1_t0.1 | standard | IDSW | -0.765 | -2.353 | 0.529 | 7 | 4 |
| D7b_da3_mono_l0.05_t0.1 | standard | HOTA | -0.114 | -0.436 | 0.074 | 6 | 3 |
| D7b_da3_mono_l0.05_t0.1 | standard | IDF1 | -0.141 | -0.573 | 0.119 | 4 | 4 |
| D7b_da3_mono_l0.05_t0.1 | standard | IDSW | -0.706 | -1.706 | 0.118 | 5 | 2 |
| D7c_unik3d_k8 | standard | HOTA | -0.113 | -0.308 | 0.051 | 3 | 6 |
| D7c_unik3d_k8 | standard | IDF1 | -0.165 | -0.509 | 0.094 | 4 | 5 |
| D7c_unik3d_k8 | standard | IDSW | 1.647 | 0.706 | 2.765 | 0 | 8 |

A 95% range that contains 0 means the change is not distinguishable from video-to-video noise.

All numbers: `final_testdev.csv`, `per_sequence_testdev.csv`, `bootstrap_testdev.csv`; figures: `figures/`.