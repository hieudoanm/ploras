# 08 — Tech Stack

## Allowed

- **Node 26 + pnpm 12 + Turborepo** — `packages/*` (`@ploras/*`).
- **Next.js 16 static export** (`output: "export"`), React 19.
- **Tailwind CSS + DaisyUI** — shared landing conventions.
- **Python + `uv`** — the data projects (`packages/data/publication`,
  `packages/pipelines/{python,data}`), standalone projects outside the
  pnpm workspace; **Rust + cargo** for `packages/pipelines/rust`.
- **SQLite** — `publication.db` via the data package.
- **Crossref API** — citation-graph lookups (the only network dependency,
  confined to the data pipeline).

## Forbidden

- No server features/API routes in the landing app.
- No backend service, accounts, or auth — nothing exists to serve them.
- No modelling/training dependencies yet — product direction is open.
