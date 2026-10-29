"""Smoke-test queue runner: one subprocess per model (GPU memory fully released between models), retries,
lock file, --status / --list / --only (Training Guide §3, §4, §10).

Usage:  python run.py smoke                 all models (skips finished ones)
        python run.py smoke --only moge2,da3_mono
        python run.py smoke --redo moge2    delete moge2's smoke result and run it again
        python run.py smoke --status        progress of every model, nothing is run
        python run.py smoke --list          the registry
"""
import json
import os
import shutil
import subprocess
import time

import numpy as np

import config
from common import FileLock, atomic_write_json, atomic_write_text, load_yaml, log, now, read_jsonl
from models.registry import load_registry

SMOKE_DIR = config.SCRATCH_ROOT / "smoke"


def pin_items():
    """Seeded random smoke images, one per scene folder where possible; saved once and reused (Training Guide §23)."""
    import pandas as pd
    path = SMOKE_DIR / "smoke_items.json"
    idx = config.RESULTS_ROOT / "index" / "sample_index.csv"
    if path.exists():
        pinned = json.loads(path.read_text())
        if idx.exists():                                   # same images, but take each mask from the latest index
            I = pd.read_csv(idx, keep_default_na=False)
            masks = {f"{r.subset}/{r.rel_dir}": r["mask"] for _, r in I.iterrows()}
            changed = 0
            for it in pinned["items"]:
                if it["item"] in masks and masks[it["item"]] != it.get("mask", ""):
                    it["mask"] = masks[it["item"]]
                    changed += 1
            if changed:
                atomic_write_json(path, pinned)
                log(f"updated the mask of {changed} pinned smoke images from the latest sample index")
        return pinned["items"]
    scfg = load_yaml(config.CONFIGS / "smoke.yaml")
    if not idx.exists():
        raise SystemExit("run `python run.py index` first (the smoke images are picked from the sample index)")
    I = pd.read_csv(idx, keep_default_na=False)
    I = I[(I.image != "") & (I.depth != "") & (I.error == "")]
    rng = np.random.default_rng(scfg["seed"])
    items = []
    for subset, n in scfg["per_subset"].items():
        X = I[I.subset == subset]
        scenes = list(X.scene.unique())
        rng.shuffle(scenes)
        picked = [X[X.scene == sc].sample(1, random_state=int(rng.integers(1e9))).index[0] for sc in scenes[:n]]
        if len(picked) < n:                                             # fewer scenes than images wanted
            rest = X.drop(index=picked)
            picked += list(rest.sample(min(n - len(picked), len(rest)), random_state=int(rng.integers(1e9))).index)
        for i in picked:
            r = I.loc[i]
            items.append(dict(item=f"{subset}/{r.rel_dir}", subset=subset, scene=r.scene, image=r.image,
                              depth=r.depth, meta=r.meta, mask=r["mask"]))
    atomic_write_json(path, dict(created=now(), seed=scfg["seed"], per_subset=scfg["per_subset"],
                                 method="seeded random, one image per scene folder where possible", items=items))
    log(f"pinned {len(items)} smoke images -> {path}")
    return items


def model_state(name, n_items):
    res = SMOKE_DIR / name / "result.json"
    if res.exists():
        r = json.loads(res.read_text())
        return r["status"], r
    n = len({x["item"] for x in read_jsonl(SMOKE_DIR / name / "records.partial.jsonl")})
    return (f"partial {n}/{n_items}" if n else "pending"), None


def status(reg, n_items):
    print(f"{'model':26s} {'status':12s} {'img':>5s} {'ms':>7s} {'corr':>6s} {'AbsRel(al.)':>11s} {'GT/pred':>8s}  flags / notes")
    for name, e in reg.items():
        if e.get("test_only"):
            continue
        st, r = model_state(name, n_items)
        s = (r or {}).get("summary", {})
        f = lambda k, fmt: (fmt.format(s[k]) if s.get(k) is not None else "-")
        why = "; ".join(s.get("flags", []) + s.get("notes", []))
        if r and r["status"] in ("load_failed", "skipped"):
            why = (r["meta"].get("error") or r["meta"].get("reason") or "").strip().splitlines()[-1][:110]
        print(f"{name:26s} {st:12s} {f('n_ok', '{}'):>5s} {f('ms_median', '{:.0f}'):>7s} {f('corr', '{:.2f}'):>6s} "
              f"{f('aligned_absrel', '{:.3f}'):>11s} {f('scale_gt_over_pred', '{:.2f}'):>8s}  {why}")


