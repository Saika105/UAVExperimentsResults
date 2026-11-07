"""Step 5 quality checks of the saved VisDrone depth maps (no ground-truth depth exists for VisDrone, so these check
completeness, speed, stability over time and physical plausibility - not accuracy; accuracy was measured on AerialMetric).

Usage:  python vd.py qc
Output: VD_OUT_ROOT/qc/qc_report.md, per_sequence.csv, agreement.csv, figures/*.pdf|png (+ the plotted numbers as CSV)
Checks (VISDRONE_DEPTH_DECISIONS.md, D6):
  completeness  every frame has a saved map, failed frames listed
  flicker       frame-to-frame change of the median depth of the whole image (a static camera would give ~0%)
  y-check       ground-truth objects lower in the image should be closer (oblique views): Spearman rho between the
                box bottom position and the depth there; strongly negative = plausible; ~0 = top-down view or no signal
  agreement     how similar the three models' depth maps are (Spearman rho on small thumbnails)
"""
import json

import numpy as np

import config
from common import atomic_write_text, log, now, read_jsonl
from visdrone.frames import CFG, VD_OUT_ROOT, depth_path, frames_of, index, load_rgb

QC = VD_OUT_ROOT / "qc"
CLASSES = {1, 4, 5, 6, 9}                      # VisDrone: pedestrian, car, van, truck, bus


def spearman(a, b):
    if len(a) < 5:
        return np.nan
    ra, rb = np.argsort(np.argsort(a)), np.argsort(np.argsort(b))
    return float(np.corrcoef(ra, rb)[0, 1])


def save(fig, name, data=None):
    import matplotlib.pyplot as plt
    out = QC / "figures"
    out.mkdir(parents=True, exist_ok=True)
    fig.savefig(out / f"{name}.pdf")
    fig.savefig(out / f"{name}.png", dpi=200)
    plt.close(fig)
    if data is not None:
        data.to_csv(out / f"{name}.csv", index=False)


