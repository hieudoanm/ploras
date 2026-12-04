"""Convert PDFs in ``01-pdf/`` to TEI XML in ``02-tei/`` with GROBID.

Needs a running GROBID server (default http://localhost:8070). Start one with
``./01_pdf_tei.sh``, which also runs this script, or manually:

    docker run -d --rm --init --ulimit core=0 -p 8070:8070 grobid/grobid:0.9.1-crf

Usage:
    uv run 01_pdf_tei.py
"""

import sys
import time
from pathlib import Path

from grobid_client.grobid_client import GrobidClient, ServerUnavailableException

PDF_DIR = Path(__file__).with_name("01-pdf")
TEI_DIR = Path(__file__).with_name("02-tei")
SERVICE = "processFulltextDocument"


def log(message):
    print(message, flush=True)


def tei_path(pdf_path):
    return TEI_DIR / f"{pdf_path.stem}.tei.xml"


def pdfs():
    if not PDF_DIR.is_dir():
        return []
    return sorted(PDF_DIR.glob("*.pdf"))


def convert_one(client, pdf_path):
    started = time.time()
    _, status, tei = client.process_pdf(SERVICE, str(pdf_path), consolidate_header=True)
    elapsed = time.time() - started
    if status != 200 or not tei:
        return status, None, elapsed
    out_path = tei_path(pdf_path)
    out_path.write_text(tei, encoding="utf-8")
    return status, out_path, elapsed


def main():
    TEI_DIR.mkdir(parents=True, exist_ok=True)
    log(f"Input PDFs: {PDF_DIR}")
    log(f"Output TEI: {TEI_DIR}")

    all_pdfs = pdfs()
    if not all_pdfs:
        log(f"No PDFs found in {PDF_DIR}")
        return

    todo = [pdf for pdf in all_pdfs if not tei_path(pdf).exists()]
    skipped = len(all_pdfs) - len(todo)
    log(
        f"Found {len(all_pdfs)} PDF(s): {skipped} already converted, {len(todo)} to process"
    )
    if not todo:
        log("Nothing to do")
        return

    log("Connecting to GROBID...")
    try:
        client = GrobidClient()
    except ServerUnavailableException as exc:
        log(f"GROBID server unavailable: {exc}")
        sys.exit(1)

    total = len(todo)
    log(f"GROBID is up; processing {total} PDF(s) one by one")

    start = time.time()
    written = 0
    failed = 0
    for index, pdf_path in enumerate(todo, start=1):
        log(f"[{index}/{total}] processing: {pdf_path.name}")
        status, out_path, elapsed = convert_one(client, pdf_path)
        if out_path is None:
            failed += 1
            log(f"[{index}/{total}] FAILED ({status}) after {elapsed:.1f}s")
        else:
            written += 1
            size = out_path.stat().st_size
            log(
                f"[{index}/{total}] wrote {out_path.name} ({size} bytes, {elapsed:.1f}s)"
            )

    elapsed = time.time() - start
    log(
        f"Done: {written} written, {failed} failed, {skipped} skipped in {elapsed:.1f}s"
    )
    if failed:
        sys.exit(1)


if __name__ == "__main__":
    main()
