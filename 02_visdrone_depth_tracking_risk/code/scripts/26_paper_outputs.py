"""
26_paper_outputs.py  -  paper figures, LaTeX tables, ledger and environment record, built ONLY from saved results
(Training Guide sections 7, 11, 14, 15, 18). One function per figure / table; a missing input skips that item with a
message. Nothing is re-run.

  python scripts/26_paper_outputs.py            (from D:\\UAV_Tracking, tracking environment)
Output: results/figures/<fig>.pdf|png (300 dpi), results/figures/data/<fig>.csv, results/tables/<table>.tex|csv|md,
        results/LEDGER.md, results/summary/environment.json, results/animations/*.mp4
"""
import json
import platform
import shutil
import subprocess
import sys
from datetime import datetime
from pathlib import Path

import numpy as np
import pandas as pd
import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
P = yaml.safe_load(open("configs/paper.yaml"))
R = Path(P["results_root"])
FIG, DATA, TAB, SUM = R / "figures", R / "figures" / "data", R / "tables", R / "summary"
for d in (FIG, DATA, TAB, SUM, R / "animations"):
    d.mkdir(parents=True, exist_ok=True)
LEDGER = []                                        # (output, sources, note)
RNG = np.random.default_rng(P["seed"])


def have(*paths):
    miss = [p for p in paths if not Path(p).exists()]
    if miss:
        print("  skipped (missing input):", miss)
    return not miss


def save(fig, name, data, sources, note=""):
    import matplotlib.pyplot as plt
    fig.savefig(FIG / f"{name}.pdf")
    fig.savefig(FIG / f"{name}.png", dpi=300)
    plt.close(fig)
    data.to_csv(DATA / f"{name}.csv", index=False)
    LEDGER.append((f"figures/{name}.pdf|png (+ figures/data/{name}.csv)", sources, note))
    print("  figure", name)


def latex(df, name, caption, best=None, sources=(), fmt=None):
    """booktabs table; best = {column: 'max'|'min'} -> best bold, second underlined."""
    fmt = fmt or {}
    cells = df.copy().astype(object)
    for c in df.columns:
        f = fmt.get(c)
        cells[c] = [f(v) if f and not (isinstance(v, float) and np.isnan(v)) else ("--" if isinstance(v, float) and np.isnan(v) else str(v))
                    for v in df[c]]
    for c, how in (best or {}).items():
        vals = pd.to_numeric(df[c], errors="coerce")
        order = vals.sort_values(ascending=(how == "min")).dropna().index.tolist()
        if order:
            cells.loc[order[0], c] = r"\textbf{" + cells.loc[order[0], c] + "}"
        if len(order) > 1:
            cells.loc[order[1], c] = r"\underline{" + cells.loc[order[1], c] + "}"
    esc = lambda s: (str(s).replace("%", r"\%").replace("_", r"\_").replace("±", r"$\pm$")
                     .replace("Δ", r"$\Delta$").replace("λ", r"$\lambda$").replace("τ", r"$\tau$"))
    lines = [r"\begin{table}[t]", r"\centering", r"\small", r"\begin{tabular}{" + "l" * 1 + "r" * (len(df.columns) - 1) + "}",
             r"\toprule", " & ".join(esc(c) for c in df.columns) + r" \\", r"\midrule"]
    lines += [" & ".join(esc(v) if not str(v).startswith("\\") else v for v in row) + r" \\" for row in cells.itertuples(index=False)]
    lines += [r"\bottomrule", r"\end{tabular}", rf"\caption{{{caption}}}", rf"\label{{tab:{name}}}", r"\end{table}"]
    (TAB / f"{name}.tex").write_text("\n".join(lines), encoding="utf-8")
    df.to_csv(TAB / f"{name}.csv", index=False)
    (TAB / f"{name}.md").write_text("| " + " | ".join(df.columns) + " |\n|" + "---|" * len(df.columns) + "\n" +
                                    "\n".join("| " + " | ".join(map(str, r)) + " |" for r in cells.itertuples(index=False)), encoding="utf-8")
    LEDGER.append((f"tables/{name}.tex|csv|md", list(sources), caption))
    print("  table", name)


