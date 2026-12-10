# arc-universal-brain-model

ARC (ds004884) lesion geometry **+ Universal Brain fMRI embeddings** → WAB
outcome prediction. Third pipeline in `packages/pipelines/python/`, sharing
the ARC cohort and lesion-feature machinery with `arc-pipeline`.

The idea: lesion masks tell you *where* the damage is; Universal Brain's fMRI
encoder tells you what the surviving functional architecture looks like.
`task-naming40` BOLD runs — a language-production task — are embedded through
Meta's Universal Brain Model (UBX engine worker, `device="fmri"`), reduced by
PCA inside cross-validation, and compared against lesion-only baselines on the
same subjects.

## Requirements

- Python `==3.13.18` (same pin as `arc`/`soop` — `antspyx` constraint)
- `arc-pipeline` (path dep, editable) — dataset access + lesion features
- A **UBX engine checkout**: `universal.brain.extensions/packages/engine` as a
  sibling repo, or `$UBX_ENGINE_PROJECT` / `--engine-project`. The engine is
  spawned as a subprocess (`uv run --project … python -m
  universal_brain_engine.worker`) so its Python 3.15.2 / torch stack never
  mixes with this 3.13 environment. First `models.inference` call downloads
  the UB checkpoint from the HF Hub.
- **UB weights are CC BY-NC 4.0** — non-commercial research use only.

## Commands

```bash
uv sync
uv run pytest -q

# 1. survey BOLD coverage (ARC ships task-naming40 + task-rest)
uv run arc-ub scan --task naming40

# 2. audit format compatibility — UB fMRI accepts CIFTI dtseries ONLY
uv run arc-ub check --task naming40 --verbose

# 3. convert volumetric BOLD -> CIFTI dtseries (template-space projection)
uv run arc-ub cifti --task naming40
#    writes <dataset>/derivatives/ub_cifti/sub-*/ses-*/func/*.dtseries.nii

# 4. embed the converted runs through the UBX engine worker
uv run arc-ub embed --dataset ../../data/dataset/arc/derivatives/ub_cifti \
    --task naming40 --size xtiny --max-windows 8 --out ub_embeddings.npz

# 5. CV-compare lesion / UB / lesion+UB on matched subjects
uv run arc-ub train --embeddings ub_embeddings.npz --n-components 10
```

`train` prints one row per model (ridge/RF regression on `wab_aq`,
logreg/RF classification on `wab_type`) × mode. The `lesion` mode is
re-evaluated on the embedding-available subset so all three columns see
identical subjects — the comparison is matched, not confounded by N.

## CIFTI conversion (`arc-ub cifti`)

ARC's BOLD is **volumetric NIfTI in native-ish space** (64×64×33,
~3.2 mm voxels, TR = 10 s). Universal Brain 0.1.1's fMRI processor accepts
**CIFTI `.dtseries.nii` in fsLR space only** — `universal_brain.processor`
reads the TR via `header.get_axis(0)`, an API that exists solely on
`Cifti2Header`; NIfTI-1/NIfTI-2 headers crash before preprocessing starts
(verified: `AttributeError: 'Nifti1Header' object has no attribute
'get_axis'`).

`cifti.py` bridges this with a **template-space projection** (v0, an
explicit approximation — not subject-specific surface reconstruction):

1. Mean BOLD is affine-registered to MNI152 2 mm (ANTsPy, same approach as
   `arc_pipeline.mni`).
2. All 91,282 grayordinates get fixed MNI-mm positions: cortical vertices
   from TemplateFlow `tpl-fsLR_den-32k` midthickness surfaces (vertex ids
   read from HCP's `91282_Greyordinates` node axis), subcortical voxels
   from the template's own 2 mm MNI grid. Templates are SHA-256-verified
   into `~/.cache/ploras-cifti/`.
3. Every TR is trilinearly sampled at those positions in native space
   (inverse point transform + `scipy.ndimage.map_coordinates`).
4. A `.dtseries.nii` is written with a `SeriesAxis` (TR from the NIfTI
   header) and the template's `BrainModelAxis` cloned verbatim — the
   format `CiftiProjector(standard_order=True)` accepts.

Output mirrors BIDS (`sub-*/ses-*/func/*.dtseries.nii`) so
`embed --dataset <out-dir>` works unchanged. Verified end-to-end on the
two local runs: real 128-dim embeddings through `models.inference`.

Caveats: template-space projection ignores individual cortical folding;
TR = 10 s heavily undersamples the HRF; out-of-FOV nodes read 0. Subject-
specific fsLR reconstruction (fMRIPrep/FastSurfer) remains the stronger
path if embedding quality proves insufficient.

## Layout

- `src/arc_universal_brain_model/bold.py` — BIDS `task-*` run discovery +
  CIFTI/volumetric classification (pure pathlib, no nibabel)
- `src/arc_universal_brain_model/cifti.py` — volumetric BOLD → CIFTI
  dtseries (ANTs affine → MNI, grayordinate sampling, dtseries writer)
- `src/arc_universal_brain_model/ubx.py` — stdio JSONL worker client
  (requests/responses/events demux; sequential calls)
- `src/arc_universal_brain_model/embed.py` — per-run `models.inference` →
  pooled-token mean → per-subject mean → `ub_embeddings.npz`
- `src/arc_universal_brain_model/model.py` — matched-subject CV comparison;
  PCA inside `ColumnTransformer`/`Pipeline` (per-fold, no leakage)
- `src/arc_universal_brain_model/cli.py` — `scan | check | cifti | embed | train`
- `tests/` — synthetic-tree unit tests (no dataset, no UBX needed)
- `notebooks/analysis.ipynb` — executable walkthrough

## Conventions

- Reuses `arc_pipeline.dataset`/`features`/`model` — no duplicated lesion or
  outcome machinery; `arc train` numbers remain the reference baseline.
- Engine access is subprocess-only: the JSONL protocol is the stable
  contract, and the py3.13/py3.15.2 split is deliberate.
- Incompatible inputs are skipped and reported (`check --verbose`,
  `report["skipped"]` in the npz meta) — never fed to the engine.

## Data contract

- Input: `../../data/dataset/arc/` — `participants.tsv` +
  `sub-*/ses-*/func/*_bold.nii[.gz]` / `*.dtseries.nii`
- BOLD fetch: `../../data/download.py --dataset arc --match naming40`
  (~11.5 GB for all 894 naming40 runs; `task-rest` is ~115 GB — avoid
  unless needed). Only ~193/228 subjects have naming40 coverage.
- Output: `ub_embeddings.npz` (`subjects`, `X`, `meta_json`) + CV tables
  on stdout. Nothing is committed — `*.npz`, `features.csv` are gitignored
  by convention.

## Validation

`uv run pytest -q` (synthetic tests, no dataset needed) +
`uv run arc-ub scan|check|cifti|embed` against `../../data/dataset/arc`.
CIFTI conversion + engine embed verified end-to-end on the two local
naming40 runs (sub-M2160, sub-M2175).
