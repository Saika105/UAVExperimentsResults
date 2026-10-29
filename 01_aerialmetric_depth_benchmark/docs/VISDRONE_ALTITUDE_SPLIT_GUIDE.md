# Where does depth help? — Altitude / viewing-angle split of the VisDrone results

*For the tracking part of the UAV depth-aware tracking project. Written 26 Oct 2026. No GPU needed, about 10 minutes.*

## Why we do this

Our supervisor's point: depth should help most when the drone flies **low and looks at an angle**, and least when it flies
**high and looks straight down** (then all vehicles are at almost the same distance, so depth cannot tell neighbours apart).

VisDrone has **no altitude labels** (its authors say it was filmed "at different altitudes" with "arbitrary viewpoints").
So we **measure** two things from the ground-truth boxes, split the sequences by them, and check whether the depth
tracker's gain over the baseline is larger in one group. Everything is numbers and reproducible: the same code on the same
annotations gives the same split.

This is an **analysis after the main experiment**, not a new experiment. It does not change the tracker or any locked setting.

## The two measurements (per sequence)

| Measurement | How | What it tells us | Why it works |
|---|---|---|---|
| **Vehicle size** | median of √(width × height) of all car + van boxes, divided by the image width | **altitude / distance proxy**: bigger = drone lower or closer | cars and vans have roughly the same real size, so how big they look depends on how far away the camera is |
| **Bottom / top size ratio** | median vehicle size in the bottom third of the image ÷ median size in the top third | **viewing-angle proxy**: ratio ≈ 1 = looking straight down; ratio > 1.5 = looking at an angle (oblique) | in an angled view, the bottom of the image is closer to the camera than the top, so vehicles there look bigger |

