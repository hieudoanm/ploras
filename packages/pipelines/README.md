# pipelines

Model-development pipelines for ploras — Python (uv), Rust (cargo), and
data (OpenNeuro ds004884 manifest + download script) pipeline components.

## Purpose

`packages/pipelines` holds the model-development pipeline implementations
for the ploras prognosis and recovery-prediction research platform:

- `python/` — uv-based Python training pipelines
- `rust/` — cargo-based Rust training pipelines
- `data/` — OpenNeuro ds004884 manifest and download script

## Commands

```bash
# From packages/pipelines
cargo build       # Rust pipelines
cargo test        # Rust pipeline tests
uv sync           # Python pipeline deps
```

## Conventions

- pnpm 12 + Node 26 + Turborepo for the landing site
- Keep pipeline code modular and reproducible
- Raw imaging data stays in gitignored `data/dataset/`

## Validation

Run `cargo test` for Rust pipelines and `uv run pytest` for Python pipelines.

See `packages/landing/AGENTS.md` and `crates/*/AGENTS.md` for per-package rules.