# ---------------------------------------------------------------- audits: labels + bootstrap CIs
def audit_frame(folder):
    folder = Path(folder)
    S = pd.read_csv(folder / "sample.csv")
    L = pd.concat([pd.read_csv(f) for f in sorted(folder.glob("labels_*.csv"))])
    shared = set(S[S.annotators == "saika+mahdia"].event_id)
    final = {}
    for e, g in L.groupby("event_id"):
        final[e] = (g.label.iloc[0] if g.label.nunique() == 1 else "disagreement") if (e in shared and len(g) == 2) else g.label.iloc[0]
    S["label"] = S.event_id.map(final)
    S = S[S.label.isin(["real conflict", "no risk", "tracking error"])].copy()
    S["false_alarm"] = S.label != "real conflict"
    return S


def audit_stats(S, gate_col, g):
    w = S.weight.to_numpy(float)
    fa = S.false_alarm.to_numpy(bool)
    keep = (S[gate_col].isna() | (S[gate_col] <= g)).to_numpy(bool) if gate_col in S else np.ones(len(S), bool)

    def one(idx):
        ww, ff, kk = w[idx], fa[idx], keep[idx]
        far0 = (ww * ff).sum() / ww.sum()
        far1 = (ww * ff * kk).sum() / max((ww * kk).sum(), 1e-12)
        real = (ww * ~ff).sum()
        rr = (ww * ~ff * ~kk).sum() / real if real > 0 else np.nan
        fr = (ww * ff * ~kk).sum() / max((ww * ff).sum(), 1e-12)
        return far0, far1, rr, fr
    point = one(np.arange(len(S)))
    boot = np.array([one(RNG.integers(0, len(S), len(S))) for _ in range(P["bootstrap"])])
    lo, hi = np.nanpercentile(boot, 2.5, axis=0), np.nanpercentile(boot, 97.5, axis=0)
    return point, lo, hi


def risk_table_and_figures():
    import matplotlib.pyplot as plt
    from viz.paper_style import COL_W, FULL_W, SYSTEM_STYLE, LABEL, panel_label, legend_above
    col = f"dlogp_{P['gate']['model']}"
    rows, srcs = [], []
    for name, folder in P["audits"].items():
        if not have(Path(folder) / "sample.csv"):
            continue
        S = audit_frame(folder)
        (f0, f1, rr, fr), lo, hi = audit_stats(S, col, P["gate"]["g"])
        n_real = int((~S.false_alarm).sum())
        rows.append({"Audit": name, "Judged": len(S), "Real conflicts": n_real,
                     "False alarms, no gate (%)": f"{100*f0:.1f} [{100*lo[0]:.1f}, {100*hi[0]:.1f}]",
                     "False alarms, with gate (%)": f"{100*f1:.1f} [{100*lo[1]:.1f}, {100*hi[1]:.1f}]",
                     "False alarms removed (%)": f"{100*fr:.1f} [{100*lo[3]:.1f}, {100*hi[3]:.1f}]",
                     "Real conflicts removed (%)": (f"{100*rr:.1f} (n<5)" if n_real < 5 else
                                                    f"0.0 [0.0, {100*(1 - 0.025 ** (1 / n_real)):.1f}]" if rr == 0 else      # exact upper bound when none removed
                                                    f"{100*rr:.1f} [{100*lo[2]:.1f}, {100*hi[2]:.1f}]"),
                     "_f0": f0, "_f0lo": lo[0], "_f0hi": hi[0], "_f1": f1, "_f1lo": lo[1], "_f1hi": hi[1]})
        srcs += [str(Path(folder) / "sample.csv"), str(Path(folder) / "labels_*.csv")]
    if not rows:
        return
    T = pd.DataFrame(rows)
    latex(T[[c for c in T.columns if not c.startswith("_")]], "risk_audits",
          f"Manual audit of the collision-risk events (vehicle-involved pairs). Depth gate: {LABEL[P['gate']['model']]}, "
          f"g = {P['gate']['g']} (fixed on val). Brackets: 95\\% bootstrap intervals over events (weighted by the sampling strata).",
          sources=srcs)
    # figure: false-alarm rate per audit without / with gate, with CIs
    fig, ax = plt.subplots(figsize=(COL_W, 2.0))
    x = np.arange(len(T))
    for k, (key, lab, st) in enumerate((("_f0", "no depth gate", SYSTEM_STYLE["baseline"]), ("_f1", "with depth gate", SYSTEM_STYLE["v2"]))):
        ax.bar(x + (k - 0.5) * 0.38, 100 * T[key], 0.38, color="white" if k == 0 else st["color"], edgecolor=st["color"],
               hatch=st["hatch"], label=lab,
               yerr=[100 * (T[key] - T[key + "lo"]), 100 * (T[key + "hi"] - T[key])], capsize=2, error_kw={"lw": 0.6})
    ax.set_xticks(x)
    ax.set_xticklabels([n.replace(" (", "\n(") for n in T.Audit])
    ax.set_ylabel("false alarms (%)")
    ax.set_ylim(0, 105)
    fig.tight_layout()
    legend_above(fig, [ax], ncol=2)
    save(fig, "fig_risk_false_alarms", T[["Audit", "_f0", "_f0lo", "_f0hi", "_f1", "_f1lo", "_f1hi"]], srcs,
         "false-alarm rate with 95% bootstrap CI")
    # figure: what the gate removes, val vs test-dev
    curves = []
    for name, folder in P["audits"].items():
        f = Path(folder) / "audit_scores.csv"
        if "v3" in name and f.exists():
            A = pd.read_csv(f)
            curves.append(A[A.gate != "none"].assign(audit=name))
    if curves:
        C = pd.concat(curves)
        fig, axes = plt.subplots(1, 2, figsize=(FULL_W, 2.4), sharex=True, sharey=True)
        for ax, (name, g), letter in zip(axes, C.groupby("audit", sort=False), "ab"):
            for gate, h in g.groupby("gate"):
                m = gate.split(" ")[0]
                h = h.sort_values("g")
                st = SYSTEM_STYLE[m]
                ax.plot(100 * h.real_removed_share, 100 * h.false_removed_share, color=st["color"], marker=st["marker"], label=LABEL[m])
                fixed = h[np.isclose(h.g, P["gate"]["g"])]
                if m == P["gate"]["model"] and len(fixed):
                    ax.scatter(100 * fixed.real_removed_share, 100 * fixed.false_removed_share, s=60, facecolors="none",
                               edgecolors="k", linewidths=0.8, zorder=5, label=f"fixed setting (g = {P['gate']['g']})")
            ax.plot([0, 100], [0, 100], color="k", lw=0.6, ls=":")
            ax.set_xlabel("real conflicts removed (%)")
            panel_label(ax, letter, name)
        axes[0].set_ylabel("false alarms removed (%)")
        fig.tight_layout()
        legend_above(fig, axes, ncol=3)
        save(fig, "fig_gate_val_vs_testdev", C, [str(Path(P["audits"][k]) / "audit_scores.csv") for k in P["audits"] if "v3" in k],
             "depth gate trade-off, (a) val, (b) test-dev; diagonal = no filtering value")


