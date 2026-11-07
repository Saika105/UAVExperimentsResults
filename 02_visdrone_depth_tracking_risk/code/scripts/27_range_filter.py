"""
27_range_filter.py  -  Step 10c: would ignoring FAR objects remove false collision alarms without losing real conflicts?
Uses only the existing audit labels (no new labelling). Built from saved results; nothing is re-tracked.

  python scripts/27_range_filter.py
For every labelled event: both objects' boxes over the event (pipeline tracks, cleaned as in rule v3), their distance in
metres (median whole-box depth over the event, per metric depth model) and box size; an event is ignored if EITHER object is
farther than the limit (or its box smaller than the size limit). The limit is chosen on val (most false alarms removed with
<= max_real_lost real conflicts lost) and checked ONCE on test-dev.
Output: results/step10_range/ (events_with_distance.csv, scores.csv, report.md, figures/ + figures/data/)
"""
import importlib.util
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
C = yaml.safe_load(open("configs/range_filter.yaml"))
OUT = Path(C["out"])
(OUT / "figures" / "data").mkdir(parents=True, exist_ok=True)


def load_risk(conf):
    spec = importlib.util.spec_from_file_location("risk_" + Path(conf).stem, Path(__file__).resolve().parent / "21_risk.py")
    saved = sys.argv
    sys.argv = [saved[0], conf]
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    sys.argv = saved
    return m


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
    S["audit"] = folder.name
    return S


def measure(split, conf):
    f = OUT / f"events_with_distance_{split}.csv"
    if f.exists():                                          # resumable
        return pd.read_csv(f)
    risk = load_risk(conf)
    S = pd.concat([audit_frame(a) for a in C["splits"][split]["audits"] if (Path(a) / "sample.csv").exists()], ignore_index=True)
    split_dir = risk.find_split_dir(Path(risk.CFG["visdrone_root"]), split)
    rows = []
    for seq, g in S.groupby("seq"):
        trk = risk.read_mot(Path(risk.CFG["tracker_run"]) / split / f"{seq}.txt")
        T = risk.clean_tracks(trk[["frame", "id", "x", "y", "w", "h", "cls"]]).set_index(["tid", "frame"]).sort_index()
        frames = risk.frame_paths(split_dir, seq)
        import cv2
        H0, W0 = cv2.imread(str(frames[0])).shape[:2]
        cache = {}
        for e in g.itertuples():
            r = dict(event_id=e.event_id, audit=e.audit, seq=seq, label=e.label, false_alarm=e.false_alarm, weight=e.weight,
                     pair_type=e.pair_type)
            sizes = []
            for obj in ("a", "b"):
                tid = int(getattr(e, obj))
                d = {m: [] for m in C["models"]}
                for fr in range(int(e.start), int(e.end) + 1):
                    if (tid, fr) not in T.index:
                        continue
                    bx = T.loc[(tid, fr)]
                    sizes.append(float(np.sqrt(bx.w * bx.h)))
                    for m in C["models"]:
                        key = (m, fr)
                        if key not in cache:
                            p = Path(C["depth_root"]) / m / split / seq / f"{fr:07d}.npz"
                            cache[key] = np.load(p)["depth"].astype(np.float32) if p.exists() else None
                        dm = cache[key]
                        if dm is not None:
                            d[m].append(risk.box_depth(dm, dm.shape[1] / W0, dm.shape[0] / H0, bx.x, bx.y, bx.w, bx.h))
                for m in C["models"]:
                    v = np.array(d[m], float)
                    r[f"dist_{obj}_{m}"] = float(np.nanmedian(v)) if np.isfinite(v).any() else np.nan
                r[f"size_{obj}"] = float(np.median(sizes)) if sizes else np.nan
            for m in C["models"]:
                r[f"far_{m}"] = np.nanmax([r[f"dist_a_{m}"], r[f"dist_b_{m}"]])
            r["small"] = np.nanmin([r["size_a"], r["size_b"]])
            rows.append(r)
            if len(cache) > 400:
                cache.clear()
        print(f"  {split}/{seq}: {len(g)} events", flush=True)
    E = pd.DataFrame(rows)
    E.to_csv(f, index=False)
    return E


def score(E, method, limit):
    if method == "none":
        keep = np.ones(len(E), bool)
    elif method == "size":
        keep = (E.small.isna() | (E.small >= limit)).to_numpy()
    else:
        keep = (E[f"far_{method}"].isna() | (E[f"far_{method}"] <= limit)).to_numpy()
    w, fa = E.weight.to_numpy(float), E.false_alarm.to_numpy(bool)
    tot_real, tot_false = (w * ~fa).sum(), (w * fa).sum()
    kept_w = (w * keep).sum()
    return dict(method=method, limit=limit, events_kept=int(keep.sum()), events=len(E),
                real_conflicts=int((~fa).sum()), real_removed_n=int((~fa & ~keep).sum()),
                false_alarm_rate_kept=float((w * fa * keep).sum() / kept_w) if kept_w else np.nan,
                real_removed_share=float((w * ~fa * ~keep).sum() / tot_real) if tot_real else np.nan,
                false_removed_share=float((w * fa * ~keep).sum() / tot_false) if tot_false else np.nan)


