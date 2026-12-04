# AGENTS.md — packages/landing

Next.js 16 (App Router) static-export site for ploras — placeholder landing
page for an early-stage prognosis-research project. Deployed to GitHub Pages
under `/ploras/` (`basePath: "/ploras"` in production).

## Commands

```bash
pnpm install
pnpm run dev      # dev server (basePath applies)
pnpm run build    # static export → out/ (uploaded to Pages by CI)
pnpm run lint
pnpm run typecheck
pnpm run test     # vitest (--passWithNoTests until tests exist)
```

## Structure

- `src/app/` — routes: `/` (landing page), `sitemap.ts`.
- `src/components/molecules/` — shared Navbar, Hero, Features, CTA, Footer,
  ThemeToggle, SectionHead (same contract as other `hieudoanm/*/landing`).
- `public/` — favicon, logo, og, robots, llms.txt, humans.txt — synced from
  `assets/branding/` via `assets/sync-assets.sh`.

## Conventions

- Keep `output: "export"` — no server features or API routes.
- `basePath` is `/ploras` in production; raw asset URLs must include it.
- Themes `ploras-light`/`ploras-dark` (dark default) on `<html>` via
  `data-theme`; keep the init script and `ploras-theme` storage key in sync.
- Content is placeholder — the product direction is undecided; keep copy
  honest about the early stage.

## Validation

`pnpm run lint` + `pnpm run typecheck` + `pnpm run test` + `pnpm run build`
(must produce `out/`).

<!-- BEGIN:nextjs-agent-rules -->

## This is NOT the Next.js you know

This version has breaking changes — APIs, conventions, and file structure may all differ from your training data. Read the relevant guide in `node_modules/next/dist/docs/` (resolved from this file's directory; in monorepos the `next` package may not be visible from the repo root) before writing any code. Heed deprecation notices.

This block is written and re-added by `next dev` — verify at `node_modules/next/dist/server/lib/generate-agent-files.js`. Removing it from a diff only re-creates the uncommitted change; committing it with your work keeps the tree clean.

<!-- END:nextjs-agent-rules -->

<!-- BEGIN:nextjs-agent-upgrade -->

## Next.js upgrade reminders

Upgrade reminders emitted by this project's installed Next.js CLI during `next dev` or `next build` are part of the `experimental.agentUpgrade` workflow. Follow these reminders' instructions while respecting user instructions declining upgrades.

<!-- END:nextjs-agent-upgrade -->