# ---------------------------------------------------------------- tracking
def tracking_tables_and_figures():
    import matplotlib.pyplot as plt
    from viz.paper_style import FULL_W, SYSTEM_STYLE, LABEL, panel_label, legend_above
    rows, data, srcs = [], [], []
    for cm, d in P["testdev"].items():
        if not have(d["final"], d["bootstrap"]):
            continue
        T, Bt = pd.read_csv(d["final"]), pd.read_csv(d["bootstrap"])
        srcs += [d["final"], d["bootstrap"]]
        base = T.iloc[0]
        for _, r in T.iterrows():
            des = r["design"].split()[0] if isinstance(r.get("design"), str) else "baseline"
            b = Bt[(Bt.run == r["run"]) & (Bt.protocol == "main")].set_index("metric")
            ci = lambda m: (f" [{b.loc[m, 'ci95_low']:+.2f}, {b.loc[m, 'ci95_high']:+.2f}]" if m in b.index else "")
            rows.append({"Camera motion": LABEL[cm], "Depth": LABEL.get(des, "none (baseline)"),
                         "HOTA": round(r["HOTA main"], 2), "IDF1": round(r["IDF1 main"], 2), "IDSW": int(r["IDSW main"]),
                         "ΔHOTA per video [95% CI]": ("--" if des == "baseline" else f"{b.loc['HOTA', 'mean_per_video_change']:+.2f}" + ci("HOTA")),
                         "ΔIDSW per video [95% CI]": ("--" if des == "baseline" else f"{b.loc['IDSW', 'mean_per_video_change']:+.2f}" + ci("IDSW"))})
            data.append(dict(camera_motion=cm, design=des, dHOTA=r["HOTA main"] - base["HOTA main"],
                             dIDF1=r["IDF1 main"] - base["IDF1 main"], dIDSW=r["IDSW main"] - base["IDSW main"]))
    if rows:
        T = pd.DataFrame(rows)
        latex(T, "tracking_testdev_2x2", "Test-dev (17 videos, main protocol): Mahdia's trackers with / without camera-motion "
              "compensation (GMC), without depth and with each depth design's val-selected setting. Per-video changes with "
              "95\\% paired bootstrap intervals over videos.", best={"HOTA": "max", "IDF1": "max", "IDSW": "min"}, sources=srcs)
        D = pd.DataFrame([x for x in data if x["design"] != "baseline"])
        fig, axes = plt.subplots(1, 3, figsize=(FULL_W, 2.0))
        designs = ["v1", "v2", "v3"]
        for ax, colname, lab, letter in zip(axes, ["dHOTA", "dIDF1", "dIDSW"], ["HOTA change", "IDF1 change", "ID-switch change"], "abc"):
            for k, cm in enumerate(["GMC", "none"]):
                v = [D[(D.camera_motion == cm) & (D.design == d)][colname].sum() for d in designs]
                st = SYSTEM_STYLE[cm]
                ax.bar(np.arange(3) + (k - 0.5) * 0.38, v, 0.38, color=st["color"], hatch=st["hatch"], edgecolor="k", lw=0.4,
                       label=LABEL[cm])
            ax.axhline(0, color="k", lw=0.6)
            ax.set_xticks(range(3))
            ax.set_xticklabels(designs)
            ax.set_ylabel(lab + " vs no depth")
            panel_label(ax, letter)
        fig.tight_layout()
        legend_above(fig, axes, ncol=2)
        save(fig, "fig_tracking_2x2_testdev", D, srcs, "change vs the same tracker without depth, test-dev")
    # val curves: HOTA and ID switches vs lambda (v1, v2; best tau per design, DA3 Mono), with / without GMC
    fig, axes = plt.subplots(2, 2, figsize=(FULL_W, 3.6), sharex=True)
    rowsd, srcs2 = [], []
    for j, cm in enumerate(["GMC", "none"]):
        for des in ["v1", "v2"]:
            f = P["grids"][cm][des]
            if not have(f):
                continue
            srcs2.append(f)
            G = pd.read_csv(f)
            L0 = G[G.run_id.str.endswith("_L0")].iloc[0]
            Dd = G[(G.model == "da3_mono") & (G.lam > 0)]
            if not len(Dd):
                continue
            tau = Dd.groupby("tau")["HOTA main"].max().idxmax()
            Dd = Dd[Dd.tau == tau].sort_values("lam")
            st = SYSTEM_STYLE[des]
            x = [0] + list(Dd.lam)
            for i, met in enumerate(["HOTA main", "IDSW main"]):
                axes[i, j].plot(x, [L0[met]] + list(Dd[met]), color=st["color"], marker=st["marker"], label=f"{LABEL[des]} (τ = {tau})")
            rowsd += [dict(camera_motion=cm, design=des, tau=tau, lam=l, HOTA=h, IDSW=s) for l, h, s in
                      zip(x, [L0["HOTA main"]] + list(Dd["HOTA main"]), [L0["IDSW main"]] + list(Dd["IDSW main"]))]
        for i, met in enumerate(["HOTA", "ID switches"]):
            axes[i, j].set_ylabel(f"{met} ({LABEL[cm]})")
        axes[1, j].set_xlabel("depth weight λ")
    for ax, letter in zip(axes.ravel(), "abcd"):
        panel_label(ax, letter)
    fig.tight_layout()
    legend_above(fig, axes.ravel(), ncol=2)
    if rowsd:
        save(fig, "fig_depth_weight_val", pd.DataFrame(rowsd), srcs2, "val, DA3 Mono, best tau per design; λ = 0 = no depth")
    # val table: best setting per design x depth model
    vrows, srcs3 = [], []
    for cm, grids in P["grids"].items():
        for des, f in grids.items():
            if not Path(f).exists():
                continue
            srcs3.append(f)
            G = pd.read_csv(f)
            base = G[G.run_id.str.startswith("baseline_")].iloc[0]
            D2 = G[~G.run_id.str.startswith("baseline_") & ~G.run_id.str.endswith("_L0")]
            for m, g in D2.groupby("model"):
                b = g.sort_values(["HOTA main", "IDSW main"], ascending=[False, True]).iloc[0]
                vrows.append({"Camera motion": LABEL[cm], "Design": LABEL[des], "Depth model": LABEL.get(m, m),
                              "ΔHOTA": round(b["HOTA main"] - base["HOTA main"], 3), "ΔIDF1": round(b["IDF1 main"] - base["IDF1 main"], 3),
                              "ΔIDSW": int(b["IDSW main"] - base["IDSW main"])})
    if vrows:
        latex(pd.DataFrame(vrows), "tracking_val_best", "Val (7 videos, main protocol): best setting of each depth design and "
              "depth model, change vs the same tracker without depth.", best={"ΔHOTA": "max", "ΔIDF1": "max", "ΔIDSW": "min"}, sources=srcs3)


