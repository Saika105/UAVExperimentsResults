# Analysis summary - 2026-10-27 15:42:35

Models: 25 finished
Main results: images with >= 10% valid ground truth; 95% intervals = bootstrap within scenes (1,000 resamples).

- tables: ok
- fig1: ok
- fig2: ok
- fig3: ok
- fig4: ok
- fig5: ok
- fig6: ok
- fig7: ok

Figures: results/figures/ (PDF + PNG; plotted numbers in figures/data/).
Tables: results/tables/main_oblique.tex|csv, main_decoupled.tex|csv.

## Oblique (sorted by AbsRel after scale + shift alignment)

1. MoGe-2-Aerial: 0.030 [0.029, 0.031] (1201 images)
2. VDA (subset): 0.032 [0.030, 0.034] (100 images)
3. UniK3D (with camera): 0.032 [0.031, 0.033] (1201 images)
4. UniK3D: 0.032 [0.031, 0.033] (1201 images)
5. UniDepth V2 (with camera): 0.032 [0.031, 0.034] (1201 images)
6. UniDepth V2: 0.033 [0.032, 0.034] (1201 images)
7. MoGe-2: 0.034 [0.033, 0.035] (1201 images)
8. Metric Anything: 0.035 [0.033, 0.036] (1201 images)
9. FoundationGeo 1.1: 0.038 [0.036, 0.040] (1201 images)
10. DA3 Mono: 0.041 [0.039, 0.043] (1201 images)
11. MapAnything: 0.043 [0.041, 0.045] (1201 images)
12. DA3 Nested: 0.043 [0.041, 0.044] (1201 images)
13. Depth Anything V2: 0.044 [0.042, 0.045] (1201 images)
14. Depth Pro: 0.046 [0.044, 0.048] (1201 images)
15. Pixel-Perfect Depth: 0.047 [0.045, 0.048] (1201 images)
16. PXDepth: 0.048 [0.046, 0.051] (1201 images)
17. MiDaS 3.1: 0.051 [0.049, 0.052] (1201 images)
18. Online VDA: 0.052 [0.050, 0.054] (1201 images)
19. VDA Metric (subset): 0.054 [0.050, 0.057] (100 images)
20. DA3 Metric: 0.067 [0.065, 0.069] (1201 images)
21. Marigold v1.1: 0.070 [0.067, 0.072] (1201 images)
22. DepthART metric (outdoor L): 0.075 [0.073, 0.077] (1201 images)
23. ZoeDepth NK: 0.075 [0.073, 0.079] (1201 images)
24. Metric3D v2: 0.084 [0.082, 0.087] (1201 images)
25. Monodepth2: 0.114 [0.110, 0.117] (1201 images)

## Decoupled (sorted by AbsRel after scale + shift alignment)

1. MoGe-2-Aerial: 0.016 [0.016, 0.016] (4625 images)
2. MoGe-2: 0.017 [0.016, 0.017] (4625 images)
3. UniK3D: 0.017 [0.017, 0.017] (4625 images)
4. UniK3D (with camera): 0.018 [0.017, 0.018] (4625 images)
5. UniDepth V2 (with camera): 0.018 [0.018, 0.018] (4625 images)
6. UniDepth V2: 0.018 [0.018, 0.019] (4625 images)
7. FoundationGeo 1.1: 0.019 [0.019, 0.019] (4625 images)
8. Metric Anything: 0.019 [0.019, 0.019] (4625 images)
9. DA3 Mono: 0.020 [0.019, 0.020] (4625 images)
10. DA3 Nested: 0.021 [0.021, 0.022] (4625 images)
11. MapAnything: 0.021 [0.021, 0.022] (4625 images)
12. Depth Anything V2: 0.022 [0.022, 0.022] (4625 images)
13. PXDepth: 0.023 [0.023, 0.024] (4625 images)
14. VDA (subset): 0.024 [0.021, 0.026] (100 images)
15. Pixel-Perfect Depth: 0.027 [0.026, 0.027] (4625 images)
16. Depth Pro: 0.027 [0.027, 0.028] (4625 images)
17. MiDaS 3.1: 0.030 [0.029, 0.030] (4625 images)
18. Online VDA: 0.031 [0.030, 0.031] (4625 images)
19. VDA Metric (subset): 0.038 [0.035, 0.041] (100 images)
20. ZoeDepth NK: 0.040 [0.039, 0.040] (4625 images)
21. DA3 Metric: 0.045 [0.044, 0.046] (4625 images)
22. Marigold v1.1: 0.046 [0.045, 0.047] (4625 images)
23. DepthART metric (outdoor L): 0.059 [0.058, 0.060] (4625 images)
24. Metric3D v2: 0.067 [0.065, 0.068] (4625 images)
25. Monodepth2: 0.092 [0.091, 0.094] (4625 images)