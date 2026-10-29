"""Full benchmark runner (decision log section 20): pin model versions, build image lists, run every model in its
own process (resumable, lock, retries), show progress with ETA, and build the result tables.

Usage:  python run.py pin                 record each model's smoke-tested version -> configs/pinned_revisions.yaml
        python run.py full                run every model (finished ones are skipped; a stopped one continues)
        python run.py full --only moge2   just these models          --redo NAME   delete NAME's result first
        python run.py full --online       allow downloads (normally off: only the cached, smoke-tested versions)
        python run.py full --status       progress, speed and time left
        python run.py report              result tables (main = >= 10% valid GT; ranking also at 5% and 20%)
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

FULL_DIR = config.RESULTS_ROOT / "full"
SMOKE_DIR = config.SCRATCH_ROOT / "smoke"
PIN_FILE = config.CONFIGS / "pinned_revisions.yaml"


def smoke_result(name):
    f = SMOKE_DIR / name / "result.json"
    return json.loads(f.read_text()) if f.exists() else None


def models_to_run(reg):
    names = [n for n, e in reg.items() if not e.get("test_only") and not (e.get("linux_only") and os.name == "nt")]
    speed = {n: ((smoke_result(n) or {}).get("summary", {}).get("ms_median") or 1e9) for n in names}
    return sorted(names, key=lambda n: speed[n])                     # fast models first (setting 10)


# ---------------------------------------------------------------- 1. pin versions (setting 5)
def pin():
    import yaml
    reg = load_registry()
    cached = {}
    try:
        from huggingface_hub import scan_cache_dir
        for repo in scan_cache_dir().repos:
            cached[repo.repo_id] = {rev.commit_hash for rev in repo.revisions}
    except Exception as ex:
        log(f"could not scan the Hugging Face cache ({type(ex).__name__}) - cache check skipped")
    pins, problems = {}, []
    for n, e in reg.items():
        if e.get("test_only"):
            continue
        r = smoke_result(n)
        revs = ((r or {}).get("meta") or {}).get("revisions", {})
        pins[n] = {}
        for repo, sha in revs.items():
            in_cache = sha in cached.get(repo, set()) if cached else None
            pins[n][repo] = dict(commit=sha, in_cache=in_cache)
            if in_cache is False:
                problems.append(f"{n}: {repo} {sha[:10]} is not in the cache")
    PIN_FILE.write_text("# Exact model versions used in the full run = the versions that passed the smoke test\n"
                        f"# written {now()} by `python run.py pin` (Training Guide section 20)\n"
                        + yaml.safe_dump(pins, sort_keys=True), encoding="utf-8")
    print(f"written {PIN_FILE}")
    print("all pinned versions are in the local cache" if not problems else "PROBLEMS:\n  " + "\n  ".join(problems))


# ---------------------------------------------------------------- 2. image lists (settings 1, 4)
def build_items(reg):
    import pandas as pd
    fcfg = load_yaml(config.CONFIGS / "full.yaml")
    item_dir = FULL_DIR / "items"
    item_dir.mkdir(parents=True, exist_ok=True)
    I = pd.read_csv(config.RESULTS_ROOT / "index" / "sample_index.csv", keep_default_na=False)
    I = I[(I.image != "") & (I.depth != "") & (I.error == "")]
    I["valid_pct"] = pd.to_numeric(I.valid_pct, errors="coerce").fillna(0)
    run_min = min([fcfg["min_valid_pct"]] + list(fcfg["sensitivity_valid_pct"]))
    pool = I[I.valid_pct >= run_min]

    def as_items(df):
        return [dict(item=f"{r.subset}/{r.rel_dir}", subset=r.subset, scene=r.scene, image=r.image, depth=r.depth,
                     meta=r.meta, mask=r["mask"], valid_pct=round(float(r.valid_pct), 2)) for _, r in df.iterrows()]
    all_items = as_items(pool)
    rng = np.random.default_rng(fcfg["seed"])
    sub = []
    main_pool = pool[pool.valid_pct >= fcfg["min_valid_pct"]]
    for subset, n in fcfg["subset_per_subset"].items():
        X = main_pool[main_pool.subset == subset]
        per_scene = max(1, int(np.ceil(n / max(1, X.scene.nunique()))))   # spread the subset over all scenes
        parts = [X[X.scene == sc].sample(min(per_scene, int((X.scene == sc).sum())), random_state=int(rng.integers(1e9)))
                 for sc in sorted(X.scene.unique())]
        picked = pd.concat(parts) if parts else X.iloc[:0]
        picked = picked.sample(min(n, len(picked)), random_state=int(rng.integers(1e9)))
        sub.append(picked)
    sub_items = as_items(pd.concat(sub))
    for n in models_to_run(reg):
        f = item_dir / f"{n}.json"
        if f.exists():
            continue                                                     # image lists are pinned once
        items = sub_items if n in fcfg["subset_models"] else all_items
        atomic_write_json(f, dict(created=now(), model=n, rule=f"valid GT >= {run_min}%"
                                  + (" ; seeded 100 + 100 subset spread over scenes" if n in fcfg["subset_models"] else ""),
                                  items=items))
    dropped = len(I) - len(pool)
    log(f"image lists ready: {len(all_items)} images (>= {run_min}% valid GT; {dropped} images below that are not run), "
        f"subset {len(sub_items)} for {fcfg['subset_models']}")


# ---------------------------------------------------------------- 3. run
def state(name):
    out = FULL_DIR / name
    if (out / "result.json").exists():
        r = json.loads((out / "result.json").read_text())
        return r["status"], r
    recs = read_jsonl(out / "records.partial.jsonl")
    if (out / "load_error.json").exists() and not recs:
        return "load_failed", json.loads((out / "load_error.json").read_text())
    return ("partial" if recs else "pending"), recs


def run(only=None, redo=None, online=False):
    reg = load_registry()
    fcfg = load_yaml(config.CONFIGS / "full.yaml")
    if not PIN_FILE.exists():
        raise SystemExit("run `python run.py pin` first")
    build_items(reg)
    names = [n.strip() for n in only.split(",")] if only else models_to_run(reg)
    for n in (redo.split(",") if redo else []):
        shutil.rmtree(FULL_DIR / n.strip(), ignore_errors=True)
        log(f"{n}: old full result deleted (--redo)")
    offline = fcfg["offline"] and not online
    (config.LOG_ROOT / "full").mkdir(parents=True, exist_ok=True)
    with FileLock(FULL_DIR / ".runner.lock"):
        t_all = time.time()
        for i, name in enumerate(names, 1):
            e = reg[name]
            py = config.PYTHONS[e["env"]]
            for attempt in range(1 + int(fcfg["retries"])):
                st, _ = state(name)
                if st in ("done", "incomplete"):
                    break
                log(f"[{i}/{len(names)}] {name} (attempt {attempt + 1}, {'offline' if offline else 'online'}) ...")
                t0 = time.time()
                env = {**os.environ, "PYTHONPATH": str(config.REPO), "MPLBACKEND": "Agg", "PYTHONIOENCODING": "utf-8"}
                if offline:
                    env.update(HF_HUB_OFFLINE="1", TRANSFORMERS_OFFLINE="1")
                with open(config.LOG_ROOT / "full" / f"{name}.log", "a", encoding="utf-8") as f:
                    f.write(f"\n===== {now()} start {name} with {py}\n")
                    f.flush()
                    rc = subprocess.run([py, "-u", "-m", "eval.full", "--model", name], cwd=config.REPO, stdout=f,
                                        stderr=subprocess.STDOUT, env=env).returncode
                st, _ = state(name)
                if rc != 0 and st == "pending":                     # crashed before the first image: keep the reason
                    tail = (config.LOG_ROOT / "full" / f"{name}.log").read_text(encoding="utf-8", errors="replace").splitlines()[-15:]
                    (FULL_DIR / name).mkdir(parents=True, exist_ok=True)
                    atomic_write_json(FULL_DIR / name / "load_error.json",
                                      dict(model=name, meta=dict(time=now(), error="\n".join(tail))))
                    st = "load_failed"
                log(f"[{i}/{len(names)}] {name}: {st} in {(time.time() - t0) / 60:.1f} min   (log: logs/full/{name}.log)")
        log(f"all done in {(time.time() - t_all) / 3600:.1f} h")
    print()
    status()


def status():
    reg = load_registry()
    names = models_to_run(reg)
    total_left = 0.0
    print(f"{'model':26s} {'status':12s} {'images':>13s} {'s/img':>6s} {'left':>8s}")
    for n in names:
        f = FULL_DIR / "items" / f"{n}.json"
        n_items = len(json.loads(f.read_text())["items"]) if f.exists() else 0
        st, r = state(n)
        if st in ("done", "incomplete"):
            done, rate = r["n_records"], None
        elif st == "load_failed":
            done, rate = 0, None
        else:
            recs = r or []
            done = len({x["item"] for x in recs})
            ms = [x["ms"] for x in recs if x.get("ms")]
            rate = (np.median(ms) / 1000 + 0.3) if ms else None              # + ~0.3 s per image for reading and scoring
        if rate is None and st not in ("done", "incomplete"):
            sm = (smoke_result(n) or {}).get("summary", {}).get("ms_median")
            rate = sm / 1000 + 0.3 if sm else None
        left = (n_items - done) * rate if (rate and st not in ("done", "incomplete")) else 0
        total_left += left
        why = ""
        if st == "load_failed":
            why = "  " + ((r.get("meta") or {}).get("error") or "").strip().splitlines()[-1][:90]
        elif st == "incomplete":
            why = f"  {r['n_failed']} failed images"
        print(f"{n:26s} {st:12s} {done:6d}/{n_items:<6d} {('%.2f' % rate) if rate else '-':>6s} "
              f"{('%.1f h' % (left / 3600)) if left else '-':>8s}{why}")
    print(f"\nestimated time left: {total_left / 3600:.1f} h")


# ---------------------------------------------------------------- 4. report
METRICS = ["med_absrel", "aligned_absrel", "raw_absrel", "med_delta1", "aligned_delta1", "raw_delta1",
           "med_rmse", "raw_rmse", "corr", "scale_gt_over_pred", "ms"]


def table(rows_by_model, labels, min_valid):
    import pandas as pd
    out = []
    for n, recs in rows_by_model.items():
        ok = [r for r in recs if not r.get("error") and r.get("valid_pct", 0) >= min_valid]
        for subset in ("oblique", "decoupled"):
            R = [r for r in ok if r["subset"] == subset]
            if not R:
                continue
            row = dict(model=n, label=labels[n], subset=subset, images=len(R))
            for m in METRICS:
                v = [r[m] for r in R if r.get(m) is not None and np.isfinite(r[m])]
                row[m] = (float(np.median(v)) if m in ("scale_gt_over_pred", "ms") else float(np.mean(v))) if v else None
            out.append(row)
    return pd.DataFrame(out)


def report():
    import pandas as pd
    reg = load_registry()
    fcfg = load_yaml(config.CONFIGS / "full.yaml")
    rows, labels, notes = {}, {}, []
    for n in models_to_run(reg):
        st, r = state(n)
        if st in ("done", "incomplete"):
            rows[n] = r["records"]
            labels[n] = r["label"] + (" (subset)" if n in fcfg["subset_models"] else "")
            if st == "incomplete":
                notes.append(f"{n}: INCOMPLETE ({r['n_records']}/{r['n_items']} images)")
        else:
            notes.append(f"{n}: not finished ({st})")
    if not rows:
        raise SystemExit("no finished model yet")
    tdir = FULL_DIR / "tables"
    tdir.mkdir(parents=True, exist_ok=True)
    main_t = table(rows, labels, fcfg["min_valid_pct"])
    atomic_write_text(tdir / "main_results.csv", main_t.to_csv(index=False))
    md = [f"# AerialMetric full benchmark - {now()}", "",
          f"Main results: images with >= {fcfg['min_valid_pct']}% valid ground truth. Mean over images (median for scale and ms).",
          "med_* = scale-only alignment (strict), aligned_* = scale + shift, raw_* = metres as predicted (metric models).",
          "Ranking by med_absrel (lower is better); log-depth models (PXDepth, Pixel-Perfect Depth) have no scale-only score "
          "and are ranked by aligned_absrel in a separate list.", ""] + ([f"- {x}" for x in notes] + [""] if notes else [])
    sens = {}
    for subset in ("oblique", "decoupled"):
        T = main_t[main_t.subset == subset].copy()
        md += [f"## {subset.capitalize()}", ""]
        ranked = T[T.med_absrel.notna()].sort_values("med_absrel")
        cols = ["label", "images", "med_absrel", "med_delta1", "aligned_absrel", "raw_absrel", "raw_delta1", "scale_gt_over_pred", "ms"]
        try:
            md += [ranked[cols].to_markdown(index=False, floatfmt=".3f"), ""]
            other = T[T.med_absrel.isna()].sort_values("aligned_absrel")
            if len(other):
                md += ["Log-depth models (ranked by aligned_absrel):", "", other[cols].to_markdown(index=False, floatfmt=".3f"), ""]
        except ImportError:
            md += [ranked[cols].to_string(index=False), ""]
        # sensitivity of the ranking to the valid-GT threshold (setting 1)
        order = {}
        for t in [fcfg["min_valid_pct"]] + list(fcfg["sensitivity_valid_pct"]):
            Tt = table(rows, labels, t)
            Tt = Tt[(Tt.subset == subset) & Tt.med_absrel.notna()].sort_values("med_absrel")
            order[t] = list(Tt.model)
        base = order[fcfg["min_valid_pct"]]
        line = []
        for t, o in order.items():
            if t == fcfg["min_valid_pct"]:
                continue
            common = [m for m in base if m in o]
            rho = np.corrcoef([base.index(m) for m in common], [o.index(m) for m in common])[0, 1] if len(common) > 2 else float("nan")
            line.append(f"{t}%: rank correlation with the {fcfg['min_valid_pct']}% ranking = {rho:.3f}"
                        + (" (identical order)" if o == base else ""))
        sens[subset] = line
        md += ["Ranking sensitivity to the minimum valid-GT share:", ""] + [f"- {x}" for x in line] + [""]
    atomic_write_text(FULL_DIR / "report.md", "\n".join(md))
    print("\n".join(md))
    print(f"\nreport: {FULL_DIR / 'report.md'}\ntable : {tdir / 'main_results.csv'}")
