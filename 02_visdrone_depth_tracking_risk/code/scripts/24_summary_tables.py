"""
24_summary_tables.py  -  Step 11: one place with every main comparison, built ONLY from saved results
(VISDRONE_DEPTH_DECISIONS.md, F7-F12). Nothing is re-run.

  python scripts/24_summary_tables.py
Output: results/final/tables/*.csv + summary.md, results/final/figures/*.pdf|png|csv
"""
from pathlib import Path

import numpy as np
import pandas as pd
import yaml

F = yaml.safe_load(open("configs/final.yaml"))
OUT = Path(F["out"])
(OUT / "tables").mkdir(parents=True, exist_ok=True)
(OUT / "figures").mkdir(parents=True, exist_ok=True)


def md(df):
    lines = ["| " + " | ".join(map(str, df.columns)) + " |", "|" + "---|" * len(df.columns)]
    for r in df.itertuples(index=False):
        lines.append("| " + " | ".join(f"{v:.3f}" if isinstance(v, float) else str(v) for v in r) + " |")
    return "\n".join(lines)


def tracking():
    rows = []
    for name, folder in F["tracking"]["val_grids"].items():
        f = Path(folder) / "grid_val.csv"
        if not f.exists():
            print("missing", f); continue
        T = pd.read_csv(f)
        base = T[T.run_id.str.startswith("baseline_")].iloc[0]
        D = T[~T.run_id.str.startswith("baseline_") & ~T.run_id.str.endswith("_L0")]
        for model, g in D.groupby("model"):
            b = g.sort_values(["HOTA main", "IDSW main"], ascending=[False, True]).iloc[0]
            rows.append(dict(split="val", camera_motion="GMC" if name.startswith("gmc") else "none", design=name.split("_")[1],
                             depth_model=model, best_run=b.run_id, HOTA=b["HOTA main"], dHOTA=b["HOTA main"] - base["HOTA main"],
                             IDF1=b["IDF1 main"], dIDF1=b["IDF1 main"] - base["IDF1 main"], IDSW=int(b["IDSW main"]),
                             dIDSW=int(b["IDSW main"] - base["IDSW main"]), baseline_HOTA=base["HOTA main"], baseline_IDSW=int(base["IDSW main"])))
    V = pd.DataFrame(rows)
    V.to_csv(OUT / "tables" / "tracking_val_best_per_design_and_model.csv", index=False)
    td = []
    for cm, f in (("GMC", F["tracking"]["testdev_gmc"]), ("none", F["tracking"]["testdev_nogmc"])):
        if not Path(f).exists():
            print("missing", f); continue
        T = pd.read_csv(f)
        for _, r in T.iterrows():
            des = r["design"] if "design" in T.columns and isinstance(r.get("design"), str) else "baseline"
            td.append(dict(split="test-dev", camera_motion=cm, run=r["run"], design=des,
                           HOTA=float(r["HOTA main"]), IDF1=float(r["IDF1 main"]), IDSW=int(r["IDSW main"])))
    TD = pd.DataFrame(td)
    for cm, g in TD.groupby("camera_motion"):
        b = g[g.design == "baseline"].iloc[0]
        TD.loc[g.index, "dHOTA"] = g.HOTA - b.HOTA
        TD.loc[g.index, "dIDF1"] = g.IDF1 - b.IDF1
        TD.loc[g.index, "dIDSW"] = g.IDSW - b.IDSW
    TD.to_csv(OUT / "tables" / "tracking_testdev_2x2.csv", index=False)
    return V, TD


