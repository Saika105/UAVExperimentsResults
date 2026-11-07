"""
18_depth_grid.py  -  Step 7: tune the depth term of ByteTrack + GMC on VAL only (VISDRONE_DEPTH_DECISIONS.md, T1-T11).

  python scripts/18_depth_grid.py --smoke      sanity checks on one val sequence (lambda = 0 must equal the baseline)
  python scripts/18_depth_grid.py              full grid on val: tracking (17_track_depth.py) + scoring (14_evaluate.py,
                                               main and standard protocol) + tables + figures + report
  python scripts/18_depth_grid.py --status     how many runs are finished
  add  --grid configs/depth_grid_v2.yaml  to use another grid (second design, v2)
Everything is resumable: finished sequences, evaluations and runs are skipped.
Outputs: results/step7/  (grid_val.csv, per_sequence_val.csv, sanity.csv, report.md, OUTPUTS.md, figures/*.pdf|png|csv)
"""
import argparse
import json
import subprocess
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import yaml

HERE = Path(__file__).resolve().parent
GRID = sys.argv[sys.argv.index("--grid") + 1] if "--grid" in sys.argv else "configs/depth_grid.yaml"
G = yaml.safe_load(open(GRID))
OUT = Path(G["out"])
PFX = G.get("prefix", "D7")
L0ID = G.get("l0_id", "D7_L0")              # the depth-off run of this grid (step 8a: D8a_L0, ByteTrack without GMC)
METRICS = ["HOTA", "DetA", "AssA", "IDF1", "MOTA", "IDSW", "Frag", "FP", "FN"]


LEVELS = "levels" in G                      # design v3: depth cascade matching, grid over the number of depth levels


def runs():
    base = [dict(run_id=L0ID, model=G["models"][0], lam=0.0, tau=0.1, k=1)]
    if LEVELS:
        return base + [dict(run_id=f"{PFX}_{m}_k{k}", model=m, lam=0.0, tau=0.1, k=k) for m in G["models"] for k in G["levels"]]
    return base + [dict(run_id=f"{PFX}_{m}_l{l}_t{t}", model=m, lam=l, tau=t, k=1)
                   for m in G["models"] for l in G["lambdas"] for t in G["taus"]]


def write_config(r, split):
    cfg = yaml.safe_load(open(G["base_config"]))
    cfg.update(tracking_id=r["run_id"], splits=[split], output_root="runs/tracking", tracker="bytetrack_gmc_depth",
               depth=dict(model=r["model"], root=G["depth_root"], **{"lambda": r["lam"]}, tau=r["tau"], ema_old=G["ema_old"],
                          mode=G.get("depth_mode", "all"), norm=G.get("depth_norm", "raw"),
                          track_from=G.get("track_depth_from", "box"), levels=r.get("k", 1),
                          source="pseudo" if r["model"] == "pseudo" else "map"))
    cfg.setdefault("params", {}).update(G.get("param_overrides") or {})   # step 8a: use_gmc false
    if r["run_id"] == L0ID:                     # the shared depth-off run always uses the plain first design
        cfg["depth"].update(mode="all", levels=1, source="map")
    p = Path("configs/depth_runs") / f"{r['run_id']}.yaml"
    p.parent.mkdir(parents=True, exist_ok=True)
    yaml.safe_dump(cfg, open(p, "w"), sort_keys=False)
    return p


def eval_dir_of(ecfg_path):
    return yaml.safe_load(open(ecfg_path)).get("eval_dir", "eval")


def evaluate(run_dir, split):
    for name, ec in G["eval_configs"].items():
        summ = Path(run_dir) / eval_dir_of(ec) / f"{split}_all" / "metrics_summary.json"
        if not summ.exists():
            subprocess.run([sys.executable, str(HERE / "14_evaluate.py"), "--tracking", str(run_dir), "--splits", split,
                            "--lists", "all", "--config", ec], check=True)


