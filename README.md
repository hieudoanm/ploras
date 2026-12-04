# ploras

Research platform exploring individualised prognosis — predicting recovery
trajectories from lesion characteristics and early measurements, inspired by
the UCL PLORAS project (Predicting Language Outcome and Recovery After
Stroke).

> **Status:** early scaffold — product direction under exploration.

## Layout

| Path                  | What it is                                                        |
| --------------------- | ----------------------------------------------------------------- |
| `docs/publication/`   | PDF → TEI → Markdown pipeline for the PLORAS publication corpus   |
| `packages/landing/`   | Next.js static-export site → GitHub Pages (`/ploras`)             |
| `assets/`             | Canonical branding SVG sources + sync scripts                    |

## Commands

```bash
pnpm install
pnpm typecheck && pnpm lint && pnpm test && pnpm build
```

See [AGENTS.md](AGENTS.md) for conventions.
