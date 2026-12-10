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

### arc-universal-brain-model — lesion geometry + UB fMRI embeddings (ds004884)

A third pipeline on the ARC cohort: `task-naming40` BOLD runs are embedded
through Meta's Universal Brain Model via the UBX engine worker (subprocess
JSONL — the engine's py3.15.2 stack never mixes with the pipeline's 3.13),
reduced by per-fold PCA, and CV-compared against lesion-only features on
matched subjects (`lesion` / `ub` / `lesion+ub`). ARC's BOLD is volumetric
while UB's fMRI path accepts CIFTI dtseries only — `arc-ub cifti` bridges
that with a template-space projection onto the 91,282 HCP grayordinates
(verified end-to-end: real embeddings through `models.inference`). See the
package README for caveats.

```bash
cd packages/pipelines/python/arc_universal_brain_model
uv sync
uv run arc-ub scan --task naming40
uv run arc-ub cifti --task naming40    # volumetric -> CIFTI dtseries
uv run arc-ub embed --dataset ../../data/dataset/arc/derivatives/ub_cifti \
    --task naming40 --out ub_embeddings.npz
uv run arc-ub train --embeddings ub_embeddings.npz
```

## Commands

```bash
pnpm install
pnpm typecheck && pnpm lint && pnpm test && pnpm build
```

See [AGENTS.md](AGENTS.md) for conventions.
