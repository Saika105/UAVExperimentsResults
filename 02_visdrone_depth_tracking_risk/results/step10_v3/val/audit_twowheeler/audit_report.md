# Step 10b - manual audit of the collision-risk events (val, two-wheeler-pairs, TTC <= 1.5 s)

Blind labels (the labelling pages showed no depth, gate or reference information). False alarm = 'no risk' or 'tracking error'; 'cannot tell' and disagreements are left out. Rates are weighted by the sampling strata.

## Labels

| label | events |
|---|---|
| no risk | 43 |
| real conflict | 18 |
| tracking error | 1 |

## Agreement between the two annotators (shared events)

| shared_events | percent_agreement | cohen_kappa |
|---|---|---|
| 0 | nan | nan |

## False-alarm rate without and with the depth gate

real_removed_share = share of the real conflicts the gate throws away (should be small); false_removed_share = share of the false alarms it throws away (should be large).

| gate | g | events_judged | false_alarm_rate | real_removed_share | false_removed_share |
|---|---|---|---|---|---|
| none | nan | 62 | 0.710 | 0.000 | 0.000 |
| da3_mono (gate v2) | 0.050 | 30 | 0.767 | 0.611 | 0.477 |
| da3_mono (gate v2) | 0.100 | 50 | 0.720 | 0.222 | 0.182 |
| da3_mono (gate v2) | 0.200 | 60 | 0.700 | 0.000 | 0.045 |
| da3_mono (gate v2) | 0.300 | 62 | 0.710 | 0.000 | 0.000 |
| da3_mono (gate v2) | 0.500 | 62 | 0.710 | 0.000 | 0.000 |
| da3_mono (gate v2) | 0.750 | 62 | 0.710 | 0.000 | 0.000 |
| da3_mono (gate v2) | 1.000 | 62 | 0.710 | 0.000 | 0.000 |
| unik3d (gate v2) | 0.050 | 43 | 0.721 | 0.333 | 0.295 |
| unik3d (gate v2) | 0.100 | 58 | 0.690 | 0.000 | 0.091 |
| unik3d (gate v2) | 0.200 | 62 | 0.710 | 0.000 | 0.000 |
| unik3d (gate v2) | 0.300 | 62 | 0.710 | 0.000 | 0.000 |
| unik3d (gate v2) | 0.500 | 62 | 0.710 | 0.000 | 0.000 |
| unik3d (gate v2) | 0.750 | 62 | 0.710 | 0.000 | 0.000 |
| unik3d (gate v2) | 1.000 | 62 | 0.710 | 0.000 | 0.000 |

## Events also found on the ground-truth tracks vs not

| in_reference | events | false_alarm_rate |
|---|---|---|
| False | 20.000 | 0.850 |
| True | 42.000 | 0.643 |

Numbers: `audit_scores.csv`; figure: `figures/s10b_fig1_gate_audit`.