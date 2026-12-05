"""Download open-access PDFs for the publications listed in ``publications.csv``.

For every publication with a DOI, resolves a PDF link via Unpaywall
(https://unpaywall.org), falling back to OpenAlex (https://openalex.org) and
OpenAIRE (https://graph.openaire.eu), then saves it in ``pdf/`` using the
publication title as the filename (``": "`` becomes ``" - "``). Publications
that could not be downloaded are listed at the end.

Usage:
    uv run download.py
"""

import csv
import json
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

SCRIPT_DIR = Path(__file__).parent
CSV_PATH = SCRIPT_DIR / ".metadata" / "publications.csv"
PDF_DIR = SCRIPT_DIR / "pdf"
UNPAYWALL_URL = "https://api.unpaywall.org/v2/{doi}?email={email}"
OPENALEX_URL = "https://api.openalex.org/works/{doi}"
OPENAIRE_URL = "https://api.openaire.eu/graph/v4/research-products?filter=ids.doi:{doi}"
EMAIL = "icatobvculhfyfhupa@jbsze.net"
USER_AGENT = (
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
    "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36"
)
HEADERS = {"User-Agent": USER_AGENT, "Accept": "application/pdf,*/*"}
TIMEOUT = 60


def log(message):
    print(message, flush=True)


def pdf_name(title):
    filename = title.strip().replace(": ", " - ").replace("/", "-")
    return f"{filename}.pdf"


def fetch_json(url):
    request = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(request, timeout=TIMEOUT) as response:
        return json.load(response)


def ranked_pdf_urls(locations, pdf_key, is_repository):
    repository = []
    other = []
    seen = set()
    for location in locations:
        if not location:
            continue
        url = location.get(pdf_key)
        if not url or url in seen:
            continue
        seen.add(url)
        (repository if is_repository(location) else other).append(url)
    return repository + other


def unpaywall_candidates(record):
    locations = []
    best = record.get("best_oa_location")
    if best:
        locations.append(best)
    locations.extend(record.get("oa_locations") or [])
    return ranked_pdf_urls(
        locations, "url_for_pdf", lambda loc: loc.get("host_type") == "repository"
    )


def openalex_candidates(doi_link):
    try:
        record = fetch_json(OPENALEX_URL.format(doi=doi_link))
    except (urllib.error.URLError, ValueError, OSError):
        return []

    locations = []
    best = record.get("best_oa_location")
    if best:
        locations.append(best)
    locations.extend(record.get("locations") or [])

    return ranked_pdf_urls(
        locations,
        "pdf_url",
        lambda loc: (loc.get("source") or {}).get("type") == "repository",
    )


def openaire_candidates(doi):
    url = OPENAIRE_URL.format(doi=urllib.parse.quote(doi))
    try:
        record = fetch_json(url)
    except (urllib.error.URLError, ValueError, OSError):
        return []

    candidates = []
    seen = set()
    for result in record.get("results") or []:
        for instance in result.get("instances") or []:
            for link in instance.get("urls") or []:
                if link and link not in seen:
                    seen.add(link)
                    candidates.append(link)
    return candidates


def download_bytes(url):
    request = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(request, timeout=TIMEOUT) as response:
        return response.read()


def try_download(candidates):
    if not candidates:
        return None, "no open-access PDF"

    last_error = None
    for candidate in candidates:
        try:
            body = download_bytes(candidate)
        except (urllib.error.URLError, OSError) as exc:
            last_error = exc
            continue
        if body.startswith(b"%PDF"):
            return body, None
        last_error = f"{candidate} is not a PDF"

    return None, last_error


def publications():
    with CSV_PATH.open(newline="", encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            doi = (row.get("doi") or "").strip()
            title = (row.get("title") or "").strip()
            link = (row.get("doi_link") or "").strip()
            year = (row.get("year") or "").strip() or "unknown"
            if doi and title:
                yield doi, title, link, year


def main():
    PDF_DIR.mkdir(parents=True, exist_ok=True)
    log(f"Publications: {CSV_PATH}")
    log(f"Output PDFs: {PDF_DIR}")

    entries = list(publications())
    log(f"Found {len(entries)} publication(s) with a DOI")

    todo = [
        (doi, title, link, year)
        for doi, title, link, year in entries
        if not (PDF_DIR / year / pdf_name(title)).exists()
    ]
    skipped = len(entries) - len(todo)
    log(f"{skipped} already downloaded, {len(todo)} to process")
    if not todo:
        log("Nothing to do")
        return

    total = len(todo)
    saved = 0
    failed = 0
    failures = []
    for index, (doi, title, link, year) in enumerate(todo, start=1):
        doi_link = link or f"https://doi.org/{doi}"
        log(f"[{index}/{total}] resolving DOI {doi}")

        candidates = []
        url = UNPAYWALL_URL.format(doi=urllib.parse.quote(doi), email=EMAIL)
        try:
            candidates = unpaywall_candidates(fetch_json(url))
        except (urllib.error.URLError, ValueError, OSError) as exc:
            log(f"[{index}/{total}] Unpaywall query failed: {exc}")

        destination = PDF_DIR / year / pdf_name(title)
        destination.parent.mkdir(parents=True, exist_ok=True)
        data, last_error = try_download(candidates)

        if data is None:
            log(f"[{index}/{total}] Unpaywall did not yield a PDF; trying OpenAlex")
            data, last_error = try_download(openalex_candidates(doi_link))

        if data is None:
            log(f"[{index}/{total}] OpenAlex did not yield a PDF; trying OpenAIRE")
            data, last_error = try_download(openaire_candidates(doi))

        if data is None:
            failed += 1
            failures.append((title, doi_link))
            log(f"[{index}/{total}] FAILED: {last_error}")
            continue

        destination.write_bytes(data)
        saved += 1
        log(f"[{index}/{total}] saved {destination.name} ({destination.stat().st_size} bytes)")

    log(f"Done: {saved} saved, {failed} failed, {skipped} skipped")

    if failures:
        log(f"\nFailed items ({len(failures)}) — download manually:")
        for position, (title, doi_link) in enumerate(failures, start=1):
            log(f"  {position}. {title}\n     {doi_link}")

    if failed:
        sys.exit(1)


if __name__ == "__main__":
    main()
