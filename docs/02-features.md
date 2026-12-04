# 02 — Features

## Publication corpus pipeline (`docs/publication`)

- `00_download_pdf.py` — fetch publication PDFs.
- `01_pdf_tei.py` / `.sh` — PDF → TEI XML conversion.
- `02_tei_md.py` — TEI → Markdown.
- `md/`, `metadata/`, `pdf/` — pipeline working directories; `Makefile`
  orchestrates the stages.

## Citation graph (`packages/data/publication`)

- `build_graph.py` — Crossref lookups → `publication.db` (SQLite);
  resumable pipeline.

## Landing (`packages/landing`)

- Placeholder marketing page: Navbar/Hero/Features/CTA/Footer shared
  molecules, `ploras-light`/`ploras-dark` DaisyUI themes, GitHub Pages
  deploy under `/ploras`.