def collect(run_dir, split, label):
    rows, per_seq = {}, []
    for name, ec in G["eval_configs"].items():
        d = Path(run_dir) / eval_dir_of(ec) / f"{split}_all"
        s = json.loads((d / "metrics_summary.json").read_text())["metrics"]
        rows.update({f"{k} {name}": s[k] for k in METRICS})
        t = pd.read_csv(d / "metrics_per_sequence.csv")
        t = t[t.sequence != "COMBINED"][["sequence", "HOTA", "IDF1", "IDSW", "AssA"]].assign(run_id=label, protocol=name)
        per_seq.append(t)
    return rows, pd.concat(per_seq)


def smoke():
    """Sanity checks on one val sequence: (1) lambda = 0 gives byte-identical tracks to Mahdia's v2G14 run on this PC,
    (2) lambda > 0 runs and depth changes some decisions."""
    split = G["split"]
    base_dir = Path(G["baseline_tracking"])
    seqs = sorted(p.stem for p in (base_dir / split).glob("*.json"))
    if not seqs:
        raise SystemExit(f"run Mahdia's baseline first (cell B2): no results in {base_dir / split}")
    seq = seqs[0]
    ok = True
    s0, s1 = f"SMOKE_{PFX}_L0", f"SMOKE_{PFX}_L1"
    if LEVELS:     # v3: one depth level must equal the baseline exactly; the largest level count must run
        smoke_runs = [dict(run_id=s0, model=G["models"][0], lam=0.0, tau=0.1, k=1),
                      dict(run_id=s1, model=G["models"][0], lam=0.0, tau=0.1, k=max(G["levels"]))]
    else:
        smoke_runs = [dict(run_id=s0, model=G["models"][0], lam=0.0, tau=G["taus"][0], k=1),
                      dict(run_id=s1, model=G["models"][0], lam=max(G["lambdas"]), tau=G["taus"][0], k=1)]
    for r in smoke_runs:
        p = write_config(r, split)
        subprocess.run([sys.executable, str(HERE / "17_track_depth.py"), "--config", str(p), "--sequences", seq], check=True)
    a = (base_dir / split / f"{seq}.txt").read_text()
    b = (Path("runs/tracking") / s0 / split / f"{seq}.txt").read_text()
    same = a == b
    ok &= same
    print(f"[{'OK' if same else 'FAIL'}] {'1 depth level' if LEVELS else 'lambda = 0'} identical to the baseline tracks on {seq}: {same}")
    info = json.loads((Path("runs/tracking") / s1 / split / f"{seq}.json").read_text())
    what = f"{max(G['levels'])} depth levels" if LEVELS else f"lambda = {max(G['lambdas'])}"
    print(f"[{'OK' if info['depth_maps_missing'] == 0 else 'FAIL'}] {what}: depth maps missing {info['depth_maps_missing']}, "
          f"depth changed {info['depth_changed_decisions']} matching decisions, {info['tracks']} tracks")
    ok &= info["depth_maps_missing"] == 0
    print("\nSMOKE TEST PASSED - start the grid" if ok else "\nSMOKE TEST FAILED - send this output to Claude")


def status():
    split = G["split"]
    done = 0
    for r in runs():
        d = Path("runs/tracking") / r["run_id"]
        ok = all((d / eval_dir_of(ec) / f"{split}_all" / "metrics_summary.json").exists() for ec in G["eval_configs"].values())
        done += ok
    print(f"{done} / {len(runs())} grid runs finished (tracking + both evaluations)")


def save_fig(fig, name, data):
    import matplotlib.pyplot as plt
    (OUT / "figures").mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT / "figures" / f"{name}.pdf")
    fig.savefig(OUT / "figures" / f"{name}.png", dpi=200)
    plt.close(fig)
    data.to_csv(OUT / "figures" / f"{name}.csv", index=False)
    return name


