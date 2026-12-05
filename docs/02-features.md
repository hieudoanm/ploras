# 02 — Features

## Publication corpus (`packages/data/publication`)

- `download.py` — fetch open-access PDFs (Unpaywall → OpenAlex → OpenAIRE)
  into `pdf/<year>/`.
- `pdf/<year>/`, `tei/<year>/`, `md/<year>/` — committed corpus outputs,
  organised by publication year from `.metadata/publications.csv`.
- `.metadata/` — seed bibliography (`publications.csv`) + inventory docs.

## Citation graph (`packages/data/publication`)

- `build_graph.py` — Crossref lookups → `publication.db` (SQLite);
  resumable pipeline.

## Landing (`packages/landing`)

- Placeholder marketing page: Navbar/Hero/Features/CTA/Footer shared
  molecules, `ploras-light`/`ploras-dark` DaisyUI themes, GitHub Pages
  deploy under `/ploras`.
