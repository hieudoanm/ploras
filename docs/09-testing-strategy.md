# 09 — Testing Strategy

- **JS side** — `pnpm typecheck && pnpm lint && pnpm test && pnpm build`
  across the workspace; landing `test` uses `--passWithNoTests` until
  tests exist — add Vitest coverage as components grow.
- **Python pipelines** — `make` targets in each `uv` project run their
  checks; pipeline correctness is verified by inspecting outputs
  (`md/`, `publication.db`) rather than unit tests at this stage.
- **Acceptance** — a clean `pnpm build` emitting `out/` and a successful
  `make` run in each pipeline are the current gates.