def grid(E, split):
    rows = [score(E, "none", np.nan)]
    for m in C["models"]:
        rows += [score(E, m, x) for x in C["distance_limits_m"]]
    rows += [score(E, "size", x) for x in C["size_limits_px"]]
    return pd.DataFrame(rows).assign(split=split)


def choose(G):
    """Selection rule fixed in advance: per method, the limit removing the most false alarms with <= max_real_lost real lost."""
    out = {}
    for m, g in G[G.method != "none"].groupby("method"):
        ok = g[g.real_removed_share <= C["max_real_lost"]]
        out[m] = ok.sort_values(["false_removed_share", "limit"], ascending=[False, False]).iloc[0].limit if len(ok) else None
    return out


def md(df):
    lines = ["| " + " | ".join(map(str, df.columns)) + " |", "|" + "---|" * len(df.columns)]
    for r in df.itertuples(index=False):
        lines.append("| " + " | ".join(f"{v:.3f}" if isinstance(v, float) else str(v) for v in r) + " |")
    return "\n".join(lines)


def figure(G, chosen):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from viz.paper_style import FULL_W, SYSTEM_STYLE, LABEL, panel_label, legend_above
    style = dict(SYSTEM_STYLE, size={"color": "#000000", "marker": "s", "hatch": ""})
    lab = dict(LABEL, size="box size (no depth)")
    fig, axes = plt.subplots(1, 2, figsize=(FULL_W, 2.5), sharex=True, sharey=True)
    for ax, split, letter in zip(axes, ["val", "test-dev"], "ab"):
        g = G[G.split == split]
        for m in C["models"] + ["size"]:
            h = g[g.method == m].sort_values("real_removed_share")
            st = style[m]
            ax.plot(100 * h.real_removed_share, 100 * h.false_removed_share, color=st["color"], marker=st["marker"], label=lab[m])
            c = chosen.get(m)
            if c is not None:
                p = h[np.isclose(h.limit, c)]
                ax.scatter(100 * p.real_removed_share, 100 * p.false_removed_share, s=60, facecolors="none", edgecolors=st["color"],
                           linewidths=1.0, zorder=5)
        ax.plot([0, 100], [0, 100], color="k", lw=0.6, ls=":")
        ax.axvline(100 * C["max_real_lost"], color="grey", lw=0.6, ls="--")
        ax.set_xlabel("real conflicts lost (%)")
        panel_label(ax, letter, split)
    axes[0].set_ylabel("false alarms removed (%)")
    fig.tight_layout()
    legend_above(fig, axes, ncol=3)
    fig.savefig(OUT / "figures" / "fig_range_filter.pdf")
    fig.savefig(OUT / "figures" / "fig_range_filter.png", dpi=300)
    plt.close(fig)
    G.to_csv(OUT / "figures" / "data" / "fig_range_filter.csv", index=False)


def main():
    import viz.paper_style  # noqa: F401
    Es = {s: measure(s, C["splits"][s]["risk_config"]) for s in C["splits"]}
    G = pd.concat([grid(E, s) for s, E in Es.items()], ignore_index=True)
    G.to_csv(OUT / "scores.csv", index=False)
    chosen = choose(G[G.split == "val"])
    check = []
    for m, x in chosen.items():
        if x is None:
            continue
        for s in Es:
            r = G[(G.split == s) & (G.method == m) & np.isclose(G.limit.astype(float), float(x))]
            if len(r):
                check.append(r.iloc[0].to_dict())
    Ck = pd.DataFrame(check)
    per_pair = []
    for s, E in Es.items():
        x = chosen.get(C["main_model"])
        for grp, sub in E.groupby(E.pair_type.astype(str).str.contains("vehicle").map({True: "vehicle pairs", False: "two-wheeler pairs"})):
            if x is not None:
                per_pair.append(dict(split=s, pairs=grp, **{k: v for k, v in score(sub, C["main_model"], x).items() if k not in ("method",)}))
    figure(G, chosen)
    cols = ["split", "method", "limit", "events_kept", "events", "real_conflicts", "real_removed_n", "real_removed_share",
            "false_removed_share", "false_alarm_rate_kept"]
    rep = ["# Step 10c - ignoring far objects (range filter), tested on the existing audit labels", "",
           f"An event is ignored if either object is farther than the limit (median whole-box depth over the event) or, for the "
           f"depth-free comparison, if a box is smaller than the size limit. Rule fixed in advance: on val, per method, the limit "
           f"that removes the most false alarms with at most {100*C['max_real_lost']:.0f}% of the real conflicts lost; then checked once on "
           f"test-dev. Labels: vehicle-pair and two-wheeler audits of rule v3 (val and test-dev). Rates weighted by sampling strata.", "",
           "## Chosen limits (on val)", "", md(pd.DataFrame([{"method": m, "chosen limit": x} for m, x in chosen.items()])), "",
           "## Chosen limits: val and test-dev", "", md(Ck[cols]) if len(Ck) else "(no limit met the rule)", "",
           f"## Main method ({C['main_model']}) by pair type", "", md(pd.DataFrame(per_pair)) if per_pair else "(none)", "",
           "## All limits", "", md(G[cols]), "",
           "Per-event distances: `events_with_distance_<split>.csv`; figure: `figures/fig_range_filter` (+ data)."]
    (OUT / "report.md").write_text("\n".join(rep), encoding="utf-8")
    print("\n".join(rep[:16]))
    print("\nRANGE FILTER DONE")


if __name__ == "__main__":
    main()
