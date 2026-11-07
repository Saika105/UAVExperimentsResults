"""Step 6: depth-only analysis on VisDrone ground-truth boxes and tracks (no YOLO, no tracker; STEP6_DECISIONS.md).

Usage:  python vd.py step6 --split val       (then --split train for the large-scale confirmation; never test-dev)
Stage 1 (resumable per sequence and model): depth of every ground-truth box in 4 regions
        -> VD_OUT_ROOT/step6/<split>/boxdepth/<model>/<seq>.csv.gz
Stage 2: analyses A-E -> VD_OUT_ROOT/step6/<split>/tables/*.csv, report.md, figures/
  A stability   : jump = |log d_t - log d_t-1| along each track (raw, frame-normalised, smoothed)
  B separation  : neighbouring objects in the same frame: |log d1 - log d2|; separable if > factor x the match error
                  (track's smoothed depth vs the new box depth = what the tracker compares) or x the raw jump
  C region      : bottom-centre / centre / bottom strip / whole box (incl. share of boxes without depth)
  D raw vs EMA  : smoothing 0.6 old + 0.4 new, and the extra error it adds when depth really changes (lag)
  E breakdowns  : per class, per sequence, per distance band (MoGe-2-Aerial metres)
"""
import argparse
import json

import numpy as np

import config
from common import atomic_write_text, load_yaml, log, now
from visdrone.frames import VD_OUT_ROOT, depth_path, frames_of, index

C6 = load_yaml(config.CONFIGS / "step6.yaml")
CAT2CLS = {c: k for k, v in C6["classes"].items() for c in v}


def region_values(d, x, y, w, h):
    """Median depth of 4 regions of one box (in depth-map pixels); 0 = no depth, ignored. NaN if nothing valid."""
    H, W = d.shape
    x0, y0, x1, y1 = int(max(0, np.floor(x))), int(max(0, np.floor(y))), int(min(W, np.ceil(x + w))), int(min(H, np.ceil(y + h)))
    out = {}
    if x1 <= x0 or y1 <= y0:
        return {r: np.nan for r in C6["regions"]}
    bw, bh = x1 - x0, y1 - y0
    cx, cy = (x0 + x1) // 2, (y0 + y1) // 2
    hw, hh = max(1, int(round(0.1 * bw))), max(1, int(round(0.15 * bh)))
    boxes = {"bottom_centre": (cx - hw, y1 - max(1, int(round(0.1 * bh))), cx + hw + 1, y1),
             "centre": (cx - max(1, int(0.15 * bw)), cy - max(1, int(0.15 * bh)), cx + max(1, int(0.15 * bw)) + 1, cy + max(1, int(0.15 * bh)) + 1),
             "bottom_strip": (x0, y1 - max(1, int(round(0.2 * bh))), x1, y1),
             "whole_box": (x0, y0, x1, y1)}
    for r in C6["regions"]:
        a, b, c, e = boxes[r]
        p = d[max(0, b):min(H, e), max(0, a):min(W, c)]
        v = p[p > 0]
        out[r] = float(np.median(v)) if v.size else np.nan
    return out


def stage1(split):
    """Depth of every ground-truth box, per model and sequence (resumable)."""
    import pandas as pd
    I = index()
    I = I[I.split == split].sort_values("seq")
    if not len(I):
        raise SystemExit(f"no sequences for split {split} in visdrone_index.csv")
    for m in C6["models"]:
        for _, r in I.iterrows():
            out = VD_OUT_ROOT / "step6" / split / "boxdepth" / m / f"{r.seq}.csv.gz"
            if out.exists():
                continue
            A = pd.read_csv(r.annotation, header=None)
            A = A[(A[6] == 1) & A[7].isin(CAT2CLS)]
            rows = []
            for f in frames_of(r):
                p = depth_path(m, split, r.seq, f)
                B = A[A[0] == int(f.stem)]
                if B.empty or not p.exists():
                    continue
                d = np.load(p)["depth"].astype(np.float32)
                sx, sy = d.shape[1] / r.width, d.shape[0] / r.height
                for b in B.itertuples(index=False):
                    v = region_values(d, b[2] * sx, b[3] * sy, b[4] * sx, b[5] * sy)
                    rows.append(dict(frame=int(b[0]), id=int(b[1]), cls=CAT2CLS[int(b[7])], occ=int(b[9]),
                                     x=b[2], y=b[3], w=b[4], h=b[5], frame_median=float(np.median(d[d > 0])) if (d > 0).any() else np.nan, **v))
            out.parent.mkdir(parents=True, exist_ok=True)
            tmp = out.with_suffix(".tmp.gz")
            pd.DataFrame(rows).to_csv(tmp, index=False, compression="gzip")
            tmp.replace(out)
            log(f"step6 boxes: {split}/{m}/{r.seq} ({len(rows):,} boxes)")