def risk():
    rows = []
    for name, f in F["risk"].items():
        if not str(name).startswith("audit_") or not Path(f).exists():
            continue
        A = pd.read_csv(f)
        none = A[A.gate == "none"].iloc[0]
        gm = A[(A.gate.str.startswith(F["risk"]["gate_model"])) & (np.isclose(A.g, F["risk"]["gate_g"]))]
        row = dict(audit=name.replace("audit_", ""), events_judged=int(none.events_judged), false_alarm_rate_no_gate=none.false_alarm_rate)
        if len(gm):
            g = gm.iloc[0]
            row.update(gate=f"{F['risk']['gate_model']} g={F['risk']['gate_g']}", false_alarm_rate_with_gate=g.false_alarm_rate,
                       false_alarms_removed=g.false_removed_share, real_conflicts_removed=g.real_removed_share)
        rows.append(row)
    R = pd.DataFrame(rows)
    R.to_csv(OUT / "tables" / "risk_audits.csv", index=False)
    curves = []
    for name in ("audit_v3_val", "audit_v3_testdev"):
        f = Path(F["risk"][name])
        if f.exists():
            A = pd.read_csv(f)
            curves.append(A[A.gate != "none"].assign(split=name.split("_")[-1]))
    C = pd.concat(curves) if curves else pd.DataFrame()
    return R, C


def figures(TD, C):
    import os
    os.environ["MPLBACKEND"] = "Agg"
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    made = []
    if len(TD):
        fig, axes = plt.subplots(1, 3, figsize=(6.9, 2.3))
        for ax, col, lab in zip(axes, ["dHOTA", "dIDF1", "dIDSW"], ["HOTA change", "IDF1 change", "ID-switch change"]):
            for k, (cm, g) in enumerate(TD[TD.design != "baseline"].groupby("camera_motion")):
                g = g.reset_index(drop=True)
                ax.bar(np.arange(len(g)) + (k - 0.5) * 0.38, g[col], 0.38, label=f"camera-motion correction: {cm}")
                ax.set_xticks(range(len(g)))
                ax.set_xticklabels([d.split()[0] for d in g.design], fontsize=6)
            ax.axhline(0, color="k", lw=0.6)
            ax.set_title(lab + " vs no depth (test-dev)", fontsize=7)
        axes[0].legend(fontsize=5, frameon=False)
        fig.tight_layout()
        fig.savefig(OUT / "figures" / "final_fig1_tracking_2x2.pdf")
        fig.savefig(OUT / "figures" / "final_fig1_tracking_2x2.png", dpi=200)
        plt.close(fig)
        TD.to_csv(OUT / "figures" / "final_fig1_tracking_2x2.csv", index=False)
        made.append("final_fig1_tracking_2x2")
    if len(C):
        fig, ax = plt.subplots(figsize=(3.6, 3.2))
        for (split, gate), g in C.groupby(["split", "gate"]):
            g = g.sort_values("g")
            ax.plot(g.real_removed_share, g.false_removed_share, marker="o", ms=3,
                    ls="-" if split == "val" else "--", label=f"{gate} - {split}")
        ax.plot([0, 1], [0, 1], color="k", lw=0.6, ls=":")
        ax.set_xlabel("share of REAL conflicts removed", fontsize=7)
        ax.set_ylabel("share of FALSE alarms removed", fontsize=7)
        ax.set_title("depth gate: val (solid) vs test-dev (dashed)", fontsize=7)
        ax.legend(fontsize=5, frameon=False)
        fig.tight_layout()
        fig.savefig(OUT / "figures" / "final_fig2_gate_val_vs_testdev.pdf")
        fig.savefig(OUT / "figures" / "final_fig2_gate_val_vs_testdev.png", dpi=200)
        plt.close(fig)
        C.to_csv(OUT / "figures" / "final_fig2_gate_val_vs_testdev.csv", index=False)
        made.append("final_fig2_gate_val_vs_testdev")
    return made


def main():
    V, TD = tracking()
    R, C = risk()
    made = figures(TD, C)
    rep = ["# Final summary - every main comparison (built from saved results only)", "",
           "## Tracking on val - best setting per design and depth model (main protocol)", "", md(V), "",
           "## Tracking on test-dev - the 2 x 2 (with / without camera-motion correction x with / without depth)", "",
           md(TD[["camera_motion", "design", "run", "HOTA", "dHOTA", "IDF1", "dIDF1", "IDSW", "dIDSW"]]), "",
           "## Collision risk - manual audits", "", md(R), "",
           "Figures: " + ", ".join(f"`figures/{m}`" for m in made)]
    (OUT / "summary.md").write_text("\n".join(rep), encoding="utf-8")
    print("\n".join(rep))
    print("\nSUMMARY DONE")


if __name__ == "__main__":
    main()
