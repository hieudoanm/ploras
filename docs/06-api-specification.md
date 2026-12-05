# 06 — API Specification

There is no HTTP/service API. The contracts are the pipeline commands:

## Publication corpus (`packages/data/publication`, run via `make`)

| Command | Script | Input → Output |
| ------- | ------ | -------------- |
| Download | `download.py` | `.metadata/publications.csv` → `pdf/<year>/` |

The PDF → TEI → Markdown conversion has already been run; outputs are
committed under `tei/<year>/` and `md/<year>/`.

## Citation graph (`packages/data/publication`, `make`)

- `build_graph.py` — Crossref API → `publication.db`.

## Landing

- Static export only; no API routes.
