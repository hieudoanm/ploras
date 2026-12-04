"""Build a citation graph of the PLORAS publication corpus via Crossref.

Seeds come from ``docs/publication/metadata/publications.csv`` — the
structured transcription of the UCL PLORAS *Selected publications* page
(https://www.ucl.ac.uk/brain-sciences/ploras/selected-publications).

For every seed the script fetches Crossref metadata (title, venue, date,
authors, abstract, citation count) plus its reference list, then expands
BFS-style: citations of seeds, and citations of those citations
(``--depth``, default 2). Every work and every citation edge is stored in a
SQLite database so the graph can be queried, exported or extended later.

References that carry no DOI are kept as labelled edges (``cited_doi = ''``)
so no bibliographic information is lost.

Usage:
    uv run build_graph.py build [--depth 2] [--db PATH] [--max-works N]
    uv run build_graph.py stats [--db PATH]
"""

import argparse
import csv
import json
import re
import sqlite3
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
from difflib import SequenceMatcher
from pathlib import Path

PACKAGE_DIR = Path(__file__).resolve().parent
REPO_ROOT = PACKAGE_DIR.parents[2]
DEFAULT_CSV = REPO_ROOT / "docs" / "publication" / "metadata" / "publications.csv"
DEFAULT_DB = PACKAGE_DIR / "publication.db"

CROSSREF_WORK = "https://api.crossref.org/works/{doi}"
CROSSREF_QUERY = "https://api.crossref.org/works"
EMAIL = "hieu.doan.professional@gmail.com"
USER_AGENT = "ploras-publication-data/0.1 (mailto:%s)" % EMAIL
TIMEOUT = 30
WORKERS = 8
MAX_ATTEMPTS = 4
SELECT_FIELDS = (
    "DOI,title,container-title,type,published-print,published-online,"
    "issued,author,abstract,reference,is-referenced-by-count,URL"
)

SCHEMA = """
CREATE TABLE IF NOT EXISTS works (
    doi                TEXT PRIMARY KEY,
    title              TEXT,
    container_title    TEXT,
    work_type          TEXT,
    published          TEXT,
    authors            TEXT,
    abstract           TEXT,
    cited_by_count     INTEGER,
    url                TEXT,
    ploras            INTEGER NOT NULL DEFAULT 0,
    depth              INTEGER,
    fetched            INTEGER NOT NULL DEFAULT 0,
    fetched_at         TEXT
);
CREATE TABLE IF NOT EXISTS citations (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    citing_doi  TEXT NOT NULL,
    cited_doi   TEXT NOT NULL DEFAULT '',
    ref_label   TEXT NOT NULL DEFAULT '',
    UNIQUE (citing_doi, cited_doi, ref_label)
);
CREATE INDEX IF NOT EXISTS idx_cit_citing ON citations (citing_doi);
CREATE INDEX IF NOT EXISTS idx_cit_cited  ON citations (cited_doi);
CREATE TABLE IF NOT EXISTS fetch_log (
    doi         TEXT PRIMARY KEY,
    status      TEXT NOT NULL,
    http_code   INTEGER,
    error       TEXT,
    fetched_at  TEXT
);
CREATE TABLE IF NOT EXISTS meta (
    key   TEXT PRIMARY KEY,
    value TEXT
);
"""

DOI_RE = re.compile(r"10\.\d{4,9}/[^\s\"'<>\]]+", re.IGNORECASE)


def log(message):
    print(message, flush=True)


def norm_doi(raw):
    """Normalise a DOI-ish string to bare lowercase ``10.xxxx/...``."""
    if not raw:
        return ""
    doi = raw.strip().strip("<>").strip('"').strip("'")
    doi = re.sub(r"^https?://(dx\.)?doi\.org/", "", doi, flags=re.I)
    doi = doi.rstrip(".,;]")
    m = DOI_RE.search(doi)
    if not m:
        return ""
    out = m.group(0).lower()
    # strip a trailing ')' left over from wrapping like "(10.x/y)"
    while out.count(")") > out.count("(") and out.endswith(")"):
        out = out[:-1]
    return out


