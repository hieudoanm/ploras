# 04 — Architecture

- **`packages/data/publication/`** — `ploras-publication-data`, a
  self-contained `uv` project (stdlib only): the publication corpus
  (`.metadata/publications.csv` seeds; `pdf/`, `tei/`, `md/` outputs
  organised by `<year>/`; `download.py` fetches PDFs) plus `build_graph.py`,
  which queries Crossref and writes `publication.db` (SQLite). Separate
  from the JS workspace.
- **`packages/pipelines/`** — model-development pipelines: `python/` (uv)
  and `rust/` (cargo) twins over a shared dataset contract, plus `data/`
  holding the OpenNeuro ds004884 manifest and `download.py` (raw imaging
  lives in gitignored `data/dataset/`).
- **`packages/landing/`** — `@ploras/landing`, Next.js 16 static export
  (`output: "export"`), `basePath: /ploras` in production.
- **`assets/`** — canonical branding SVGs + `svg-to-png.sh` /
  `sync-assets.sh`.
- **`.skills/`** — research-workflow skill notes.

## Boundaries

- The Python pipelines are independent `uv` projects — they do not
  share code with the pnpm workspace. `arc_universal_brain_model` adds a
  path dep on `arc-pipeline` and talks to the external UBX engine only
  through its stdio JSONL worker protocol (subprocess, no shared env).
- `publication.db` is a build artifact of the data pipeline — regenerate
  via its Makefile rather than editing by hand.