# ---------------------------------------------------------------- step 6
def step6_table_and_figure():
    import matplotlib.pyplot as plt
    from viz.paper_style import FULL_W, SYSTEM_STYLE, LABEL, panel_label, legend_above
    frames = []
    for split, f in P["step6"].items():
        if have(f):
            frames.append(pd.read_csv(f).assign(split=split))
    if not frames:
        return
    S = pd.concat(frames)
    W = S[S.region == "whole_box"]
    T = W[["split", "model", "separable % tracker", "match error %", "jump % raw", "jump % smoothed"]].copy()
    T["model"] = T.model.map(lambda m: LABEL.get(m, m))
    T = T.rename(columns={"split": "Split", "model": "Depth model", "separable % tracker": "Separable pairs (%)",
                          "match error %": "Match error (%)", "jump % raw": "Jump raw (%)", "jump % smoothed": "Jump smoothed (%)"}).round(2)
    latex(T.reset_index(drop=True), "depth_quality_gt_tracks", "Depth on VisDrone ground-truth tracks (whole box): share of "
          "neighbouring pairs separable by depth, and frame-to-frame depth change.",
          best={"Separable pairs (%)": "max", "Match error (%)": "min"}, sources=list(P["step6"].values()))
    fig, axes = plt.subplots(1, 2, figsize=(FULL_W, 2.0), sharey=True)
    regions = ["bottom_centre", "centre", "bottom_strip", "whole_box"]
    for ax, (split, g), letter in zip(axes, S.groupby("split", sort=False), "ab"):
        models = list(dict.fromkeys(g.model))
        w = 0.8 / len(models)
        for i, m in enumerate(models):
            st = SYSTEM_STYLE.get(m, SYSTEM_STYLE["baseline"])
            v = [g[(g.model == m) & (g.region == r)]["separable % tracker"].mean() for r in regions]
            ax.bar(np.arange(len(regions)) + i * w - 0.4 + w / 2, v, w, color=st["color"], hatch=st["hatch"], edgecolor="k", lw=0.4,
                   label=LABEL.get(m, m))
        ax.set_xticks(range(len(regions)))
        ax.set_xticklabels([r.replace("_", " ") for r in regions])
        panel_label(ax, letter, split)
    axes[0].set_ylabel("separable pairs (%)")
    fig.tight_layout()
    legend_above(fig, axes, ncol=3)
    save(fig, "fig_depth_separation", S[["split", "model", "region", "separable % tracker", "match error %"]],
         list(P["step6"].values()), "(a) val, (b) train")


