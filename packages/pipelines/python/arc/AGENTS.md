# AGENTS.md — packages/pipelines/python/arc

`arc-pipeline` uv project: lesion-mask → WAB outcome prediction on the
Aphasia Recovery Cohort (OpenNeuro **ds004884**), the open stand-in for the
access-restricted PLORAS dataset. `README.md` (project root) holds the
brief; `../references/` holds the seed-paper corpus.

## Structure

- `src/arc_pipeline/dataset.py` — participants.tsv + lesion-mask index;
  dataset root resolves via arg > `$PLORAS_DATASET` >
  `../../data/dataset/arc`
- `src/arc_pipeline/features.py` — native-space mask → geometry features
  (volume, laterality, normalized centroid, bbox); per-subject = largest mask
- `src/arc_pipeline/model.py` — 5-fold CV: Ridge/RF regression on `wab_aq`,
  LogReg/RF classification on `wab_type` (classes ≥5 subjects);
  `COVARIATE_COLUMNS` (`age_at_stroke`) is in the design matrix by default,
  class_weight="balanced", labels fit as integer codes
- `src/arc_pipeline/report.py` — `write_report`: 4 PNGs (pred-vs-actual,
  confusion matrix, feature importance, target distribution) from the CV run
- `src/arc_pipeline/cli.py` — `arc features|train|sweep` entry point;
  `train --features features.csv` reuses a built table, `--report DIR` writes
  figures, `--n-splits` sets CV folds, `--lesion-only` drops covariates,
  `--exclude-class <label>` drops a class; `sweep` runs `SWEEP_PRESETS`
  (default/lesion-only/no-global/lesion-no-global) over one table and prints
  a comparison table (`--configs`, `--json`)
- `tests/` — synthetic-mask unit tests (no dataset needed)
- `notebooks/` — `analysis.ipynb` (pipeline walkthrough),
  `paper.ipynb` (paper-structured manuscript, executed)

## Data contract

- Input: `../../data/dataset/arc/` — `participants.tsv`
  (wab_aq/wab_type/wab_days + covariates) and
  `derivatives/lesion_masks/**/_desc-lesion_mask.nii.gz` (228 subjects,
  **native T2w space** — no cross-subject voxel comparison without MNI
  registration)
- Raw imaging is NOT local (293 GB); fetch subsets with
  `../../data/download.py --match sub-XXX` (writes into `dataset/arc/`)
- Output: `features.csv` (gitignored), CV metrics on stdout

## Commands

```bash
uv sync
uv run pytest -q
uv run arc features --out features.csv   # build subject feature table
uv run arc train                         # CV benchmarks both targets
uv run --with nbconvert jupyter nbconvert --to notebook --execute --inplace notebooks/paper.ipynb
```

## Conventions

- Masks are native-space → features must stay registration-free
  (volume/geometry/laterality); atlas-region fractions are the planned
  extension once T1w scans are fetched
- Small N (228), imbalanced classes — prefer regularized models; document
  baselines (`dummy_baselines`) alongside any new model
- `wab_type` values `None`/`n/a` are excluded from classification
  (`MIN_CLASS_COUNT = 5`)

## Validation

`uv run pytest -q` (11 tests) + `uv run arc train` must run against
`../../data/dataset/arc`; notebooks must execute via nbconvert without
errors.
