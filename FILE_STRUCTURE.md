# File structure — what each file is and how the files connect

## How the pieces connect (stage 01)

~~~
notebooks/*.ipynb ── cells with %%writefile ──► code/*.py, code/configs/*.yaml     (the notebooks WRITE the code)
notebooks/*.ipynb ── cells with run.py <stage> ──► code/run.py ──► the module of that stage   (and START it)

code/configs/data.yaml + models.yaml ─┐
code/.env  (paths of the PC) ──────────┴─► code/config.py ─► used by every module

run.py verify / unpack / index ──► data/verify.py, unpack.py, index.py ──► results/checks/, results/index/sample_index.csv
run.py smoke   ──► scripts/runner.py ──► eval/smoke.py (one model per process) ──► results/smoke/  (smoke report)
run.py scale-check ──► eval/scale_check.py ──► results/scale_check/
run.py pin     ──► scripts/full_runner.py ──► code/configs/pinned_revisions.yaml
run.py full    ──► scripts/full_runner.py ──► eval/full.py (one model per process)
                       └─ per image: eval/metrics.py (all scores)  ──► per-model result.json + 256 px predictions
                                                                     (kept on the PC; per-image scores copied to results/per_image/)
run.py analysis ──► analysis/figures.py + viz/style.py ──► results/figures/fig1–fig7, results/tables/main_*.tex|csv, results/analysis/summary.md
python -m analysis.error_maps    ──► results/figures/fig8_error_maps
python -m analysis.report_tables ──► results/tables/report_tables.md + report_*.csv
python -m analysis.gt_closeness  ──► results/tables/gt_closeness.md + gt_closeness_*.csv
                                         └─► all of these numbers ──► README.md (the benchmark report)

models/registry.py reads configs/models.yaml and builds each model:
   source "fyp" ──► models/fyp.py imports code/external/run_depth.py (the FYP driving benchmark's 20 loaders, reused unchanged)
   source "new" ──► models/new_loaders.py (MoGe-2-Aerial, Metric3D v2, DA3 Metric, DepthART, UniDepth V2 / UniK3D with camera)
~~~

## Repository tree

~~~
UAVExperimentsResults/
├── README.md                       overview of the whole project and its stages
├── FILE_STRUCTURE.md               this file
├── .gitignore                      keeps .env, data, predictions and caches out of git
└── 01_aerialmetric_depth_benchmark/
    ├── README.md                   THE BENCHMARK REPORT: method, settings, results, figures, limitations, cells, reasons
    ├── docs/
    │   ├── AERIALMETRIC_DEPTH_DECISIONS.md   every decision with its reason + code versions v1–v23 (problem -> change)
    │   ├── HANDOVER_DEPTH_TRACKING.md        who does which step; what the two team members give each other
    │   └── VISDRONE_ALTITUDE_SPLIT_GUIDE.md  altitude / viewing-angle split of the VisDrone results (later step)
    ├── notebooks/                  run in VS Code; they write the code and start each stage (list: notebooks/README.md)
    │   ├── README.md               every notebook, its date and what it does
    │   ├── aerial_depth_full_benchmark.ipynb  F0–F6 write the code; R1 pin, R2 run (background), K stop, R3 status, R4 report, R5 log, R6 online models
    │   ├── aerial_depth_analysis*.ipynb       X0–X11: figures, error maps, report tables, ground-truth closeness
    │   └── smoke_test/
    │       ├── aerial_depth_smoke_test*.ipynb every version of the smoke-test notebook (newest = final)
    │       └── aerial_depth_scale_check.ipynb C0–C3: scale check of Depth Pro, Metric3D v2, DA3 Metric
    ├── code/                       the actual Python code (written by the notebooks; on the PC in D:\AerialMetric_Bench)
    │   ├── run.py                  single entry point: python run.py check|verify|unpack|index|resume-test|smoke|scale-check|pin|full|report|analysis
    │   ├── config.py               all paths, read from .env
    │   ├── common.py               atomic writes, resumable JSONL, GPU lock, run metadata
    │   ├── .env.example            template of the PC paths (copy to .env)
    │   ├── configs/
    │   │   ├── data.yaml           archive names, expected counts, 1,000 m cap, placeholder value
    │   │   ├── models.yaml         all 26 runs: loader, kind, Python environment, repositories
    │   │   ├── smoke.yaml          smoke-test settings (20 images, flag thresholds)
    │   │   ├── full.yaml           full-run settings (10% rule, VDA subset, offline, ...)
    │   │   └── pinned_revisions.yaml  exact model versions used (from the smoke test)
    │   ├── data/                   verify.py (SHA-256), unpack.py, index.py (sample index + data check)
    │   ├── models/                 registry.py, fyp.py (imports the FYP loaders), new_loaders.py
    │   ├── eval/                   metrics.py (every number), smoke.py, scale_check.py, full.py
    │   ├── scripts/                runner.py (smoke queue), full_runner.py (pin, image lists, run, status, report)
    │   ├── analysis/               figures.py, error_maps.py, report_tables.py, gt_closeness.py
    │   ├── viz/                    style.py (paper style, fixed colour per model)
    │   └── external/
    │       └── run_depth.py        copy of the FYP benchmark runner (its 20 loaders are imported, not copied)
    └── results/
        ├── checks/                 download check (SHA-256), unpack report
        ├── index/                  data_check_report.txt, sample_index.csv (every AerialMetric sample + checks)
        ├── smoke/                  smoke_report.md, smoke_summary.csv, smoke_items.json (the 20 images)
        ├── scale_check/            depth_pro.json, metric3d_v2.json, da3_metric.json
        ├── full/                   verify_report.md (results check), report.md, image_list_main.json, image_list_subset.json
        ├── per_image/              <model>.csv.gz — every score of every image, one file per model (all tables can be recomputed from these)
        ├── analysis/               summary.md (ranking with 95% intervals)
        ├── tables/                 main_oblique|decoupled .tex/.csv, report_tables.md + report_*.csv, gt_closeness.md + gt_closeness_*.csv
        └── figures/                fig1–fig8 (.pdf + .png) and data/ (the exact numbers each figure plots)
~~~

## Where things live on the PC (not in git)

| What | Where |
|---|---|
| Project folder (code + full results) | `D:\AerialMetric_Bench\` |
| Notebooks | `D:\UAV Project Codes\Depth Comparison Areial Metric\` and its `Smoke Test\` subfolder |
| AerialMetric data (archives / unpacked) | `D:\AerialMetric_Dataset\`, `D:\AerialMetric_Data\` |
| FYP loaders (original) | `D:\Depth_Algo_Comparison\100VD Depth Algo Comparison\run_depth.py` |
| Cloned model code | `D:\repos\` (AerialMetric incl. `_aerial_deps`, DepthART, Video-Depth-Anything, …) |
| Model weights | `C:\Users\User\.cache\huggingface`, `C:\Users\User\.cache\torch` |
| DA3 Python environment | `D:\envs\da3` |
