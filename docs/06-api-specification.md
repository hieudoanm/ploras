# 06 — API Specification

There is no HTTP/service API. The contracts are the pipeline commands:

## Publication pipeline (`docs/publication`, run via `make`)

| Stage | Script | Input → Output |
| ----- | ------ | -------------- |
| Download | `00_download_pdf.py` | bibliography → `pdf/` |
| PDF→TEI  | `01_pdf_tei.py` / `.sh` | `pdf/` → TEI XML |
| TEI→MD   | `02_tei_md.py` | TEI XML → `md/` |

## Citation graph (`packages/data/publication`, `make`)

- `build_graph.py` — Crossref API → `publication.db`.

## Landing

- Static export only; no API routes.