def grid():
    split = G["split"]
    OUT.mkdir(parents=True, exist_ok=True)
    base_dir = Path(G["baseline_tracking"])
    evaluate(base_dir, split)
    rows, seqs = [], []
    r0, s0 = collect(base_dir, split, "baseline_" + G.get("baseline_name", "v2G14"))
    rows.append(dict(run_id="baseline_" + G.get("baseline_name", "v2G14"), model="-", lam=None, tau=None, **r0))
    seqs.append(s0)
    for i, r in enumerate(runs(), 1):
        p = write_config(r, split)
        print(f"\n===== [{i}/{len(runs())}] {r['run_id']}", flush=True)
        subprocess.run([sys.executable, str(HERE / "17_track_depth.py"), "--config", str(p)], check=True)
        evaluate(Path("runs/tracking") / r["run_id"], split)
        m, s = collect(Path("runs/tracking") / r["run_id"], split, r["run_id"])
        rows.append(dict(**r, **m))
        seqs.append(s)
    T = pd.DataFrame(rows)
    L0 = T[T.run_id == L0ID].iloc[0]
    for k in ("HOTA main", "IDF1 main", "IDSW main", "AssA main", "HOTA standard", "IDSW standard"):
        T[f"d{k}"] = T[k] - L0[k]
    T.to_csv(OUT / "grid_val.csv", index=False)
    S = pd.concat(seqs)
    S.to_csv(OUT / "per_sequence_val.csv", index=False)
    # sanity: lambda 0 == baseline (scores and files)
    same_files = all((base_dir / split / f.name).read_text() == f.read_text()
                     for f in ((Path("runs/tracking") / L0ID) / split).glob("*.txt"))
    B = T[T.run_id == "baseline_" + G.get("baseline_name", "v2G14")].iloc[0]
    sanity = pd.DataFrame([dict(check="lambda 0 tracks identical to baseline (all sequences)", result=same_files)] +
                          [dict(check=f"{k}: lambda 0 = baseline", result=bool(abs(L0[k] - B[k]) < 1e-9)) for k in
                           ("HOTA main", "IDF1 main", "IDSW main", "HOTA standard")])
    sanity.to_csv(OUT / "sanity.csv", index=False)
    D = T[T.run_id.str.startswith(PFX + "_")].copy()
    best = D.sort_values(["HOTA main", "IDSW main"], ascending=[False, True]).iloc[0]
    figures(T, S, best)
    cols = ["run_id", "model", "lam", "tau", "k", "HOTA main", "dHOTA main", "AssA main", "IDF1 main", "dIDF1 main",
            "IDSW main", "dIDSW main", "HOTA standard", "IDSW standard"]
    top = T.sort_values("HOTA main", ascending=False)[cols].head(12)

    def md(df):
        lines = ["| " + " | ".join(df.columns) + " |", "|" + "---|" * len(df.columns)]
        for row in df.itertuples(index=False):
            lines.append("| " + " | ".join(f"{v:.3f}" if isinstance(v, float) else str(v) for v in row) + " |")
        return "\n".join(lines)
    rep = [f"# Step 7 - depth in ByteTrack + GMC, val grid ({PFX}: mode {G.get('depth_mode', 'all')}, "
           f"norm {G.get('depth_norm', 'raw')}, track depth from {G.get('track_depth_from', 'box')})", "",
           "## Sanity checks", "", md(sanity), "",
           f"## Best setting on val (by HOTA main, ties -> fewer ID switches)", "",
           f"**{best.run_id}**: model {best.model}, " + (f"{int(best.k)} depth levels" if LEVELS else f"lambda {best.lam}, tau {best.tau}") +
           f" -> HOTA {best['HOTA main']:.3f} "
           f"({best['dHOTA main']:+.3f} vs lambda 0), IDF1 {best['IDF1 main']:.3f} ({best['dIDF1 main']:+.3f}), "
           f"ID switches {int(best['IDSW main'])} ({int(best['dIDSW main']):+d}).", "",
           "## Top 12 runs (main protocol; d = change vs lambda 0)", "", md(top), "",
           "All runs: `grid_val.csv`; per sequence: `per_sequence_val.csv`; figures: `figures/`; list: `OUTPUTS.md`."]
    (OUT / "report.md").write_text("\n".join(rep), encoding="utf-8")
    print("\n".join(rep))


