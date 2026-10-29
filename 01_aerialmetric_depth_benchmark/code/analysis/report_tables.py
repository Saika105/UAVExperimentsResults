"""All result tables of the AerialMetric depth benchmark, in the style of the FYP benchmark report, generated from the
SAVED results only (no model is run). Every number in the output comes from the result files.

Usage:  python -m analysis.report_tables        (after `python run.py analysis`; uses its distance cache if present)
Output: RESULTS_ROOT/tables/report_tables.md  (all tables, Markdown)
        RESULTS_ROOT/tables/report_<name>.csv  (each table as CSV)
Scores: ss = scale + shift alignment (primary, fair to every model kind, decision log v16); s = scale-only (metric models);
raw = metres as predicted (metric models). Main results use images with >= min_valid_pct valid ground truth.
"""
import json

import numpy as np

import config
from common import atomic_write_text, load_yaml, log, now

TAB_DIR = config.RESULTS_ROOT / "tables"
SUBSETS = ("oblique", "decoupled")
SELECTED = "moge2_aerial"            # the model the "who is best at what" table compares against
KIND = {"metric": "metric", "relative_depth": "relative (depth)", "relative_disparity": "relative (disparity)",
        "relative_log1p": "relative (log-depth)"}


def md_table(df, floatfmt=3):
    """Markdown table without extra packages."""
    cols = list(df.columns)
    def cell(v):
        if v is None or (isinstance(v, float) and np.isnan(v)):
            return "–"
        if isinstance(v, float):
            return f"{v:.{floatfmt}f}"
        return str(v)
    lines = ["| " + " | ".join(cols) + " |", "|" + "|".join(["---"] * len(cols)) + "|"]
    lines += ["| " + " | ".join(cell(v) for v in row) + " |" for row in df.itertuples(index=False)]
    return "\n".join(lines)


def pct(v):
    return None if v is None or (isinstance(v, float) and np.isnan(v)) else f"{v:.1f}%"