def ema(v, old):
    s = np.empty_like(v)
    s[0] = v[0]
    for i in range(1, len(v)):
        s[i] = old * s[i - 1] + (1 - old) * v[i]
    return s


def stage2(split):
    import pandas as pd
    base = VD_OUT_ROOT / "step6" / split
    tab = base / "tables"
    tab.mkdir(parents=True, exist_ok=True)
    regions, old = C6["regions"], C6["ema_old"]
    bins = C6["distance_bins_m"]
    ref = {}
    for f in (base / "boxdepth" / C6["reference_model"]).glob("*.csv.gz"):
        R = pd.read_csv(f)
        ref[f.name.replace(".csv.gz", "")] = R.set_index(["frame", "id"])["bottom_strip"]
    stab, sep, lag = [], [], []
    for m in C6["models"]:
        for f in sorted((base / "boxdepth" / m).glob("*.csv.gz")):
            seq = f.name.replace(".csv.gz", "")
            X = pd.read_csv(f)
            X = X[X.occ <= C6["max_occlusion"]].sort_values(["id", "frame"])
            dist = ref.get(seq)
            X["ref_m"] = dist.reindex(list(zip(X.frame, X.id))).to_numpy() if dist is not None else np.nan
            X["band"] = pd.cut(X.ref_m, bins, labels=[f"{a}-{b} m" for a, b in zip(bins[:-1], bins[1:])])
            for reg in regions:
                X[f"{reg}_n"] = X[reg] / X.frame_median                       # frame-normalised (removes whole-scene flicker)
                X[f"{reg}_s"] = np.nan
                for _, g in X.groupby("id"):
                    ok = g[reg].notna() & (g[reg] > 0)
                    if ok.sum() >= 2:
                        X.loc[g.index[ok], f"{reg}_s"] = ema(g.loc[ok, reg].to_numpy(), old)
                # A: jumps between consecutive frames of the same track
                for var, col in (("raw", reg), ("frame-normalised", f"{reg}_n"), ("smoothed", f"{reg}_s")):
                    Y = X[["id", "frame", "cls", "band", col]].dropna()
                    Y = Y[Y[col] > 0]
                    Y["lg"] = np.log(Y[col])
                    Y["dj"] = Y.groupby("id").lg.diff().abs()
                    Y["df"] = Y.groupby("id").frame.diff()
                    J = Y[Y.df == 1].dropna(subset=["dj"])
                    for (cls, band), g in J.groupby(["cls", "band"], observed=True):
                        stab.append(dict(model=m, seq=seq, region=reg, variant=var, cls=cls, band=str(band), n=len(g),
                                         jump_median=float(g.dj.median())))
                    for cls, g in J.groupby("cls"):                                    # per class, all distances
                        stab.append(dict(model=m, seq=seq, region=reg, variant=var, cls=cls, band="all", n=len(g),
                                         jump_median=float(g.dj.median())))
                    stab.append(dict(model=m, seq=seq, region=reg, variant=var, cls="all", band="all", n=len(J),
                                     jump_median=float(J.dj.median()) if len(J) else np.nan))
                # tracker-style error: the track's smoothed depth up to the previous frame vs the new raw box depth
                Y = X[["id", "frame", "cls", "band", reg, f"{reg}_s"]].dropna(subset=[reg])
                Y = Y[Y[reg] > 0].copy()
                Y["sprev"] = Y.groupby("id")[f"{reg}_s"].shift()
                Y["df"] = Y.groupby("id").frame.diff()
                J = Y[(Y.df == 1) & Y.sprev.notna() & (Y.sprev > 0)].copy()
                J["dj"] = np.abs(np.log(J[reg]) - np.log(J.sprev))
                for (cls, band), g in J.groupby(["cls", "band"], observed=True):
                    stab.append(dict(model=m, seq=seq, region=reg, variant="match error", cls=cls, band=str(band), n=len(g),
                                     jump_median=float(g.dj.median())))
                for cls, g in J.groupby("cls"):                                        # per class, all distances
                    stab.append(dict(model=m, seq=seq, region=reg, variant="match error", cls=cls, band="all", n=len(g),
                                     jump_median=float(g.dj.median())))
                stab.append(dict(model=m, seq=seq, region=reg, variant="match error", cls="all", band="all", n=len(J),
                                 jump_median=float(J.dj.median()) if len(J) else np.nan))
                ok = X[reg].notna() & X[f"{reg}_s"].notna()
                lag.append(dict(model=m, seq=seq, region=reg, missing_pct=100 * float(X[reg].isna().mean()),
                                ema_minus_raw=float(np.median(np.abs(np.log(X.loc[ok, f"{reg}_s"] / X.loc[ok, reg])))) if ok.any() else np.nan))
            # B: neighbouring pairs in the same frame
            noise = {(r["region"], r["variant"]): r["jump_median"] for r in stab
                     if r["model"] == m and r["seq"] == seq and r["cls"] == "all"}
            for fr, g in X.groupby("frame"):
                if len(g) < 2:
                    continue
                cx, cy = (g.x + g.w / 2).to_numpy(), (g.y + g.h / 2).to_numpy()
                size = np.sqrt(g.w * g.h).to_numpy()
                ii, jj = np.triu_indices(len(g), 1)
                close = np.hypot(cx[ii] - cx[jj], cy[ii] - cy[jj]) < C6["pair_distance"] * (size[ii] + size[jj]) / 2
                ii, jj = ii[close], jj[close]
                if not len(ii):
                    continue
                for reg in regions:
                    for var, col, nkey in (("raw", reg, "raw"), ("tracker", reg, "match error")):
                        v = g[col].to_numpy()
                        good = np.isfinite(v[ii]) & np.isfinite(v[jj]) & (v[ii] > 0) & (v[jj] > 0)
                        if not good.any():
                            continue
                        diff = np.abs(np.log(v[ii][good]) - np.log(v[jj][good]))
                        nz = noise.get((reg, nkey), np.nan)
                        sep.append(dict(model=m, seq=seq, region=reg, variant=var, pairs=int(good.sum()),
                                        diff_sum=float(diff.sum()), separable=int((diff > C6["separable_factor"] * nz).sum()) if np.isfinite(nz) else 0,
                                        same_class=int((g.cls.to_numpy()[ii][good] == g.cls.to_numpy()[jj][good]).sum())))
            log(f"step6 analysis: {split}/{m}/{seq}")
    S, L = pd.DataFrame(stab), pd.DataFrame(lag)
    P = pd.DataFrame(sep, columns=["model", "seq", "region", "variant", "pairs", "diff_sum", "separable", "same_class"])
    S.to_csv(tab / "A_stability_detail.csv", index=False)
    L.to_csv(tab / "C_missing_and_lag.csv", index=False)
    Pg = P.groupby(["model", "seq", "region", "variant"], as_index=False)[["pairs", "diff_sum", "separable"]].sum()
    Pg.to_csv(tab / "B_separation_per_sequence.csv", index=False)
    return S, Pg, L


