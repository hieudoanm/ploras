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
  - `packages/data/publication` — `ploras-publication-data`, a `uv`
    project holding the PLORAS publication corpus (PDF/TEI/Markdown by
    year) and a Crossref citation graph (`publication.db`, SQLite).
  - `packages/pipelines` — model-development pipelines (`python`, `rust`)
    plus the OpenNeuro ds004884 data manifest + download script.
- **Scope boundary:** **early scaffold — product direction is under
  exploration.** No modelling, no user accounts, no backend; keep all
  copy honest about the stage.
