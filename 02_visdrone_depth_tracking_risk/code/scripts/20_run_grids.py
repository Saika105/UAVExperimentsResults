"""
20_run_grids.py  -  Step 8a: run several depth grids one after another (resumable) and write one summary.
Usage:  python scripts/20_run_grids.py configs/depth_grid_8a_v1.yaml configs/depth_grid_8a_v2.yaml configs/depth_grid_8a_v3.yaml
Output: each grid's own results folder + results/step8a/summary.md (best run of each design vs the baseline)
"""
import subprocess
import sys
from pathlib import Path

import pandas as pd
import yaml

HERE = Path(__file__).resolve().parent
grids = sys.argv[1:]
rows = []
for g in grids:
    G = yaml.safe_load(open(g))
    print(f"\n######## grid {g}", flush=True)
    subprocess.run([sys.executable, "-u", str(HERE / "18_depth_grid.py"), "--grid", g], check=True)
    T = pd.read_csv(Path(G["out"]) / "grid_val.csv")
    base = T[T.run_id.str.startswith("baseline_")].iloc[0]
    D = T[T.run_id.str.startswith(G["prefix"] + "_")]
    best = D.sort_values(["HOTA main", "IDSW main"], ascending=[False, True]).iloc[0]
    rows.append(dict(grid=Path(g).stem, best_run=best.run_id, HOTA=best["HOTA main"], dHOTA=best["HOTA main"] - base["HOTA main"],
                     IDF1=best["IDF1 main"], dIDF1=best["IDF1 main"] - base["IDF1 main"], IDSW=int(best["IDSW main"]),
                     dIDSW=int(best["IDSW main"] - base["IDSW main"]), baseline_HOTA=base["HOTA main"],
                     baseline_IDSW=int(base["IDSW main"]), runs=len(D)))
S = pd.DataFrame(rows)
out = Path("results/step8a")
out.mkdir(parents=True, exist_ok=True)
S.to_csv(out / "summary.csv", index=False)
lines = ["# Step 8a - depth on ByteTrack WITHOUT camera-motion correction (val)", "",
         "| " + " | ".join(S.columns) + " |", "|" + "---|" * len(S.columns)]
lines += ["| " + " | ".join(f"{v:.3f}" if isinstance(v, float) else str(v) for v in r) + " |" for r in S.itertuples(index=False)]
lines += ["", "Each grid's full report: its own results folder (report.md, grid_val.csv, per_sequence_val.csv, figures/)."]
(out / "summary.md").write_text("\n".join(lines), encoding="utf-8")
print("\n".join(lines))
print("\nSTEP 8a DONE")
