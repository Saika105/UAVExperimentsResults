"""One style for every figure (Training Guide §15, §18): paper fonts and sizes, one fixed colour per model,
colour-blind-safe palettes, every figure saved as PDF + PNG together with a CSV of the numbers it plots."""
import matplotlib

matplotlib.use("Agg")
import matplotlib as mpl
import matplotlib.pyplot as plt

import config
from common import atomic_write_text

COL_W, FULL_W = 3.25, 6.875                          # inches: CVPR/ECCV single column and full width
FIG_DIR = config.RESULTS_ROOT / "figures"

mpl.rcParams.update({
    "font.family": "serif", "font.serif": ["Times New Roman", "Times", "DejaVu Serif"],
    "font.size": 8, "axes.labelsize": 8, "axes.titlesize": 8,
    "legend.fontsize": 6.5, "xtick.labelsize": 7, "ytick.labelsize": 7,
    "axes.linewidth": 0.6, "lines.linewidth": 1.2, "lines.markersize": 4,
    "axes.spines.top": False, "axes.spines.right": False,
    "pdf.fonttype": 42, "ps.fonttype": 42,          # embed TrueType fonts (required by most venues)
    "savefig.bbox": "tight", "savefig.pad_inches": 0.02, "savefig.dpi": 300,
})

# Okabe-Ito (colour-blind safe) first, then Tol's muted palette; models get a fixed colour by their order in models.yaml
_PALETTE = ["#0072B2", "#D55E00", "#009E73", "#CC79A7", "#E69F00", "#56B4E9", "#F0E442", "#000000",
            "#332288", "#88CCEE", "#44AA99", "#117733", "#999933", "#DDCC77", "#CC6677", "#882255",
            "#AA4499", "#DDDDDD", "#6699CC", "#997700", "#EE99AA", "#994455", "#004488", "#BBBBBB",
            "#66CCEE", "#228833"]


def model_colors(names):
    return {n: _PALETTE[i % len(_PALETTE)] for i, n in enumerate(names)}


def save_fig(fig, name, data=None):
    """Write <name>.pdf, <name>.png and data/<name>.csv (the exact numbers plotted)."""
    FIG_DIR.mkdir(parents=True, exist_ok=True)
    fig.savefig(FIG_DIR / f"{name}.pdf")
    fig.savefig(FIG_DIR / f"{name}.png")
    plt.close(fig)
    if data is not None:
        (FIG_DIR / "data").mkdir(exist_ok=True)
        atomic_write_text(FIG_DIR / "data" / f"{name}.csv", data.to_csv(index=False))
    return FIG_DIR / f"{name}.pdf"