def write_report(reg, n_items):
    import pandas as pd
    rows = []
    for name, e in reg.items():
        if e.get("test_only"):
            continue
        st, r = model_state(name, n_items)
        s = (r or {}).get("summary", {})
        m = (r or {}).get("meta", {})
        rows.append(dict(model=name, label=e["label"], kind=e["kind"], status=st, images_ok=s.get("n_ok"),
                         ms_median=s.get("ms_median"), peak_vram_gb=m.get("peak_vram_gb"), corr=s.get("corr"),
                         aligned_absrel=s.get("aligned_absrel"), aligned_delta1=s.get("aligned_delta1"),
                         raw_absrel=s.get("raw_absrel"), scale_gt_over_pred=s.get("scale_gt_over_pred"),
                         flags="; ".join(s.get("flags", [])), notes="; ".join(s.get("notes", [])),
                         error=((m.get("error") or m.get("reason") or "").strip().splitlines() or [""])[-1][:200],
                         revisions=json.dumps(m.get("revisions", {}))))
    df = pd.DataFrame(rows)
    atomic_write_text(SMOKE_DIR / "smoke_summary.csv", df.to_csv(index=False))
    counts = df.status.value_counts().to_dict()
    try:
        table = df.drop(columns=["revisions"]).to_markdown(index=False, floatfmt=".3f")
    except ImportError:                                   # to_markdown needs the 'tabulate' package
        table = df.drop(columns=["revisions"]).to_string(index=False)
    md = [f"# Smoke test report ({now()})", "", f"{n_items} images per model. Status counts: {counts}", "", table]
    atomic_write_text(SMOKE_DIR / "smoke_report.md", "\n".join(md))
    return df


def run_one(e, attempt_log):
    py = config.PYTHONS[e["env"]]
    if not os.path.exists(py):
        out = SMOKE_DIR / e["name"]
        out.mkdir(parents=True, exist_ok=True)
        atomic_write_json(out / "result.json", dict(model=e["name"], label=e["label"], kind=e["kind"], status="load_failed",
                                                    summary={}, records=[], entry=e,
                                                    meta=dict(time=now(), error=f"Python for env '{e['env']}' not found: {py} (set it in .env)")))
        return
    with open(attempt_log, "a", encoding="utf-8") as f:
        f.write(f"\n===== {now()} start {e['name']} with {py}\n")
        f.flush()
        subprocess.run([py, "-u", "-m", "eval.smoke", "--model", e["name"]], cwd=config.REPO, stdout=f,
                       stderr=subprocess.STDOUT, env={**os.environ, "PYTHONPATH": str(config.REPO), "MPLBACKEND": "Agg",
                                                      "PYTHONIOENCODING": "utf-8"})


def main(only=None, redo=None, show_status=False, show_list=False):
    reg = load_registry()
    if show_list:
        for n, e in reg.items():
            print(f"{n:26s} {e['kind']:20s} env={e['env']:8s} {e['source']:8s} {e.get('status', '')}")
        return
    scfg = load_yaml(config.CONFIGS / "smoke.yaml")
    SMOKE_DIR.mkdir(parents=True, exist_ok=True)
    items = pin_items()
    if show_status:
        return status(reg, len(items))
    names = [n.strip() for n in only.split(",")] if only else [n for n, e in reg.items() if not e.get("test_only")]
    unknown = [n for n in names if n not in reg]
    if unknown:
        raise SystemExit(f"unknown model(s): {unknown}")
    for n in (redo.split(",") if redo else []):
        shutil.rmtree(SMOKE_DIR / n.strip(), ignore_errors=True)
        log(f"{n}: old smoke result deleted (--redo)")
    (config.LOG_ROOT / "smoke").mkdir(parents=True, exist_ok=True)
    with FileLock(SMOKE_DIR / ".runner.lock"):
        t_all = time.time()
        for i, name in enumerate(names, 1):
            e = reg[name]
            for attempt in range(1 + int(scfg["retries"])):
                st, _ = model_state(name, len(items))
                if st in ("passed", "flagged", "skipped"):
                    break
                if st == "load_failed" and attempt > 0:
                    break
                if st == "load_failed":                         # first visit after an earlier failed load: try again
                    (SMOKE_DIR / name / "result.json").unlink()
                log(f"[{i}/{len(names)}] {name} (attempt {attempt + 1}) ...")
                t0 = time.time()
                run_one(e, config.LOG_ROOT / "smoke" / f"{name}.log")
                st, _ = model_state(name, len(items))
                log(f"[{i}/{len(names)}] {name}: {st} in {time.time() - t0:.0f} s   (log: logs/smoke/{name}.log)")
        log(f"all done in {(time.time() - t_all) / 60:.1f} min")
    print()
    status(reg, len(items))
    write_report(reg, len(items))
    print(f"\nreport: {SMOKE_DIR / 'smoke_report.md'}\ntable : {SMOKE_DIR / 'smoke_summary.csv'}")
