"""One shared place for every depth number (Training Guide §14: metrics computed by one function everywhere).

kind -> the space the raw output lives in:  metric / relative_depth = depth,  relative_disparity = 1/depth,
relative_log1p = log(1 + depth). Alignment = least-squares scale + shift in that space, per image.
"""
import numpy as np

SPACE = {"metric": "depth", "relative_depth": "depth", "relative_disparity": "inv", "relative_log1p": "log1p"}


def to_space(sp, d):
    return d if sp == "depth" else (1.0 / d if sp == "inv" else np.log1p(d))


def from_space(sp, q):
    if sp == "depth":
        return q
    if sp == "inv":
        with np.errstate(divide="ignore", invalid="ignore"):
            return np.where(q > 0, 1.0 / q, np.nan)
    return np.expm1(q)


def depth_errors(p, g):
    r = np.maximum(p / g, g / p)
    return dict(absrel=float(np.mean(np.abs(p - g) / g)), rmse=float(np.sqrt(np.mean((p - g) ** 2))),
                delta1=float(100 * np.mean(r < 1.25)), delta2=float(100 * np.mean(r < 1.25 ** 2)),
                delta3=float(100 * np.mean(r < 1.25 ** 3)))


def spearman(a, b):
    ra = np.argsort(np.argsort(a)).astype(np.float64)
    rb = np.argsort(np.argsort(b)).astype(np.float64)
    return float(np.corrcoef(ra, rb)[0, 1])


def image_stats(pred, gt, valid, kind, rng, max_px=200_000):
    """pred and gt are HxW at the ground-truth size; valid = pixels that are scored."""
    p, g = pred[valid].astype(np.float64), gt[valid].astype(np.float64)
    out = dict(n_px=int(valid.sum()))
    fin = np.isfinite(p)
    out["nan_pct"] = float(100 * (1 - fin.mean())) if len(p) else 100.0
    p, g = p[fin], g[fin]
    if len(g) < 100:
        out["stats_error"] = "fewer than 100 valid pixels"
        return out
    if len(g) > max_px:
        idx = rng.choice(len(g), max_px, replace=False)
        p, g = p[idx], g[idx]
    out.update(pred_p05=float(np.percentile(p, 5)), pred_med=float(np.median(p)), pred_p95=float(np.percentile(p, 95)))
    sp = SPACE[kind]
    tg = to_space(sp, g)
    out["corr"] = spearman(p, tg)                       # > 0 expected for every kind (disparity is compared with 1/depth)
    A = np.stack([p, np.ones_like(p)], 1)
    (a, b), *_ = np.linalg.lstsq(A, tg, rcond=None)
    d = from_space(sp, a * p + b)
    good = np.isfinite(d) & (d > 0)
    out["aligned_valid_pct"] = float(100 * good.mean())
    if good.sum() >= 100:
        out.update({f"aligned_{k}": v for k, v in depth_errors(d[good], g[good]).items()})
    # stricter "shape" score (decision log section 20, setting 2): ONE scale factor, no shift, median ratio.
    # Done in the model's own space (depth, or 1/depth for disparity models); not defined for log-depth outputs.
    if sp in ("depth", "inv"):
        pos = p > 0
        if pos.sum() >= 100:
            s_med = float(np.median(tg[pos] / p[pos]))
            dm = from_space(sp, s_med * p[pos])
            gm = g[pos]
            okm = np.isfinite(dm) & (dm > 0)
            if okm.sum() >= 100:
                out.update({f"med_{k}": v for k, v in depth_errors(dm[okm], gm[okm]).items()})
    if kind == "metric":
        pos = p > 0
        if pos.sum() >= 100:
            out.update({f"raw_{k}": v for k, v in depth_errors(p[pos], g[pos]).items()})
            out["scale_gt_over_pred"] = float(np.median(g[pos] / p[pos]))
    return out


def summarize(records, kind, flags_cfg, n_items):
    ok = [r for r in records if not r.get("error")]
    s = dict(n_items=n_items, n_ok=len(ok), n_failed=len(records) - len(ok), n_missing=n_items - len(records))

    def med(k):
        v = [r[k] for r in ok if r.get(k) is not None and np.isfinite(r[k])]
        return float(np.median(v)) if v else None
    for k in ("corr", "nan_pct", "aligned_absrel", "aligned_delta1", "raw_absrel", "raw_delta1", "scale_gt_over_pred"):
        s[k] = med(k)
    lat = [r["ms"] for r in ok if r.get("ms") is not None]
    lat = lat[2:] if len(lat) > 5 else lat                       # first images include warm-up
    s["ms_median"] = float(np.median(lat)) if lat else None
    flags = []
    if s["n_failed"] or s["n_missing"]:
        flags.append(f"{s['n_failed']} failed / {s['n_missing']} not run")
    if s["corr"] is not None and s["corr"] < 0:
        flags.append("INVERTED (depth vs disparity mixed up?)")
    elif s["corr"] is not None and s["corr"] < flags_cfg["min_corr"]:
        flags.append(f"low correlation {s['corr']:.2f} (resize / crop bug?)")
    if s["nan_pct"] is not None and s["nan_pct"] > flags_cfg["max_nan_pct"]:
        flags.append(f"{s['nan_pct']:.1f}% NaN/inf")
    notes = []
    sc = s["scale_gt_over_pred"]
    lo, hi = flags_cfg["scale_ok"]
    if kind == "metric" and sc is not None and not lo <= sc <= hi:
        notes.append(f"metric scale off: GT/pred = {sc:.2f} (reported, not a failure)")
    s["flags"], s["notes"] = flags, notes
    s["passed"] = not flags and len(ok) == n_items
    return s
