| Camera motion | Depth | HOTA | IDF1 | IDSW | ΔHOTA per video [95% CI] | ΔIDSW per video [95% CI] |
|---|---|---|---|---|---|---|
| with GMC | none (baseline) | \textbf{49.56} | \textbf{63.07} | 604 | -- | -- |
| with GMC | v1 cost term | \underline{49.53} | \underline{63.04} | \underline{594} | -0.07 [-0.40, +0.16] | -0.59 [-2.24, +0.88] |
| with GMC | v2 ambiguous only | 49.45 | 62.92 | \textbf{592} | -0.09 [-0.36, +0.07] | -0.71 [-1.71, +0.12] |
| with GMC | v3 depth cascade | 49.39 | 62.82 | 636 | -0.13 [-0.32, +0.03] | +1.88 [+0.76, +3.12] |
| without GMC | none (baseline) | 46.51 | 58.04 | 1671 | -- | -- |
| without GMC | v1 cost term | 46.59 | 58.13 | 1673 | +0.12 [-0.13, +0.40] | +0.12 [-3.24, +3.18] |
| without GMC | v2 ambiguous only | 46.61 | 58.23 | 1607 | +0.15 [-0.05, +0.40] | -3.76 [-9.94, +0.53] |
| without GMC | v3 depth cascade | 46.4 | 57.76 | 1749 | -0.11 [-0.22, -0.01] | +4.59 [+2.24, +7.47] |