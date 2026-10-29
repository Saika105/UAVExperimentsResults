"""Build the sample index and check every sample on the real files (Training Guide §23).

Usage:  python run.py index
Finds every sample (folder with image + depth.npy + meta.json), matches the moving-object masks, and records per
sample: photo vs depth size, intrinsics present, % valid ground truth, % "no depth" placeholders, % real depth
beyond max_depth_m, depth range, mask size / coverage.
Writes: RESULTS_ROOT/index/sample_index.csv (atomic) - every later stage reads it
        RESULTS_ROOT/index/data_check_report.txt - short summary to send to Claude
Resume: one JSON line per checked sample in sample_check.partial.jsonl; checked samples are skipped
"""
import json
import re
import time

import numpy as np

import config
from common import append_jsonl, atomic_write_text, load_yaml, log, now, read_jsonl

IMG_EXT = (".jpg", ".jpeg", ".png")
MASK_EXT = (".png", ".jpg", ".jpeg", ".bmp", ".tif", ".tiff", ".npy")
HEX40 = re.compile(r"[0-9a-fA-F]{40}")


def find_samples():
    rows = []
    for subset in ("oblique", "decoupled"):
        root = config.DATA_ROOT / f"{subset}_norm"
        if not root.exists():
            log(f"{subset}: not unpacked yet - skipped")
            continue
        for meta in sorted(root.rglob("meta.json")):
            d = meta.parent
            img = next((p for p in d.iterdir() if p.stem == "image" and p.suffix.lower() in IMG_EXT), None)
            rel = d.relative_to(root)
            rows.append(dict(subset=subset, scene=rel.parts[-2] if len(rel.parts) >= 2 else "", sid=d.name,
                             rel_dir=str(rel).replace("\\", "/"), image=str(img) if img else "",
                             depth=str(d / "depth.npy") if (d / "depth.npy").exists() else "", meta=str(meta), mask=""))
    return rows


def match_masks(rows):
    report = {}
    for subset in ("oblique", "decoupled"):
        mroot = config.DATA_ROOT / f"{subset}_masks"
        sub = [i for i, r in enumerate(rows) if r["subset"] == subset]
        if not mroot.exists() or not sub:
            continue
        ids = [rows[i]["sid"] for i in sub]
        by_id = {rows[i]["sid"]: i for i in sub if ids.count(rows[i]["sid"]) == 1}
        by_scene_id = {(rows[i]["scene"], rows[i]["sid"]): i for i in sub}
        files = sorted(p for p in mroot.rglob("*") if p.is_file() and p.suffix.lower() in MASK_EXT)
        matched, unmatched = 0, []
        for p in files:
            # mask folders are called "<scene>-mask" (checked on the real files, 2026-10-25): strip that suffix
            parts = [re.sub(r"[-_]mask$", "", x, flags=re.IGNORECASE) for x in p.relative_to(mroot).with_suffix("").parts]
            hit = None
            if len(parts) >= 2:
                hit = by_scene_id.get((parts[-2], parts[-1]))                 # scene/id.png
            if hit is None and len(parts) >= 3:
                hit = by_scene_id.get((parts[-3], parts[-2]))                 # scene/id/mask.png
            for cand in [parts[-1]] + parts[:-1][::-1] + HEX40.findall("/".join(parts)):
                if hit is None and cand in by_id:
                    hit = by_id[cand]
            if hit is None:
                unmatched.append(str(p.relative_to(mroot)))
            else:
                rows[hit]["mask"] = str(p)
                matched += 1
        report[subset] = dict(mask_files=len(files), matched=matched, unmatched=len(unmatched),
                              example_files=[str(p.relative_to(mroot)) for p in files[:3]], example_unmatched=unmatched[:5])
    return report


def check(r, max_d, placeholder):
    import cv2
    from PIL import Image
    out = dict(subset=r["subset"], rel_dir=r["rel_dir"], mask_file=r["mask"], error="")
    try:
        if r["image"]:
            with Image.open(r["image"]) as im:
                out["img_w"], out["img_h"] = im.size
        if r["depth"]:
            g = np.load(r["depth"]).astype(np.float32).squeeze()
            out["dep_h"], out["dep_w"] = g.shape[:2]
            fin = np.isfinite(g) & (g > 0)
            ok = fin & (g <= max_d)
            n = g.size
            out.update(valid_pct=100 * ok.sum() / n, placeholder_pct=100 * (fin & (g >= placeholder)).sum() / n,
                       beyond_max_pct=100 * (fin & (g > max_d) & (g < placeholder)).sum() / n)
            if ok.any():
                v = g[ok]
                out.update(gt_min=float(v.min()), gt_med=float(np.median(v)), gt_max=float(v.max()))
        meta = json.loads(open(r["meta"], encoding="utf-8").read())
        K = meta.get("intrinsics")
        out["has_K"] = K is not None and np.array(K, dtype=float).shape == (3, 3)
        if r["mask"]:
            m = np.load(r["mask"]) if r["mask"].endswith(".npy") else cv2.imread(r["mask"], cv2.IMREAD_UNCHANGED)
            m = np.asarray(m).squeeze()
            if m.ndim == 3:
                m = m.max(axis=2)
            out["mask_h"], out["mask_w"] = m.shape[:2]
            out["mask_on_pct"] = 100 * float((m > 0).mean())
    except Exception as e:
        out["error"] = f"{type(e).__name__}: {e}"[:300]
    return out