def ref_label(ref):
    """Human-readable label for a Crossref reference entry."""
    parts = []
    for key in ("article-title", "journal-title", "volume", "issue", "year"):
        value = ref.get(key)
        if isinstance(value, list):
            value = value[0] if value else ""
        if value:
            parts.append(str(value))
    if not parts:
        parts.append(str(ref.get("unstructured", "")))
    return " — ".join(p for p in parts if p)[:500]


def ref_doi(ref):
    return norm_doi(str(ref.get("doi") or ref.get("DOI") or ""))


# --------------------------------------------------------------------------
# Crossref client
# --------------------------------------------------------------------------


def http_get_json(url, params=None):
    """GET a JSON URL with retries. Returns parsed body or raises."""
    if params:
        url = url + "?" + urllib.parse.urlencode(params)
    request = urllib.request.Request(
        url, headers={"User-Agent": USER_AGENT, "Accept": "application/json"}
    )
    last_error = None
    for attempt in range(MAX_ATTEMPTS):
        try:
            with urllib.request.urlopen(request, timeout=TIMEOUT) as response:
                return json.load(response)
        except urllib.error.HTTPError as exc:
            if exc.code == 404:
                return None
            last_error = exc
            retry_after = exc.headers.get("Retry-After") if exc.headers else None
            delay = float(retry_after) if retry_after else 2**attempt * 2
            time.sleep(min(delay, 60))
        except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as exc:
            last_error = exc
            time.sleep(2**attempt * 2)
    raise RuntimeError(f"GET {url} failed after {MAX_ATTEMPTS} attempts: {last_error}")


def fetch_work(doi):
    """Fetch one work from Crossref. Returns (doi, status, payload)."""
    url = CROSSREF_WORK.format(doi=urllib.parse.quote(doi, safe=""))
    body = http_get_json(url, {"mailto": EMAIL})
    if body is None:
        return doi, "missing", None
    return doi, "ok", body.get("message", {})


def search_work(title, container="", year=""):
    """Resolve a title to a DOI via Crossref bibliographic search."""
    query = title
    if container:
        query += " " + container
    if year:
        query += " " + str(year)
    body = http_get_json(
        CROSSREF_QUERY,
        {
            "query.bibliographic": query,
            "rows": "5",
            "mailto": EMAIL,
            "select": "DOI,title,container-title,issued",
        },
    )
    items = (body or {}).get("message", {}).get("items", [])
    want = norm_text(title)
    best, best_score = None, 0.0
    for item in items:
        got = norm_text(" ".join(item.get("title") or []))
        score = SequenceMatcher(None, want, got).ratio()
        if score > best_score:
            best, best_score = item, score
    if best and best_score >= 0.72:
        return norm_doi(best.get("DOI", "")), best_score, best
    return "", best_score, best


def norm_text(text):
    return re.sub(r"[^a-z0-9]+", " ", text.lower()).strip()


# --------------------------------------------------------------------------
# Database
# --------------------------------------------------------------------------


def connect(db_path):
    conn = sqlite3.connect(db_path)
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA foreign_keys=ON")
    conn.executescript(SCHEMA)
    return conn


def already_fetched(conn):
    return {
        row[0]
        for row in conn.execute(
            "SELECT doi FROM fetch_log WHERE status IN ('ok','missing')"
        )
    }


