"""Check the downloaded AerialMetric archives against the official SHA-256 checksums.

Usage:  python run.py verify
Reads : DOWNLOAD_ROOT (archives anywhere inside), proof/_download_manifest.json
Writes: RESULTS_ROOT/checks/download_check.json (atomic), hash cache (re-hash only if size/date changed)
"""
import hashlib
import json
import time
from pathlib import Path

import config
from common import atomic_write_json, load_yaml, log, now


def find_files(name):
    return [p for p in config.DOWNLOAD_ROOT.rglob(name) if p.is_file()]


def manifest_entries(obj):
    # works for any JSON shape: every dict holding a 64-character SHA-256 gives (file name -> size, sha)
    found = {}

    def walk(o, hint=None):
        if isinstance(o, dict):
            sha = next((v for k, v in o.items() if "sha" in k.lower() and isinstance(v, str) and len(v.strip()) == 64), None)
            if sha:
                name = next((v for k, v in o.items() if k.lower() in ("file", "filename", "file_name", "name", "archive",
                                                                      "path", "local_path", "repo_path") and isinstance(v, str)), hint)
                size = next((v for k, v in o.items() if "size" in k.lower() and isinstance(v, (int, float))), None)
                if name:
                    found[Path(str(name).replace("\\", "/")).name] = (size, sha.strip().lower())
            for k, v in o.items():
                walk(v, k)
        elif isinstance(o, list):
            for v in o:
                walk(v, hint)
    walk(obj)
    return found


def sha256(p, cache, cache_path):
    st = p.stat()
    key = f"{p}|{st.st_size}|{int(st.st_mtime)}"
    if key in cache:
        return cache[key]
    log(f"hashing {p.name} ({st.st_size / 1e9:.2f} GB) ...")
    h, t0 = hashlib.sha256(), time.time()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(16 * 1024 * 1024), b""):
            h.update(chunk)
    cache[key] = h.hexdigest()
    atomic_write_json(cache_path, cache)
    log(f"  done in {time.time() - t0:.0f} s")
    return cache[key]


def main():
    if not config.DOWNLOAD_ROOT.exists():
        raise SystemExit(f"download folder not found: {config.DOWNLOAD_ROOT} (AM_DOWNLOAD_ROOT in .env)")
    archives = load_yaml(config.CONFIGS / "data.yaml")["archives"]
    hits = find_files("_download_manifest.json")
    if not hits:
        raise SystemExit("proof/_download_manifest.json not found - download the 'proof' folder from Drive first")
    raw = json.loads(hits[0].read_text(encoding="utf-8"))
    manifest = manifest_entries(raw)
    if not manifest:
        raise SystemExit("could not read any checksum from the manifest. It starts with: " + str(raw)[:500])
    out_dir = config.RESULTS_ROOT / "checks"
    cache_path = out_dir / "hash_cache.json"
    cache = json.loads(cache_path.read_text()) if cache_path.exists() else {}
    rows = []
    for short, fname in archives.items():
        r = dict(short=short, archive=fname, path="", size_gb=None, size_ok="", sha_ok="", status="")
        found = find_files(fname)
        if not found:
            partial = [p.name for p in config.DOWNLOAD_ROOT.rglob("*") if p.suffix.lower() in (".crdownload", ".part", ".tmp")]
            r["status"] = "MISSING" + (f" (unfinished downloads: {partial[:3]})" if partial
                                       else " - if Drive gave you a .zip of the folder, unzip it first")
        elif len(found) > 1:
            r["status"] = "FOUND SEVERAL COPIES - keep one: " + "; ".join(map(str, found))
        elif fname not in manifest:
            r.update(path=str(found[0]), status="NOT IN MANIFEST - cannot verify")
        else:
            p = found[0]
            m_size, m_sha = manifest[fname]
            r.update(path=str(p), size_gb=round(p.stat().st_size / 1e9, 3))
            r["size_ok"] = "n/a" if m_size is None else ("yes" if int(m_size) == p.stat().st_size else f"NO (manifest {m_size})")
            r["sha_ok"] = "yes" if sha256(p, cache, cache_path) == m_sha else "NO"
            r["status"] = "OK" if r["sha_ok"] == "yes" and r["size_ok"] in ("yes", "n/a") else "BROKEN - download this file again"
        rows.append(r)
    small = {n: bool(find_files(n)) for n in ("_download_manifest.json",)}   # the only small file the code needs
    ok = all(r["status"] == "OK" for r in rows) and all(small.values())
    atomic_write_json(out_dir / "download_check.json", dict(checked=now(), all_ok=ok, archives=rows, small_files=small))
    print(f"\n{'archive':44s} {'GB':>6s}  size  sha256  status")
    for r in rows:
        print(f"{r['archive']:44s} {str(r['size_gb'] or '-'):>6s}  {r['size_ok'] or '-':4s}  {r['sha_ok'] or '-':6s}  {r['status']}")
    print("\nsmall files:", {k: ("yes" if v else "MISSING") for k, v in small.items()})
    print("\nALL GOOD - every archive matches the official checksum." if ok else "\nPROBLEMS - see the status column above.")
    return ok


if __name__ == "__main__":
    main()
