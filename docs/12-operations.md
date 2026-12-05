# 12 — Operations

## Build & checks

```bash
pnpm install
pnpm typecheck && pnpm lint && pnpm test && pnpm build
cd packages/data/publication && uv sync && make
cd packages/pipelines/data && ./download.py   # OpenNeuro ds004884 → dataset/
```

## Debugging

- Pipeline stage failures: run stages in order (`00` → `01` → `02`);
  each writes into `pdf/`/`md/`/`.metadata/` so partial output shows
  where it stopped.
- Citation graph: `build_graph.py` is resumable — re-run after fixing
  Crossref issues; `publication.db` can be regenerated from scratch.
- Landing: `pnpm --filter @ploras/landing dev` on `:3000`.

## Known sharp edges

- The seed bibliography retains known source inconsistencies by design —
  verify against publisher records before citing.
- Product direction is undecided; avoid building features that presume
  one.

## Security

- Landing is a static export — no backend, no user data.
- The only network egress is Crossref lookups inside the data pipeline.