def summarise(split, S, Pg, L):
    import pandas as pd
    base = VD_OUT_ROOT / "step6" / split
    tab = base / "tables"
    A_all = S[(S.cls == "all") & (S.band == "all")].groupby(["model", "region", "variant"]).jump_median.median().unstack("variant")
    B = Pg.groupby(["model", "region", "variant"])[["pairs", "diff_sum", "separable"]].sum()
    B["separable_pct"] = 100 * B.separable / B.pairs.clip(lower=1)
    B["median_like_diff"] = B.diff_sum / B.pairs.clip(lower=1)
    Bv = B.separable_pct.unstack("variant")
    Lm = L.groupby(["model", "region"])[["missing_pct", "ema_minus_raw"]].median()
    T = pd.concat([100 * (np.exp(A_all) - 1), Bv.add_prefix("separable % "), Lm], axis=1).reset_index()
    T = T.rename(columns={"raw": "jump % raw", "frame-normalised": "jump % frame-normalised", "smoothed": "jump % smoothed",
                          "match error": "match error %", "missing_pct": "no depth %", "ema_minus_raw": "EMA vs raw (log)"})
    T = T.sort_values("separable % tracker", ascending=False)
    T.to_csv(tab / "summary.csv", index=False)
    by_cls = S[(S.band == "all") & (S.cls != "all")].groupby(["model", "region", "variant", "cls"]).jump_median.median().unstack("cls")
    by_band = S[(S.cls != "all") & (S.band != "all")].groupby(["model", "region", "variant", "band"]).jump_median.median().unstack("band")
    by_cls.reset_index().to_csv(tab / "E_jump_by_class.csv", index=False)
    by_band.reset_index().to_csv(tab / "E_jump_by_distance.csv", index=False)
    per_seq = Pg[Pg.variant == "tracker"].assign(sep=lambda d: 100 * d.separable / d.pairs.clip(lower=1)).pivot_table(
        index=["seq"], columns=["model", "region"], values="sep")
    per_seq.to_csv(tab / "E_separable_per_sequence.csv")
    best = T.iloc[0] if len(T) else None

    def md(df, ff=2):
        cols = list(df.columns)
        lines = ["| " + " | ".join(map(str, cols)) + " |", "|" + "---|" * len(cols)]
        for row in df.itertuples(index=False):
            lines.append("| " + " | ".join(f"{v:.{ff}f}" if isinstance(v, float) else str(v) for v in row) + " |")
        return "\n".join(lines)
    rep = [f"# Step 6 - depth-only analysis on VisDrone {split} ({now()})", "",
           "Ground-truth boxes and tracks; heavily occluded boxes excluded. jump % = typical depth change of the same object "
           "between consecutive frames (raw / after removing whole-scene changes / smoothed). match error % = how far a new box's "
           "depth is from its track's smoothed depth (what the tracker compares). separable % tracker = share of neighbouring "
           f"object pairs whose depth difference is larger than {C6['separable_factor']} x the match error (higher = depth can "
           "tell them apart in the tracker); separable % raw uses the raw jump instead. no depth % = region without valid depth.",
           "", "## Model x region (sorted by separable % tracker)", "",
           md(T), ""]
    if best is not None:
        rep += [f"**Best combination on {split}: {best['model']} + {best['region']}** "
                f"(separable {best['separable % tracker']:.1f}% in tracker style, match error {best['match error %']:.2f}%).", ""]
    rep += ["## Match error % by distance band (median, MoGe-2-Aerial metres)", "",
            md((100 * (np.exp(by_band) - 1)).reset_index().query("variant == 'match error'")), "",
            "## Match error % by class", "", md((100 * (np.exp(by_cls) - 1)).reset_index().query("variant == 'match error'")), "",
            "Every table: `tables/`; every figure with its numbers: `figures/`; list of all outputs: `OUTPUTS.md`."]
    atomic_write_text(base / "report.md", "\n".join(rep))
    print("\n".join(rep))
    return T


