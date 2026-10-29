"""Smoke-test ONE model on the pinned smoke images (Training Guide §10). Started by the runner, one process per model.

Usage:  python -m eval.smoke --model moge2       (normally via:  python run.py smoke)
Writes: SCRATCH_ROOT/smoke/<model>/records.partial.jsonl  (one line per finished image, resumable)
        SCRATCH_ROOT/smoke/<model>/result.json            (final, atomic: summary + per-image records + metadata)
        SCRATCH_ROOT/smoke/<model>/preds/<item>.npz        (prediction, float16, longest side 512, for later checks)
A failed image is recorded and the loop continues; an out-of-memory error frees the GPU and continues.
"""
import argparse
import json
import os
import sys
import time
import traceback
from pathlib import Path

import config                                    # sets HF_HOME / TORCH_HOME / PYTORCH_CUDA_ALLOC_CONF before torch
from common import append_jsonl, atomic_write_json, load_yaml, log, meta_block, read_jsonl
from eval.metrics import image_stats, summarize
from models.registry import build, load_registry

SMOKE_DIR = config.SCRATCH_ROOT / "smoke"


def load_item(it, max_d, max_side):
    import cv2
    import numpy as np
    bgr = cv2.imread(it["image"])
    if bgr is None:
        raise IOError(f"cannot read image {it['image']}")
    rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)
    K = np.array(json.load(open(it["meta"], encoding="utf-8"))["intrinsics"], dtype=np.float64)
    if K[0, 2] <= 2 and K[1, 2] <= 2:
        # AerialMetric stores NORMALIZED intrinsics (fx/W, fy/H, cx/W, cy/H): its own code computes
        # fov_x = 2*atan(0.5/fx). Every camera-using loader expects pixels, so convert here.
        H, W = rgb.shape[:2]
        K = np.diag([W, H, 1.0]) @ K
    if max_side and max(rgb.shape[:2]) > max_side:
        s = max_side / max(rgb.shape[:2])
        rgb = cv2.resize(rgb, None, fx=s, fy=s, interpolation=cv2.INTER_AREA)
        K = K.copy()
        K[:2] *= s
    gt = np.load(it["depth"]).astype(np.float32).squeeze()
    valid = np.isfinite(gt) & (gt > 0) & (gt <= max_d)
    if it.get("mask"):
        m = np.load(it["mask"]) if it["mask"].endswith(".npy") else cv2.imread(it["mask"], cv2.IMREAD_UNCHANGED)
        m = np.asarray(m).squeeze()
        if m.ndim == 3:
            m = m.max(axis=2)
        if m.shape != gt.shape:
            m = cv2.resize(m.astype(np.uint8), (gt.shape[1], gt.shape[0]), interpolation=cv2.INTER_NEAREST)
        valid &= m == 0
    return rgb, K, gt, valid


def resolved_revisions(repos):
    out = {}
    try:
        from huggingface_hub import HfApi
        api = HfApi()
        for r in repos:
            try:
                info = api.dataset_info(r["id"]) if r.get("type") == "dataset" else api.model_info(r["id"])
                out[r["id"]] = info.sha
            except Exception as e:
                out[r["id"]] = f"unknown ({type(e).__name__})"
    except ImportError:
        pass
    return out


def finish(e, out, status, extra, records=(), n_items=0, notes=None, scfg=None):
    summ = summarize(list(records), e["kind"], scfg["flags"], n_items) if scfg else {}
    if status == "done":
        status = "passed" if summ.get("passed") else "flagged"
    res = dict(model=e["name"], label=e["label"], kind=e["kind"], status=status, summary=summ, records=list(records),
               run_notes=dict(notes or {}), entry=e, meta=meta_block(config.REPO, extra))
    atomic_write_json(out / "result.json", res)
    part = out / "records.partial.jsonl"
    if part.exists() and status in ("passed", "flagged"):
        part.unlink()
    log(f"{e['name']}: {status} | {summ.get('flags') or ''} {summ.get('notes') or ''}")


