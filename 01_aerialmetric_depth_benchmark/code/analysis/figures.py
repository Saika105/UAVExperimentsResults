"""Analysis of the full benchmark: figures and tables from the SAVED results only (no model is run again;
Training Guide §24). One function per figure (§15); every figure writes PDF + PNG + a CSV of its numbers.

Usage:  python run.py analysis            all figures and tables
Inputs: RESULTS_ROOT/full/<model>/result.json (per-image scores) and .../preds/*.npz (256 px predictions)
Output: RESULTS_ROOT/figures/*.pdf|png, figures/data/*.csv, RESULTS_ROOT/tables/*.tex|csv, analysis/summary.md
Primary score (ranking) = AbsRel after per-image scale + shift alignment in each model's own output space (aligned_absrel),
the one protocol that is fair to every kind of model (decision log v16). Metric models also get the scale-only score and
the raw-metre score. Main results use images with >= min_valid_pct valid ground truth.
"""
import json
import time

import numpy as np

import config
from common import atomic_write_json, atomic_write_text, load_yaml, log, now

FULL_DIR = config.RESULTS_ROOT / "full"
AN_DIR = config.RESULTS_ROOT / "analysis"
TAB_DIR = config.RESULTS_ROOT / "tables"
SUBSETS = ("oblique", "decoupled")
SPILL = {"vda_metric", "vda_relative", "da3_nested"}          # exceed 8 GB GPU memory: speed not comparable (setting 11)
DIST_BINS = [0, 50, 100, 150, 200, 300, 1000]                  # metres


# ---------------------------------------------------------------- loading
def load_all():
    """-> (records DataFrame, model info dict, ordered model names). Only finished models."""
    import pandas as pd
    from models.registry import load_registry
    fcfg = load_yaml(config.CONFIGS / "full.yaml")
    reg = load_registry()
    rows, info = [], {}
    for name, e in reg.items():
        f = FULL_DIR / name / "result.json"
        if e.get("test_only") or not f.exists():
            continue
        r = json.loads(f.read_text())
        info[name] = dict(label=e["label"], kind=e["kind"], family=e.get("family", ""), video=bool(e.get("video")),
                          camera=bool(e.get("needs_camera")), aerial=bool(e.get("aerial")),
                          subset=name in fcfg["subset_models"], status=r["status"])
        for rec in r["records"]:
            rows.append(dict(rec, model=name))
    if not rows:
        raise SystemExit("no finished model in results/full - run the full benchmark first")
    D = pd.DataFrame(rows)
    D = D[D.error.fillna("") == ""].copy()
    D["primary"] = D["aligned_absrel"]                                    # scale + shift: fair to every kind (v16)
    kinds = {n: v["kind"] for n, v in info.items()}
    if "med_absrel" in D:                                                 # scale-only: only meaningful for metric models
        D.loc[D.model.map(kinds) != "metric", ["med_absrel", "med_delta1", "med_rmse"]] = np.nan
    names = [n for n in reg if n in info]
    return D, info, names


def label(info, n):
    lab = info[n]["label"]
    if info[n]["subset"]:
        lab += " (subset)"
    return lab


def boot_ci(df, col, B=1000, seed=0):
    """Mean of `col` with a 95% bootstrap interval; images are resampled WITHIN each scene, so every resample keeps the
    scene mix (Decoupled has only 4 scenes, too few to resample scenes themselves)."""
    rng = np.random.default_rng(seed)
    groups = [g[col].dropna().to_numpy() for _, g in df.groupby("scene")]
    groups = [g for g in groups if len(g)]
    if not groups:
        return np.nan, np.nan, np.nan
    allv = np.concatenate(groups)
    means = np.empty(B)
    for b in range(B):
        means[b] = np.concatenate([g[rng.integers(0, len(g), len(g))] for g in groups]).mean()
    return float(allv.mean()), float(np.percentile(means, 2.5)), float(np.percentile(means, 97.5))


