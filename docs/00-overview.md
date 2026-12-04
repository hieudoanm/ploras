# 00 — Overview

Product vision and scope for `ploras`.

- **What it is:** a research platform exploring individualised prognosis —
  predicting recovery trajectories from lesion characteristics and early
  measurements — inspired by the UCL PLORAS project (Predicting Language
  Outcome and Recovery After Stroke).
- **Why it exists:** stroke prognosis research is fragmented across
  publications, datasets and one-off analyses; `ploras` aims to consolidate
  the literature corpus, its citation graph and eventually modelling
  tooling in one place.
- **Surfaces (current):**
  - `packages/landing` — Next.js static-export placeholder site →
    GitHub Pages (`/ploras`).
  - `docs/publication` — academic PDF → TEI → Markdown corpus pipeline
    (Python/`uv` project with its own Makefile).
  - `packages/data/publication` — `ploras-publication-data`, a `uv`
    project building a Crossref citation graph of the corpus into
    `publication.db` (SQLite).
- **Scope boundary:** **early scaffold — product direction is under
  exploration.** No modelling, no user accounts, no backend; keep all
  copy honest about the stage.
