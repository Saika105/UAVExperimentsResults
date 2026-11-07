"""viz/paper_style.py - figure style of the Training Guide (section 18): CVPR column widths, serif 8 pt, embedded fonts,
one fixed colour / marker per system, used by every paper figure."""
import matplotlib as mpl

COL_W, FULL_W = 3.25, 6.875                       # inches: single column / full width (CVPR two-column)
mpl.rcParams.update({
    "font.family": "serif", "font.serif": ["Times New Roman", "Times", "DejaVu Serif"],
    "font.size": 8, "axes.labelsize": 8, "axes.titlesize": 8,
    "legend.fontsize": 7, "xtick.labelsize": 7, "ytick.labelsize": 7,
    "axes.linewidth": 0.6, "lines.linewidth": 1.2, "lines.markersize": 4,
    "axes.spines.top": False, "axes.spines.right": False,
    "pdf.fonttype": 42, "ps.fonttype": 42,
    "savefig.bbox": "tight", "savefig.pad_inches": 0.02, "savefig.dpi": 300,
})
SYSTEM_STYLE = {                                  # colour-blind safe (Okabe-Ito), also distinguishable by marker / hatch in greyscale
    "baseline":   {"color": "#000000", "marker": "s", "hatch": ""},
    "v1":         {"color": "#0072B2", "marker": "o", "hatch": "//"},
    "v2":         {"color": "#009E73", "marker": "^", "hatch": ".."},
    "v3":         {"color": "#D55E00", "marker": "D", "hatch": "xx"},
    "da3_mono":   {"color": "#0072B2", "marker": "o", "hatch": "//"},
    "unik3d":     {"color": "#E69F00", "marker": "^", "hatch": ".."},
    "moge2_aerial": {"color": "#CC79A7", "marker": "D", "hatch": "xx"},
    "pseudo":     {"color": "#999999", "marker": "v", "hatch": "--"},
    "GMC":        {"color": "#0072B2", "marker": "o", "hatch": ""},
    "none":       {"color": "#E69F00", "marker": "^", "hatch": "//"},
}
LABEL = {"da3_mono": "DA3 Mono", "unik3d": "UniK3D", "moge2_aerial": "MoGe-2-Aerial", "pseudo": "pseudo-depth",
         "v1": "v1 cost term", "v2": "v2 ambiguous only", "v3": "v3 depth cascade", "GMC": "with GMC", "none": "without GMC"}


def panel_label(ax, letter, text=""):
    """(a), (b), ... above the top-left corner, optionally followed by a short panel name - never on top of the data."""
    ax.text(-0.18, 1.04, f"({letter})" + (f" {text}" if text else ""), transform=ax.transAxes, fontsize=8,
            fontweight="bold", va="bottom")


def legend_above(fig, axes, ncol=3):
    """One legend for the whole figure, above the panels, so it never covers data (guide section 18)."""
    h, l = [], []
    for ax in (axes if hasattr(axes, "__iter__") else [axes]):
        for hh, ll in zip(*ax.get_legend_handles_labels()):
            if ll not in l:
                h.append(hh); l.append(ll)
    fig.legend(h, l, loc="lower center", bbox_to_anchor=(0.5, 1.0), ncol=ncol, frameon=False)