def main():
    import pandas as pd
    dcfg = load_yaml(config.CONFIGS / "data.yaml")
    max_d, placeholder = float(dcfg["max_depth_m"]), float(dcfg["placeholder_m"])
    out_dir = config.RESULTS_ROOT / "index"
    rows = find_samples()
    if not rows:
        raise SystemExit(f"no samples under {config.DATA_ROOT} - run `python run.py unpack` first")
    mask_report = match_masks(rows)
    part = out_dir / "sample_check.partial.jsonl"
    # a sample is re-checked only if it was never checked or its matched mask changed since
    done = {(d["subset"], d["rel_dir"], d.get("mask_file", "")) for d in read_jsonl(part)}
    todo = [r for r in rows if (r["subset"], r["rel_dir"], r["mask"]) not in done]
    log(f"{len(rows)} samples, {len(todo)} to check ({len(done)} already checked)")
    t0 = time.time()
    for k, r in enumerate(todo, 1):
        append_jsonl(part, check(r, max_d, placeholder))
        if k % 200 == 0 or k == len(todo):
            log(f"  {k}/{len(todo)} ({time.time() - t0:.0f} s)")
    C = pd.DataFrame(read_jsonl(part)).drop_duplicates(["subset", "rel_dir"], keep="last").drop(columns=["mask_file"], errors="ignore")
    I = pd.DataFrame(rows).merge(C, on=["subset", "rel_dir"], how="left")
    I["size_match"] = (I.img_h == I.dep_h) & (I.img_w == I.dep_w)
    I["mask_size_ok"] = I["mask"].eq("") | ((I.mask_h == I.dep_h) & (I.mask_w == I.dep_w))
    atomic_write_text(out_dir / "sample_index.csv", I.to_csv(index=False))

    L = [f"DATA CHECK REPORT  {now()}  (max_depth_m={max_d:g}, placeholder_m={placeholder:g})"]
    for subset, exp in dcfg["expected_samples"].items():
        X = I[I.subset == subset]
        if not len(X):
            L.append(f"\n[{subset}] not unpacked")
            continue
        mm = X[~X.size_match]
        L += [f"\n[{subset}] samples {len(X)} (expected {exp}) -> {'OK' if len(X) == exp else 'MISMATCH'}",
              f"  scenes: {X.scene.nunique()}",
              f"  missing image: {(X.image == '').sum()} | missing depth: {(X.depth == '').sum()} | read errors: {(X.error.fillna('') != '').sum()}",
              f"  intrinsics present: {int(X.has_K.fillna(False).sum())}/{len(X)}",
              f"  image vs depth size differ: {len(mm)} samples" + (f" in scenes {mm.scene.value_counts().to_dict()}" if len(mm) else "")]
        if len(mm):
            e = mm.iloc[0]
            L.append(f"    example: image {e.img_w:.0f}x{e.img_h:.0f}  depth {e.dep_w:.0f}x{e.dep_h:.0f}  ({e.rel_dir})")
            L.append(f"    depth/image width ratio (most common): {(mm.dep_w / mm.img_w).round(3).value_counts().head(5).to_dict()}")
        L += [f"  valid GT %   : median {X.valid_pct.median():.1f} | min {X.valid_pct.min():.1f}",
              f"  placeholder %: median {X.placeholder_pct.median():.1f} | max {X.placeholder_pct.max():.1f} | samples with any: {(X.placeholder_pct > 0).sum()}",
              f"  real depth beyond {max_d:g} m: samples with any {(X.beyond_max_pct > 0).sum()} | max {X.beyond_max_pct.max():.2f}% of an image",
              f"  GT range (valid): {X.gt_min.min():.1f} - {X.gt_max.max():.1f} m | median of medians {X.gt_med.median():.1f} m",
              f"  masks matched: {(X['mask'] != '').sum()} | mask size wrong: {(~X.mask_size_ok).sum()} | mean moving-object area {X.mask_on_pct.mean():.2f}%",
              f"  mask matching: {mask_report.get(subset)}"]
    L.append("\nmeta.json keys (first sample): " + str(list(json.loads(open(I.meta.iloc[0], encoding="utf-8").read()).keys())))
    meta_dir = config.DATA_ROOT / "decoupled_meta"
    if meta_dir.exists():
        L.append("\ndecoupled metadata files (first 20):")
        L += ["  " + str(p.relative_to(meta_dir)) for p in sorted(meta_dir.rglob("*")) if p.is_file() and p.name != "_UNPACKED_OK.txt"][:20]
    txt = "\n".join(L)
    atomic_write_text(out_dir / "data_check_report.txt", txt)
    print(txt)


if __name__ == "__main__":
    main()
