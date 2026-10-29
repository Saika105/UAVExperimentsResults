"""Unpack every archive that passed `verify` into DATA_ROOT/<short name>/ (one folder per archive).

Usage:  python run.py unpack
Resume: finished archives have _UNPACKED_OK.txt and are skipped; an interrupted one skips files already fully written.
"""
import json
import shutil
import tarfile
import time
import zipfile
from pathlib import Path

import config
from common import atomic_write_json, load_yaml, log, now


def free_gb(p):
    return shutil.disk_usage(p).free / 1e9


def folder_gb(p):
    return sum(f.stat().st_size for f in p.rglob("*") if f.is_file()) / 1e9


def count_files(p):
    return sum(1 for f in p.rglob("*") if f.is_file() and f.name != "_UNPACKED_OK.txt")


def main():
    check = config.RESULTS_ROOT / "checks" / "download_check.json"
    if not check.exists():
        raise SystemExit("run `python run.py verify` first")
    rows = json.loads(check.read_text())["archives"]
    expected = load_yaml(config.CONFIGS / "data.yaml")["expected_files"]
    config.DATA_ROOT.mkdir(parents=True, exist_ok=True)
    report = []
    for r in rows:
        short = r["short"]
        if r["status"] != "OK":
            log(f"{short}: NOT unpacked (download check: {r['status']})")
            continue
        src, dest = Path(r["path"]), config.DATA_ROOT / short
        marker = dest / "_UNPACKED_OK.txt"
        if not marker.exists():
            need = 4 * src.stat().st_size / 1e9 + 5          # rough upper bound (.xz expands ~3x) + 5 GB margin
            if free_gb(config.DATA_ROOT) < need:
                log(f"{short}: STOPPED - needs ~{need:.0f} GB free, only {free_gb(config.DATA_ROOT):.0f} GB")
                continue
            dest.mkdir(parents=True, exist_ok=True)
            log(f"{short}: unpacking {src.name} ({src.stat().st_size / 1e9:.2f} GB)")
            t0, n_new, n_skip = time.time(), 0, 0
            if src.suffix == ".zip":
                with zipfile.ZipFile(src) as z:
                    for info in z.infolist():
                        target = dest / info.filename
                        if not info.is_dir() and target.exists() and target.stat().st_size == info.file_size:
                            n_skip += 1
                            continue
                        z.extract(info, dest)
                        n_new += 1
            else:
                with tarfile.open(src, "r:*") as tf:
                    for m in tf:
                        target = dest / m.name
                        if m.isfile() and target.exists() and target.stat().st_size == m.size:
                            n_skip += 1
                            continue
                        try:
                            tf.extract(m, dest, filter="data")   # safe extraction where Python supports it
                        except TypeError:
                            tf.extract(m, dest)
                        n_new += 1
                        if n_new % 1000 == 0:
                            log(f"  {n_new} files, {time.time() - t0:.0f} s")
            marker.write_text(f"unpacked from {src} on {now()}\n")
            log(f"  done: {n_new} written, {n_skip} already there, {time.time() - t0:.0f} s")
        n = count_files(dest)
        report.append(dict(archive=short, files=n, expected=expected.get(short), match=n == expected.get(short),
                           unpacked_gb=round(folder_gb(dest), 2)))
    atomic_write_json(config.RESULTS_ROOT / "checks" / "unpack_report.json", dict(checked=now(), archives=report))
    print(f"\n{'archive':16s} {'files':>7s} {'expected':>9s} {'GB':>7s}")
    for x in report:
        print(f"{x['archive']:16s} {x['files']:7d} {str(x['expected']):>9s} {x['unpacked_gb']:7.2f}  {'OK' if x['match'] else 'CHECK'}")
    print(f"\nfree space left: {free_gb(config.DATA_ROOT):.0f} GB")


if __name__ == "__main__":
    main()
