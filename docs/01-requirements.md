# 01 — Requirements

## Functional requirements

- **FR-1** Ingest the PLORAS publication bibliography (seeded from the UCL
  selected-publications page) as structured metadata.
- **FR-2** Convert publication PDFs to TEI XML, then to Markdown, via the
  `docs/publication` pipeline (`00_download_pdf.py` → `01_pdf_tei` →
  `02_tei_md`).
- **FR-3** Build a Crossref citation graph over the corpus into
  `publication.db` (SQLite) via `packages/data/publication`.
- **FR-4** Serve a static landing page describing the project honestly as
  early-stage.

## Non-functional requirements

- **NFR-1** All pipelines run locally via `uv`; no hosted services.
- **NFR-2** Corpus metadata keeps provenance — the seed bibliography
  documents its source and known inconsistencies rather than silently
  "fixing" them.
- **NFR-3** Landing stays a static export — no API routes, no server
  features.
- **NFR-4** pnpm 12 + Node 26 + Turborepo for JS packages; Conventional
  Commits enforced.
