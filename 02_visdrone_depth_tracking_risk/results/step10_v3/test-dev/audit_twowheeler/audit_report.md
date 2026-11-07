# Step 10b - manual audit of the collision-risk events (test-dev, two-wheeler-pairs, TTC <= 1.5 s)

Blind labels (the labelling pages showed no depth, gate or reference information). False alarm = 'no risk' or 'tracking error'; 'cannot tell' and disagreements are left out. Rates are weighted by the sampling strata.

## Labels

| label | events |
|---|---|
| no risk | 30 |
| real conflict | 8 |
| tracking error | 2 |

## Agreement between the two annotators (shared events)

| shared_events | percent_agreement | cohen_kappa |
|---|---|---|
| 0 | nan | nan |

## False-alarm rate without and with the depth gate

real_removed_share = share of the real conflicts the gate throws away (should be small); false_removed_share = share of the false alarms it throws away (should be large).

| gate | g | events_judged | false_alarm_rate | real_removed_share | false_removed_share |
|---|---|---|---|---|---|
| none | nan | 40 | 0.800 | 0.000 | 0.000 |
| da3_mono (gate v2) | 0.050 | 12 | 0.917 | 0.875 | 0.656 |
| da3_mono (gate v2) | 0.100 | 28 | 0.786 | 0.250 | 0.312 |
| da3_mono (gate v2) | 0.200 | 37 | 0.784 | 0.000 | 0.094 |
| da3_mono (gate v2) | 0.300 | 38 | 0.789 | 0.000 | 0.062 |
| da3_mono (gate v2) | 0.500 | 40 | 0.800 | 0.000 | 0.000 |
| da3_mono (gate v2) | 0.750 | 40 | 0.800 | 0.000 | 0.000 |
| da3_mono (gate v2) | 1.000 | 40 | 0.800 | 0.000 | 0.000 |
| unik3d (gate v2) | 0.050 | 15 | 0.867 | 0.750 | 0.594 |
| unik3d (gate v2) | 0.100 | 27 | 0.741 | 0.125 | 0.375 |
| unik3d (gate v2) | 0.200 | 36 | 0.778 | 0.000 | 0.125 |
| unik3d (gate v2) | 0.300 | 39 | 0.795 | 0.000 | 0.031 |
| unik3d (gate v2) | 0.500 | 40 | 0.800 | 0.000 | 0.000 |
| unik3d (gate v2) | 0.750 | 40 | 0.800 | 0.000 | 0.000 |
| unik3d (gate v2) | 1.000 | 40 | 0.800 | 0.000 | 0.000 |

## Events also found on the ground-truth tracks vs not

| in_reference | events | false_alarm_rate |
|---|---|---|
| False | 19.000 | 0.895 |
| True | 21.000 | 0.714 |

Numbers: `audit_scores.csv`; figure: `figures/s10b_fig1_gate_audit`.