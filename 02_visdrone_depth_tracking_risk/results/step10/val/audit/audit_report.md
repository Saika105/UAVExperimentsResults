# Step 10b - manual audit of the collision-risk events (val, vehicle-involved, TTC <= 2 s)

Blind labels (the labelling pages showed no depth, gate or reference information). False alarm = 'no risk' or 'tracking error'; 'cannot tell' and disagreements are left out. Rates are weighted by the sampling strata.

## Labels

| label | events |
|---|---|
| no risk | 57 |
| cannot tell | 1 |
| tracking error | 1 |
| real conflict | 1 |

## Agreement between the two annotators (shared events)

| shared_events | percent_agreement | cohen_kappa |
|---|---|---|
| 10 | 1.000 | 1.000 |

## False-alarm rate without and with the depth gate

real_removed_share = share of the real conflicts the gate throws away (should be small); false_removed_share = share of the false alarms it throws away (should be large).

| gate | g | events_judged | false_alarm_rate | real_removed_share | false_removed_share |
|---|---|---|---|---|---|
| none | nan | 59 | 0.957 | 0.000 | 0.000 |
| da3_mono (gate v2) | 0.050 | 5 | 1.000 | 1.000 | 0.774 |
| da3_mono (gate v2) | 0.100 | 8 | 0.875 | 0.000 | 0.683 |
| da3_mono (gate v2) | 0.200 | 16 | 0.938 | 0.000 | 0.321 |
| da3_mono (gate v2) | 0.300 | 20 | 0.945 | 0.000 | 0.222 |
| da3_mono (gate v2) | 0.500 | 37 | 0.953 | 0.000 | 0.076 |
| da3_mono (gate v2) | 0.750 | 46 | 0.955 | 0.000 | 0.044 |
| da3_mono (gate v2) | 1.000 | 54 | 0.956 | 0.000 | 0.017 |
| unik3d (gate v2) | 0.050 | 6 | 0.833 | 0.000 | 0.774 |
| unik3d (gate v2) | 0.100 | 13 | 0.923 | 0.000 | 0.456 |
| unik3d (gate v2) | 0.200 | 17 | 0.941 | 0.000 | 0.275 |
| unik3d (gate v2) | 0.300 | 20 | 0.950 | 0.000 | 0.139 |
| unik3d (gate v2) | 0.500 | 39 | 0.954 | 0.000 | 0.068 |
| unik3d (gate v2) | 0.750 | 48 | 0.955 | 0.000 | 0.037 |
| unik3d (gate v2) | 1.000 | 54 | 0.956 | 0.000 | 0.017 |

## Events also found on the ground-truth tracks vs not

| in_reference | events | false_alarm_rate |
|---|---|---|
| False | 21.000 | 1.000 |
| True | 38.000 | 0.937 |

Numbers: `audit_scores.csv`; figure: `figures/s10b_fig1_gate_audit`.