def main_table(D, info, names, min_valid):
    import pandas as pd
    out = []
    for n in names:
        for s in SUBSETS:
            X = D[(D.model == n) & (D.subset == s) & (D.valid_pct >= min_valid)]
            if not len(X):
                continue
            m, lo, hi = boot_ci(X, "primary")
            row = dict(model=n, label=label(info, n), subset=s, images=len(X), primary=m, primary_lo=lo, primary_hi=hi)
            for c in ("aligned_delta1", "med_absrel", "med_delta1", "raw_absrel", "raw_delta1", "raw_rmse"):
                row[c] = float(X[c].mean()) if c in X and X[c].notna().any() else np.nan
            row["scale_gt_over_pred"] = float(X["scale_gt_over_pred"].median()) if "scale_gt_over_pred" in X and X["scale_gt_over_pred"].notna().any() else np.nan
            row["ms"] = float(X["ms"].median()) if X["ms"].notna().any() else np.nan
            out.append(row)
    return pd.DataFrame(out)


# ---------------------------------------------------------------- figure 1: ranking with 95% intervals
def fig_ranking(T, colors):
    import matplotlib.pyplot as plt
    from viz.style import FULL_W, save_fig
    fig, axes = plt.subplots(1, 2, figsize=(FULL_W, 0.16 * T.model.nunique() + 0.8), sharex=True)
    for ax, s, tag in zip(axes, SUBSETS, "ab"):
        X = T[T.subset == s].sort_values("primary", ascending=False)
        y = np.arange(len(X))
        ax.barh(y, X.primary, color=[colors[m] for m in X.model], height=0.7)
        ax.errorbar(X.primary, y, xerr=[X.primary - X.primary_lo, X.primary_hi - X.primary], fmt="none", ecolor="k", lw=0.6)
        ax.set_yticks(y)
        ax.set_yticklabels(X.label, fontsize=6)
        ax.set_xlabel("AbsRel, scale + shift alignment (lower is better)")
        ax.text(0.98, 0.02, f"({tag}) {s.capitalize()}", transform=ax.transAxes, ha="right", va="bottom")
    fig.tight_layout()
    return save_fig(fig, "fig1_ranking", T[["model", "label", "subset", "images", "primary", "primary_lo", "primary_hi"]])


# ---------------------------------------------------------------- figure 2: metric scale on drone images
def fig_scale(D, info, names, colors, min_valid):
    import matplotlib.pyplot as plt
    import pandas as pd
    from viz.style import FULL_W, save_fig
    metric = [n for n in names if info[n]["kind"] == "metric"]
    fig, axes = plt.subplots(1, 2, figsize=(FULL_W, 2.6), sharey=True)
    rows = []
    for ax, s, tag in zip(axes, SUBSETS, "ab"):
        data, labs, cols = [], [], []
        order = sorted(metric, key=lambda n: D[(D.model == n) & (D.subset == s)].scale_gt_over_pred.median())
        for n in order:
            v = D[(D.model == n) & (D.subset == s) & (D.valid_pct >= min_valid)].scale_gt_over_pred.dropna()
            if len(v):
                data.append(v.to_numpy())
                labs.append(label(info, n))
                cols.append(colors[n])
                rows.append(dict(model=n, subset=s, median=float(v.median()), q25=float(v.quantile(.25)), q75=float(v.quantile(.75)), images=len(v)))
        if data:
            bp = ax.boxplot(data, vert=True, patch_artist=True, showfliers=False, widths=0.6)
            for patch, c in zip(bp["boxes"], cols):
                patch.set_facecolor(c)
                patch.set_alpha(0.75)
            ax.set_xticks(range(1, len(labs) + 1))
            ax.set_xticklabels(labs, rotation=60, ha="right", fontsize=6)
        ax.axhline(1.0, color="k", lw=0.7, ls="--")
        ax.set_yscale("log")
        ax.set_ylabel("ground truth / prediction (1 = correct metres)")
        ax.text(0.02, 0.97, f"({tag}) {s.capitalize()}", transform=ax.transAxes, va="top")
    fig.tight_layout()
    return save_fig(fig, "fig2_metric_scale", pd.DataFrame(rows))


