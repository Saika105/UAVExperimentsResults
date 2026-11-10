"""
19_testdev_final.py  -  Step 9: the val-selected setting of each depth design, run ONCE on test-dev and compared with
Mahdia's baseline (VISDRONE_DEPTH_DECISIONS.md, F1-F6). Nothing is tuned here.

  python scripts/19_testdev_final.py            baseline re-run on test-dev (her 13_track.py) + each chosen setting
                                                (17_track_depth.py) + both evaluations + tables + figures + report
Resumable: finished sequences and evaluations are skipped.
Outputs: results/step9/ (final_testdev.csv, per_sequence_testdev.csv, bootstrap_testdev.csv, report.md, figures/)
"""
import json
import subprocess
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import yaml

HERE = Path(__file__).resolve().parent
CONF = sys.argv[1] if len(sys.argv) > 1 else "configs/final_testdev.yaml"     # step 8a: configs/final_testdev_8a.yaml
F = yaml.safe_load(open(CONF))
BL = "baseline_" + F.get("baseline_name", "v2G14")
OUT = Path(F["out"])
SPLIT = "test-dev"
METRICS = ["HOTA", "DetA", "AssA", "IDF1", "MOTA", "IDSW", "Frag", "FP", "FN"]


def eval_dir_of(ec):
    return yaml.safe_load(open(ec)).get("eval_dir", "eval")


def evaluate(run_dir):
    for name, ec in F["eval_configs"].items():
        if not (Path(run_dir) / eval_dir_of(ec) / f"{SPLIT}_all" / "metrics_summary.json").exists():
            subprocess.run([sys.executable, str(HERE / "14_evaluate.py"), "--tracking", str(run_dir), "--splits", SPLIT,
                            "--lists", "all", "--config", ec], check=True)


def collect(run_dir, label):
    row, seqs = {"run": label}, []
    for name, ec in F["eval_configs"].items():
        d = Path(run_dir) / eval_dir_of(ec) / f"{SPLIT}_all"
        m = json.loads((d / "metrics_summary.json").read_text())["metrics"]
        row.update({f"{k} {name}": m[k] for k in METRICS})
        t = pd.read_csv(d / "metrics_per_sequence.csv")
        seqs.append(t[t.sequence != "COMBINED"][["sequence", "HOTA", "IDF1", "IDSW", "AssA"]].assign(run=label, protocol=name))
    return row, pd.concat(seqs)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    # 1) Mahdia's baseline on test-dev with her own script (must reproduce her handover numbers)
    base_cfg = Path(F["base_config"])
    bc = yaml.safe_load(open(base_cfg))
    base_dir = Path(bc["output_root"]) / bc["tracking_id"]
    subprocess.run([sys.executable, str(HERE / "13_track.py"), "--config", str(base_cfg), "--splits", SPLIT], check=True)
    evaluate(base_dir)
    rows, seqs = [], []
    r, s = collect(base_dir, BL)
    rows.append(r)
    seqs.append(s)
    # 2) each design's val-selected setting, once
    for c in F["chosen"]:
        cfg = yaml.safe_load(open(Path("configs/depth_runs") / f"{c['val_run']}.yaml"))
        cfg.update(tracking_id=f"TD_{c['val_run']}", splits=[SPLIT])
        p = Path("configs/depth_runs") / f"TD_{c['val_run']}.yaml"
        yaml.safe_dump(cfg, open(p, "w"), sort_keys=False)
        print(f"\n===== {c['design']}: {c['val_run']} on test-dev", flush=True)
        subprocess.run([sys.executable, str(HERE / "17_track_depth.py"), "--config", str(p)], check=True)
        evaluate(Path("runs/tracking") / f"TD_{c['val_run']}")
        r, s = collect(Path("runs/tracking") / f"TD_{c['val_run']}", c["val_run"])
        rows.append(dict(r, design=c["design"]))
        seqs.append(s)
    T = pd.DataFrame(rows)
    B = T.iloc[0]
    for k in ("HOTA main", "IDF1 main", "IDSW main", "AssA main", "HOTA standard", "IDF1 standard", "IDSW standard"):
        T[f"d{k}"] = T[k] - B[k]
    T.to_csv(OUT / "final_testdev.csv", index=False)
    S = pd.concat(seqs)
    S.to_csv(OUT / "per_sequence_testdev.csv", index=False)
    # 3) paired bootstrap over sequences (resample the 17 videos), mean per-video change vs baseline
    rng = np.random.default_rng(F.get("seed", 0))
    boot = []
    for proto in F["eval_configs"]:
        P = S[S.protocol == proto].pivot_table(index="sequence", columns="run", values=["HOTA", "IDF1", "IDSW"])
        n = len(P)
        idx = rng.integers(0, n, size=(F.get("bootstrap", 10000), n))
        for run in T.run[1:]:
            for met in ("HOTA", "IDF1", "IDSW"):
                d = (P[met][run] - P[met][BL]).to_numpy()
                means = d[idx].mean(axis=1)
                boot.append(dict(run=run, protocol=proto, metric=met, mean_per_video_change=float(d.mean()),
                                 ci95_low=float(np.percentile(means, 2.5)), ci95_high=float(np.percentile(means, 97.5)),
                                 videos_better=int((d > 0).sum() if met != "IDSW" else (d < 0).sum()),
                                 videos_worse=int((d < 0).sum() if met != "IDSW" else (d > 0).sum()), videos=n))
    Bt = pd.DataFrame(boot)
    Bt.to_csv(OUT / "bootstrap_testdev.csv", index=False)
    figures(T, S)

    def md(df):
        lines = ["| " + " | ".join(map(str, df.columns)) + " |", "|" + "---|" * len(df.columns)]
        for row in df.itertuples(index=False):
            lines.append("| " + " | ".join(f"{v:.3f}" if isinstance(v, float) else str(v) for v in row) + " |")
        return "\n".join(lines)
    cols = ["run", "HOTA main", "dHOTA main", "IDF1 main", "dIDF1 main", "IDSW main", "dIDSW main",
            "HOTA standard", "dHOTA standard", "IDF1 standard", "IDSW standard", "dIDSW standard"]
    her = F.get("her_testdev")
    check = (f"Baseline check: her handover test-dev numbers (standard) HOTA {her['HOTA standard']}, IDF1 {her['IDF1 standard']}, "
             f"IDSW {her['IDSW standard']}, main HOTA {her['HOTA main']} -> " if her else
             "Baseline check: compare with her handover A6 rows (printed by the notebook) -> ")
    rep = [f"# {F.get('title', 'Step 9 - test-dev, each design\'s val-selected setting run once')}", "",
           check + f"this PC: HOTA {B['HOTA standard']:.3f}, IDF1 {B['IDF1 standard']:.3f}, IDSW {int(B['IDSW standard'])}, "
           f"main HOTA {B['HOTA main']:.3f}, main IDF1 {B['IDF1 main']:.3f}, main IDSW {int(B['IDSW main'])}", "",
           "## Overall (d = change vs baseline)", "", md(T[[c for c in cols if c in T.columns]]), "",
           "## Paired bootstrap over the 17 videos (mean per-video change, 95% range; videos better / worse)", "",
           md(Bt[["run", "protocol", "metric", "mean_per_video_change", "ci95_low", "ci95_high", "videos_better", "videos_worse"]]), "",
           "A 95% range that contains 0 means the change is not distinguishable from video-to-video noise.", "",
           "All numbers: `final_testdev.csv`, `per_sequence_testdev.csv`, `bootstrap_testdev.csv`; figures: `figures/`."]
    (OUT / "report.md").write_text("\n".join(rep), encoding="utf-8")
    print("\n".join(rep))