# ---------------------------------------------------------------- step 10c: range filter (table + figure)
def range_filter_outputs():
    folder = Path(P.get("range_filter", "results/step10_range"))
    if not have(folder / "scores.csv", folder / "figures" / "fig_range_filter.pdf"):
        return
    G = pd.read_csv(folder / "scores.csv")
    chosen = {"moge2_aerial": 60.0, "unik3d": 60.0, "size": 30.0}            # chosen on val by the fixed rule (report.md)
    rows = []
    for m, x in chosen.items():
        for split in ("val", "test-dev"):
            r = G[(G.split == split) & (G.method == m) & np.isclose(G.limit.astype(float), x)]
            if len(r):
                r = r.iloc[0]
                rows.append({"Filter": ("box size" if m == "size" else {"moge2_aerial": "MoGe-2-Aerial", "unik3d": "UniK3D"}[m]),
                             "Limit": f"{x:.0f} {'px' if m == 'size' else 'm'}", "Split": split,
                             "False alarms removed (%)": round(100 * r.false_removed_share, 1),
                             "Real conflicts lost": f"{int(r.real_removed_n)} of {int(r.real_conflicts)}",
                             "Real conflicts lost (%)": round(100 * r.real_removed_share, 1),
                             "False alarms left (%)": round(100 * r.false_alarm_rate_kept, 1)})
    latex(pd.DataFrame(rows), "risk_range_filter", "Ignoring far objects: an event is dropped if either object is farther "
          "than the limit (median whole-box depth) or, without depth, if a box is smaller than the size limit. Limits chosen on "
          "val (most false alarms removed with at most 10\\% of the real conflicts lost) and applied once to test-dev; existing "
          "audit labels (vehicle and two-wheeler pairs).", best={"False alarms removed (%)": "max"},
          sources=[str(folder / "scores.csv"), str(folder / "events_with_distance_val.csv"), str(folder / "events_with_distance_test-dev.csv")])
    for ext in ("pdf", "png"):
        shutil.copy2(folder / "figures" / f"fig_range_filter.{ext}", FIG / f"fig_range_filter.{ext}")
    shutil.copy2(folder / "figures" / "data" / "fig_range_filter.csv", DATA / "fig_range_filter.csv")
    LEDGER.append(("figures/fig_range_filter.pdf|png (+ figures/data/fig_range_filter.csv)", [str(folder / "scores.csv")],
                   "made by scripts/27_range_filter.py; (a) val, (b) test-dev; circles = limits chosen on val"))
    print("  table risk_range_filter, figure fig_range_filter")


