"""How close are the best models to the ground truth? (the AerialMetric version of the FYP report's "How close is the
selected model to LiDAR?"). Uses only saved results: the 256 px predictions and the ground-truth cache built by
`python run.py analysis` (no photos and no model runs needed).

Usage:  python -m analysis.gt_closeness
Output: RESULTS_ROOT/tables/gt_closeness.md + gt_closeness_<table>.csv
Tables per model and subset (metric models only, metres as predicted unless stated):
  A  accuracy by ground-truth distance band: pixels, AbsRel, MAE (m), δ1
  B  direction of the errors: share of pixels > 10% / > 25% too close and too far
  C  can calibration close the gap? raw / one fixed scale learned on the OTHER subset / perfect scale per image
     (needs the ground truth, impossible in use) / perfect scale + shift per image (also impossible in use)
"""
import json

import numpy as np

import config
from common import atomic_write_text, load_yaml, log, now

MODELS = ["moge2_aerial", "unik3d", "unidepth_v2", "moge2"]   # selected model + main competitors (photo-only, metric)
BANDS = [0, 50, 100, 150, 200, 300, 1000]
SUBSETS = ("oblique", "decoupled")


def main():
    import pandas as pd
    from analysis.figures import AN_DIR, FULL_DIR, load_all
    from analysis.report_tables import md_table
    fcfg = load_yaml(config.CONFIGS / "full.yaml")
    D, info, _ = load_all()
    D = D[D.valid_pct >= fcfg["min_valid_pct"]]
    cdir = AN_DIR / "gt_cache"
    if not cdir.exists():
        raise SystemExit("run `python run.py analysis` first (it builds the ground-truth cache)")
    nb = len(BANDS) - 1
    A, Bdir, C = [], [], []
    for n in [m for m in MODELS if m in info]:
        per_img = {}                                            # (subset) -> list of (pred, gt) on valid pixels
        for _, r in D[D.model == n].iterrows():
            key = r["item"].replace("/", "__") + ".npz"
            pf, gf = FULL_DIR / n / "preds" / key, cdir / key
            if not pf.exists() or not gf.exists():
                continue
            p = np.load(pf)["pred"].astype(np.float64)
            G = np.load(gf)
            g, v = G["gt"].astype(np.float64), G["valid"]
            if p.shape != g.shape:
                continue
            ok = v & np.isfinite(p) & (p > 0)
            if ok.sum() >= 50:
                per_img.setdefault(r.subset, []).append((p[ok], g[ok]))
        # one fixed scale per subset = median over images of the per-image median ratio (what a calibration would learn)
        fixed = {s: float(np.median([np.median(g / p) for p, g in L])) for s, L in per_img.items()}
        for s, L in per_img.items():
            other = [x for x in SUBSETS if x != s and x in fixed]
            k_other = fixed[other[0]] if other else np.nan
            P = np.concatenate([p for p, _ in L])
            Gt = np.concatenate([g for _, g in L])
            b = np.clip(np.digitize(Gt, BANDS) - 1, 0, nb - 1)
            for i in range(nb):
                m = b == i
                if not m.any():
                    continue
                pp, gg = P[m], Gt[m]
                r_ = np.maximum(pp / gg, gg / pp)
                A.append({"Model": info[n]["label"], "Subset": s, "Band": f"{BANDS[i]}–{BANDS[i + 1]} m",
                          "pixels (256 px)": int(m.sum()), "AbsRel": float(np.mean(np.abs(pp - gg) / gg)),
                          "MAE (m)": float(np.mean(np.abs(pp - gg))), "δ1": f"{100 * np.mean(r_ < 1.25):.1f}%"})
            ratio = P / Gt
            Bdir.append({"Model": info[n]["label"], "Subset": s,
                         "> 10% too close": f"{100 * np.mean(ratio < 0.9):.1f}%", "> 10% too far": f"{100 * np.mean(ratio > 1.1):.1f}%",
                         "> 25% too close": f"{100 * np.mean(ratio < 0.8):.1f}%", "> 25% too far": f"{100 * np.mean(ratio > 1.25):.1f}%",
                         "median pred / GT": float(np.median(ratio))})
            def absrel(fn):
                e = [np.mean(np.abs(fn(p, g) - g) / g) for p, g in L]
                return float(np.mean(e))
            def per_image_ss(p, g):
                A_ = np.stack([p, np.ones_like(p)], 1)
                (a, c), *_ = np.linalg.lstsq(A_, g, rcond=None)
                return a * p + c
            C.append({"Model": info[n]["label"], "Subset": s,
                      "raw (as used)": absrel(lambda p, g: p),
                      "one fixed scale from the other subset": absrel(lambda p, g: p * k_other) if np.isfinite(k_other) else np.nan,
                      "fixed scale learned": k_other,
                      "perfect scale per image (needs GT)": absrel(lambda p, g: p * np.median(g / p)),
                      "perfect scale + shift per image (needs GT)": absrel(per_image_ss)})
        log(f"{n}: done")
    TAB = config.RESULTS_ROOT / "tables"
    TAB.mkdir(parents=True, exist_ok=True)
    out = [f"# How close are the best models to the ground truth? (generated {now()})", "",
           "Metric models, photo-only versions, metres as predicted unless stated; computed on the 256 px saved predictions "
           f"and ground truth; images with >= {fcfg['min_valid_pct']}% valid ground truth.", ""]
    for title, rows, name, note in [
            ("A. Accuracy by ground-truth distance", A, "bands", "AbsRel = typical relative miss; MAE = average miss in metres."),
            ("B. Direction of the errors (share of pixels)", Bdir, "direction", "Too close = predicted nearer than the ground truth."),
            ("C. Can calibration close the gap?", C, "calibration",
             "Fixed scale = one number learned on the other subset (what a one-off calibration could do in practice); "
             "perfect scale / scale + shift per image need the ground truth of that very image (impossible in use).")]:
        df = pd.DataFrame(rows)
        out += [f"## {title}", "", note, "", md_table(df), ""]
        atomic_write_text(TAB / f"gt_closeness_{name}.csv", df.to_csv(index=False))
    atomic_write_text(TAB / "gt_closeness.md", "\n".join(out))
    print("\n".join(out))


if __name__ == "__main__":
    main()
