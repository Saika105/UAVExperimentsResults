"""Full benchmark for ONE model on its list of images (decision log section 20). Started by the full runner,
one process per model.

Usage:  python -m eval.full --model moge2        (normally via:  python run.py full)
Writes: RESULTS_ROOT/full/<model>/records.partial.jsonl  (one line per finished image - resumable)
        RESULTS_ROOT/full/<model>/result.json            (final, atomic: per-image records + metadata)
        RESULTS_ROOT/full/<model>/preds/<item>.npz        (prediction, float16, longest side 256 px)
Failed images are recorded, not fatal; out-of-memory frees the GPU and continues.
"""
import argparse
import json
import os
import time
import traceback

import config                                    # sets cache folders before torch is imported
from common import append_jsonl, atomic_write_json, load_yaml, log, meta_block, read_jsonl
from eval.metrics import image_stats
from eval.smoke import load_item
from models.registry import build, load_registry

FULL_DIR = config.RESULTS_ROOT / "full"


def main(model):
    import cv2
    import numpy as np
    reg = load_registry()
    e = reg[model]
    fcfg = load_yaml(config.CONFIGS / "full.yaml")
    dcfg = load_yaml(config.CONFIGS / "data.yaml")
    out = FULL_DIR / model
    out.mkdir(parents=True, exist_ok=True)
    if (out / "result.json").exists():
        log(f"{model}: already finished - skipped")
        return
    items = json.loads((FULL_DIR / "items" / f"{model}.json").read_text())["items"]
    extra = dict(n_items=len(items), offline=os.environ.get("HF_HUB_OFFLINE") == "1",
                 pinned=(load_yaml(config.CONFIGS / "pinned_revisions.yaml") or {}).get(model, {}))
    part = out / "records.partial.jsonl"
    done = {r["item"] for r in read_jsonl(part)}
    todo = [it for it in items if it["item"] not in done]
    log(f"{model}: {len(items)} images, {len(todo)} to do | kind={e['kind']} | offline={extra['offline']}")
    import torch
    t0 = time.perf_counter()
    try:
        predict, is_video, notes = build(e)
    except Exception:
        extra["error"] = traceback.format_exc()[-2500:]
        print(extra["error"])
        atomic_write_json(out / "load_error.json", dict(model=model, meta=meta_block(config.REPO, extra)))
        raise SystemExit(2)                                   # no result.json: the runner retries / reports it
    (out / "load_error.json").unlink(missing_ok=True)
    extra["load_s"] = round(time.perf_counter() - t0, 1)
    torch.cuda.reset_peak_memory_stats()
    rng = np.random.default_rng(fcfg["seed"])
    fails, t_start = 0, time.time()
    (out / "preds").mkdir(exist_ok=True)
    for k, it in enumerate(todo, 1):
        rec = dict(item=it["item"], subset=it["subset"], scene=it["scene"], valid_pct=it["valid_pct"], error="")
        try:
            rgb, K, gt, valid = load_item(it, float(dcfg["max_depth_m"]), None)
            torch.cuda.synchronize()
            t1 = time.perf_counter()
            d = predict([rgb], [it["image"]])[0] if is_video else predict(rgb, it["image"], K)
            torch.cuda.synchronize()
            rec["ms"] = round(1000 * (time.perf_counter() - t1), 1)
            d = np.asarray(d, np.float32).squeeze()
            if d.ndim != 2:
                raise ValueError(f"prediction has shape {d.shape}, expected 2-D")
            if d.shape != gt.shape:
                d = cv2.resize(d, (gt.shape[1], gt.shape[0]), interpolation=cv2.INTER_LINEAR)
            rec.update(image_stats(d, gt, valid, e["kind"], rng))
            s = fcfg["pred_save_side"] / max(d.shape)
            small = cv2.resize(np.nan_to_num(d, nan=0, posinf=0, neginf=0), None, fx=s, fy=s, interpolation=cv2.INTER_AREA)
            np.savez_compressed(out / "preds" / (it["item"].replace("/", "__") + ".npz"), pred=small.astype(np.float16))
        except Exception as ex:
            fails += 1
            oom = isinstance(ex, torch.cuda.OutOfMemoryError)
            rec["error"] = ("OUT OF GPU MEMORY: " if oom else "") + traceback.format_exc()[-1200:]
            if oom:
                torch.cuda.empty_cache()
        append_jsonl(part, rec)
        if k % 50 == 0 or k == len(todo) or k <= 3:
            rate = (time.time() - t_start) / k
            log(f"  {k}/{len(todo)} | {rate:.2f} s/image | ETA {rate * (len(todo) - k) / 60:.0f} min | failed {fails}")
        if fails >= fcfg["max_failed_images"]:
            log(f"{model}: {fails} failed images - stopping this model")
            break
    extra["peak_vram_gb"] = round(torch.cuda.max_memory_allocated() / 1e9, 2)
    recs = {r["item"]: r for r in read_jsonl(part)}
    records = [recs[i["item"]] for i in items if i["item"] in recs]
    status = "done" if len(records) == len(items) and fails < fcfg["max_failed_images"] else "incomplete"
    atomic_write_json(out / "result.json", dict(model=model, label=e["label"], kind=e["kind"], status=status,
                                                n_items=len(items), n_records=len(records),
                                                n_failed=sum(1 for r in records if r.get("error")),
                                                records=records, run_notes=dict(notes or {}), entry=e,
                                                meta=meta_block(config.REPO, extra)))
    if status == "done":
        part.unlink(missing_ok=True)
    log(f"{model}: {status} ({len(records)} images, {sum(1 for r in records if r.get('error'))} failed)")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--model", required=True)
    main(ap.parse_args().model)