# ---------------------------------------------------------------- figure 3: accuracy vs speed (top models only)
def fig_speed(T, info, colors, top=8):
    """Only the `top` most accurate models (Decoupled), names in a legend so nothing overlaps; all models are in the tables."""
    import matplotlib.pyplot as plt
    from matplotlib.lines import Line2D
    from viz.style import COL_W, save_fig
    A = T[T.subset == "decoupled"].dropna(subset=["ms", "primary"]).sort_values("primary").copy()
    A["shown"] = False
    A.loc[A.index[:top], "shown"] = True
    X = A[A.shown]
    fig, ax = plt.subplots(figsize=(COL_W, 3.3))
    handles = []
    for rank, (_, r) in enumerate(X.iterrows(), 1):
        mk = "^" if info[r.model]["video"] else ("o" if info[r.model]["kind"] == "metric" else "s")
        hollow = r.model in SPILL
        ax.scatter(r.ms, r.primary, marker=mk, s=26, facecolors="none" if hollow else colors[r.model],
                   edgecolors=colors[r.model], linewidths=0.9, zorder=3)
        ax.annotate(str(rank), (r.ms, r.primary), fontsize=5.5, xytext=(3, 2), textcoords="offset points")
        handles.append(Line2D([], [], marker=mk, ls="", ms=4, color=colors[r.model],
                              markerfacecolor="none" if hollow else colors[r.model],
                              label=f"{rank}. {info[r.model]['label']}" + (" *" if hollow else "")))
    ax.set_xscale("log")
    ax.set_xlabel("time per image on RTX 5060 (ms, log scale)")
    ax.set_ylabel("AbsRel, scale + shift (Decoupled)")
    leg = ax.legend(handles=handles, fontsize=5.2, frameon=False, ncol=2, loc="upper center", bbox_to_anchor=(0.5, -0.22),
                    title="\u25cb metric   \u25a1 relative   \u25b3 video   (* exceeds 8 GB: time not comparable)",
                    title_fontsize=5)
    leg._legend_box.align = "center"
    return save_fig(fig, "fig3_accuracy_vs_speed", A[["model", "label", "ms", "primary", "shown"]])


# ---------------------------------------------------------------- figure 4: error vs distance (from saved predictions)
def _gt_cache(items, max_d):
    """Ground truth and valid mask at the size of the saved predictions (256 px), cached and resumable."""
    import cv2
    from eval.smoke import load_item
    cdir = AN_DIR / "gt_cache"
    cdir.mkdir(parents=True, exist_ok=True)
    todo = [it for it in items if not (cdir / (it["item"].replace("/", "__") + ".npz")).exists()]
    if todo:
        log(f"ground-truth cache: {len(todo)} images to prepare (once)")
    t0 = time.time()
    for k, it in enumerate(todo, 1):
        _, _, gt, valid = load_item(it, max_d, None)
        s = 256 / max(gt.shape)
        g = cv2.resize(gt, None, fx=s, fy=s, interpolation=cv2.INTER_NEAREST)
        v = cv2.resize(valid.astype(np.uint8), None, fx=s, fy=s, interpolation=cv2.INTER_NEAREST).astype(bool)
        np.savez_compressed(cdir / (it["item"].replace("/", "__") + ".npz"), gt=g.astype(np.float32), valid=v)
        if k % 500 == 0:
            log(f"  {k}/{len(todo)} ({time.time() - t0:.0f} s)")
    return cdir


def _align(p, g, kind):
    """Prediction -> metres on the scored pixels: scale + shift in the model's own output space for EVERY model, exactly
    the protocol of the ranking (decision log v16, v20), so distance bands and error maps compare models fairly."""
    from eval.metrics import SPACE, from_space, to_space
    sp = SPACE[kind]
    tg = to_space(sp, g)
    if len(p) < 50:
        return None
    A = np.stack([p, np.ones_like(p)], 1)
    (a, b), *_ = np.linalg.lstsq(A, tg, rcond=None)
    return from_space(sp, a * p + b)


