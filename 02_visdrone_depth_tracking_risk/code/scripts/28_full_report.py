"""
28_full_report.py  -  one long report of EVERYTHING after the depth-model choice (steps 5-11, 10c, videos), built from the
saved result files: every report table is embedded, every figure is shown (PNG) and linked (PDF), every CSV the reports
point to is linked. Narrative text explains method and decisions; numbers come from the files.

  python scripts/28_full_report.py
Output: results/FULL_REPORT.md + results/report_assets/ (copies of all figures, so the report is self-contained)
"""
import re
import shutil
from datetime import datetime
from pathlib import Path

R = Path("results")
VD = Path(r"D:/VisDrone_Depth")
ASSETS = R / "report_assets"
ASSETS.mkdir(parents=True, exist_ok=True)
OUT = R / "FULL_REPORT.md"
L = []                 # report lines
FIGN = [0]
INDEX = []             # (section, figure count, table count)


def h(level, text):
    L.append("")
    L.append("#" * level + " " + text)
    L.append("")


def p(text):
    L.append(text.strip("\n"))
    L.append("")


def embed_md(path, shift=3, note=None):
    """Embed a saved report: its headings pushed down by `shift`, its title dropped. Returns number of tables."""
    path = Path(path)
    if not path.exists():
        p(f"*(missing: `{path}`)*")
        return 0
    txt = path.read_text(encoding="utf-8", errors="replace")
    lines = txt.splitlines()
    if lines and lines[0].startswith("# "):
        lines = lines[1:]
    out, ntab, in_tab = [], 0, False
    for ln in lines:
        m = re.match(r"^(#+) (.*)", ln)
        if m:
            ln = "#" * min(6, len(m.group(1)) + shift) + " " + m.group(2)
        if ln.startswith("|") and not in_tab:
            ntab += 1
            in_tab = True
        if not ln.startswith("|"):
            in_tab = False
        out.append(ln)
    L.append(f"*Source: `{path.as_posix()}`*" + (f" — {note}" if note else ""))
    L.append("")
    L.extend(out)
    L.append("")
    return ntab


def figures(globs, section, caption_from_name=True):
    """Copy every matching PNG into report_assets and show it; link the PDF and the data CSV if they exist."""
    n = 0
    seen = set()
    for g in globs:
        gp = Path(g)
        found = (Path(gp.anchor).glob(str(gp.relative_to(gp.anchor))) if gp.is_absolute() else Path(".").glob(g))
        for f in sorted(found):
            if f.suffix.lower() != ".png" or f in seen:
                continue
            seen.add(f)
            FIGN[0] += 1
            n += 1
            dst = ASSETS / section / f.name
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(f, dst)
            name = f.stem
            L.append(f"**Figure {FIGN[0]}. `{name}`** ({section})")
            L.append("")
            L.append(f"![{name}]({dst.relative_to(R).as_posix()})")
            extra = []
            pdf = f.with_suffix(".pdf")
            if pdf.exists():
                extra.append(f"PDF: `{pdf.as_posix()}`")
            for data in (f.with_suffix(".csv"), f.parent / "data" / (f.stem + ".csv")):
                if data.exists():
                    extra.append(f"plotted numbers: `{data.as_posix()}`")
            L.append("")
            L.append(f"*Original: `{f.as_posix()}`" + ("; " + "; ".join(extra) if extra else "") + "*")
            L.append("")
    if n == 0:
        p(f"*(no figures found for: {', '.join(globs)})*")
    return n


def csv_links(paths):
    rows = [f"- `{Path(x).as_posix()}`" for x in paths if Path(x).exists()]
    if rows:
        p("Full result files (every row; too long to print here):\n\n" + "\n".join(rows))


def section(title, level, intro, reports=(), figs=(), csvs=(), key=None):
    h(level, title)
    if intro:
        p(intro)
    nt = 0
    for rp in reports:
        if isinstance(rp, tuple):
            nt += embed_md(*rp)
        else:
            nt += embed_md(rp)
    nf = figures(list(figs), key or re.sub(r"[^a-z0-9]+", "_", title.lower())[:40]) if figs else 0
    if csvs:
        csv_links(csvs)
    INDEX.append((title, nf, nt))