def load_seeds(csv_path):
    """Read the publications CSV -> list of seed dicts."""
    seeds = []
    with open(csv_path, newline="", encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            seeds.append(
                {
                    "doi": norm_doi(row.get("doi", "")),
                    "title": row.get("title", "").strip(),
                    "journal": row.get("journal", "").strip(),
                    "year": row.get("year", "").strip(),
                    "authors": row.get("authors", "").strip(),
                }
            )
    return seeds


def iso_date(message):
    parts = (message.get("issued") or {}).get("date-parts") or [[None]]
    vals = [v for v in (list(parts[0]) + [None, None, None])[:3] if v is not None]
    if not vals:
        return None
    widths = [4, 2, 2]
    out = str(vals[0])
    for i, v in enumerate(vals[1:], start=1):
        out += "-" + str(v).zfill(widths[i])
    return out


def authors_json(message):
    authors = message.get("author") or []
    names = []
    for a in authors:
        name = " ".join(
            p for p in (a.get("given", ""), a.get("family", "")) if p
        ).strip()
        if name:
            names.append(name)
    return json.dumps(names, ensure_ascii=False)


def upsert_work(conn, doi, message, depth, ploras):
    conn.execute(
        """
        INSERT INTO works (doi, title, container_title, work_type, published,
                           authors, abstract, cited_by_count, url,
                           ploras, depth, fetched, fetched_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 1, datetime('now'))
        ON CONFLICT(doi) DO UPDATE SET
            title=excluded.title,
            container_title=excluded.container_title,
            work_type=excluded.work_type,
            published=excluded.published,
            authors=excluded.authors,
            abstract=excluded.abstract,
            cited_by_count=excluded.cited_by_count,
            url=excluded.url,
            ploras=MAX(works.ploras, excluded.ploras),
            depth=MIN(COALESCE(works.depth, excluded.depth), excluded.depth),
            fetched=1,
            fetched_at=excluded.fetched_at
        """,
        (
            doi,
            " ".join(message.get("title") or []) or None,
            " ".join(message.get("container-title") or []) or None,
            message.get("type"),
            iso_date(message),
            authors_json(message),
            message.get("abstract"),
            message.get("is-referenced-by-count"),
            message.get("URL"),
            1 if ploras else 0,
            depth,
        ),
    )


def ensure_stub(conn, doi, depth):
    if depth is None:
        conn.execute(
            "INSERT OR IGNORE INTO works (doi, fetched) VALUES (?, 0)", (doi,)
        )
    else:
        conn.execute(
            "INSERT INTO works (doi, depth, fetched) VALUES (?, ?, 0) "
            "ON CONFLICT(doi) DO UPDATE SET "
            "depth=MIN(COALESCE(works.depth, 127), excluded.depth)",
            (doi, depth),
        )


def record_citations(conn, citing_doi, message):
    refs = message.get("reference") or []
    for ref in refs:
        if not isinstance(ref, dict):
            continue
        cited = ref_doi(ref)
        label = ref_label(ref) or str(ref.get("unstructured", ""))[:500]
        conn.execute(
            """
            INSERT OR IGNORE INTO citations (citing_doi, cited_doi, ref_label)
            VALUES (?, ?, ?)
            """,
            (citing_doi, cited or "", label or ""),
        )
        if cited:
            ensure_stub(conn, cited, None)
    return len(refs), sum(1 for r in refs if isinstance(r, dict) and ref_doi(r))


# --------------------------------------------------------------------------
# Build
# --------------------------------------------------------------------------


def resolve_seeds(conn, seeds):
    """Fill in DOIs for seeds that lack one, via Crossref search."""
    resolved, unresolved = [], []
    todo = [s for s in seeds if not s["doi"]]
    log(f"Resolving {len(todo)} seeds without DOI via Crossref search…")
    with ThreadPoolExecutor(max_workers=WORKERS) as pool:
        futures = {
            pool.submit(search_work, s["title"], s["journal"], s["year"]): s
            for s in todo
        }
        for future in as_completed(futures):
            seed = futures[future]
            try:
                doi, score, item = future.result()
            except Exception as exc:  # noqa: BLE001 - report and continue
                log(f"  search failed for '{seed['title'][:60]}': {exc}")
                doi, score = "", 0.0
            if doi:
                seed["doi"] = doi
                seed["resolved_via"] = f"crossref-search:{score:.2f}"
                resolved.append(seed)
                log(f"  resolved '{seed['title'][:60]}' -> {doi} ({score:.2f})")
            else:
                unresolved.append(seed)
                log(f"  UNRESOLVED '{seed['title'][:60]}'")
    return resolved, unresolved


def cmd_build(args):
    conn = connect(args.db)
    seeds = load_seeds(args.csv)
    log(f"Loaded {len(seeds)} seed publications from {args.csv}")

    resolved, unresolved = resolve_seeds(conn, seeds)
    for seed in unresolved:
        conn.execute(
            "INSERT OR IGNORE INTO works (doi, title, ploras, depth, fetched) "
            "VALUES (?, ?, 1, 0, 0)",
            ("seed:" + norm_text(seed["title"])[:80], seed["title"]),
        )
    conn.commit()

    seed_dois = []
    for seed in seeds:
        doi = seed.get("doi") or ""
        if doi:
            seed_dois.append((doi, seed))
        else:
            log(f"Skipping unresolved seed (no DOI): {seed['title'][:70]}")

    done = already_fetched(conn)
    # frontier: doi -> (depth, ploras, seed_meta)
    frontier = {}
    for doi, seed in seed_dois:
        if doi not in frontier:
            frontier[doi] = (0, True, seed)
    for doi in frontier:
        if doi in done:
            log(f"seed {doi} already fetched — skipping")

    # Rebuild frontier from stored citations: works fetched in earlier runs
    # are skipped above, so their reference edges (already in the DB) must
    # re-enqueue their cited DOIs at depth + 1.
    rebuilt = 0
    for nd, cited in conn.execute(
        """
        SELECT MIN(w.depth) + 1 AS nd, c.cited_doi
        FROM citations c
        JOIN works w ON w.doi = c.citing_doi
        WHERE w.fetched = 1 AND w.depth IS NOT NULL AND w.depth < ?
          AND c.cited_doi != ''
        GROUP BY c.cited_doi
        """,
        (args.depth,),
    ):
        if nd <= args.depth and cited not in done and cited not in frontier:
            frontier[cited] = (nd, False, None)
            rebuilt += 1
    if rebuilt:
        log(f"Rebuilt frontier from stored citations: {rebuilt} works to fetch")

    fetched_count = 0
    total_refs = total_doi_refs = 0
    t0 = time.time()

    while frontier:
        if args.max_works and fetched_count >= args.max_works:
            log(f"Reached --max-works {args.max_works}; stopping expansion")
            break
        batch = []
        next_frontier = {}
        while frontier and len(batch) < WORKERS * 4:
            doi, meta = frontier.popitem()
            if doi in done:
                continue
            batch.append((doi, meta))
        if not batch and not frontier:
            break

        with ThreadPoolExecutor(max_workers=WORKERS) as pool:
            futures = {pool.submit(fetch_work, doi): (doi, meta) for doi, meta in batch}
            for future in as_completed(futures):
                doi, (depth, ploras, seed_meta) = futures[future]
                try:
                    _, status, message = future.result()
                except Exception as exc:  # noqa: BLE001
                    status, message = "error", None
                    conn.execute(
                        "INSERT OR REPLACE INTO fetch_log (doi, status, error, fetched_at) "
                        "VALUES (?, 'error', ?, datetime('now'))",
                        (doi, str(exc)[:500]),
                    )
                    conn.commit()
                    continue

                conn.execute(
                    "INSERT OR REPLACE INTO fetch_log (doi, status, http_code, fetched_at) "
                    "VALUES (?, ?, NULL, datetime('now'))",
                    (doi, status),
                )
                done.add(doi)

                if status == "ok" and message:
                    upsert_work(conn, doi, message, depth, ploras)
                    n_refs, n_doi = record_citations(conn, doi, message)
                    total_refs += n_refs
                    total_doi_refs += n_doi
                    if depth + 1 <= args.depth:
                        for ref in message.get("reference") or []:
                            if not isinstance(ref, dict):
                                continue
                            cited = ref_doi(ref)
                            if cited and cited not in done and cited not in next_frontier:
                                next_frontier[cited] = (depth + 1, False, None)
                                ensure_stub(conn, cited, depth + 1)
                else:
                    ensure_stub(conn, doi, depth)
                conn.commit()
                fetched_count += 1
                if fetched_count % 100 == 0:
                    rate = fetched_count / max(time.time() - t0, 1)
                    log(
                        f"  {fetched_count} works ({rate:.1f}/s) — "
                        f"frontier {len(frontier) + len(next_frontier)}, "
                        f"refs {total_refs} ({total_doi_refs} with DOI)"
                    )

        # merge unprocessed leftovers with newly discovered refs, keeping
        # the shallowest depth for each DOI
        merged = dict(frontier)
        for doi, meta in next_frontier.items():
            if doi not in merged or meta[0] < merged[doi][0]:
                merged[doi] = meta
        frontier = merged

    conn.execute(
        "INSERT OR REPLACE INTO meta (key, value) VALUES ('built_at', datetime('now'))"
    )
    conn.execute(
        "INSERT OR REPLACE INTO meta (key, value) VALUES ('max_depth', ?)",
        (str(args.depth),),
    )
    conn.commit()

    n_works = conn.execute("SELECT COUNT(*) FROM works").fetchone()[0]
    n_fetched = conn.execute("SELECT COUNT(*) FROM works WHERE fetched=1").fetchone()[0]
    n_edges = conn.execute("SELECT COUNT(*) FROM citations").fetchone()[0]
    log(
        f"Done in {time.time() - t0:.0f}s — {n_fetched} works fetched "
        f"({n_works} nodes incl. stubs), {n_edges} reference edges "
        f"({total_doi_refs} DOI links, {total_refs - total_doi_refs} unlabelled→labelled), "
        f"{len(unresolved)} seeds unresolved → {args.db}"
    )
    conn.close()


def cmd_export(args):
    """Export the kept graph (seeds + direct references) as compact JSON."""
    conn = connect(args.db)
    nodes = {}
    for doi, title, ploras, cited, container in conn.execute(
        "SELECT doi, title, ploras, cited_by_count, container_title "
        "FROM works WHERE fetched = 1 ORDER BY doi"
    ):
        nodes[doi] = [
            doi,
            title or "",
            bool(ploras),
            cited or 0,
            container or "",
        ]
    index = {doi: i for i, doi in enumerate(nodes)}
    edges = []
    for citing, cited in conn.execute(
        "SELECT DISTINCT citing_doi, cited_doi FROM citations WHERE cited_doi != ''"
    ):
        if citing in index and cited in index:
            edges.append([index[citing], index[cited]])
    payload = {"nodes": list(nodes.values()), "edges": edges}
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(payload, ensure_ascii=False, separators=(",", ":")))
    log(
        f"Exported {len(nodes)} nodes, {len(edges)} edges "
        f"({args.out.stat().st_size / 1e6:.1f} MB) -> {args.out}"
    )
    conn.close()