def main():
    import cv2
    import pandas as pd
    import viz.style                              # paper style (fonts, sizes)  # noqa: F401
    import matplotlib.pyplot as plt
    from models.registry import load_registry
    reg = load_registry()
    I = index()
    I = I[I.split.isin(CFG["splits"])]
    models = CFG["models"]
    nth, tsz = CFG["qc"]["every_nth_frame"], CFG["qc"]["agreement_size"]
    QC.mkdir(parents=True, exist_ok=True)
    rows, agree = [], []
    for _, r in I.sort_values(["split", "seq"]).iterrows():
        frames = frames_of(r)
        ann = pd.read_csv(r["annotation"], header=None)
        ann = ann[(ann[6] == 1) & ann[7].isin(CLASSES)]
        for m in models:
            R = {x["frame"]: x for x in read_jsonl(VD_OUT_ROOT / "records" / "full" / f"{m}.jsonl")
                 if x["split"] == r.split and x["seq"] == r.seq}
            ok = [R[f.stem] for f in frames if f.stem in R and not R[f.stem].get("error") and depth_path(m, r.split, r.seq, f).exists()]
            med = np.array([x["median"] for x in ok if x.get("median")], float)
            flick = float(np.median(np.abs(np.diff(np.log(med))))) if len(med) > 2 else np.nan
            ys, ds = [], []
            for f in frames[::nth]:
                p = depth_path(m, r.split, r.seq, f)
                if not p.exists():
                    continue
                d = np.load(p)["depth"].astype(np.float32)
                sy, sx = d.shape[0] / r.height, d.shape[1] / r.width
                A = ann[ann[0] == int(f.stem)]
                for _, b in A.iterrows():
                    cx, by = int((b[2] + b[4] / 2) * sx), int(min(b[3] + b[5] - 1, r.height - 1) * sy)
                    patch = d[max(0, by - 1):by + 2, max(0, cx - 1):cx + 2]
                    if patch.size and np.isfinite(patch).all() and (patch > 0).all():
                        ys.append((b[3] + b[5]) / r.height)
                        ds.append(float(np.median(patch)))
            rows.append(dict(split=r.split, seq=r.seq, model=m, kind=reg[m]["kind"], frames=len(frames), done=len(ok),
                             failed=sum(1 for x in R.values() if x.get("error")),
                             ms=float(np.median([x["ms"] for x in ok])) if ok else np.nan,
                             median_depth=float(np.median(med)) if len(med) else np.nan,
                             flicker_pct=100 * (np.exp(flick) - 1) if np.isfinite(flick) else np.nan,
                             y_check_rho=spearman(np.array(ys), np.array(ds)), y_check_boxes=len(ys)))
        # agreement between models on the same frames
        for f in frames[::nth]:
            th = {}
            for m in models:
                p = depth_path(m, r.split, r.seq, f)
                if p.exists():
                    th[m] = cv2.resize(np.load(p)["depth"].astype(np.float32), (tsz, tsz), interpolation=cv2.INTER_AREA).ravel()
            for i, a in enumerate(models):
                for b in models[i + 1:]:
                    if a in th and b in th:
                        agree.append(dict(split=r.split, seq=r.seq, frame=f.stem, pair=f"{a} vs {b}", rho=spearman(th[a], th[b])))
        log(f"qc: {r.split}/{r.seq} done")
    P, A = pd.DataFrame(rows), pd.DataFrame(agree)
    P.to_csv(QC / "per_sequence.csv", index=False)
    A.to_csv(QC / "agreement.csv", index=False)

    # ---- summary
    lines = [f"# Step 5 - depth on VisDrone: quality checks ({now()})", "",
             "No depth ground truth exists for VisDrone: these numbers check completeness, speed, stability and plausibility. "
             "Accuracy comes from the AerialMetric benchmark.", "", "## Per model", "",
             "| model | kind | frames done | failed | ms / frame (median) | median depth | flicker (median over sequences) | y-check rho (median) | sequences with rho < -0.3 |",
             "|---|---|---|---|---|---|---|---|---|"]
    for m in models:
        X = P[P.model == m]
        lines.append(f"| {m} | {reg[m]['kind']} | {int(X.done.sum()):,} / {int(X.frames.sum()):,} | {int(X.failed.sum())} | "
                     f"{X.ms.median():.0f} | {X.median_depth.median():.1f} | {X.flicker_pct.median():.1f}% | "
                     f"{X.y_check_rho.median():.2f} | {int((X.y_check_rho < -0.3).sum())} / {len(X)} |")
    lines += ["", "## Agreement between models (Spearman rho on 96 px thumbnails, median over sampled frames)", "",
              "| pair | val | test-dev |", "|---|---|---|"]
    for pair, g in A.groupby("pair"):
        lines.append(f"| {pair} | " + " | ".join(f"{g[g.split == s].rho.median():.2f}" for s in CFG["splits"]) + " |")
    lines += ["", "Per sequence: `per_sequence.csv`; figures: `figures/`.", "",
              "How to read: flicker = typical change of the whole-image median depth from one frame to the next (part of it "
              "is real camera motion, the rest is model noise; smoothing in step 6/7 targets it). y-check: negative = objects "
              "lower in the image are nearer, as expected for an oblique camera; near 0 for top-down sequences."]
    atomic_write_text(QC / "qc_report.md", "\n".join(lines))
    print("\n".join(lines))

    # ---- figures
    from viz.style import FULL_W, model_colors
    col = model_colors(models)
    rng = np.random.default_rng(CFG["qc"]["seed"])
    picks = []
    for s in CFG["splits"]:
        seqs = sorted(I[I.split == s].seq)
        picks += [(s, q) for q in rng.choice(seqs, size=min(CFG["qc"]["example_sequences_per_split"], len(seqs)), replace=False)]
    fig, axes = plt.subplots(len(picks), 1 + len(models), figsize=(FULL_W, 1.0 * len(picks) + 0.3), squeeze=False)
    for i, (s, q) in enumerate(picks):
        r = I[(I.split == s) & (I.seq == q)].iloc[0]
        fr = frames_of(r)
        f = fr[len(fr) // 2]
        axes[i, 0].imshow(load_rgb(f))
        axes[i, 0].set_ylabel(f"{s}\n{q}", fontsize=5)
        for j, m in enumerate(models, 1):
            p = depth_path(m, s, q, f)
            if p.exists():
                d = np.load(p)["depth"].astype(np.float32)
                lo, hi = np.percentile(d[d > 0], [2, 98]) if (d > 0).any() else (0, 1)
                axes[i, j].imshow(d, cmap="viridis_r", vmin=lo, vmax=hi)
        for j, t in enumerate(["frame"] + [reg[m]["label"] for m in models]):
            axes[0, j].set_title(t, fontsize=6)
    for ax in axes.ravel():
        ax.set_xticks([])
        ax.set_yticks([])
    fig.tight_layout(pad=0.2)
    save(fig, "vd_fig1_examples", pd.DataFrame(picks, columns=["split", "seq"]))
    fig, axes = plt.subplots(1, 2, figsize=(FULL_W, 2.2))
    for ax, colname, title, ref in ((axes[0], "flicker_pct", "frame-to-frame change of the median depth (%)", None),
                                    (axes[1], "y_check_rho", "y-check: rho(box bottom position, depth)", 0)):
        for j, m in enumerate(models):
            X = P[P.model == m]
            for k, s in enumerate(CFG["splits"]):
                v = X[X.split == s][colname]
                ax.scatter(np.full(len(v), j) + (k - 0.5) * 0.25, v, s=10, color=col[m], marker="o" if k == 0 else "s",
                           label=s if j == 0 else None, alpha=0.8)
        ax.set_xticks(range(len(models)))
        ax.set_xticklabels([reg[m]["label"] for m in models], fontsize=6)
        ax.set_ylabel(title, fontsize=6)
        if ref is not None:
            ax.axhline(ref, color="k", lw=0.6, ls="--")
    axes[0].legend(fontsize=5, frameon=False, title="o val   \u25a1 test-dev", title_fontsize=5)
    fig.tight_layout()
    save(fig, "vd_fig2_flicker_and_ycheck", P[["split", "seq", "model", "flicker_pct", "y_check_rho"]])
    log(f"qc report -> {QC / 'qc_report.md'}")


if __name__ == "__main__":
    main()
