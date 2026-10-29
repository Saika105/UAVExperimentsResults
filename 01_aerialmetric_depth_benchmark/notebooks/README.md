# Notebooks of the AerialMetric depth benchmark

The notebooks WRITE the code files (`%%writefile` cells) into `D:\AerialMetric_Bench` and START each stage
through `run.py`; the code itself is in `../code/`. Several smoke-test notebooks exist because a new copy was made
for each code version during development (see `../docs/AERIALMETRIC_DEPTH_DECISIONS.md`, section 16, versions
v1–v23); the copy with the highest number / newest date is the one that produced the final smoke-test results.

| Folder | Notebook | Last changed | What it is |
|---|---|---|---|
| `notebooks` | `aerial_depth_analysis3.ipynb` | 2026-10-27 15:50 | analysis (X0–X11: figures, error maps, report tables, ground-truth closeness) |
| `notebooks` | `aerial_depth_full_benchmark.ipynb` | 2026-10-27 04:46 | full benchmark (F0–F6 write the code; R1 pin, R2 run, K stop, R3 status, R4 report, R5 log, R6 online models) |
| `notebooks/smoke_test` | `aerial_depth_scale_check.ipynb` | 2026-10-25 23:10 | scale check of Depth Pro, Metric3D v2, DA3 Metric (C0–C3) |
| `notebooks/smoke_test` | `aerial_depth_smoke_test.ipynb` | 2026-10-25 02:45 | smoke-test notebook (A0–A17 write the code; B1–B7 check, verify, unpack, index, resume test, smoke test) |
| `notebooks/smoke_test` | `aerial_depth_smoke_test2.ipynb` | 2026-10-25 03:04 | smoke-test notebook (A0–A17 write the code; B1–B7 check, verify, unpack, index, resume test, smoke test) |
| `notebooks/smoke_test` | `aerial_depth_smoke_test3.ipynb` | 2026-10-25 12:53 | smoke-test notebook (A0–A17 write the code; B1–B7 check, verify, unpack, index, resume test, smoke test) |
| `notebooks/smoke_test` | `aerial_depth_smoke_test4.ipynb` | 2026-10-25 13:58 | smoke-test notebook (A0–A17 write the code; B1–B7 check, verify, unpack, index, resume test, smoke test) |
