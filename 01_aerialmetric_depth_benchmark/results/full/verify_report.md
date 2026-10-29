# Full results check

| model                    | kind               | images    |   oblique |   decoupled |   corr |   scale |   smoke_scale | status   | detail                                                                              |
|:-------------------------|:-------------------|:----------|----------:|------------:|-------:|--------:|--------------:|:---------|:------------------------------------------------------------------------------------|
| da2_relative             | relative_disparity | 5847/5847 |      1222 |        4625 |   0.98 |  nan    |        nan    | WARN     | very large AbsRel 16.63                                                             |
| da3_metric               | metric             | 5847/5847 |      1222 |        4625 |   0.91 |   18.92 |         16.66 | OK       |                                                                                     |
| da3_mono                 | relative_depth     | 5847/5847 |      1222 |        4625 |   0.98 |  nan    |        nan    | OK       |                                                                                     |
| da3_nested               | metric             | 5847/5847 |      1222 |        4625 |   0.98 |   20.22 |         13.17 | WARN     | scale 20.22 vs smoke test 13.17                                                     |
| depth_pro                | metric             | 5847/5847 |      1222 |        4625 |   0.98 |   42.66 |         35.92 | OK       |                                                                                     |
| depthart_metric          | metric             | 5847/5847 |      1222 |        4625 |   0.88 |    8.52 |          7.23 | OK       |                                                                                     |
| foundationgeo            | metric             | 5847/5847 |      1222 |        4625 |   0.98 |    1.25 |          1.12 | WARN     | ran online on purpose (decision log v14): pinned version FoundationGeo-1.1 d2d95d9e |
| mapanything              | metric             | 5847/5847 |      1222 |        4625 |   0.98 |   15.82 |         15.6  | OK       |                                                                                     |
| marigold_v1_1            | relative_depth     | 5847/5847 |      1222 |        4625 |   0.9  |  nan    |        nan    | OK       |                                                                                     |
| metric3d_v2              | metric             | 5847/5847 |      1222 |        4625 |   0.84 |    3.78 |          4.19 | OK       |                                                                                     |
| metric_anything_pointmap | metric             | 5847/5847 |      1222 |        4625 |   0.98 |    1.58 |          2.01 | OK       |                                                                                     |
| midas_v31                | relative_disparity | 5847/5847 |      1222 |        4625 |   0.95 |  nan    |        nan    | WARN     | very large AbsRel 16.65                                                             |
| moge2                    | metric             | 5847/5847 |      1222 |        4625 |   0.99 |    1.58 |          1.75 | OK       |                                                                                     |
| moge2_aerial             | metric             | 5847/5847 |      1222 |        4625 |   0.99 |    1.02 |          0.96 | OK       |                                                                                     |
| monodepth2               | relative_disparity | 5847/5847 |      1222 |        4625 |   0.61 |  nan    |        nan    | OK       |                                                                                     |
| online_vda               | relative_disparity | 5847/5847 |      1222 |        4625 |   0.96 |  nan    |        nan    | OK       |                                                                                     |
| pixel_perfect_depth      | relative_log1p     | 5847/5847 |      1222 |        4625 |   0.97 |  nan    |        nan    | OK       |                                                                                     |
| pxdepth                  | relative_log1p     | 5847/5847 |      1222 |        4625 |   0.98 |  nan    |        nan    | WARN     | ran online on purpose (decision log v14): pinned version PXDepth 56d0218b           |
| unidepth_v2              | metric             | 5847/5847 |      1222 |        4625 |   0.98 |    1.28 |          1.16 | OK       |                                                                                     |
| unidepth_v2_cam          | metric             | 5847/5847 |      1222 |        4625 |   0.98 |    1.21 |          1.16 | OK       |                                                                                     |
| unik3d                   | metric             | 5847/5847 |      1222 |        4625 |   0.98 |    1.22 |          1.12 | OK       |                                                                                     |
| unik3d_cam               | metric             | 5847/5847 |      1222 |        4625 |   0.98 |    1.16 |          1.11 | OK       |                                                                                     |
| vda_metric               | metric             | 200/200   |       100 |         100 |   0.9  |    8.05 |          7.67 | OK       |                                                                                     |
| vda_relative             | relative_disparity | 200/200   |       100 |         100 |   0.96 |  nan    |        nan    | OK       |                                                                                     |
| zoedepth_nk              | metric             | 5847/5847 |      1222 |        4625 |   0.94 |   40.58 |         26.21 | WARN     | scale 40.58 vs smoke test 26.21                                                     |

- not run (expected): ['moge3']
