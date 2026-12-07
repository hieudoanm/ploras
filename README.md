# ploras

Research platform exploring individualised prognosis — predicting recovery
trajectories from lesion characteristics and early measurements, inspired by
the UCL PLORAS project (Predicting Language Outcome and Recovery After
Stroke).

> **Status:** early scaffold — product direction under exploration.

## Layout

| Path                         | What it is                                                              |
| ---------------------------- | ----------------------------------------------------------------------- |
| `packages/data/publication/` | Publication corpus (PDF/TEI/Markdown by year) + Crossref citation graph |
| `packages/pipelines/`        | Model pipelines (python) + OpenNeuro data manifests/downloaders         |
| `packages/landing/`          | Next.js static-export site → GitHub Pages (`/ploras`)                   |
| `assets/`                    | Canonical branding SVG sources + sync scripts                           |

## Pipelines

Two lesion-mask → outcome pipelines over open stroke cohorts, sharing the
same architecture: native-space geometry features → optional MNI/AAL3 atlas
features → scikit-learn 5-fold CV on severity (regression) and subtype
(classification) targets.

### arc — Aphasia Recovery Cohort (ds004884, chronic)

<img src="packages/pipelines/python/arc/pipeline.svg" alt="arc-pipeline diagram" width="720"/>

Predicts chronic language outcomes (`wab_aq` severity, `wab_type` subtype)
from lesion geometry — the open stand-in for the access-restricted PLORAS
dataset.

```bash
cd packages/pipelines/python/arc
uv sync
uv run arc features --out features.csv
uv run arc train
```

### soop — Stroke Outcome Optimization Project (ds004889, acute)

<img src="packages/pipelines/python/soop/pipeline.svg" alt="soop-pipeline diagram" width="720"/>

Predicts acute clinical outcomes (`nihss` stroke severity,
`gs_rankin_6isdeath` mRS grade) — ~4× larger than ARC and the test-bed for
the dataset-size hypothesis.

```bash
cd packages/pipelines/python/soop
uv sync
uv run soop features --out features.csv
uv run soop train
```

Both accept `features|train|sweep`; dataset roots resolve via `--dataset`,
`$PLORAS_DATASET`, or `packages/pipelines/data/dataset/<name>` (fetch with
`packages/pipelines/data/download.py`).

## Commands

```bash
pnpm install
pnpm typecheck && pnpm lint && pnpm test && pnpm build
```

See [AGENTS.md](AGENTS.md) for conventions.