def figures(T, S, best):
    import os
    os.environ["MPLBACKEND"] = "Agg"          # the notebook's plotting backend is unknown to this environment (v10)
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    made = []
    L0 = T[T.run_id == L0ID].iloc[0]
    D = T[T.run_id.str.startswith(PFX + "_")]
    if LEVELS:
        for name, col, ylab in (("s7_fig1_hota_vs_levels", "HOTA main", "HOTA (main protocol)"),
                                ("s7_fig2_idsw_vs_levels", "IDSW main", "ID switches (main protocol)"),
                                ("s7_fig3_idf1_vs_levels", "IDF1 main", "IDF1 (main protocol)"),
                                ("s7_fig4_assa_vs_levels", "AssA main", "AssA (main protocol)")):
            fig, ax = plt.subplots(figsize=(3.4, 2.4))
            for m in G["models"]:
                X = D[D.model == m].sort_values("k")
                ax.plot([1] + list(X.k), [L0[col]] + list(X[col]), marker="o", ms=3, label=m)
            ax.axhline(L0[col], color="k", lw=0.6, ls="--")
            ax.set_xlabel("number of depth levels (1 = no depth)", fontsize=7)
            ax.set_ylabel(ylab, fontsize=7)
            ax.legend(fontsize=6, frameon=False)
            fig.tight_layout()
            made.append(save_fig(fig, name, D[["run_id", "model", "k", col]]))
    for name, col, ylab in ([] if LEVELS else (("s7_fig1_hota_vs_lambda", "HOTA main", "HOTA (main protocol)"),
                            ("s7_fig2_idsw_vs_lambda", "IDSW main", "ID switches (main protocol)"),
                            ("s7_fig3_idf1_vs_lambda", "IDF1 main", "IDF1 (main protocol)"),
                            ("s7_fig4_assa_vs_lambda", "AssA main", "AssA (main protocol)"))):
        fig, axes = plt.subplots(1, len(G["models"]), figsize=(6.9, 2.3), sharey=True, squeeze=False)
        for j, m in enumerate(G["models"]):
            ax = axes[0, j]
            for t in G["taus"]:
                X = D[(D.model == m) & (D.tau == t)].sort_values("lam")
                ax.plot([0] + list(X.lam), [L0[col]] + list(X[col]), marker="o", ms=3, label=f"tau {t}")
            ax.axhline(L0[col], color="k", lw=0.6, ls="--")
            ax.set_title(m, fontsize=7)
            ax.set_xlabel("lambda (weight of depth)", fontsize=7)
        axes[0, 0].set_ylabel(ylab, fontsize=7)
        axes[0, 0].legend(fontsize=6, frameon=False)
        fig.tight_layout()
        made.append(save_fig(fig, name, D[["run_id", "model", "lam", "tau", col]]))
    P = S[S.protocol == "main"].pivot_table(index="sequence", columns="run_id", values=["HOTA", "IDSW"])
    dd = pd.DataFrame({"dHOTA": P["HOTA"][best.run_id] - P["HOTA"][L0ID],
                       "dIDSW": P["IDSW"][best.run_id] - P["IDSW"][L0ID]}).reset_index()
    fig, axes = plt.subplots(1, 2, figsize=(6.9, 2.3))
    axes[0].barh(dd.sequence, dd.dHOTA, color=np.where(dd.dHOTA >= 0, "#009E73", "#D55E00"))
    axes[0].set_xlabel("HOTA change vs lambda 0", fontsize=7)
    axes[1].barh(dd.sequence, dd.dIDSW, color=np.where(dd.dIDSW <= 0, "#009E73", "#D55E00"))
    axes[1].set_xlabel("ID-switch change vs lambda 0", fontsize=7)
    for ax in axes:
        ax.tick_params(labelsize=5)
    fig.suptitle(f"best setting {best.run_id} per video (val)", fontsize=7)
    fig.tight_layout()
    made.append(save_fig(fig, "s7_fig5_best_per_video", dd))
    tables = sorted(p.name for p in OUT.glob("*.csv"))
    (OUT / "OUTPUTS.md").write_text("# Step 7 outputs (val)\n\n## Tables\n\n" + "\n".join(f"- `{t}`" for t in tables) +
                                    "\n\n## Figures (`figures/`, .pdf + .png + .csv)\n\n" + "\n".join(f"- `{m}`" for m in made) + "\n",
                                    encoding="utf-8")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--smoke", action="store_true")
    ap.add_argument("--status", action="store_true")
    ap.add_argument("--grid", default="configs/depth_grid.yaml")
    a = ap.parse_args()
    smoke() if a.smoke else status() if a.status else grid()