def main(model, crash_after=None):
    import numpy as np
    reg = load_registry()
    if model not in reg:
        raise SystemExit(f"unknown model {model}; see python run.py smoke --list")
    e = reg[model]
    scfg = load_yaml(config.CONFIGS / "smoke.yaml")
    dcfg = load_yaml(config.CONFIGS / "data.yaml")
    out = SMOKE_DIR / model
    out.mkdir(parents=True, exist_ok=True)
    if (out / "result.json").exists():
        log(f"{model}: already finished ({json.loads((out / 'result.json').read_text())['status']}) - skipped")
        return
    items = json.loads((SMOKE_DIR / "smoke_items.json").read_text())["items"]
    extra = dict(n_items=len(items))
    if e.get("linux_only") and os.name == "nt":
        return finish(e, out, "skipped", dict(extra, reason=e.get("status", "Linux only")), n_items=len(items), scfg=scfg)
    part = out / "records.partial.jsonl"
    done = {r["item"] for r in read_jsonl(part)}
    todo = [it for it in items if it["item"] not in done]
    log(f"{model}: {len(items)} images, {len(todo)} to do | kind={e['kind']} | env={e['env']}")
    try:
        import torch
        cuda = torch.cuda.is_available()
    except ImportError:
        torch, cuda = None, False
    if cuda:
        free, total = torch.cuda.mem_get_info()
        extra.update(vram_free_gb=round(free / 1e9, 2), vram_total_gb=round(total / 1e9, 2))
        log(f"GPU {torch.cuda.get_device_name(0)}: {free / 1e9:.1f} of {total / 1e9:.1f} GB free")
        if free / total < 0.7:
            log("WARNING: more than 30% of GPU memory is already used by other programs")
    extra["revisions"] = resolved_revisions(e.get("repos", []))
    notes = {}
    try:
        t0 = time.perf_counter()
        predict, is_video, notes = build(e)
        extra["load_s"] = round(time.perf_counter() - t0, 1)
    except Exception:
        extra["error"] = traceback.format_exc()[-2500:]
        print(extra["error"])
        return finish(e, out, "load_failed", extra, read_jsonl(part), len(items), notes, scfg)
    if cuda:
        torch.cuda.reset_peak_memory_stats()
    rng = np.random.default_rng(scfg["seed"])
    fails = 0
    import cv2
    for k, it in enumerate(todo, 1):
        rec = dict(item=it["item"], subset=it["subset"], scene=it["scene"], error="")
        try:
            rgb, K, gt, valid = load_item(it, float(dcfg["max_depth_m"]), scfg.get("image_max_side"))
            rec["img_shape"], rec["gt_shape"] = list(rgb.shape[:2]), list(gt.shape)
            if cuda:
                torch.cuda.synchronize()
            t0 = time.perf_counter()
            d = predict([rgb], [it["image"]])[0] if is_video else predict(rgb, it["image"], K)
            if cuda:
                torch.cuda.synchronize()
            rec["ms"] = round(1000 * (time.perf_counter() - t0), 1)
            d = np.asarray(d, np.float32).squeeze()
            if d.ndim != 2:
                raise ValueError(f"prediction has shape {d.shape}, expected 2-D")
            rec["pred_shape"] = list(d.shape)
            if d.shape != gt.shape:
                d = cv2.resize(d, (gt.shape[1], gt.shape[0]), interpolation=cv2.INTER_LINEAR)
            rec.update(image_stats(d, gt, valid, e["kind"], rng))
            s = 512 / max(d.shape)
            small = cv2.resize(np.nan_to_num(d, nan=0, posinf=0, neginf=0), None, fx=s, fy=s, interpolation=cv2.INTER_AREA)
            (out / "preds").mkdir(exist_ok=True)
            np.savez_compressed(out / "preds" / (it["item"].replace("/", "__") + ".npz"), pred=small.astype(np.float16))
        except Exception as ex:
            fails += 1
            oom = torch is not None and isinstance(ex, torch.cuda.OutOfMemoryError)
            rec["error"] = ("OUT OF GPU MEMORY: " if oom else "") + traceback.format_exc()[-1200:]
            print(rec["error"])
            if oom:
                torch.cuda.empty_cache()
        append_jsonl(part, rec)
        log(f"  {k}/{len(todo)} {it['item'][:60]} | {rec.get('ms', '-')} ms | corr {rec.get('corr', float('nan')):.2f}"
            + (" | ERROR" if rec["error"] else ""))
        if crash_after and k == crash_after:                    # resume test: die mid-run, leaving a half-written line
            with open(part, "a", encoding="utf-8") as f:
                f.write('{"item": "half-written')
            os._exit(1)
        if fails >= scfg["max_failed_images"]:
            log(f"{model}: {fails} failed images - stopping this model")
            break
    if cuda:
        extra["peak_vram_gb"] = round(torch.cuda.max_memory_allocated() / 1e9, 2)
    recs = {r["item"]: r for r in read_jsonl(part)}             # last record per image wins
    finish(e, out, "done", extra, [recs[i["item"]] for i in items if i["item"] in recs], len(items), notes, scfg)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--model", required=True)
    ap.add_argument("--crash-after", type=int, default=None, help="test only: exit abruptly after N images")
    a = ap.parse_args()
    main(a.model, a.crash_after)
