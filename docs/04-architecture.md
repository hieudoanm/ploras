# 04 — Architecture

- **`docs/publication/`** — self-contained `uv` project: Python scripts +
  Makefile turning PDFs into TEI then Markdown. Own README documents the
  stage order.
- **`packages/data/publication/`** — `ploras-publication-data` `uv`
  project: `build_graph.py` queries Crossref and writes `publication.db`
  (SQLite). Separate from the JS workspace.
- **`packages/landing/`** — `@ploras/landing`, Next.js 16 static export
  (`output: "export"`), `basePath: /ploras` in production.
- **`assets/`** — canonical branding SVGs + `svg-to-png.sh` /
  `sync-assets.sh`.
- **`.skills/`** — research-workflow skill notes.

## Boundaries

- The two Python pipelines are independent `uv` projects — they do not
  share code with the pnpm workspace.
- `publication.db` is a build artifact of the data pipeline — regenerate
  via its Makefile rather than editing by hand.