def main():
    L.extend([
        "# Depth-aware multi-object tracking and collision-risk detection on VisDrone: full experimental report",
        "",
        "*Steps 5–11 and 10c of the UAV project (Saika), after the depth models were chosen on AerialMetric (that benchmark has its "
        "own report). Every table below is embedded from a saved result file and every figure is the saved figure file; nothing "
        f"is typed by hand. Generated {datetime.now():%Y-%m-%d %H:%M} by `scripts/28_full_report.py`. The reasons behind every "
        "decision, every problem met and every fix are in `VISDRONE_DEPTH_DECISIONS.md` (version history v1–v64).*",
        "",
        "---"])
    h(2, "0. The result in six sentences")
    p("""1. **Depth maps** for all VisDrone val, test-dev and train frames (33,682 frames × 3 models: MoGe-2-Aerial, UniK3D,
   DA3 Mono) were produced without failures and pass all plausibility checks (§2).
2. **On true boxes, depth separates ~80% of neighbouring objects** and is stable from frame to frame (~1%); DA3 Mono with the
   whole box is best, MoGe-2-Aerial weakest (§3).
3. **Depth does not improve Mahdia's ByteTrack + camera-motion compensation (GMC)** in any of three designs, on val or
   test-dev; the published depth-cascade design (DepthMOT / SparseTrack) significantly increases ID switches (§4–5).
4. **Without GMC, depth gives a small, real gain** (test-dev: +0.10 HOTA, +0.19 IDF1 significant, −64 ID switches) — GMC
   already covers most of what depth can do for association (§6).
5. **For collision risk**, the image-plane rule v3 is ~85% false alarms (vehicle pairs) / 71–80% (two-wheeler pairs) in blind
   manual audits; a **depth-difference gate** looked excellent on val but lost 38% of real conflicts on test-dev (§7–8).
6. **A depth range filter** (ignore objects farther than 60 m, MoGe-2-Aerial) removes 26% (val) / 58% (test-dev) of false
   alarms while losing 5% / 11% of real conflicts and beats a depth-free box-size rule — the first depth use that holds on
   both splits (§9).""")
    L.append("---")

    section("1. Setting: data, baseline, protocols", 2,
            """- **Data:** VisDrone2019-MOT val (7 videos, 2,846 frames), test-dev (17 videos, 6,635 frames), train (56 videos, only for
  depth-only checks in steps 5–6 because the detector was trained on it).
- **Baseline (Mahdia, handover A, verified 30 / 30):** YOLO26s detector D04, ByteTrack + GMC (v2G14, locked); plain ByteTrack
  without GMC (v2T11). Re-run on this PC: val main HOTA 51.942 / IDF1 66.661 / 156 ID switches; test-dev 49.562 / 63.074 /
  604 (standard protocol 51.458 / 65.474 / 572) — identical to the handover.
- **Protocols:** *main* (her evaluation: road users, ignore regions) and *standard* VisDrone; TrackEval.
- **Rules:** tune on val only, test-dev once per question; resumable code; every figure from saved results.""")

    section("2. Step 5 — depth maps for every frame", 2,
            """Three depth models chosen on AerialMetric: **MoGe-2-Aerial** (best metric depth), **UniK3D** (metric), **DA3 Mono**
(relative). Saved at 960 px width, float16 (`.npz`), depth 0 = no depth. Quality checks: frame-to-frame flicker, the
"lower in the image = nearer" check, agreement between models, median depth.""",
            reports=[p_ for p_ in sorted(VD.glob("qc/*.md"))],
            figs=[str(VD / "qc" / "**" / "*.png")], key="step5_qc")

    for split in ("val", "train"):
        section(f"3. Step 6 — depth on ground-truth boxes ({split})", 2 if split == "val" else 3,
                """Question: without any tracker, is depth stable over time and does it separate neighbouring objects? Tested on the
true VisDrone boxes: 3 models × 4 box regions (bottom centre, centre, bottom strip, whole box) × raw / smoothed depth;
val first, train as confirmation (never test-dev).""" if split == "val" else "Same analysis on the 56 train videos (confirmation).",
                reports=[VD / "step6" / split / "report.md"],
                figs=[str(VD / "step6" / split / "figures" / "*.png")], key=f"step6_{split}",
                csvs=[*sorted((VD / "step6" / split / "tables").glob("*.csv"))])

    intro7 = {"step7": """**Design v1 — depth in every match.** Matching cost = (1 − IoU) + λ · depth difference (relative, threshold τ);
λ ∈ {0, 0.1, 0.2, 0.3, 0.5}, τ ∈ {0.02, 0.05, 0.10}, DA3 Mono and UniK3D. λ = 0 reproduces Mahdia's tracker exactly.""",
              "step7_v2": """**Design v2 — depth only in ambiguous cases**, frame-normalised depth, track depth from the matched detection;
λ ∈ {0.05, 0.1, 0.2}, τ ∈ {0.1, 0.2, 0.3}.""",
              "step7_v3": """**Design v3 — published depth-cascade matching** (DepthMOT / SparseTrack): objects sorted into K depth levels and
matched level by level; K ∈ {2, 3, 4, 6, 8}; DA3 Mono, UniK3D and SparseTrack's pseudo-depth (no model)."""}
    h(2, "4. Step 7 — depth inside ByteTrack + GMC (val)")
    p("All three designs keep Mahdia's locked settings; only the depth term is added. Each grid starts with a sanity check "
      "(depth off = her tracks byte-for-byte).")
    for k, txt in intro7.items():
        section(f"4.{list(intro7).index(k) + 1} {txt.split('**')[1]}", 3, txt, reports=[R / k / "report.md"],
                figs=[f"results/{k}/figures/*.png"], key=k,
                csvs=[R / k / "grid_val.csv", R / k / "per_sequence_val.csv", R / k / "sanity.csv"])

    section("5. Step 9 — test-dev, once (with GMC)", 2,
            """Each design's val-chosen setting run once on test-dev, compared with Mahdia's tracker re-run on test-dev; paired
bootstrap over the 17 videos (10,000 resamples).""",
            reports=[R / "step9" / "report.md"], figs=["results/step9/figures/*.png"], key="step9",
            csvs=[R / "step9" / "final_testdev.csv", R / "step9" / "per_sequence_testdev.csv", R / "step9" / "bootstrap_testdev.csv"])

    h(2, "6. Step 8a — depth in ByteTrack WITHOUT camera-motion correction")
    p("Question: does depth help when GMC is missing (her plain ByteTrack v2T11)? Same three designs and grids as step 7; "
      "decision rule fixed in advance (gain over more than one video and a smooth pattern → test-dev once).")
    section("6.1 Summary of the three grids (val)", 3, "", reports=[R / "step8a" / "summary.md"], key="step8a")
    for i, k in enumerate(("step8a_v1", "step8a_v2", "step8a_v3"), 2):
        section(f"6.{i} Design v{i - 1} without GMC (val)", 3, "", reports=[R / k / "report.md"],
                figs=[f"results/{k}/figures/*.png"], key=k, csvs=[R / k / "grid_val.csv", R / k / "per_sequence_val.csv"])
    section("6.5 Test-dev, once (without GMC)", 3, "", reports=[R / "step8a_testdev" / "report.md"],
            figs=["results/step8a_testdev/figures/*.png"], key="step8a_testdev",
            csvs=[R / "step8a_testdev" / "final_testdev.csv", R / "step8a_testdev" / "bootstrap_testdev.csv"])

    h(2, "7. Step 10 — collision risk with and without a depth gate")
    p("""Risk is measured in the image plane (VisDrone has no calibration): camera-compensated velocities, time to closest
approach t\\* and distance at closest approach (DCA); a conflict must last ≥ 5 frames. Reference events = the same rule on the
ground-truth tracks. Because the reference shares the image-plane weakness, the deciding test is a **blind manual audit**
(Steinmaßl et al.): clips shown without any depth / gate information, labelled real conflict / no risk / tracking error /
can't tell. Rule history: v1 (too loose, design flaw in the gate) → **v2** (interaction filters, gate at closest approach)
→ **v3** (stricter: larger-object scale, close-now, real motion, track quality, TTC ≤ 1.5 s).""")
    section("7.1 Rule v2 on val (events, gate, reference)", 3, "", reports=[R / "step10" / "val" / "report.md"],
            figs=["results/step10/val/figures/*.png"], key="step10_v2",
            csvs=[R / "step10" / "val" / x for x in ("events_pipeline.csv", "events_reference.csv", "scores.csv")])
    section("7.2 Rule v2 — manual audit (val; Saika + Mahdia)", 3, "", reports=[R / "step10" / "val" / "audit" / "audit_report.md"],
            figs=["results/step10/val/audit/figures/*.png"], key="step10_v2_audit")
    for split in ("val", "test-dev"):
        section(f"7.{3 if split == 'val' else 5} Rule v3 on {split} (events, gate, reference)", 3, "",
                reports=[R / "step10_v3" / split / "report.md"], figs=[f"results/step10_v3/{split}/figures/*.png"],
                key=f"step10_v3_{split}",
                csvs=[R / "step10_v3" / split / x for x in ("events_pipeline.csv", "events_reference.csv", "scores.csv", "filtered_counts.csv")])
        section(f"7.{4 if split == 'val' else 6} Rule v3 — manual audit, vehicle pairs ({split}; Saika + Mahdia)", 3,
                "" if split == "val" else "Gate fixed on val in advance (UniK3D, g = 0.10); success criterion stated in advance.",
                reports=[R / "step10_v3" / split / "audit" / "audit_report.md"],
                figs=[f"results/step10_v3/{split}/audit/figures/*.png"], key=f"step10_v3_{split}_audit")
    for i, split in enumerate(("val", "test-dev"), 7):
        section(f"7.{i} Rule v3 — manual audit, two-wheeler pairs ({split}; Saika only)", 3,
                "Motorcycle / bicycle / tricycle pairs with each other or with pedestrians (left out of the first audits by mistake).",
                reports=[R / "step10_v3" / split / "audit_twowheeler" / "audit_report.md"],
                figs=[f"results/step10_v3/{split}/audit_twowheeler/figures/*.png"], key=f"twowheeler_{split}")

    section("8. Step 10c — ignore far objects (range filter)", 2,
            """Idea of Saika and Mahdia: far objects should not raise alarms. Tested on the **existing** audit labels (no new labelling):
an event is ignored if either object is farther than X m (median whole-box depth over the event; MoGe-2-Aerial main,
UniK3D second) or, as a depth-free comparison, if a box is smaller than Y px. Limit chosen on val (most false alarms
removed with ≤ 10% of real conflicts lost), checked once on test-dev.""",
            reports=[R / "step10_range" / "report.md"], figs=["results/step10_range/figures/*.png"], key="step10c",
            csvs=[R / "step10_range" / "events_with_distance_val.csv", R / "step10_range" / "events_with_distance_test-dev.csv",
                  R / "step10_range" / "scores.csv"])

    section("9. Output videos (snapshots)", 2,
            """Three videos per version (val uav0000137_00458_v; test-dev uav0000355_00001_v, uav0000161_00000_v). Red = conflict,
orange = close interaction. **v3** (no suffix): rule v3, vehicle pairs, larger-object scale — lines to far vehicles,
no motorcycle pairs. **v4**: display like the old pipeline test (mean size, all pairs, per-frame t\\* / gap). **v5 (final)**:
v4 + objects beyond 60 m (MoGe-2-Aerial) grey and ignored. The v4 / v5 display rule itself is not audited.""",
            figs=["results/animations/*_snapshot.png", "results/final/videos/*_snapshot.png"], key="videos")

    section("10. Final summary tables (all main comparisons)", 2, "", reports=[R / "final" / "summary.md"],
            figs=["results/final/figures/*.png"], key="final_summary")

    h(2, "11. Paper tables and figures (Training Guide §18 style)")
    p("Redrawn from the saved results in the paper style (serif, column widths, panel letters, colour-blind safe, CIs). "
      "LaTeX versions: `results/tables/*.tex`.")
    nt = 0
    for t in sorted((R / "tables").glob("*.md")):
        h(3, f"Table: {t.stem}")
        nt += embed_md(t)
    INDEX.append(("11. Paper tables", 0, nt))
    section("11.b Paper figures", 3, "", figs=["results/figures/*.png"], key="paper_figures")

    section("12. Results ledger", 2, "Every paper figure / table and the files it is built from.", reports=[R / "LEDGER.md"], key="ledger")

    h(2, "13. Limitations")
    p("""- Risk is measured in the image plane (no calibration); metric depth from monocular models has ~10–15% error.
- Real conflicts are few (8–37 per audit); confidence intervals are wide; annotator agreement kappa 0.55 (val) / 0.15
  (test-dev); the two-wheeler audits have one annotator.
- The 60 m range filter was chosen on val and checked on test-dev labels that had been looked at before; UAVDT is the clean
  confirmation (Mahdia, step 13).
- Rule v3 measures closeness in the larger object's size (over-sensitive near big vehicles); v4 / v5 change this for the
  video only and are not audited.
- Training Guide deviations kept until packaging: hard-coded paths from step 7 on, no timestamps in step 7–10 logs, no per-run
  metadata in steps 7–10 (environment recorded afterwards).""")

    h(2, "Appendix — what this report contains")
    L.append("| Section | Figures | Embedded tables |")
    L.append("|---|---|---|")
    for t, nf, ntt in INDEX:
        L.append(f"| {t} | {nf} | {ntt} |")
    L.append(f"| **total** | **{FIGN[0]}** | **{sum(x[2] for x in INDEX)}** |")
    OUT.write_text("\n".join(L) + "\n", encoding="utf-8")
    print(f"{OUT}: {FIGN[0]} figures, {sum(x[2] for x in INDEX)} tables, {len(L)} lines; assets in {ASSETS}")
    missing = [l for l in L if l.startswith("*(missing") or l.startswith("*(no figures")]
    print(f"missing items: {len(missing)}")
    for m in missing:
        print("  ", m)
    print("FULL REPORT DONE")


if __name__ == "__main__":
    main()
