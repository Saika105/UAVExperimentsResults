# Step 10c - ignoring far objects (range filter), tested on the existing audit labels

An event is ignored if either object is farther than the limit (median whole-box depth over the event) or, for the depth-free comparison, if a box is smaller than the size limit. Rule fixed in advance: on val, per method, the limit that removes the most false alarms with at most 10% of the real conflicts lost; then checked once on test-dev. Labels: vehicle-pair and two-wheeler audits of rule v3 (val and test-dev). Rates weighted by sampling strata.

## Chosen limits (on val)

| method | chosen limit |
|---|---|
| moge2_aerial | 60.000 |
| size | 30.000 |
| unik3d | 60.000 |

## Chosen limits: val and test-dev

| split | method | limit | events_kept | events | real_conflicts | real_removed_n | real_removed_share | false_removed_share | false_alarm_rate_kept |
|---|---|---|---|---|---|---|---|---|---|
| val | moge2_aerial | 60.000 | 148 | 190 | 37 | 2 | 0.054 | 0.261 | 0.764 |
| test-dev | moge2_aerial | 60.000 | 84 | 146 | 25 | 2 | 0.111 | 0.583 | 0.721 |
| val | size | 30.000 | 174 | 190 | 37 | 3 | 0.081 | 0.085 | 0.805 |
| test-dev | size | 30.000 | 108 | 146 | 25 | 2 | 0.033 | 0.287 | 0.803 |
| val | unik3d | 60.000 | 153 | 190 | 37 | 2 | 0.054 | 0.229 | 0.771 |
| test-dev | unik3d | 60.000 | 84 | 146 | 25 | 2 | 0.111 | 0.579 | 0.723 |

## Main method (moge2_aerial) by pair type

| split | pairs | limit | events_kept | events | real_conflicts | real_removed_n | false_alarm_rate_kept | real_removed_share | false_removed_share |
|---|---|---|---|---|---|---|---|---|---|
| val | two-wheeler pairs | 60.000 | 54 | 62 | 18 | 1 | 0.685 | 0.056 | 0.159 |
| val | vehicle pairs | 60.000 | 94 | 128 | 19 | 1 | 0.809 | 0.053 | 0.303 |
| test-dev | two-wheeler pairs | 60.000 | 37 | 40 | 8 | 0 | 0.784 | 0.000 | 0.094 |
| test-dev | vehicle pairs | 60.000 | 47 | 106 | 17 | 2 | 0.706 | 0.128 | 0.636 |

## All limits

| split | method | limit | events_kept | events | real_conflicts | real_removed_n | real_removed_share | false_removed_share | false_alarm_rate_kept |
|---|---|---|---|---|---|---|---|---|---|
| val | none | nan | 190 | 190 | 37 | 0 | 0.000 | 0.000 | 0.805 |
| val | moge2_aerial | 20.000 | 3 | 190 | 37 | 35 | 0.946 | 0.993 | 0.333 |
| val | moge2_aerial | 30.000 | 34 | 190 | 37 | 25 | 0.676 | 0.856 | 0.647 |
| val | moge2_aerial | 40.000 | 75 | 190 | 37 | 10 | 0.270 | 0.686 | 0.640 |
| val | moge2_aerial | 60.000 | 148 | 190 | 37 | 2 | 0.054 | 0.261 | 0.764 |
| val | moge2_aerial | 80.000 | 171 | 190 | 37 | 0 | 0.000 | 0.124 | 0.784 |
| val | moge2_aerial | 100.000 | 185 | 190 | 37 | 0 | 0.000 | 0.033 | 0.800 |
| val | unik3d | 20.000 | 6 | 190 | 37 | 35 | 0.946 | 0.974 | 0.667 |
| val | unik3d | 30.000 | 32 | 190 | 37 | 24 | 0.649 | 0.876 | 0.594 |
| val | unik3d | 40.000 | 68 | 190 | 37 | 12 | 0.324 | 0.719 | 0.632 |
| val | unik3d | 60.000 | 153 | 190 | 37 | 2 | 0.054 | 0.229 | 0.771 |
| val | unik3d | 80.000 | 166 | 190 | 37 | 0 | 0.000 | 0.157 | 0.777 |
| val | unik3d | 100.000 | 182 | 190 | 37 | 0 | 0.000 | 0.052 | 0.797 |
| val | size | 10.000 | 190 | 190 | 37 | 0 | 0.000 | 0.000 | 0.805 |
| val | size | 15.000 | 190 | 190 | 37 | 0 | 0.000 | 0.000 | 0.805 |
| val | size | 20.000 | 188 | 190 | 37 | 2 | 0.054 | 0.000 | 0.814 |
| val | size | 30.000 | 174 | 190 | 37 | 3 | 0.081 | 0.085 | 0.805 |
| test-dev | none | nan | 146 | 146 | 25 | 0 | 0.000 | 0.000 | 0.846 |
| test-dev | moge2_aerial | 20.000 | 1 | 146 | 25 | 24 | 0.955 | 1.000 | 0.000 |
| test-dev | moge2_aerial | 30.000 | 16 | 146 | 25 | 20 | 0.839 | 0.921 | 0.731 |
| test-dev | moge2_aerial | 40.000 | 64 | 146 | 25 | 6 | 0.289 | 0.720 | 0.685 |
| test-dev | moge2_aerial | 60.000 | 84 | 146 | 25 | 2 | 0.111 | 0.583 | 0.721 |
| test-dev | moge2_aerial | 80.000 | 100 | 146 | 25 | 0 | 0.000 | 0.448 | 0.753 |
| test-dev | moge2_aerial | 100.000 | 125 | 146 | 25 | 0 | 0.000 | 0.213 | 0.813 |
| test-dev | unik3d | 20.000 | 2 | 146 | 25 | 24 | 0.955 | 0.992 | 0.500 |
| test-dev | unik3d | 30.000 | 11 | 146 | 25 | 23 | 0.939 | 0.936 | 0.852 |
| test-dev | unik3d | 40.000 | 51 | 146 | 25 | 11 | 0.555 | 0.786 | 0.726 |
| test-dev | unik3d | 60.000 | 84 | 146 | 25 | 2 | 0.111 | 0.579 | 0.723 |
| test-dev | unik3d | 80.000 | 100 | 146 | 25 | 0 | 0.000 | 0.448 | 0.753 |
| test-dev | unik3d | 100.000 | 126 | 146 | 25 | 0 | 0.000 | 0.201 | 0.815 |
| test-dev | size | 10.000 | 146 | 146 | 25 | 0 | 0.000 | 0.000 | 0.846 |
| test-dev | size | 15.000 | 144 | 146 | 25 | 0 | 0.000 | 0.020 | 0.844 |
| test-dev | size | 20.000 | 135 | 146 | 25 | 0 | 0.000 | 0.089 | 0.834 |
| test-dev | size | 30.000 | 108 | 146 | 25 | 2 | 0.033 | 0.287 | 0.803 |

Per-event distances: `events_with_distance_<split>.csv`; figure: `figures/fig_range_filter` (+ data).