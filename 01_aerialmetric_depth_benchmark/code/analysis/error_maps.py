"""Figure 8: per-pixel error maps (absolute relative error, red = large error), like the FYP driving benchmark.

Usage:  python -m analysis.error_maps        (after `python run.py analysis`, which picks the images for figure 6)
Uses the same 4 traffic images and the same models as figure 6. Each panel shows |prediction - truth| / truth per pixel
after the same alignment as the ranking (scale + shift for every model); grey = no ground truth
(sky, moving cars / people). The number in each panel is that image's mean AbsRel. Colour scale fixed at 0-0.30 so all
panels are comparable (errors above 0.30 are shown as 0.30).
Output: RESULTS_ROOT/figures/fig8_error_maps.pdf|png + figures/data/fig8_error_maps.csv
"""
import json

import numpy as np

import config
from common import load_yaml, log

VMAX = 0.30


def main():
    import cv2
    import matplotlib.pyplot as plt
    import pandas as pd
    from analysis.figures import FULL_DIR, _align, load_all
    from eval.smoke import load_item
    from viz.style import FULL_W, save_fig
    picks_file = config.RESULTS_ROOT / "figures" / "data" / "fig6_qualitative_items.json"
    if not picks_file.exists():
        raise SystemExit("run `python run.py analysis` first (it chooses the images for figures 6 and 8)")
    sel = json.loads(picks_file.read_text())
    picks, models = sel["items"], sel["models"]
    _, info, _ = load_all()
    dcfg = load_yaml(config.CONFIGS / "data.yaml")
    items = {}
    for n in models:
        for it in json.loads((FULL_DIR / "items" / f"{n}.json").read_text())["items"]:
            items[it["item"]] = it
    fig, axes = plt.subplots(len(picks), 1 + len(models), figsize=(FULL_W, 0.95 * len(picks) + 0.3), squeeze=False)
    cmap = plt.get_cmap("Reds").copy()
    cmap.set_bad("0.6")
    rows, im = [], None
    for r, item in enumerate(picks):
        rgb, _, gt, valid = load_item(items[item], float(dcfg["max_depth_m"]), None)
        s = 256 / max(gt.shape)
        g = cv2.resize(gt, None, fx=s, fy=s, interpolation=cv2.INTER_NEAREST).astype(np.float64)
        v = cv2.resize(valid.astype(np.uint8), None, fx=s, fy=s, interpolation=cv2.INTER_NEAREST).astype(bool)
        axes[r, 0].imshow(cv2.resize(rgb, (g.shape[1], g.shape[0])))
        for c, n in enumerate(models, 1):
            p = np.load(FULL_DIR / n / "preds" / (item.replace("/", "__") + ".npz"))["pred"].astype(np.float64)
            err = np.full(p.shape, np.nan)
            ok = v & np.isfinite(p) & (p != 0)
            if ok.sum() > 50 and p.shape == g.shape:
                d = _align(p[ok], g[ok], info[n]["kind"])
                if d is not None:
                    e = np.where(np.isfinite(d) & (d > 0), np.abs(d - g[ok]) / g[ok], np.nan)
                    err[ok] = e
            mean = float(np.nanmean(err)) if np.isfinite(err).any() else np.nan
            rows.append(dict(item=item, model=n, mean_absrel=mean, pixels=int(np.isfinite(err).sum())))
            im = axes[r, c].imshow(np.clip(err, 0, VMAX), cmap=cmap, vmin=0, vmax=VMAX)
            axes[r, c].text(0.03, 0.05, f"{mean:.3f}", transform=axes[r, c].transAxes, fontsize=5,
                            bbox=dict(facecolor="white", edgecolor="none", pad=0.8, alpha=0.85))
            if r == 0:
                axes[r, c].set_title(info[n]["label"], fontsize=5.5)
        if r == 0:
            axes[r, 0].set_title("photo", fontsize=5.5)
        axes[r, 0].set_ylabel(item.split("/")[0], fontsize=5.5)
    for ax in axes.ravel():
        ax.set_xticks([])
        ax.set_yticks([])
    fig.tight_layout(pad=0.2, rect=(0, 0, 0.94, 1))
    cax = fig.add_axes([0.95, 0.15, 0.012, 0.7])
    cb = fig.colorbar(im, cax=cax)
    cb.set_label("AbsRel per pixel", fontsize=5.5)
    cb.ax.tick_params(labelsize=5)
    out = save_fig(fig, "fig8_error_maps", pd.DataFrame(rows))
    log(f"fig8: ok -> {out}")


if __name__ == "__main__":
    main()
