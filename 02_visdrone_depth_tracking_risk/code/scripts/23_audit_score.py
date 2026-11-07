"""
23_audit_score.py  -  Step 10b: score the manual audit (VISDRONE_DEPTH_DECISIONS.md, A1-A10).

  python scripts/23_audit_score.py [configs/risk.yaml]

Reads results/step10/val/audit/labels_saika.csv and labels_mahdia.csv (downloaded from the labelling pages) and
sample.csv, then: agreement on the shared events (percent, Cohen's kappa); false-alarm rate (events labelled 'no risk' or
'tracking error' among all judged events, 'cannot tell' left out) without the gate and with every depth gate (model, g);
how many real conflicts / false alarms the gate removes. Estimates are weighted by the sampling strata.
Output: audit_report.md, audit_scores.csv, figures/s10b_fig1_gate_audit.(pdf|png|csv)
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import yaml

CONF = sys.argv[1] if len(sys.argv) > 1 else "configs/risk.yaml"
C = yaml.safe_load(open(CONF))
AUD = Path(C["out"]) / C["split"] / C.get("audit", {}).get("folder", "audit")
FALSE = {"no risk", "tracking error"}


def kappa(a, b):
    cats = sorted(set(a) | set(b))
    po = np.mean(np.array(a) == np.array(b))
    pe = sum((np.mean(np.array(a) == c)) * (np.mean(np.array(b) == c)) for c in cats)
    return (po - pe) / (1 - pe) if pe < 1 else 1.0


def main():
    S = pd.read_csv(AUD / "sample.csv")
    labs = [pd.read_csv(f) for f in sorted(AUD.glob("labels_*.csv"))]
    if not labs:
        raise SystemExit(f"no labels found in {AUD} - save the downloaded labels_*.csv files there")
    Lb = pd.concat(labs)
    print("labels found:", Lb.groupby("annotator").size().to_dict())
    shared = S[S.annotators == "saika+mahdia"].event_id
    P = Lb[Lb.event_id.isin(shared)].pivot_table(index="event_id", columns="annotator", values="label", aggfunc="first").dropna()
    agree = dict(shared_events=len(P), percent_agreement=float((P.iloc[:, 0] == P.iloc[:, 1]).mean()) if P.shape[1] == 2 and len(P) else np.nan,
                 cohen_kappa=float(kappa(P.iloc[:, 0], P.iloc[:, 1])) if P.shape[1] == 2 and len(P) else np.nan)
    # one label per event: own annotator; shared events count only when both agree
    final = {}
    for e, g in Lb.groupby("event_id"):
        if e in set(shared) and len(g) == 2:
            final[e] = g.label.iloc[0] if g.label.nunique() == 1 else "disagreement"
        elif e in set(shared):
            final[e] = g.label.iloc[0]                    # only one person has labelled it so far
        else:
            final[e] = g.label.iloc[0]
    S["label"] = S.event_id.map(final)
    S = S[S.label.notna()].copy()
    S["judged"] = S.label.isin(["real conflict", "no risk", "tracking error"])
    S["false_alarm"] = S.label.isin(FALSE)
    J = S[S.judged]

    def fdr(D):
        w = D.weight
        return float((w * D.false_alarm).sum() / w.sum()) if len(D) else np.nan
    gate_cols = [c for c in S.columns if c.startswith("dlogp_")]
    rows = [dict(gate="none", g=np.nan, events_judged=len(J), false_alarm_rate=fdr(J), real_removed_share=0.0, false_removed_share=0.0)]
    gs = C.get("gate_g", [0.3, 0.5, 0.75, 1.0])
    wreal = (J.weight * ~J.false_alarm).sum()
    wfalse = (J.weight * J.false_alarm).sum()
    for col in gate_cols:
        for g in gs:
            keep = J[col].isna() | (J[col] <= g)
            rem = J[~keep]
            rows.append(dict(gate=col.replace("dlogp_", "") + " (gate v2)", g=g, events_judged=int(keep.sum()), false_alarm_rate=fdr(J[keep]),
                             real_removed_share=float((rem.weight * ~rem.false_alarm).sum() / wreal) if wreal else np.nan,
                             false_removed_share=float((rem.weight * rem.false_alarm).sum() / wfalse) if wfalse else np.nan))
    R = pd.DataFrame(rows)
    R.to_csv(AUD / "audit_scores.csv", index=False)
    by_ref = J.groupby("in_reference").apply(lambda D: pd.Series(dict(events=len(D), false_alarm_rate=fdr(D))), include_groups=False).reset_index()
    counts = S.label.value_counts().rename("events").reset_index()
    figure(R)

    def md(df):
        lines = ["| " + " | ".join(map(str, df.columns)) + " |", "|" + "---|" * len(df.columns)]
        for row in df.itertuples(index=False):
            lines.append("| " + " | ".join(f"{v:.3f}" if isinstance(v, float) else str(v) for v in row) + " |")
        return "\n".join(lines)
    rep = [f"# Step 10b - manual audit of the collision-risk events ({C['split']}, {C.get('audit', {}).get('pairs', 'vehicle')}-pairs, "
           f"TTC <= {C.get('audit', {}).get('ttc_threshold_s', 2.0)} s)", "",
           "Blind labels (the labelling pages showed no depth, gate or reference information). False alarm = 'no risk' or "
           "'tracking error'; 'cannot tell' and disagreements are left out. Rates are weighted by the sampling strata.", "",
           "## Labels", "", md(counts), "",
           "## Agreement between the two annotators (shared events)", "", md(pd.DataFrame([agree])), "",
           "## False-alarm rate without and with the depth gate", "",
           "real_removed_share = share of the real conflicts the gate throws away (should be small); "
           "false_removed_share = share of the false alarms it throws away (should be large).", "", md(R), "",
           "## Events also found on the ground-truth tracks vs not", "", md(by_ref), "",
           "Numbers: `audit_scores.csv`; figure: `figures/s10b_fig1_gate_audit`."]
    (AUD / "audit_report.md").write_text("\n".join(rep), encoding="utf-8")
    print("\n".join(rep))
    print("\nAUDIT SCORED")


def figure(R):
    import os
    os.environ["MPLBACKEND"] = "Agg"
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fd = AUD / "figures"
    fd.mkdir(exist_ok=True)
    base = R[R.gate == "none"].iloc[0]
    fig, axes = plt.subplots(1, 2, figsize=(6.9, 2.4))
    for gate, Y in R[R.gate != "none"].groupby("gate"):
        Y = Y.sort_values("g")
        axes[0].plot(Y.g, Y.false_alarm_rate, marker="o", ms=3, label=gate)
        axes[1].plot(Y.real_removed_share, Y.false_removed_share, marker="o", ms=3, label=gate)
    axes[0].axhline(base.false_alarm_rate, color="k", lw=0.6, ls="--", label="no gate")
    axes[0].set_xlabel("depth gate g", fontsize=7)
    axes[0].set_title("false-alarm rate among kept events", fontsize=7)
    axes[1].plot([0, 1], [0, 1], color="k", lw=0.6, ls=":")
    axes[1].set_xlabel("share of REAL conflicts removed", fontsize=7)
    axes[1].set_ylabel("share of FALSE alarms removed", fontsize=7)
    axes[1].set_title("what the gate removes (above the dotted line = useful)", fontsize=7)
    axes[0].legend(fontsize=5, frameon=False)
    fig.tight_layout()
    fig.savefig(fd / "s10b_fig1_gate_audit.pdf")
    fig.savefig(fd / "s10b_fig1_gate_audit.png", dpi=200)
    plt.close(fig)
    R.to_csv(fd / "s10b_fig1_gate_audit.csv", index=False)


if __name__ == "__main__":
    main()