def distance_stats(D, info, names, min_valid):
    """Per model x subset x distance bin: mean AbsRel (aligned) and, for metric models, raw. Cached per model."""
    dcfg = load_yaml(config.CONFIGS / "data.yaml")
    items = {}
    for n in names:
        f = FULL_DIR / "items" / f"{n}.json"
        if f.exists():
            for it in json.loads(f.read_text())["items"]:
                items[it["item"]] = it
    cdir = _gt_cache(list(items.values()), float(dcfg["max_depth_m"]))
    out_dir = AN_DIR / "distance"
    out_dir.mkdir(parents=True, exist_ok=True)
    nb = len(DIST_BINS) - 1
    for n in names:
        fout = out_dir / f"{n}.json"
        if fout.exists():
            continue
        acc = {s: dict(al=np.zeros(nb), raw=np.zeros(nb), cnt=np.zeros(nb)) for s in SUBSETS}
        X = D[(D.model == n) & (D.valid_pct >= min_valid)]
        for _, r in X.iterrows():
            pf = FULL_DIR / n / "preds" / (r["item"].replace("/", "__") + ".npz")
            gf = cdir / (r["item"].replace("/", "__") + ".npz")
            if not pf.exists() or not gf.exists():
                continue
            p = np.load(pf)["pred"].astype(np.float64)
            G = np.load(gf)
            g, v = G["gt"].astype(np.float64), G["valid"]
            if p.shape != g.shape:
                continue
            ok = v & np.isfinite(p) & (p != 0)
            if ok.sum() < 50:
                continue
            pv, gv = p[ok], g[ok]
            d = _align(pv, gv, info[n]["kind"])
            if d is None:
                continue
            b = np.clip(np.digitize(gv, DIST_BINS) - 1, 0, nb - 1)
            good = np.isfinite(d) & (d > 0)
            a = acc[r.subset]
            np.add.at(a["al"], b[good], np.abs(d[good] - gv[good]) / gv[good])
            np.add.at(a["cnt"], b[good], 1)
            if info[n]["kind"] == "metric":
                np.add.at(a["raw"], b[good], np.abs(pv[good] - gv[good]) / gv[good])
        res = {s: dict(aligned=(acc[s]["al"] / np.maximum(acc[s]["cnt"], 1)).tolist(),
                       raw=((acc[s]["raw"] / np.maximum(acc[s]["cnt"], 1)).tolist() if info[n]["kind"] == "metric" else None),
                       pixels=acc[s]["cnt"].tolist()) for s in SUBSETS}
        atomic_write_json(fout, dict(model=n, bins_m=DIST_BINS, created=now(), note="256 px predictions", by_subset=res))
        log(f"distance stats: {n} done")
    return {n: json.loads((out_dir / f"{n}.json").read_text()) for n in names if (out_dir / f"{n}.json").exists()}


def fig_distance(stats, T, info, colors, top=6):
    import matplotlib.pyplot as plt
    import pandas as pd
    from viz.style import FULL_W, save_fig
    fig, axes = plt.subplots(1, 2, figsize=(FULL_W, 2.4), sharey=True)
    centers = [(a + b) / 2 for a, b in zip(DIST_BINS[:-1], DIST_BINS[1:])]
    rows = []
    for ax, s, tag in zip(axes, SUBSETS, "ab"):
        best = list(T[T.subset == s].sort_values("primary").model[:top])
        show = best + [m for m in ("moge2", "moge2_aerial") if m in stats and m not in best]
        for n, st in stats.items():
            y, c = st["by_subset"][s]["aligned"], st["by_subset"][s]["pixels"]
            for i, (yy, cc) in enumerate(zip(y, c)):
                rows.append(dict(model=n, subset=s, bin_lo=DIST_BINS[i], bin_hi=DIST_BINS[i + 1], absrel_aligned=yy, pixels=cc))
            if n in show:
                yy = [v if cc > 0 else np.nan for v, cc in zip(y, c)]
                ax.plot(centers, yy, marker="o", ms=2.5, color=colors[n], label=info[n]["label"])
        ax.set_xlabel("ground-truth distance (m)")
        ax.set_ylabel("AbsRel, aligned")
        ax.text(0.02, 0.97, f"({tag}) {s.capitalize()}", transform=ax.transAxes, va="top")
        ax.legend(fontsize=5, frameon=False, loc="upper right")
    fig.tight_layout()
    return save_fig(fig, "fig4_error_vs_distance", pd.DataFrame(rows))


