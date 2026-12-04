# 11 — Deployment

- **CI** — pnpm workspace checks + landing build; GitHub Pages deploy
  under `basePath: /ploras`.
- **Site** — `packages/landing` static export → GitHub Pages.
- **Pipelines** — run locally via `make`/`uv`; no hosted deployment.
- **Data** — `publication.db` is generated locally; publish exports
  deliberately if needed.
