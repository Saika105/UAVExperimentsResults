# Step 10b - manual audit of the collision-risk events (val, vehicle-involved, TTC <= 2 s)

Blind labels (the labelling pages showed no depth, gate or reference information). False alarm = 'no risk' or 'tracking error'; 'cannot tell' and disagreements are left out. Rates are weighted by the sampling strata.

## Labels

| label | events |
|---|---|
| no risk | 109 |
| real conflict | 19 |
| disagreement | 2 |

## Agreement between the two annotators (shared events)

| shared_events | percent_agreement | cohen_kappa |
|---|---|---|
| 10 | 0.800 | 0.545 |

## False-alarm rate without and with the depth gate

real_removed_share = share of the real conflicts the gate throws away (should be small); false_removed_share = share of the false alarms it throws away (should be large).

| gate | g | events_judged | false_alarm_rate | real_removed_share | false_removed_share |
|---|---|---|---|---|---|
| none | nan | 128 | 0.852 | 0.000 | 0.000 |
| da3_mono (gate v2) | 0.050 | 22 | 0.682 | 0.632 | 0.862 |
| da3_mono (gate v2) | 0.100 | 60 | 0.767 | 0.263 | 0.578 |
| da3_mono (gate v2) | 0.200 | 100 | 0.810 | 0.000 | 0.257 |
| da3_mono (gate v2) | 0.300 | 109 | 0.826 | 0.000 | 0.174 |
| da3_mono (gate v2) | 0.500 | 123 | 0.846 | 0.000 | 0.046 |
| da3_mono (gate v2) | 0.750 | 125 | 0.848 | 0.000 | 0.028 |
| da3_mono (gate v2) | 1.000 | 126 | 0.849 | 0.000 | 0.018 |
| unik3d (gate v2) | 0.050 | 37 | 0.676 | 0.368 | 0.771 |
| unik3d (gate v2) | 0.100 | 77 | 0.753 | 0.000 | 0.468 |
| unik3d (gate v2) | 0.200 | 106 | 0.821 | 0.000 | 0.202 |
| unik3d (gate v2) | 0.300 | 118 | 0.839 | 0.000 | 0.092 |
| unik3d (gate v2) | 0.500 | 125 | 0.848 | 0.000 | 0.028 |
| unik3d (gate v2) | 0.750 | 127 | 0.850 | 0.000 | 0.009 |
| unik3d (gate v2) | 1.000 | 128 | 0.852 | 0.000 | 0.000 |

## Events also found on the ground-truth tracks vs not

| in_reference | events | false_alarm_rate |
|---|---|---|
| False | 42.000 | 0.905 |
| True | 86.000 | 0.826 |

Numbers: `audit_scores.csv`; figure: `figures/s10b_fig1_gate_audit`.