# ---------------------------------------------------------------- figure 5: per-scene heat map
def fig_scenes(D, info, names, T, min_valid):
    import matplotlib.pyplot as plt
    from viz.style import FULL_W, save_fig
    X = D[D.valid_pct >= min_valid]
    P = X.pivot_table(index="model", columns=["subset", "scene"], values="primary", aggfunc="mean")
    order = list(T[T.subset == "decoupled"].sort_values("primary").model)
    order += [m for m in P.index if m not in order]
    P = P.reindex([m for m in order if m in P.index])
    fig, ax = plt.subplots(figsize=(FULL_W, 0.14 * len(P) + 1.2))
    im = ax.imshow(P.to_numpy(), aspect="auto", cmap="viridis_r")
    ax.set_yticks(range(len(P)))
    ax.set_yticklabels([label(info, m) for m in P.index], fontsize=5)
    ax.set_xticks(range(P.shape[1]))
    ax.set_xticklabels([f"{s[:3]}:{sc}" for s, sc in P.columns], rotation=90, fontsize=4)
    fig.colorbar(im, ax=ax, fraction=0.02, pad=0.01, label="AbsRel (lower is better)")
    data = P.copy()
    data.columns = [f"{s}/{sc}" for s, sc in P.columns]
    return save_fig(fig, "fig5_per_scene", data.reset_index())