**Rules used, and why:**
- Only **car (4) and van (5)** boxes: similar real size. Buses, trucks and people would mix very different real sizes.
- Only boxes with **score = 1, not truncated, occlusion ≤ 1** (VisDrone's own flags): cut-off or hidden boxes are too small.
- Size **as a fraction of image width**: VisDrone sequences have different resolutions; a fraction makes them comparable.
- **Groups = split at the median vehicle size** of all sequences ("large-scale" vs "small-scale"). We have no metres, so we do
  not invent metre thresholds; the median split is data-driven and gives two equal-sized groups.
- **View threshold 1.5**, and the labels are also computed at **1.3 and 2.0** to show whether the choice matters.
- Bottom / top ratio needs **≥ 20 vehicles in each third**; otherwise the view is "unknown".

**Assumption (write it in the limitations):** sequences were filmed with lenses of similar field of view. A wider lens also
makes cars look smaller, so vehicle size is a proxy for distance, not an exact altitude.

## What you need

1. The VisDrone-MOT **val** and **test-dev** folders (each with `annotations\<seq>.txt` and `sequences\<seq>\*.jpg`).
2. **Per-sequence** tracking results from TrackEval for the **locked baseline** (ByteTrack + GMC) and for the **depth version**,
   same protocol for both. Make two small CSV files with one row per sequence and the columns `seq, HOTA, IDF1, IDSW`
   (TrackEval writes per-sequence numbers in its detailed output; copy those columns).
3. Python with numpy, pandas, matplotlib, pillow, scipy.

## The cells (copy into a notebook, run in order)

**Cell 1 — settings.** Change the three paths to where the data is on your PC.

```python
# ===== CELL 1: SETTINGS =====
from pathlib import Path

SPLITS = {   # VisDrone-MOT folders, each containing  annotations\<seq>.txt  and  sequences\<seq>\*.jpg
    "val":      Path(r"D:\VisDrone\VisDrone2019-MOT-val"),
    "test-dev": Path(r"D:\VisDrone\VisDrone2019-MOT-test-dev"),
}
OUT = Path(r"D:\VisDrone\altitude_analysis")     # all outputs go here
OUT.mkdir(parents=True, exist_ok=True)

VEHICLE_CLASSES = {4, 5}      # VisDrone categories: 4 = car, 5 = van (similar real size, so pixel size tracks distance)
MIN_VEHICLES_PER_FRAME = 3    # frames with fewer vehicles are not used for the per-frame median
OBLIQUE_RATIO = 1.5           # bottom-third / top-third vehicle size above this = oblique view (sensitivity: 1.3 and 2.0)
```

**Cell 2 — measure both proxies for every sequence.** Saves `visdrone_altitude_proxies.csv` and prints a table.

```python
# ===== CELL 2: MEASURE THE TWO PROXIES PER SEQUENCE =====
import numpy as np, pandas as pd
from PIL import Image

COLS = ["frame", "id", "x", "y", "w", "h", "score", "cls", "trunc", "occ"]

def sequence_proxies(ann_file, img_dir):
    first = sorted(img_dir.glob("*.jpg"))[0]
    W, H = Image.open(first).size
    A = pd.read_csv(ann_file, header=None, names=COLS)
    V = A[A.cls.isin(VEHICLE_CLASSES) & (A.score == 1) & (A.trunc == 0) & (A.occ <= 1) & (A.w > 0) & (A.h > 0)].copy()
    V["size"] = np.sqrt(V.w * V.h) / W                  # vehicle size as a fraction of image width
    V["yc"] = (V.y + V.h / 2) / H                       # vertical position: 0 = top, 1 = bottom
    per_frame = V.groupby("frame").filter(lambda g: len(g) >= MIN_VEHICLES_PER_FRAME).groupby("frame")["size"].median()
    top, bottom = V[V.yc < 1 / 3]["size"], V[V.yc > 2 / 3]["size"]
    ratio = float(bottom.median() / top.median()) if len(top) >= 20 and len(bottom) >= 20 else np.nan
    return dict(width=W, height=H, frames=int(A.frame.nunique()), vehicle_boxes=len(V),
                vehicle_size=float(V["size"].median()) if len(V) else np.nan,          # altitude proxy (bigger = lower)
                size_iqr_over_frames=float(per_frame.quantile(.75) - per_frame.quantile(.25)) if len(per_frame) else np.nan,
                size_bottom_over_top=ratio)                                           # view proxy (bigger = more oblique)

rows = []
for split, root in SPLITS.items():
    for ann in sorted((root / "annotations").glob("*.txt")):
        seq = ann.stem
        rows.append(dict(split=split, seq=seq, **sequence_proxies(ann, root / "sequences" / seq)))
P = pd.DataFrame(rows)

# groups: altitude proxy split at the median of all sequences; view by the bottom/top size ratio
med = P.vehicle_size.median()
P["scale_group"] = np.where(P.vehicle_size >= med, "large-scale (lower / closer)", "small-scale (higher / farther)")
P["view"] = np.where(P.size_bottom_over_top >= OBLIQUE_RATIO, "oblique",
                     np.where(P.size_bottom_over_top.isna(), "unknown", "near-nadir"))
for r in (1.3, 2.0):                                    # does the view label depend on the threshold?
    P[f"view_at_{r}"] = np.where(P.size_bottom_over_top >= r, "oblique", "near-nadir")
P.to_csv(OUT / "visdrone_altitude_proxies.csv", index=False)
print(P[["split", "seq", "vehicle_boxes", "vehicle_size", "size_bottom_over_top", "scale_group", "view"]].to_string(index=False))
print(f"\nmedian vehicle size = {med:.4f} of image width  |  saved {OUT / 'visdrone_altitude_proxies.csv'}")
```

**Cell 3 — sanity sheet.** First frame of every sequence with its numbers, to catch a broken measurement
(e.g. a sequence with almost no cars). This is a check of the measurement, **not** the evidence: the paper uses the numbers.

```python
# ===== CELL 3: SANITY SHEET (first frame of every sequence with its numbers) =====
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

n = len(P)
cols = 6
fig, axes = plt.subplots(int(np.ceil(n / cols)), cols, figsize=(14, 2.2 * np.ceil(n / cols)), squeeze=False)
for ax in axes.ravel():
    ax.axis("off")
for ax, (_, r) in zip(axes.ravel(), P.iterrows()):
    img = Image.open(sorted((SPLITS[r.split] / "sequences" / r.seq).glob("*.jpg"))[0])
    img.thumbnail((400, 400))
    ax.imshow(img)
    ax.set_title(f"{r.seq}\nsize {r.vehicle_size:.3f} | ratio {r.size_bottom_over_top:.2f}\n{r.scale_group.split(' ')[0]}, {r.view}", fontsize=6)
fig.tight_layout()
fig.savefig(OUT / "sanity_sheet.png", dpi=150)
print("saved", OUT / "sanity_sheet.png")
```

**Cell 4 — combine with the tracking results.** Reads the two per-sequence CSV files and computes the gain
(depth − baseline) per sequence. Saves `per_seq_gain.csv`.

```python
# ===== CELL 4: PER-SEQUENCE TRACKING RESULTS (baseline vs depth) =====
# Make two CSV files with one row per sequence and these columns: seq, HOTA, IDF1, IDSW
# (from TrackEval's per-sequence output of the locked baseline tracker and of the depth tracker; same protocol for both).
BASELINE_CSV = Path(r"D:\VisDrone\altitude_analysis\per_seq_baseline.csv")
DEPTH_CSV = Path(r"D:\VisDrone\altitude_analysis\per_seq_depth.csv")

B = pd.read_csv(BASELINE_CSV)
Dp = pd.read_csv(DEPTH_CSV)
M = P.merge(B, on="seq").merge(Dp, on="seq", suffixes=("_base", "_depth"))
for m in ("HOTA", "IDF1", "IDSW"):
    M[f"d_{m}"] = M[f"{m}_depth"] - M[f"{m}_base"]
M.to_csv(OUT / "per_seq_gain.csv", index=False)
```

**Cell 5 — gain by group, correlation and the figure.** Prints the mean gain per group, a Spearman correlation between
vehicle size and IDF1 gain (with its p-value), and saves `gain_vs_vehicle_size.pdf/.png`.

```python
# ===== CELL 5: GAIN BY GROUP + CORRELATION + FIGURE =====
from scipy.stats import spearmanr

summary = M.groupby(["scale_group", "view"]).agg(sequences=("seq", "count"), d_HOTA=("d_HOTA", "mean"),
                                                 d_IDF1=("d_IDF1", "mean"), d_IDSW=("d_IDSW", "sum")).reset_index()
summary.to_csv(OUT / "gain_by_group.csv", index=False)
print(summary.to_string(index=False))
rho, p = spearmanr(M.vehicle_size, M.d_IDF1)
print(f"\nSpearman: vehicle size vs IDF1 gain  rho = {rho:.2f}, p = {p:.3f}  ({len(M)} sequences)")

fig, ax = plt.subplots(figsize=(3.4, 2.6))
for view, mk in (("oblique", "o"), ("near-nadir", "s"), ("unknown", "x")):
    X = M[M.view == view]
    ax.scatter(X.vehicle_size, X.d_IDF1, marker=mk, s=18, label=view)
ax.axhline(0, color="k", lw=0.6)
ax.set_xlabel("median vehicle size (fraction of image width)")
ax.set_ylabel("IDF1 gain from depth")
ax.legend(fontsize=6, frameon=False)
ax.text(0.02, 0.97, f"Spearman rho = {rho:.2f}, p = {p:.3f}", transform=ax.transAxes, va="top", fontsize=6)
fig.tight_layout()
fig.savefig(OUT / "gain_vs_vehicle_size.pdf")
fig.savefig(OUT / "gain_vs_vehicle_size.png", dpi=300)
```

**Cell 6 — official per-group numbers.** Writes TrackEval "seqmap" files (lists of sequences) for each group. Rerun
TrackEval once per group with these lists, for baseline and depth: those combined scores are the ones to put in the paper,
because they are computed exactly like the main table (Cell 5 averages per sequence, which is only a quick view).

```python
# ===== CELL 6: SEQMAP FILES FOR OFFICIAL PER-GROUP METRICS =====
# TrackEval reports one combined score for a list of sequences ("seqmap"). These files let you rerun TrackEval
# per group, so the group numbers are computed exactly like the main table (not averaged per sequence).
for (split, group), G in P.groupby(["split", "scale_group"]):
    name = f"seqmap_{split}_{group.split(' ')[0]}.txt"
    (OUT / name).write_text("name\n" + "\n".join(G.seq) + "\n")
    print("written", OUT / name, f"({len(G)} sequences)")
```

## What to report

- **Use test-dev for the reported numbers** (val was used for tuning; reporting on it would be biased).
- A table: rows = groups (large-scale / small-scale, and oblique / near-nadir), columns = HOTA, IDF1, ID switches for
  baseline and depth, and the gain. Add the number of sequences per group.
- The scatter plot with the Spearman ρ and p-value.
- Note that test-dev has 17 sequences, so groups are small (≈ 8 each): treat the result as **supporting evidence**, not a
  strong statistical claim, and say so.

**Wording that is safe:** "VisDrone provides no altitude labels. We therefore split the sequences by the median apparent
vehicle size (median car/van box size as a fraction of image width), a proxy for camera distance, and by the ratio of
vehicle size in the bottom vs top third of the image, a proxy for viewing angle (oblique if > 1.5; labels unchanged / changed
at 1.3 and 2.0)." Do **not** write "low-altitude" or metres for VisDrone.

## Files produced (in the OUT folder)

| File | Content |
|---|---|
| `visdrone_altitude_proxies.csv` | per sequence: resolution, frames, vehicle boxes, vehicle size, bottom/top ratio, groups |
| `sanity_sheet.png` | first frame of each sequence with its numbers |
| `per_seq_gain.csv` | per sequence: proxies + baseline / depth metrics + gain |
| `gain_by_group.csv` | mean gain per group |
| `gain_vs_vehicle_size.pdf/.png` | the scatter plot |
| `seqmap_<split>_<group>.txt` | sequence lists for per-group TrackEval runs |

*The code was tested on synthetic VisDrone-format annotations (it recovered the planted sizes and viewing angles correctly);
it has not yet run on the real VisDrone files.*