# ---------------------------------------------------------------- environment, animations, ledger
def environment():
    env = {"recorded": datetime.now().isoformat(timespec="seconds"),
           "note": "recorded after the experiments (the step 7-10 scripts did not save it per run)",
           "hostname": platform.node(), "os": platform.platform()}
    try:
        env["gpu"] = subprocess.run(["nvidia-smi", "--query-gpu=name,driver_version,memory.total", "--format=csv,noheader"],
                                    capture_output=True, text=True).stdout.strip()
    except Exception as e:
        env["gpu"] = f"not available ({e})"
    for name, py in P["python_envs"].items():
        try:
            env[f"pip_freeze_{name}"] = subprocess.run([py, "-m", "pip", "freeze"], capture_output=True, text=True).stdout.splitlines()
        except Exception as e:
            env[f"pip_freeze_{name}"] = f"not available ({e})"
    (SUM / "environment.json").write_text(json.dumps(env, indent=1), encoding="utf-8")
    LEDGER.append(("summary/environment.json", ["pip freeze of both environments", "nvidia-smi"], env["note"]))
    print("  environment record")


def animations():
    src = Path(P["videos"])
    n = 0
    for f in sorted(src.glob("*.mp4")) + sorted(src.glob("*_snapshot.png")) + sorted(src.glob("*_events.csv")):
        dst = R / "animations" / f.name
        if not dst.exists():
            shutil.copy2(f, dst)
        n += 1
    if n:
        LEDGER.append(("animations/*.mp4|png|csv", [str(src)], "output videos (25_risk_video.py). Files without suffix = rule v3 "
                       "(superseded), _v4 = old-pipeline display, _v5 = v4 + objects beyond 60 m (MoGe-2-Aerial) ignored (final)"))
    print(f"  animations: {n} files")


def ledger():
    lines = ["# Results ledger", "", f"Generated {datetime.now():%Y-%m-%d %H:%M} by `scripts/26_paper_outputs.py` (configs/paper.yaml). "
             "Every paper figure / table and the result files it is built from. The experiment steps that produced those files "
             "are described in `VISDRONE_DEPTH_DECISIONS.md`.", "", "| Output | Built from | Note |", "|---|---|---|"]
    lines += [f"| `{o}` | " + "<br>".join(f"`{s}`" for s in src) + f" | {note} |" for o, src, note in LEDGER]
    (R / "LEDGER.md").write_text("\n".join(lines), encoding="utf-8")
    print("  ledger", R / "LEDGER.md")


def main():
    import viz.paper_style  # noqa: F401  (sets the style before any figure)
    for f in (step6_table_and_figure, tracking_tables_and_figures, risk_table_and_figures, range_filter_outputs, animations, environment):
        print(f.__name__)
        try:
            f()
        except Exception as e:                      # one failing item never stops the others
            print(f"  FAILED: {type(e).__name__}: {e}")
    ledger()
    print("PAPER OUTPUTS DONE")


if __name__ == "__main__":
    main()
