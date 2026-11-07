# Step 10b - manual audit of the collision-risk events (test-dev, vehicle-involved, TTC <= 1.5 s)

Blind labels (the labelling pages showed no depth, gate or reference information). False alarm = 'no risk' or 'tracking error'; 'cannot tell' and disagreements are left out. Rates are weighted by the sampling strata.

## Labels

| label | events |
|---|---|
| no risk | 79 |
| real conflict | 17 |
| tracking error | 10 |
| disagreement | 4 |

## Agreement between the two annotators (shared events)

| shared_events | percent_agreement | cohen_kappa |
|---|---|---|
| 10 | 0.600 | 0.149 |

## False-alarm rate without and with the depth gate

real_removed_share = share of the real conflicts the gate throws away (should be small); false_removed_share = share of the false alarms it throws away (should be large).

| gate | g | events_judged | false_alarm_rate | real_removed_share | false_removed_share |
|---|---|---|---|---|---|
| none | nan | 106 | 0.852 | 0.000 | 0.000 |
| da3_mono (gate v2) | 0.050 | 17 | 0.891 | 0.897 | 0.853 |
| da3_mono (gate v2) | 0.100 | 42 | 0.791 | 0.511 | 0.678 |
| da3_mono (gate v2) | 0.200 | 77 | 0.845 | 0.280 | 0.319 |
| da3_mono (gate v2) | 0.300 | 94 | 0.855 | 0.152 | 0.133 |
| da3_mono (gate v2) | 0.500 | 100 | 0.853 | 0.076 | 0.066 |
| da3_mono (gate v2) | 0.750 | 100 | 0.853 | 0.076 | 0.066 |
| da3_mono (gate v2) | 1.000 | 103 | 0.847 | 0.000 | 0.040 |
| unik3d (gate v2) | 0.050 | 24 | 0.875 | 0.845 | 0.811 |
| unik3d (gate v2) | 0.100 | 54 | 0.778 | 0.381 | 0.623 |
| unik3d (gate v2) | 0.200 | 84 | 0.848 | 0.229 | 0.252 |
| unik3d (gate v2) | 0.300 | 98 | 0.849 | 0.076 | 0.093 |
| unik3d (gate v2) | 0.500 | 100 | 0.853 | 0.076 | 0.066 |
| unik3d (gate v2) | 0.750 | 103 | 0.847 | 0.000 | 0.040 |
| unik3d (gate v2) | 1.000 | 104 | 0.848 | 0.000 | 0.027 |

## Events also found on the ground-truth tracks vs not

| in_reference | events | false_alarm_rate |
|---|---|---|
| False | 45.000 | 0.963 |
| True | 61.000 | 0.773 |

Numbers: `audit_scores.csv`; figure: `figures/s10b_fig1_gate_audit`.