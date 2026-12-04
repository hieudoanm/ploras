# ploras-publication-data

Builds a citation graph of the PLORAS publication corpus using the Crossref
API, stored in a local SQLite database (`publication.db`, gitignored).

## Seeds

`docs/publication/metadata/publications.csv` — the structured transcription
of the UCL [Selected publications](https://www.ucl.ac.uk/brain-sciences/ploras/selected-publications)
page (the page itself blocks direct fetching; the CSV is the canonical local
copy). Seeds without a DOI are resolved through Crossref bibliographic
search (title similarity ≥ 0.72); unresolved seeds are logged and kept as
`ploras` stub nodes.

## Graph

BFS expansion from the seeds:

- **depth 0** — the ~74 seed publications
- **depth 1** — every DOI-bearing reference of the seeds
- **depth 2** — references of those references (`--depth` controls this)

Every fetched work stores title, venue, type, date, authors, abstract,
Crossref `is-referenced-by-count`, and URL. `references` edges keep
`cited_doi = ''` plus a `ref_label` for citations that carry no DOI, so no
bibliographic information is dropped. Works discovered but beyond the depth
limit remain as unfetched stub nodes (`fetched = 0`), showing the graph's
extent.

The build is resumable: `fetch_log` records per-DOI status, so re-running
`build` only fetches what is missing.

## Commands

```bash
uv sync                       # create .venv (stdlib only — no deps)
uv run build_graph.py build   # full graph, depth 2
uv run build_graph.py stats   # summary: nodes per depth, top-cited, edges
make graph stats              # same via Makefile
```

Useful flags: `--depth N`, `--max-works N` (cap fetches), `--db PATH`,
`--csv PATH`.

## Schema

```sql
works(doi PK, title, container_title, work_type, published, authors JSON,
      abstract, cited_by_count, url, ploras, depth, fetched, fetched_at)
citations(id PK, citing_doi, cited_doi, ref_label, UNIQUE(citing,cited,label))
fetch_log(doi PK, status, http_code, error, fetched_at)
meta(key PK, value)
```

## Rate limiting

8 concurrent workers, `mailto` polite-pool parameter, retry with exponential
backoff honouring `Retry-After` on 429/5xx. A full depth-2 build issues
roughly 10k Crossref requests — expect several minutes.