def _save(fig, out, name, data):
    """Every figure: PDF + PNG + the exact numbers it shows as CSV (Training Guide §15, §18)."""
    import matplotlib.pyplot as plt
    fig.savefig(out / f"{name}.pdf")
    fig.savefig(out / f"{name}.png", dpi=200)
    plt.close(fig)
    data.to_csv(out / f"{name}.csv", index=False)
    return name


def figures(split, T, Pg, S):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import pandas as pd
    import viz.style  # noqa: F401  (paper style)
    from viz.style import FULL_W, model_colors
    base = VD_OUT_ROOT / "step6" / split
    out = base / "figures"
    out.mkdir(parents=True, exist_ok=True)
    models, regions = C6["models"], C6["regions"]
    col = model_colors(models)
    made = []

    def grouped(ax, values, ylabel):
        w = 0.8 / len(models)
        for i, m in enumerate(models):
            ax.bar(np.arange(len(regions)) + i * w - 0.4 + w / 2, [values(m, r) for r in regions], w, color=col[m], label=m)
        ax.set_xticks(range(len(regions)))
        ax.set_xticklabels([r.replace("_", " ") for r in regions], fontsize=6)
        ax.set_ylabel(ylabel, fontsize=6)

    # fig1: the two key numbers per model x region
    fig, axes = plt.subplots(1, 2, figsize=(FULL_W, 2.4))
    grouped(axes[0], lambda m, r: T[(T.model == m) & (T.region == r)]["separable % tracker"].mean(), "neighbouring pairs separable by depth (%)")
    grouped(axes[1], lambda m, r: T[(T.model == m) & (T.region == r)]["match error %"].mean(), "track vs new box depth difference (%)")
    axes[0].legend(fontsize=5, frameon=False)
    fig.tight_layout()
    made.append(_save(fig, out, "s6_fig1_separable_and_match_error", T))

    # fig2: raw vs frame-normalised vs smoothed vs match error (one panel per model)
    var_cols = ["jump % raw", "jump % frame-normalised", "jump % smoothed", "match error %"]
    fig, axes = plt.subplots(1, len(models), figsize=(FULL_W, 2.2), sharey=True, squeeze=False)
    for j, m in enumerate(models):
        X = T[T.model == m].set_index("region").reindex(regions)
        w = 0.8 / len(var_cols)
        for k, c in enumerate(var_cols):
            axes[0, j].bar(np.arange(len(regions)) + k * w - 0.4 + w / 2, X[c], w, label=c.replace(" %", ""), color=f"C{k}")
        axes[0, j].set_xticks(range(len(regions)))
        axes[0, j].set_xticklabels([r.replace("_", " ") for r in regions], fontsize=5, rotation=20)
        axes[0, j].set_title(m, fontsize=6)
    axes[0, 0].set_ylabel("depth change between frames (%)", fontsize=6)
    axes[0, 0].legend(fontsize=4.5, frameon=False)
    fig.tight_layout()
    made.append(_save(fig, out, "s6_fig2_raw_vs_smoothed", T[["model", "region"] + var_cols]))

    # fig3: match error by distance band (one panel per region)
    D = S[(S.cls != "all") & (S.band != "all") & (S.variant == "match error")]
    D = D.groupby(["model", "region", "band"], as_index=False).jump_median.median()
    D["match error %"] = 100 * (np.exp(D.jump_median) - 1)
    bands = [f"{a}-{b} m" for a, b in zip(C6["distance_bins_m"][:-1], C6["distance_bins_m"][1:])]
    fig, axes = plt.subplots(1, len(regions), figsize=(FULL_W, 2.0), sharey=True, squeeze=False)
    for j, r in enumerate(regions):
        for m in models:
            X = D[(D.model == m) & (D.region == r)].set_index("band").reindex(bands)
            axes[0, j].plot(range(len(bands)), X["match error %"], marker="o", ms=2.5, color=col[m], label=m)
        axes[0, j].set_xticks(range(len(bands)))
        axes[0, j].set_xticklabels(bands, fontsize=4.5, rotation=30)
        axes[0, j].set_title(r.replace("_", " "), fontsize=6)
    axes[0, 0].set_ylabel("match error (%)", fontsize=6)
    axes[0, 0].legend(fontsize=4.5, frameon=False)
    fig.tight_layout()
    made.append(_save(fig, out, "s6_fig3_match_error_by_distance", D.drop(columns="jump_median")))

    # fig4: match error by class (one panel per region)
    K = S[(S.band == "all") & (S.cls != "all") & (S.variant == "match error")]
    K = K.groupby(["model", "region", "cls"], as_index=False).jump_median.median()
    K["match error %"] = 100 * (np.exp(K.jump_median) - 1)
    classes = list(C6["classes"])
    fig, axes = plt.subplots(1, len(regions), figsize=(FULL_W, 2.0), sharey=True, squeeze=False)
    for j, r in enumerate(regions):
        w = 0.8 / len(models)
        for i, m in enumerate(models):
            X = K[(K.model == m) & (K.region == r)].set_index("cls").reindex(classes)
            axes[0, j].bar(np.arange(len(classes)) + i * w - 0.4 + w / 2, X["match error %"], w, color=col[m], label=m)
        axes[0, j].set_xticks(range(len(classes)))
        axes[0, j].set_xticklabels(classes, fontsize=5)
        axes[0, j].set_title(r.replace("_", " "), fontsize=6)
    axes[0, 0].set_ylabel("match error (%)", fontsize=6)
    axes[0, 0].legend(fontsize=4.5, frameon=False)
    fig.tight_layout()
    made.append(_save(fig, out, "s6_fig4_match_error_by_class", K.drop(columns="jump_median")))

    # fig5: separable % per video (heat map: video x model/region)
    Q = Pg[Pg.variant == "tracker"].assign(separable_pct=lambda d: 100 * d.separable / d.pairs.clip(lower=1))
    H = Q.pivot_table(index="seq", columns=["model", "region"], values="separable_pct")
    if len(H):
        fig, ax = plt.subplots(figsize=(FULL_W, 0.18 * len(H) + 1.4))
        im = ax.imshow(H.to_numpy(), aspect="auto", cmap="viridis", vmin=0, vmax=100)
        ax.set_yticks(range(len(H)))
        ax.set_yticklabels(H.index, fontsize=4.5)
        ax.set_xticks(range(H.shape[1]))
        ax.set_xticklabels([f"{m}\n{r.replace('_', ' ')}" for m, r in H.columns], fontsize=4, rotation=90)
        fig.colorbar(im, ax=ax, fraction=0.02, pad=0.01, label="separable % (tracker)")
        fig.tight_layout()
        made.append(_save(fig, out, "s6_fig5_separable_per_video", Q[["seq", "model", "region", "pairs", "separable", "separable_pct"]]))

    # fig6: example tracks, raw vs smoothed (seeded choice; 3 longest vehicle tracks of one video)
    rng = np.random.default_rng(C6["seed"])
    files = sorted((base / "boxdepth" / C6["reference_model"]).glob("*.csv.gz"))
    if files:
        f = files[int(rng.integers(len(files)))]
        seq = f.name.replace(".csv.gz", "")
        rows = []
        fig, axes = plt.subplots(1, len(models), figsize=(FULL_W, 2.0), squeeze=False)
        for j, m in enumerate(models):
            X = pd.read_csv(base / "boxdepth" / m / f.name)
            X = X[(X.occ <= C6["max_occlusion"]) & (X.cls == "vehicle")]
            for k, i in enumerate(X.groupby("id").size().sort_values(ascending=False).index[:3]):
                g = X[X.id == i].sort_values("frame")
                v = g.bottom_strip.to_numpy()
                ok = np.isfinite(v) & (v > 0)
                if ok.sum() < 2:
                    continue
                sm = ema(v[ok], C6["ema_old"])
                axes[0, j].plot(g.frame[ok], v[ok], lw=0.5, alpha=0.5, color=f"C{k}")
                axes[0, j].plot(g.frame[ok], sm, lw=1.0, color=f"C{k}")
                rows += [dict(model=m, seq=seq, track_id=int(i), frame=int(fr), raw=float(a), smoothed=float(b))
                         for fr, a, b in zip(g.frame[ok], v[ok], sm)]
            axes[0, j].set_title(m, fontsize=6)
            axes[0, j].set_xlabel("frame", fontsize=6)
        axes[0, 0].set_ylabel("depth (bottom strip)", fontsize=6)
        fig.suptitle(f"{split}/{seq}: 3 longest vehicle tracks, thin = raw, thick = smoothed", fontsize=6)
        fig.tight_layout()
        made.append(_save(fig, out, "s6_fig6_example_tracks", pd.DataFrame(rows)))

    # index of every table and figure of this run
    tables = sorted(p.name for p in (base / "tables").glob("*.csv"))
    idx = [f"# Step 6 outputs - {split} ({now()})", "", "## Tables (`tables/`)", ""] + [f"- `{t}`" for t in tables] + \
          ["", "## Figures (`figures/`, each as .pdf + .png + .csv of the plotted numbers)", ""] + [f"- `{n}`" for n in made]
    atomic_write_text(base / "OUTPUTS.md", "\n".join(idx))
    log(f"step6 figures -> {out} ({len(made)} figures)")


def main(split):
    if split == "test-dev":
        raise SystemExit("step 6 makes choices: it is never run on test-dev")
    stage1(split)
    S, Pg, L = stage2(split)
    T = summarise(split, S, Pg, L)
    figures(split, T, Pg, S)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--split", required=True, choices=["val", "train"])
    main(ap.parse_args().split)