def main():
    import pandas as pd
    from analysis.figures import AN_DIR, DIST_BINS, FULL_DIR, SPILL, boot_ci, label, load_all
    fcfg = load_yaml(config.CONFIGS / "full.yaml")
    mv = fcfg["min_valid_pct"]
    D_all, info, names = load_all()
    D = D_all[D_all.valid_pct >= mv]
    TAB_DIR.mkdir(parents=True, exist_ok=True)
    out = [f"# AerialMetric depth benchmark - all result tables", "",
           f"*Generated {now()} by `analysis/report_tables.py` from `{FULL_DIR}`. Images with >= {mv}% valid ground truth. "
           "ss = scale + shift alignment (primary), s = scale-only (metric models), raw = metres as predicted (metric models). "
           "95% intervals: bootstrap within scenes, 1,000 resamples.*", ""]
    saved = {}

    def add(title, df, note=None, name=None, ff=3):
        out.extend([f"## {title}", ""])
        if note:
            out.extend([note, ""])
        out.extend([md_table(df, ff), ""])
        if name:
            atomic_write_text(TAB_DIR / f"report_{name}.csv", df.to_csv(index=False))
            saved[name] = df

    def mean(X, c):
        return float(X[c].mean()) if c in X and X[c].notna().any() else np.nan

    # ---- per model x subset base numbers
    base = []
    for n in names:
        for s in SUBSETS:
            X = D[(D.model == n) & (D.subset == s)]
            if not len(X):
                continue
            m, lo, hi = boot_ci(X, "primary")
            sc = X.scale_gt_over_pred.dropna() if "scale_gt_over_pred" in X else pd.Series(dtype=float)
            base.append(dict(model=n, label=label(info, n), kind=info[n]["kind"], subset=s, images=len(X),
                             ss=m, lo=lo, hi=hi, ss_rmse=mean(X, "aligned_rmse"), ss_d1=mean(X, "aligned_delta1"),
                             ss_d2=mean(X, "aligned_delta2"), ss_d3=mean(X, "aligned_delta3"),
                             s=mean(X, "med_absrel"), s_d1=mean(X, "med_delta1"), s_rmse=mean(X, "med_rmse"),
                             raw=mean(X, "raw_absrel"), raw_rmse=mean(X, "raw_rmse"), raw_d1=mean(X, "raw_delta1"),
                             scale=float(sc.median()) if len(sc) else np.nan,
                             scale_iqr=float(sc.quantile(.75) - sc.quantile(.25)) if len(sc) else np.nan,
                             scale_ok=float(100 * ((sc > 0.9) & (sc < 1.1)).mean()) if len(sc) else np.nan,
                             corr=float(X["corr"].median()), ms=float(X["ms"].median()), ms90=float(X["ms"].quantile(.9))))
    B = pd.DataFrame(base)

    # ---- 1. main ranking
    for s in SUBSETS:
        X = B[B.subset == s].sort_values("ss").reset_index(drop=True)
        T = pd.DataFrame({"Rank": range(1, len(X) + 1), "Model": X.label, "Type": X.kind.map(KIND),
                          "AbsRel ss [95% CI]": [f"{a:.3f} [{b:.3f}–{c:.3f}]" for a, b, c in zip(X.ss, X.lo, X.hi)],
                          "δ1 ss": X.ss_d1.map(pct), "RMSE ss (m)": X.ss_rmse, "Images": X.images})
        add(f"1. Main ranking — {s.capitalize()} (AbsRel after scale + shift; lower is better)", T, name=f"ranking_{s}",
            note="Ranking score fair to every kind of model (relative models have an unknown scale and shift per image).")

    # ---- 2. all accuracy metrics
    for s in SUBSETS:
        X = B[B.subset == s].sort_values("ss")
        T = pd.DataFrame({"Model": X.label, "AbsRel ss": X.ss, "RMSE ss": X.ss_rmse, "δ1 ss": X.ss_d1.map(pct),
                          "δ2 ss": X.ss_d2.map(pct), "δ3 ss": X.ss_d3.map(pct), "AbsRel s": X.s, "δ1 s": X.s_d1.map(pct),
                          "AbsRel raw": X.raw, "RMSE raw (m)": X.raw_rmse, "δ1 raw": X.raw_d1.map(pct)})
        add(f"2. All accuracy metrics — {s.capitalize()} (same order)", T, name=f"metrics_{s}",
            note="s and raw only for metric models (they predict metres); – = not defined for that model.")

    # ---- 3. metric or relative?
    rows = []
    for s in SUBSETS:
        X = B[B.subset == s]
        for k, sel in (("best metric", X.kind == "metric"), ("best relative", X.kind != "metric")):
            r = X[sel].sort_values("ss").iloc[0]
            rows.append({"Subset": s, "Group": k, "Model": r.label, "AbsRel ss [95% CI]": f"{r.ss:.3f} [{r.lo:.3f}–{r.hi:.3f}]"})
    add("3. Metric or relative? (best of each group, scale + shift)", pd.DataFrame(rows), name="metric_vs_relative")

    # ---- 4. three ways of scoring the metric models
    rows = []
    for n in [m for m in names if info[m]["kind"] == "metric"]:
        r = {"Model": label(info, n)}
        for s in SUBSETS:
            x = B[(B.model == n) & (B.subset == s)]
            if len(x):
                x = x.iloc[0]
                r.update({f"{s[:3]} raw": x.raw, f"{s[:3]} s": x.s, f"{s[:3]} ss": x.ss})
        rows.append(r)
    T = pd.DataFrame(rows).sort_values("dec raw")
    add("4. Metric models: raw metres vs scale-only vs scale + shift (AbsRel)", T, name="protocols",
        note="raw = no correction; s = one scale factor per image; ss = scale and shift per image. "
             "The gap raw -> s is the scale error; s -> ss is what a shift adds.")

    # ---- 5. metric scale
    rows = []
    for n in [m for m in names if info[m]["kind"] == "metric"]:
        X = D[D.model == n]
        per_scene = X.groupby("scene").scale_gt_over_pred.median().dropna()
        r = {"Model": label(info, n)}
        for s in SUBSETS:
            x = B[(B.model == n) & (B.subset == s)]
            if len(x):
                x = x.iloc[0]
                r.update({f"GT/pred {s[:3]}": x.scale, f"IQR {s[:3]}": x.scale_iqr, f"within ±10% {s[:3]}": pct(x.scale_ok)})
        r["scene spread (max/min)"] = float(per_scene.max() / per_scene.min()) if len(per_scene) > 1 else np.nan
        rows.append(r)
    T = pd.DataFrame(rows)
    T = T.iloc[(T["GT/pred dec"] - 1).abs().argsort()] if "GT/pred dec" in T else T
    add("5. Metric scale on drone images (ground truth / prediction; 1 = correct metres)", T, name="scale", ff=2,
        note="within ±10% = share of images whose median scale is between 0.9 and 1.1; scene spread = largest / smallest "
             "per-scene median scale (1 = the same scale everywhere).")

    # ---- 6. per scene
    P = D.pivot_table(index="model", columns="scene", values="primary", aggfunc="mean")
    sub_of = D.drop_duplicates("scene").set_index("scene").subset
    rows = []
    for n in P.index:
        v = P.loc[n].dropna()
        rows.append({"Model": label(info, n), "mean over scenes": float(v.mean()), "worst scene": v.idxmax(),
                     "worst-scene AbsRel": float(v.max()), "best scene": v.idxmin()})
    add("6. Consistency over scenes (scale + shift AbsRel per scene)", pd.DataFrame(rows).sort_values("worst-scene AbsRel"),
        name="scene_consistency", note="Sorted by the worst scene: a low value means the model never fails badly.")
    rows = []
    for sc in P.columns:
        v = P[sc].dropna().sort_values()
        rows.append({"Scene": sc, "Subset": sub_of.get(sc, ""), "Images": int((D.scene == sc).sum() / max(1, D[D.scene == sc].model.nunique())),
                     "Best": label(info, v.index[0]), "Best AbsRel": float(v.iloc[0]),
                     "Median of models": float(v.median()), "Worst": label(info, v.index[-1]), "Worst AbsRel": float(v.iloc[-1])})
    add("7. Per scene: best and worst model", pd.DataFrame(rows).sort_values(["Subset", "Scene"]), name="per_scene")

    # ---- 8. by distance
    ddir = AN_DIR / "distance"
    if ddir.exists():
        rows = []
        for n in names:
            f = ddir / f"{n}.json"
            if not f.exists():
                continue
            st = json.loads(f.read_text())
            for s in SUBSETS:
                r = {"Model": label(info, n), "Subset": s}
                for i, v in enumerate(st["by_subset"][s]["aligned"]):
                    if st["by_subset"][s]["pixels"][i] > 0:
                        r[f"{DIST_BINS[i]}–{DIST_BINS[i + 1]} m"] = v
                rows.append(r)
        T = pd.DataFrame(rows)
        for s in SUBSETS:
            add(f"8. Error by distance — {s.capitalize()} (aligned AbsRel per ground-truth distance band)",
                T[T.Subset == s].drop(columns="Subset"), name=f"distance_{s}",
                note="Computed on the 256 px saved predictions; scale + shift alignment for every model, as in the ranking.")
    else:
        out.extend(["## 8. Error by distance", "", "Run `python run.py analysis` first (it builds the distance statistics).", ""])

    # ---- 9. runtime
    rows = []
    for n in names:
        r = json.loads((FULL_DIR / n / "result.json").read_text())
        meta = r.get("meta", {})
        X = D[D.model == n]
        rows.append({"Model": label(info, n), "ms P50": float(X.ms.median()), "ms P90": float(X.ms.quantile(.9)),
                     "images / s": 1000 / float(X.ms.median()), "peak GPU memory (GB)": meta.get("peak_vram_gb"),
                     "load time (s)": meta.get("load_s"), "note": "exceeds 8 GB: not comparable" if n in SPILL else ""})
    add("9. Runtime (RTX 5060, batch 1, model time only)", pd.DataFrame(rows).sort_values("ms P50"), name="runtime", ff=2)

    # ---- 10. camera effect
    rows = []
    for a, b in (("unidepth_v2", "unidepth_v2_cam"), ("unik3d", "unik3d_cam")):
        for s in SUBSETS:
            xa, xb = B[(B.model == a) & (B.subset == s)], B[(B.model == b) & (B.subset == s)]
            if len(xa) and len(xb):
                xa, xb = xa.iloc[0], xb.iloc[0]
                for met, col in (("AbsRel raw", "raw"), ("δ1 raw (%)", "raw_d1"), ("GT/pred", "scale"), ("AbsRel ss", "ss")):
                    rows.append({"Model": info[a]["label"], "Subset": s, "Metric": met, "without camera": xa[col],
                                 "with camera": xb[col], "change": xb[col] - xa[col]})
    add("10. Does giving the camera help? (UniDepth V2, UniK3D)", pd.DataFrame(rows), name="camera_effect",
        note="Camera = AerialMetric's true intrinsics (converted to pixels). VisDrone has none, so only the "
             "without-camera versions can be used there.")

    # ---- 11. aerial training effect
    rows = []
    for s in SUBSETS:
        xa, xb = B[(B.model == "moge2") & (B.subset == s)], B[(B.model == "moge2_aerial") & (B.subset == s)]
        if len(xa) and len(xb):
            xa, xb = xa.iloc[0], xb.iloc[0]
            for met, col in (("AbsRel raw", "raw"), ("δ1 raw (%)", "raw_d1"), ("RMSE raw (m)", "raw_rmse"), ("GT/pred", "scale"),
                             ("AbsRel s", "s"), ("AbsRel ss", "ss"), ("δ1 ss (%)", "ss_d1")):
                rows.append({"Subset": s, "Metric": met, "MoGe-2": xa[col], "MoGe-2-Aerial": xb[col],
                             "change": f"{100 * (xb[col] - xa[col]) / xa[col]:+.0f}%" if xa[col] else "–"})
    add("11. What aerial training changes (MoGe-2 -> MoGe-2-Aerial, same network)", pd.DataFrame(rows), name="aerial_effect",
        note="Decoupled is the fair comparison: MoGe-2-Aerial has seen several Oblique locations in training.")

    # ---- 12. who is best at what
    mets = [("ranking", "AbsRel ss (primary)", "ss", "low"), ("ranking", "δ1 ss", "ss_d1", "high"), ("ranking", "RMSE ss", "ss_rmse", "low"),
            ("metres", "AbsRel raw", "raw", "low"), ("metres", "δ1 raw", "raw_d1", "high"), ("metres", "RMSE raw", "raw_rmse", "low"),
            ("metres", "scale closest to 1", "scale", "one"), ("metres", "images within ±10% scale", "scale_ok", "high"),
            ("shape", "AbsRel s (scale-only)", "s", "low"), ("ordering", "rank correlation with GT", "corr", "high"),
            ("speed", "time per image (ms)", "ms", "low")]
    rows = []
    for s in SUBSETS:
        X = B[B.subset == s]
        for grp, title, col, how in mets:
            v = X[["model", col]].dropna()
            if not len(v):
                continue
            key = (v[col] - 1).abs() if how == "one" else (v[col] if how == "low" else -v[col])
            v = v.assign(k=key).sort_values("k").reset_index(drop=True)
            fmt = (lambda x: f"{x:.1f}%") if col in ("raw_d1", "ss_d1", "scale_ok") else (lambda x: f"{x:.3f}")
            sel = v.index[v.model == SELECTED]
            rows.append({"Subset": s, "Group": grp, "Metric": title,
                         "Best": f"{label(info, v.model[0])} ({fmt(v[col][0])})",
                         "2nd": f"{label(info, v.model[1])} ({fmt(v[col][1])})" if len(v) > 1 else "–",
                         info.get(SELECTED, {}).get("label", SELECTED): f"#{sel[0] + 1} of {len(v)} ({fmt(v[col][sel[0]])})" if len(sel) else "–"})
    add("12. Who is best at what", pd.DataFrame(rows), name="winners")

    # ---- 13. threshold sensitivity
    rows = []
    for s in SUBSETS:
        rank = {t: D_all[(D_all.subset == s) & (D_all.valid_pct >= t)].groupby("model").primary.mean().rank()
                for t in sorted(set([mv] + list(fcfg["sensitivity_valid_pct"])))}
        for t, r in rank.items():
            if t == mv:
                continue
            common = r.index.intersection(rank[mv].index)
            rho = float(np.corrcoef(r[common], rank[mv][common])[0, 1]) if len(common) > 2 else np.nan
            rows.append({"Subset": s, "Threshold": f"{t}% vs {mv}%", "rank correlation": rho,
                         "models changing rank": int((r[common] != rank[mv][common]).sum())})
    add("13. Does the 10% valid-ground-truth rule change the ranking?", pd.DataFrame(rows), name="threshold",
        note="Rank correlation 1.000 = identical order.")

    out.extend(["## Not measured here (and why)", "",
                "- **Object-level accuracy:** AerialMetric has no ground truth on moving objects (cars / people are masked "
                "out of the 3D reconstruction), so object depth cannot be scored here. It is tested on VisDrone through tracking.",
                "- **Temporal stability:** AerialMetric images are single photos, not videos; stability is tested on VisDrone.",
                "- **Altitude / pitch / lens breakdown:** waits for the Decoupled metadata format (notebook cell X4)."])
    atomic_write_text(TAB_DIR / "report_tables.md", "\n".join(out))
    log(f"report tables -> {TAB_DIR / 'report_tables.md'} ({len(saved)} CSV files)")


if __name__ == "__main__":
    main()
