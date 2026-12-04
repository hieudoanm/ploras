# Landing

Next.js 16 (App Router) static-export site + Tailwind CSS v4 + DaisyUI —
placeholder landing page for ploras, deployed to GitHub Pages at
`https://hieudoanm.github.io/ploras/` (`basePath: "/ploras"` in production).

## Layout

- `src/app/page.tsx` — landing page (hero, features grid, CTA)
- `src/app/globals.css` — Tailwind v4 entry + DaisyUI `ploras-dark`/`ploras-light` themes
- `src/components/molecules/` — shared Navbar/Hero/Features/CTA/Footer/ThemeToggle
- `public/` — static assets served under `/ploras/` (generated from `assets/`)

## Commands

```sh
cd packages/landing
pnpm install
pnpm run dev     # dev server (no basePath)
pnpm run build   # static export → out/ (uploaded to Pages by CI)
pnpm run lint    # eslint
```

## Conventions

- **Keep `output: "export"`** — the site must build to static HTML; no server
  features, no API routes.
- **`basePath` is `/ploras` in production** (see `next.config.ts`);
  `next/link`, `next/image` and metadata get it automatically, but raw
  `<a href>` does not — prefix manually where needed.
- Branding lives in `assets/branding/svg/` at the repo root — run
  `assets/sync-assets.sh` to regenerate `public/`.
