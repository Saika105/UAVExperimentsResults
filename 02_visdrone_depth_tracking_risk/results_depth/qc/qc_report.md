# Step 5 - depth on VisDrone: quality checks (2026-10-30 04:00:19)

No depth ground truth exists for VisDrone: these numbers check completeness, speed, stability and plausibility. Accuracy comes from the AerialMetric benchmark.

## Per model

| model | kind | frames done | failed | ms / frame (median) | median depth | flicker (median over sequences) | y-check rho (median) | sequences with rho < -0.3 |
|---|---|---|---|---|---|---|---|---|
| moge2_aerial | metric | 9,481 / 9,481 | 0 | 290 | 30.9 | 1.0% | -0.95 | 24 / 24 |
| unik3d | metric | 9,481 / 9,481 | 0 | 188 | 34.4 | 0.8% | -0.95 | 24 / 24 |
| da3_mono | relative_depth | 9,481 / 9,481 | 0 | 78 | 1.1 | 0.5% | -0.97 | 24 / 24 |

## Agreement between models (Spearman rho on 96 px thumbnails, median over sampled frames)

| pair | val | test-dev |
|---|---|---|
| moge2_aerial vs da3_mono | 0.83 | 0.99 |
| moge2_aerial vs unik3d | 0.84 | 1.00 |
| unik3d vs da3_mono | 0.99 | 1.00 |

Per sequence: `per_sequence.csv`; figures: `figures/`.

How to read: flicker = typical change of the whole-image median depth from one frame to the next (part of it is real camera motion, the rest is model noise; smoothing in step 6/7 targets it). y-check: negative = objects lower in the image are nearer, as expected for an oblique camera; near 0 for top-down sequences.