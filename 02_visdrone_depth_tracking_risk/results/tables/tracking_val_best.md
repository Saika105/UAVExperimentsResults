| Camera motion | Design | Depth model | ΔHOTA | ΔIDF1 | ΔIDSW |
|---|---|---|---|---|---|
| with GMC | v1 cost term | DA3 Mono | -0.002 | -0.006 | 13 |
| with GMC | v1 cost term | UniK3D | -0.017 | -0.03 | 15 |
| with GMC | v2 ambiguous only | DA3 Mono | -0.003 | -0.009 | 10 |
| with GMC | v2 ambiguous only | UniK3D | -0.006 | -0.007 | 7 |
| with GMC | v3 depth cascade | DA3 Mono | -0.009 | -0.012 | 4 |
| with GMC | v3 depth cascade | pseudo-depth | -0.005 | -0.004 | 3 |
| with GMC | v3 depth cascade | UniK3D | 0.056 | 0.12 | 2 |
| without GMC | v1 cost term | DA3 Mono | 0.15 | 0.165 | -17 |
| without GMC | v1 cost term | UniK3D | 0.104 | 0.115 | \textbf{-34} |
| without GMC | v2 ambiguous only | DA3 Mono | \textbf{0.178} | \underline{0.238} | -21 |
| without GMC | v2 ambiguous only | UniK3D | \underline{0.17} | \textbf{0.258} | \underline{-22} |
| without GMC | v3 depth cascade | DA3 Mono | 0.0 | 0.008 | -1 |
| without GMC | v3 depth cascade | pseudo-depth | -0.001 | -0.002 | 1 |
| without GMC | v3 depth cascade | UniK3D | 0.006 | 0.037 | 4 |