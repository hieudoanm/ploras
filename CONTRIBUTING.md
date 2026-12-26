# Contributing to ploras

Thanks for your interest! ploras is a research platform for individualised
stroke prognosis — keep changes focused, reproducible, and honest about what
the data can and cannot support.

## Development setup

```bash
git clone https://github.com/hieudoanm/ploras
cd ploras

# Python pipelines (uv)
cd packages/pipelines && uv sync       # or the relevant sub-project
uv run pytest -q

# Landing site
pnpm install
pnpm --filter @ploras/landing dev
```

## Ground rules

- **uv only** for Python — no pip/poetry; dependencies locked in `uv.lock`.
- **No big imaging downloads locally** — dataset pulls, preprocessing, and
  training-scale runs belong on runners. Metadata-only smoke tests and tiny
  synthetic fixtures are fine.
- **Landing**: `pnpm typecheck`, `pnpm lint`, `pnpm test`, and `pnpm build`
  must pass; the build must emit `out/`. `output: "export"` stays.
- **Honesty in copy** — do not claim predictive accuracy the pipeline has not
  demonstrated; document evaluation gaps explicitly.
- **Ruff** for Python lint/format; **prettier** for web files — no unrelated
  formatting churn.
- **Commits**: Conventional Commits (`feat:`, `fix:`, `docs:`, …) — enforced
  by commitlint via Husky.

## Pull requests

1. Fork and branch from `master`.
2. Run the validation commands above.
3. Open a PR with a clear Conventional Commit-style title and a short
   explanation of the _why_.

## Reporting issues

Use the [issue tracker](https://github.com/hieudoanm/ploras/issues). For
pipeline bugs, include the exact command and the dataset/step it failed on.
