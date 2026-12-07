#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.10"
# dependencies = ["requests"]
# ///
"""Download OpenNeuro dataset snapshots into ./dataset/<name>/.

Each dataset has a manifest/<name>.json generated from the OpenNeuro
GraphQL API (see AGENTS.md) listing every file with its versioned S3
URL. Files that already exist with a matching size are skipped, so
re-running resumes an interrupted download.

Datasets:
    arc   ds004884 v1.0.2 — Aphasia Recovery Cohort (~293 GB)
    soop  ds004889 v1.1.2 — Stroke Outcome Optimization Project (~72 GB)

Usage:
    ./download.py --dataset arc            # everything (~293 GB)
    ./download.py --dataset soop           # everything (~72 GB)
    ./download.py --match sub-M2001        # subset by path substring
    ./download.py --workers 16
"""

import argparse
import json
import os
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

import requests

HERE = Path(__file__).resolve().parent
DATASETS = {
    "arc": ("manifest/arc.json", HERE / "dataset" / "arc"),
    "soop": ("manifest/soop.json", HERE / "dataset" / "soop"),
}


def load_manifest(name: str) -> tuple[list[dict], Path]:
    manifest_name, out_dir = DATASETS[name]
    manifest = json.loads((HERE / manifest_name).read_text())
    return manifest["files"], out_dir


def fetch_one(entry: dict, out_dir: Path) -> tuple[str, str, int]:
    """Download one file to a .part sibling, then rename into place."""
    rel = entry["path"]
    dest = out_dir / rel
    want = entry["size"]

    if dest.exists() and dest.stat().st_size == want:
        return rel, "skip", want

    dest.parent.mkdir(parents=True, exist_ok=True)
    part = dest.with_name(dest.name + ".part")
    have = part.stat().st_size if part.exists() else 0
    if have == want:
        os.replace(part, dest)
        return rel, "ok", want
    if have > want:
        part.unlink()
        have = 0
    try:
        headers = {"Range": f"bytes={have}-"} if have else {}
        with requests.get(
            entry["url"], stream=True, timeout=120, headers=headers
        ) as r:
            if have and r.status_code == 200:
                have = 0  # server ignored Range — restart from scratch
            r.raise_for_status()
            mode = "ab" if have and r.status_code == 206 else "wb"
            with open(part, mode) as fh:
                for chunk in r.iter_content(chunk_size=1 << 20):
                    fh.write(chunk)
        if part.stat().st_size != want:
            return rel, f"size-mismatch ({part.stat().st_size}!={want})", want
        os.replace(part, dest)
        return rel, "ok", want
    except requests.RequestException as e:
        return rel, f"error: {e}", want


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument(
        "--dataset",
        choices=sorted(DATASETS),
        default="arc",
        help="which snapshot to fetch (default: arc)",
    )
    ap.add_argument("--dir", type=Path, help="output dir (overrides dataset default)")
    ap.add_argument("--match", help="only fetch paths containing this substring")
    ap.add_argument("--workers", type=int, default=8)
    args = ap.parse_args()

    files, default_dir = load_manifest(args.dataset)
    out_dir = args.dir or default_dir
    if args.match:
        files = [f for f in files if args.match.lower() in f["path"].lower()]
    total = sum(f["size"] for f in files)
    print(
        f"{len(files)} files, {total / 1e9:.1f} GB -> {out_dir}",
        file=sys.stderr,
    )

    done = ok = skipped = 0
    fetched = 0
    t0 = time.time()
    with ThreadPoolExecutor(max_workers=args.workers) as ex:
        futures = [ex.submit(fetch_one, f, out_dir) for f in files]
        for fut in as_completed(futures):
            rel, status, size = fut.result()
            done += 1
            if status == "ok":
                ok += 1
                fetched += size
            elif status == "skip":
                skipped += 1
            else:
                print(f"FAIL {rel}: {status}", file=sys.stderr)
            if done % 200 == 0 or done == len(files):
                rate = fetched / max(time.time() - t0, 1) / 1e6
                print(
                    f"[{done}/{len(files)}] +{fetched / 1e9:.1f} GB "
                    f"({rate:.0f} MB/s) skips={skipped}",
                    file=sys.stderr,
                )

    print(f"done: {ok} fetched, {skipped} skipped, {done - ok - skipped} failed", file=sys.stderr)
    return 0 if done == ok + skipped else 1


if __name__ == "__main__":
    raise SystemExit(main())