def cmd_stats(args):
    conn = connect(args.db)
    log("== works ==")
    for row in conn.execute(
        "SELECT COALESCE(depth,-1), COUNT(*), SUM(fetched) FROM works GROUP BY depth ORDER BY depth"
    ):
        log(f"  depth {row[0]:>3}: {row[1]:>6} nodes, {row[2] or 0:>6} fetched")
    log("== top cited (within fetched set) ==")
    for doi, title, cited in conn.execute(
        "SELECT doi, substr(title,1,70), cited_by_count FROM works "
        "WHERE fetched=1 AND cited_by_count IS NOT NULL "
        "ORDER BY cited_by_count DESC LIMIT 10"
    ):
        log(f"  {cited or 0:>7}  {doi}  {title}")
    log("== edges ==")
    for row in conn.execute(
        "SELECT COUNT(*), SUM(cited_doi != '') FROM citations"
    ):
        log(f"  {row[0]} edges, {row[1] or 0} with DOI target")
    conn.close()


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="command", required=True)

    p_build = sub.add_parser("build", help="fetch Crossref data and build the graph")
    p_build.add_argument("--depth", type=int, default=2,
                         help="citation distance from seeds to expand (default 2)")
    p_build.add_argument("--db", type=Path, default=DEFAULT_DB)
    p_build.add_argument("--csv", type=Path, default=DEFAULT_CSV)
    p_build.add_argument("--max-works", type=int, default=0,
                         help="cap total fetches (0 = unlimited)")
    p_build.set_defaults(func=cmd_build)

    p_stats = sub.add_parser("stats", help="print graph statistics")
    p_stats.add_argument("--db", type=Path, default=DEFAULT_DB)
    p_stats.set_defaults(func=cmd_stats)

    p_export = sub.add_parser("export", help="export graph as JSON for the landing page")
    p_export.add_argument("--db", type=Path, default=DEFAULT_DB)
    p_export.add_argument(
        "--out",
        type=Path,
        default=REPO_ROOT / "packages" / "landing" / "public" / "data" / "graph.json",
    )
    p_export.set_defaults(func=cmd_export)

    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    sys.exit(main())