def figures(T, S):
    import os
    os.environ["MPLBACKEND"] = "Agg"
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    (OUT / "figures").mkdir(parents=True, exist_ok=True)
    made = []
    D = T.iloc[1:]
    fig, axes = plt.subplots(1, 3, figsize=(6.9, 2.3))
    for ax, col, lab in zip(axes, ["dHOTA main", "dIDF1 main", "dIDSW main"], ["HOTA change", "IDF1 change", "ID-switch change"]):
        ax.bar(range(len(D)), D[col], color=["#009E73" if (v > 0) != (col == "dIDSW main") else "#D55E00" for v in D[col]])
        ax.axhline(0, color="k", lw=0.6)
        ax.set_xticks(range(len(D)))
        ax.set_xticklabels([str(x).split()[0] for x in D.get("design", D.run)], fontsize=8)
        ax.set_title(lab + " vs baseline", fontsize=7)
    fig.tight_layout()
    fig.savefig(OUT / "figures" / "s9_fig1_change_vs_baseline.pdf")
    fig.savefig(OUT / "figures" / "s9_fig1_change_vs_baseline.png", dpi=200)
    plt.close(fig)
    D[["run"] + [c for c in ("design", "dHOTA main", "dIDF1 main", "dIDSW main") if c in D.columns]].to_csv(
        OUT / "figures" / "s9_fig1_change_vs_baseline.csv", index=False)
    made.append("s9_fig1_change_vs_baseline")
    P = S[S.protocol == "main"].pivot_table(index="sequence", columns="run", values="HOTA")
    runs = [r for r in P.columns if r != BL]
    dd = P[runs].sub(P[BL], axis=0)
    fig, ax = plt.subplots(figsize=(6.9, 0.22 * len(dd) + 1.0))
    w = 0.8 / max(len(runs), 1)
    for i, r in enumerate(runs):
        ax.barh(np.arange(len(dd)) + i * w - 0.4 + w / 2, dd[r], w, label=r)
    ax.set_yticks(range(len(dd)))
    ax.set_yticklabels(dd.index, fontsize=5)
    ax.axvline(0, color="k", lw=0.6)
    ax.set_xlabel("HOTA change vs baseline (main protocol)", fontsize=7)
    ax.legend(fontsize=5, frameon=False)
    fig.tight_layout()
    fig.savefig(OUT / "figures" / "s9_fig2_hota_change_per_video.pdf")
    fig.savefig(OUT / "figures" / "s9_fig2_hota_change_per_video.png", dpi=200)
    plt.close(fig)
    dd.reset_index().to_csv(OUT / "figures" / "s9_fig2_hota_change_per_video.csv", index=False)
    made.append("s9_fig2_hota_change_per_video")
    (OUT / "OUTPUTS.md").write_text("# Step 9 outputs\n\n- `final_testdev.csv`\n- `per_sequence_testdev.csv`\n- `bootstrap_testdev.csv`\n"
                                    + "".join(f"- `figures/{m}` (.pdf/.png/.csv)\n" for m in made), encoding="utf-8")


if __name__ == "__main__":
    main()
