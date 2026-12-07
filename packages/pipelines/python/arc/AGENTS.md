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
  (volume, laterality, normalized centroid, bbox); per-subject = largest mask;
  `build_feature_table(atlas=True)` adds `aal_*` columns via `mni.py`
- `src/arc_pipeline/mni.py` — affine-registers each subject's T2w source to
  MNI152 2 mm (ANTsPy, Mattes MI), warps the lesion mask, fractionates
  lesion voxels over the AAL3 atlas (166 `aal_<Region>` columns = fraction
  of lesion per region); warped masks cached as packed npz under
  `derivatives/mni_atlas/` (covered by the CI dataset cache)
- `src/arc_pipeline/model.py` — 5-fold CV: Ridge/RF regression on `wab_aq`,
  LogReg/RF classification on `wab_type` (classes ≥5 subjects);
  `COVARIATE_COLUMNS` (`age_at_stroke`) is in the design matrix by default,
  class_weight="balanced", labels fit as integer codes
- `src/arc_pipeline/report.py` — `write_report`: 4 PNGs (pred-vs-actual,
  confusion matrix, feature importance, target distribution) from the CV run
- `src/arc_pipeline/cli.py` — `arc features|train|sweep` entry point;
  `train --features features.csv` reuses a built table, `--report DIR` writes
  figures, `--n-splits` sets CV folds, `--lesion-only` drops covariates,
  `--exclude-class <label>` drops a class, `--no-atlas` skips MNI/AAL
  features when rebuilding the table; `sweep` runs `SWEEP_PRESETS`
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
- Atlas features need the source scan `sub-*/ses-*/anat/*_T2w.nii.gz`
  per masked session — fetch with
  `../../data/download.py --dataset arc --match _T2w.nii.gz` (~2 GB for
  all 441 sessions); subjects without it get NaN `aal_*` columns and drop
  out of the design matrix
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

- Python is pinned `>=3.13,<3.14` — `antspyx` has no cp315 wheels and caps
  `numpy<2.4`/`scipy<1.16` (hence `numpy==2.3.5`)
- Masks are native-space → geometry features stay registration-free;
  `aal_*` region fractions come from affine MNI registration of the T2w
  source. AAL3 is cerebrum-only — infratentorial lesions land in "outside
  atlas" (fractions sum to <1); upgrade path is a whole-brain atlas
  (e.g. AICHA) or nonlinear registration
- Small N (228), imbalanced classes — prefer regularized models; document
  baselines (`dummy_baselines`) alongside any new model
- `wab_type` values `None`/`n/a` are excluded from classification
  (`MIN_CLASS_COUNT = 5`)

## Validation

`uv run pytest -q` (14 tests) + `uv run arc train` must run against
`../../data/dataset/arc`; notebooks must execute via nbconvert without
errors. Atlas registration is exercised in CI (`train-models.yaml`), not
locally.