# ---------------------------------------------------------------- figure 6: qualitative grid
def fig_qualitative(D, info, T, n_rows=4, seed=0):
    import cv2
    import matplotlib.pyplot as plt
    import pandas as pd
    from eval.smoke import load_item
    from viz.style import FULL_W, save_fig
    dcfg = load_yaml(config.CONFIGS / "data.yaml")
    best = list(T[T.subset == "decoupled"].sort_values("primary").model[:4])
    models = best + [m for m in ("moge2", "moge2_aerial") if m in info and m not in best]
    common = set.intersection(*[set(D[D.model == m]["item"]) for m in models])
    common = {i for i in common                              # only images every shown model has a saved prediction for
              if all((FULL_DIR / m / "preds" / (i.replace("/", "__") + ".npz")).exists() for m in models)}
    # rule (stated in the caption): images WITH traffic = the 20% of each subset's images with the largest moving-object
    # mask (AerialMetric masks cars and people); among those, seeded random, 2 Oblique + 2 Decoupled
    idx = pd.read_csv(config.RESULTS_ROOT / "index" / "sample_index.csv", keep_default_na=False)
    cover = {f"{r.subset}/{r.rel_dir}": float(r.mask_on_pct) if str(r.mask_on_pct) not in ("", "nan") else 0.0
             for r in idx.itertuples()}
    rng = np.random.default_rng(seed)
    picks = []
    for s in SUBSETS:
        cand = sorted(i for i in common if i.startswith(s + "/") and cover.get(i, 0) > 0)
        if cand:
            cut = np.quantile([cover[i] for i in cand], 0.8)
            cand = [i for i in cand if cover[i] >= cut]
        else:                                                # no image with a mask: fall back to all images
            cand = sorted(i for i in common if i.startswith(s + "/"))
        picks += list(rng.choice(cand, size=min(n_rows // 2, len(cand)), replace=False)) if cand else []
    items = {}
    for n in models:
        for it in json.loads((FULL_DIR / "items" / f"{n}.json").read_text())["items"]:
            items[it["item"]] = it
    cols = 2 + len(models)
    fig, axes = plt.subplots(len(picks), cols, figsize=(FULL_W, 0.95 * len(picks) + 0.3), squeeze=False)
    for r, item in enumerate(picks):
        rgb, _, gt, valid = load_item(items[item], float(dcfg["max_depth_m"]), None)
        s = 256 / max(gt.shape)
        g = cv2.resize(gt, None, fx=s, fy=s, interpolation=cv2.INTER_NEAREST)
        v = cv2.resize(valid.astype(np.uint8), None, fx=s, fy=s, interpolation=cv2.INTER_NEAREST).astype(bool)
        lo, hi = np.percentile(g[v], [2, 98]) if v.any() else (0, 1)
        panels = [("photo", cv2.resize(rgb, (g.shape[1], g.shape[0]))), ("ground truth", np.where(v, g, np.nan))]
        for n in models:
            p = np.load(FULL_DIR / n / "preds" / (item.replace("/", "__") + ".npz"))["pred"].astype(np.float64)
            ok = v & np.isfinite(p) & (p != 0)
            d = np.full(p.shape, np.nan)
            if ok.sum() > 50 and p.shape == g.shape:
                a = _align(p[ok], g[ok], info[n]["kind"])
                if a is not None:
                    full = np.full(p.shape, np.nan)
                    full[ok] = a
                    d = full
            panels.append((info[n]["label"], d))
        for c, (title, img) in enumerate(panels):
            ax = axes[r, c]
            if c == 0:
                ax.imshow(img)
            else:
                cmap = plt.get_cmap("viridis_r").copy()
                cmap.set_bad("0.6")
                ax.imshow(img, cmap=cmap, vmin=lo, vmax=hi)
            ax.set_xticks([])
            ax.set_yticks([])
            if r == 0:
                ax.set_title(title, fontsize=5.5)
        axes[r, 0].set_ylabel(item.split("/")[0], fontsize=5.5)
    fig.tight_layout(pad=0.2)
    out = save_fig(fig, "fig6_qualitative", pd.DataFrame(dict(item=picks)))
    atomic_write_json(config.RESULTS_ROOT / "figures" / "data" / "fig6_qualitative_items.json",
                      dict(rule="images with traffic: top 20% moving-object mask coverage per subset; seeded random (seed 0), "
                                "2 Oblique + 2 Decoupled; moving objects have no ground truth (grey in the ground-truth panel)",
                           items=picks, models=models, alignment="scale + shift for every model (as the ranking)"))
    return out


# ---------------------------------------------------------------- figure 7: ranking vs minimum valid-GT share
def fig_threshold(D, info, names, colors, fcfg, top=10):
    import matplotlib.pyplot as plt
    import pandas as pd
    from viz.style import FULL_W, save_fig
    ths = sorted(set([fcfg["min_valid_pct"]] + list(fcfg["sensitivity_valid_pct"])))
    rows = []
    for s in SUBSETS:
        for t in ths:
            X = D[(D.subset == s) & (D.valid_pct >= t)].groupby("model").primary.mean().sort_values()
            for rank, (m, v) in enumerate(X.items(), 1):
                rows.append(dict(subset=s, min_valid_pct=t, model=m, rank=rank, primary=v))
    R = pd.DataFrame(rows)
    keep = set(R[(R.min_valid_pct == fcfg["min_valid_pct"]) & (R["rank"] <= top)].model)   # top models only (readable)
    R = R[R.model.isin(keep)]
    fig, axes = plt.subplots(1, 2, figsize=(FULL_W, 2.4), sharey=True)
    for ax, s, tag in zip(axes, SUBSETS, "ab"):
        X = R[R.subset == s]
        for m, g in X.groupby("model"):
            ax.plot(g.min_valid_pct, g["rank"], marker="o", ms=2.5, color=colors[m], lw=0.8)
            last = g.sort_values("min_valid_pct").iloc[-1]
            ax.annotate(info[m]["label"], (last.min_valid_pct, last["rank"]), fontsize=4.5, xytext=(3, 0),
                        textcoords="offset points", va="center")
        ax.set_xticks(ths)
        ax.set_xlabel("minimum valid ground truth per image (%)")
        ax.set_ylabel("rank (1 = best)")
        ax.invert_yaxis()
        ax.text(0.02, 0.02, f"({tag}) {s.capitalize()}", transform=ax.transAxes)
    fig.tight_layout()
    return save_fig(fig, "fig7_threshold_sensitivity", R)


# ---------------------------------------------------------------- tables (LaTeX booktabs + CSV + Markdown)
def tables(T):
    TAB_DIR.mkdir(parents=True, exist_ok=True)
    cols = [("primary", "AbsRel$_{ss}$", "min", "{:.3f}"), ("aligned_delta1", "$\\delta_1$$_{ss}$", "max", "{:.1f}"),
            ("med_absrel", "AbsRel$_{s}$", "min", "{:.3f}"), ("raw_absrel", "AbsRel$_{raw}$", "min", "{:.3f}"),
            ("raw_delta1", "$\\delta_1$$_{raw}$", "max", "{:.1f}"), ("scale_gt_over_pred", "GT/pred", "one", "{:.2f}"),
            ("ms", "ms", "min", "{:.0f}")]
    for s in SUBSETS:
        X = T[T.subset == s].sort_values("primary").reset_index(drop=True)
        atomic_write_text(TAB_DIR / f"main_{s}.csv", X.to_csv(index=False))
        best = {}
        for c, _, how, _ in cols:
            v = X[c].dropna()
            if not len(v):
                continue
            key = (v - 1).abs() if how == "one" else (v if how == "min" else -v)
            order = key.sort_values().index
            best[c] = (order[0], order[1] if len(order) > 1 else None)
        lines = ["% generated by analysis/figures.py " + now(), "\\begin{tabular}{l r " + "r " * len(cols) + "}",
                 "\\toprule", "Model & Images & " + " & ".join(h for _, h, _, _ in cols) + " \\\\", "\\midrule"]
        for i, r in X.iterrows():
            cells = []
            for c, _, _, fmt in cols:
                v = r[c]
                txt = "--" if v is None or (isinstance(v, float) and np.isnan(v)) else fmt.format(v)
                if c == "primary" and txt != "--":
                    txt += f" \\scriptsize[{r.primary_lo:.3f}, {r.primary_hi:.3f}]"
                if c in best and i == best[c][0]:
                    txt = "\\textbf{" + txt + "}"
                elif c in best and i == best[c][1]:
                    txt = "\\underline{" + txt + "}"
                cells.append(txt)
            lab = r.label.replace("_", "\\_")
            lines.append(f"{lab} & {r.images} & " + " & ".join(cells) + " \\\\")
        lines += ["\\bottomrule", "\\end{tabular}"]
        atomic_write_text(TAB_DIR / f"main_{s}.tex", "\n".join(lines))


# ---------------------------------------------------------------- main
def main():
    from viz.style import model_colors
    fcfg = load_yaml(config.CONFIGS / "full.yaml")
    mv = fcfg["min_valid_pct"]
    D, info, names = load_all()
    colors = model_colors(names)
    log(f"{len(names)} finished models, {len(D)} scored images")
    T = main_table(D, info, names, mv)
    made = []
    for title, fn in [("tables", lambda: tables(T)), ("fig1", lambda: fig_ranking(T, colors)),
                      ("fig2", lambda: fig_scale(D, info, names, colors, mv)), ("fig3", lambda: fig_speed(T, info, colors)),
                      ("fig4", lambda: fig_distance(distance_stats(D, info, names, mv), T, info, colors)),
                      ("fig5", lambda: fig_scenes(D, info, names, T, mv)), ("fig6", lambda: fig_qualitative(D, info, T)),
                      ("fig7", lambda: fig_threshold(D, info, names, colors, fcfg))]:
        try:
            fn()
            made.append(f"{title}: ok")
            log(f"{title}: ok")
        except Exception as ex:
            import traceback
            made.append(f"{title}: FAILED - {type(ex).__name__}: {ex}")
            log(f"{title}: FAILED\n{traceback.format_exc()[-1500:]}")
    unfinished = [n for n in names if info[n]["status"] != "done"]
    md = [f"# Analysis summary - {now()}", "", f"Models: {len(names)} finished" + (f"; not complete: {unfinished}" if unfinished else ""),
          f"Main results: images with >= {mv}% valid ground truth; 95% intervals = bootstrap within scenes (1,000 resamples).", "",
          *[f"- {m}" for m in made], "", "Figures: results/figures/ (PDF + PNG; plotted numbers in figures/data/).",
          "Tables: results/tables/main_oblique.tex|csv, main_decoupled.tex|csv."]
    for s in SUBSETS:
        X = T[T.subset == s].sort_values("primary")
        md += ["", f"## {s.capitalize()} (sorted by AbsRel after scale + shift alignment)", ""]
        md += [f"{i + 1}. {r.label}: {r.primary:.3f} [{r.primary_lo:.3f}, {r.primary_hi:.3f}] ({r.images} images)"
               for i, (_, r) in enumerate(X.iterrows())]
    AN_DIR.mkdir(parents=True, exist_ok=True)
    atomic_write_text(AN_DIR / "summary.md", "\n".join(md))
    print("\n".join(md))
    print(f"\nsummary: {AN_DIR / 'summary.md'}")
