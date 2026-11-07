# Step 6 - depth-only analysis on VisDrone val (2026-10-30 14:13:00)

Ground-truth boxes and tracks; heavily occluded boxes excluded. jump % = typical depth change of the same object between consecutive frames (raw / after removing whole-scene changes / smoothed). match error % = how far a new box's depth is from its track's smoothed depth (what the tracker compares). separable % tracker = share of neighbouring object pairs whose depth difference is larger than 2.0 x the match error (higher = depth can tell them apart in the tracker); separable % raw uses the raw jump instead. no depth % = region without valid depth.

## Model x region (sorted by separable % tracker)

| model | region | jump % frame-normalised | match error % | jump % raw | jump % smoothed | separable % raw | separable % tracker | no depth % | EMA vs raw (log) |
|---|---|---|---|---|---|---|---|---|---|
| da3_mono | whole_box | 0.81 | 1.22 | 0.87 | 0.49 | 85.73 | 81.36 | 0.00 | 0.01 |
| da3_mono | centre | 0.96 | 1.35 | 1.02 | 0.54 | 83.35 | 78.90 | 0.00 | 0.01 |
| da3_mono | bottom_strip | 0.70 | 1.16 | 0.78 | 0.46 | 82.66 | 77.97 | 0.00 | 0.01 |
| da3_mono | bottom_centre | 0.73 | 1.17 | 0.80 | 0.47 | 82.50 | 77.35 | 0.00 | 0.01 |
| unik3d | whole_box | 0.55 | 1.09 | 0.86 | 0.43 | 78.30 | 75.95 | 0.00 | 0.01 |
| unik3d | centre | 0.63 | 1.12 | 0.89 | 0.45 | 78.31 | 75.85 | 0.00 | 0.01 |
| moge2_aerial | whole_box | 0.56 | 1.24 | 1.08 | 0.49 | 75.77 | 73.59 | 0.00 | 0.01 |
| moge2_aerial | centre | 0.64 | 1.27 | 1.11 | 0.50 | 75.85 | 73.24 | 0.00 | 0.01 |
| unik3d | bottom_centre | 0.53 | 1.04 | 0.83 | 0.41 | 75.73 | 72.93 | 0.00 | 0.01 |
| unik3d | bottom_strip | 0.51 | 1.02 | 0.81 | 0.41 | 75.38 | 72.62 | 0.00 | 0.01 |
| moge2_aerial | bottom_centre | 0.53 | 1.23 | 1.07 | 0.49 | 73.31 | 70.48 | 0.00 | 0.01 |
| moge2_aerial | bottom_strip | 0.50 | 1.21 | 1.05 | 0.48 | 72.79 | 70.43 | 0.00 | 0.01 |

**Best combination on val: da3_mono + whole_box** (separable 81.4% in tracker style, match error 1.22%).

## Match error % by distance band (median, MoGe-2-Aerial metres)

| model | region | variant | 0-20 m | 20-40 m | 40-80 m | 80-1000 m |
|---|---|---|---|---|---|---|
| da3_mono | bottom_centre | match error | 2.24 | 1.22 | 1.02 | 1.17 |
| da3_mono | bottom_strip | match error | 2.28 | 1.16 | 0.97 | 1.14 |
| da3_mono | centre | match error | 2.37 | 1.47 | 1.33 | 1.19 |
| da3_mono | whole_box | match error | 2.22 | 1.29 | 1.09 | 1.16 |
| moge2_aerial | bottom_centre | match error | 1.56 | 1.19 | 1.24 | 1.22 |
| moge2_aerial | bottom_strip | match error | 1.56 | 1.18 | 1.19 | 1.11 |
| moge2_aerial | centre | match error | 1.77 | 1.23 | 1.26 | 1.36 |
| moge2_aerial | whole_box | match error | 1.43 | 1.18 | 1.17 | 1.27 |
| unik3d | bottom_centre | match error | 1.56 | 1.23 | 0.99 | 1.16 |
| unik3d | bottom_strip | match error | 1.61 | 1.20 | 0.97 | 1.15 |
| unik3d | centre | match error | 1.33 | 1.31 | 1.13 | 1.35 |
| unik3d | whole_box | match error | 1.43 | 1.23 | 1.01 | 1.22 |

## Match error % by class

| model | region | variant | cyclist | pedestrian | vehicle |
|---|---|---|---|---|---|
| da3_mono | bottom_centre | match error | 1.07 | 0.98 | 1.29 |
| da3_mono | bottom_strip | match error | 1.06 | 0.98 | 1.23 |
| da3_mono | centre | match error | 1.19 | 1.23 | 1.35 |
| da3_mono | whole_box | match error | 1.11 | 1.06 | 1.27 |
| moge2_aerial | bottom_centre | match error | 1.15 | 1.08 | 1.36 |
| moge2_aerial | bottom_strip | match error | 1.12 | 1.07 | 1.31 |
| moge2_aerial | centre | match error | 1.18 | 1.21 | 1.36 |
| moge2_aerial | whole_box | match error | 1.13 | 1.14 | 1.35 |
| unik3d | bottom_centre | match error | 1.09 | 0.99 | 1.19 |
| unik3d | bottom_strip | match error | 1.07 | 0.98 | 1.18 |
| unik3d | centre | match error | 1.12 | 1.15 | 1.21 |
| unik3d | whole_box | match error | 1.09 | 1.03 | 1.22 |

Every table: `tables/`; every figure with its numbers: `figures/`; list of all outputs: `OUTPUTS.md`.