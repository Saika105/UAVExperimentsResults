# Step 6 - depth-only analysis on VisDrone train (2026-10-30 16:17:09)

Ground-truth boxes and tracks; heavily occluded boxes excluded. jump % = typical depth change of the same object between consecutive frames (raw / after removing whole-scene changes / smoothed). match error % = how far a new box's depth is from its track's smoothed depth (what the tracker compares). separable % tracker = share of neighbouring object pairs whose depth difference is larger than 2.0 x the match error (higher = depth can tell them apart in the tracker); separable % raw uses the raw jump instead. no depth % = region without valid depth.

## Model x region (sorted by separable % tracker)

| model | region | jump % frame-normalised | match error % | jump % raw | jump % smoothed | separable % raw | separable % tracker | no depth % | EMA vs raw (log) |
|---|---|---|---|---|---|---|---|---|---|
| da3_mono | whole_box | 0.75 | 1.21 | 0.76 | 0.49 | 88.59 | 84.34 | 0.00 | 0.01 |
| da3_mono | centre | 0.82 | 1.30 | 0.87 | 0.52 | 87.94 | 83.59 | 0.00 | 0.01 |
| da3_mono | bottom_strip | 0.70 | 1.17 | 0.72 | 0.46 | 87.05 | 82.32 | 0.00 | 0.01 |
| da3_mono | bottom_centre | 0.73 | 1.24 | 0.76 | 0.49 | 87.11 | 82.22 | 0.00 | 0.01 |
| unik3d | whole_box | 0.51 | 1.05 | 0.80 | 0.42 | 84.14 | 81.21 | 0.00 | 0.01 |
| unik3d | centre | 0.55 | 1.13 | 0.84 | 0.45 | 83.62 | 80.72 | 0.00 | 0.01 |
| moge2_aerial | whole_box | 0.50 | 1.24 | 0.99 | 0.49 | 81.79 | 79.09 | 0.00 | 0.01 |
| unik3d | bottom_strip | 0.48 | 1.04 | 0.80 | 0.41 | 81.98 | 78.90 | 0.00 | 0.01 |
| unik3d | bottom_centre | 0.51 | 1.06 | 0.81 | 0.42 | 82.00 | 78.82 | 0.00 | 0.01 |
| moge2_aerial | centre | 0.56 | 1.28 | 1.03 | 0.51 | 81.30 | 78.46 | 0.00 | 0.01 |
| moge2_aerial | bottom_strip | 0.49 | 1.24 | 1.00 | 0.49 | 79.16 | 76.32 | 0.00 | 0.01 |
| moge2_aerial | bottom_centre | 0.55 | 1.27 | 1.02 | 0.50 | 79.09 | 76.04 | 0.00 | 0.01 |

**Best combination on train: da3_mono + whole_box** (separable 84.3% in tracker style, match error 1.21%).

## Match error % by distance band (median, MoGe-2-Aerial metres)

| model | region | variant | 0-20 m | 20-40 m | 40-80 m | 80-1000 m |
|---|---|---|---|---|---|---|
| da3_mono | bottom_centre | match error | 3.77 | 1.66 | 1.04 | 1.02 |
| da3_mono | bottom_strip | match error | 3.79 | 1.63 | 1.03 | 0.99 |
| da3_mono | centre | match error | 3.21 | 1.65 | 1.16 | 1.09 |
| da3_mono | whole_box | match error | 2.77 | 1.55 | 1.05 | 1.03 |
| moge2_aerial | bottom_centre | match error | 2.68 | 1.39 | 1.14 | 1.05 |
| moge2_aerial | bottom_strip | match error | 2.57 | 1.38 | 1.12 | 1.03 |
| moge2_aerial | centre | match error | 2.50 | 1.46 | 1.24 | 1.08 |
| moge2_aerial | whole_box | match error | 2.24 | 1.36 | 1.13 | 1.02 |
| unik3d | bottom_centre | match error | 2.35 | 1.25 | 0.99 | 0.90 |
| unik3d | bottom_strip | match error | 2.40 | 1.21 | 0.97 | 0.89 |
| unik3d | centre | match error | 1.93 | 1.27 | 1.04 | 0.94 |
| unik3d | whole_box | match error | 1.86 | 1.22 | 0.98 | 0.90 |

## Match error % by class

| model | region | variant | cyclist | pedestrian | vehicle |
|---|---|---|---|---|---|
| da3_mono | bottom_centre | match error | 1.23 | 1.02 | 1.17 |
| da3_mono | bottom_strip | match error | 1.18 | 0.97 | 1.15 |
| da3_mono | centre | match error | 1.24 | 1.18 | 1.22 |
| da3_mono | whole_box | match error | 1.19 | 1.04 | 1.16 |
| moge2_aerial | bottom_centre | match error | 1.24 | 1.09 | 1.18 |
| moge2_aerial | bottom_strip | match error | 1.22 | 1.07 | 1.15 |
| moge2_aerial | centre | match error | 1.23 | 1.18 | 1.16 |
| moge2_aerial | whole_box | match error | 1.17 | 1.06 | 1.12 |
| unik3d | bottom_centre | match error | 1.04 | 0.95 | 1.02 |
| unik3d | bottom_strip | match error | 1.04 | 0.94 | 1.00 |
| unik3d | centre | match error | 1.09 | 1.02 | 1.00 |
| unik3d | whole_box | match error | 1.06 | 0.97 | 0.99 |

Every table: `tables/`; every figure with its numbers: `figures/`; list of all outputs: `OUTPUTS.md`.