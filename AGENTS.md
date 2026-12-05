# AGENTS.md — ploras

Prognosis and recovery-prediction research platform, inspired by the UCL
PLORAS project (Predicting Language Outcome and Recovery After Stroke).
Exploratory — the product direction is still open.

## Structure

- `packages/data/publication/` — `ploras-publication-data`, uv project
  (stdlib only) holding the publication corpus (`.metadata/` seeds;
  `pdf/`, `tei/`, `md/` outputs organised by `<year>/`; `download.py`
  fetches PDFs) plus the Crossref citation graph (`build_graph.py` →
  `publication.db`, SQLite)
- `packages/pipelines/` — model-development pipelines: `python/` (uv),
  `rust/` (cargo), and `data/` (OpenNeuro ds004884 manifest + download
  script; raw imaging stays in gitignored `data/dataset/`)
- `packages/landing/` — `@ploras/landing`, Next.js 16 static-export site →
  GitHub Pages (`/ploras` basePath in production)
- `assets/` — canonical branding SVG sources + sync scripts
- `.skills/` — research-workflow skill notes

## Commands

```bash
pnpm install
pnpm typecheck && pnpm lint && pnpm test && pnpm build
make install build lint test
```

Publication pipeline (separate uv project):

```bash
cd packages/data/publication && uv sync && make
```

## Conventions

- pnpm 12 + Node 26 + Turborepo; packages are `@ploras/*`.
- `packages/landing` is a static export (`output: "export"`), no API routes,
  no server features. `basePath` is `/ploras` in production.
- Landing `src/components/molecules/` files follow the shared cross-repo
  contract — keep structure shared, adapt copy per repo.
- Git hooks (when installed): `.husky/pre-commit` runs lint-staged
  (prettier), `.husky/commit-msg` enforces Conventional Commits.
- Commit messages are Conventional Commits (commitlint enforced).

## Validation

`pnpm typecheck && pnpm lint && pnpm test && pnpm build` must pass;
`packages/landing` build must emit `out/`.
