# soop — SOOP (ds004889) acute-stroke outcome pipeline

SOOP-pipeline uv project: lesion-mask → clinical-outcome prediction on the
Stroke Outcome Optimization Project (OpenNeuro **ds004889** v1.1.2), the
acute-stage companion to ARC (ds004884). `README.md` (project root) holds
the brief; `../.references/` holds the seed-paper corpus.

## Structure

- `src/soop_pipeline/dataset.py` — participants.tsv + lesion-mask index;
  dataset root resolves via arg > `$PLORAS_DATASET` >
  `../../data/dataset/soop`
- `src/soop_pipeline/features.py` — native-space mask → geometry features
  (volume, laterality, normalized centroid, bbox) for the union mask plus
  per-stage (`acute`/`chronic`) volumes, fractions, and lateralities;
  `build_feature_table(atlas=True)` adds `aal_*` columns via `mni.py`
- `src/soop_pipeline/mni.py` — affine-registers each union mask's TRACE
  source to MNI152 2 mm (ANTsPy, Mattes MI), warps the mask, fractionates
  lesion voxels over the AAL3 atlas (166 `aal_<Region>` columns = fraction
  of lesion per region); warped masks cached as packed npz under
  `derivatives/mni_atlas/` (covered by the CI dataset cache)
- `src/soop_pipeline/model.py` — 5-fold CV: Ridge/RF regression on `nihss`,
  LogReg/RF classification on `gs_rankin_6isdeath` (mRS 0–6, classes ≥5);
  covariates (`COVARIATE_COLUMNS`: age/bmi/stroke history) are in the design
  matrix by default, class_weight="balanced", labels fit as integer codes
- `src/soop_pipeline/report.py` — `write_report`: 4 PNGs (pred-vs-actual,
  confusion matrix, feature importance, target distribution) from the CV run
- `src/soop_pipeline/cli.py` — `soop features|train|sweep` entry point;
  `train --features features.csv` reuses a built table, `--report DIR` writes
  figures, `--n-splits` sets CV folds, `--lesion-only` drops covariates,
  `--no-atlas` skips MNI/AAL features when rebuilding the table,
  `--exclude-class <label>` drops a class (e.g. `6` = mRS death);
  `sweep` runs `SWEEP_PRESETS` (default/lesion-only/no-death/lesion-no-death)
  over one table and prints a comparison table (`--configs`, `--json`)
- `tests/` — synthetic-mask unit tests (no dataset needed)

## Data contract

- Input: `../../data/dataset/soop/` — `participants.tsv`
  (`nihss`/`gs_rankin_6isdeath` outcomes + demographics) and
  `derivatives/lesion_masks/**/sub-*_desc-lesion*_mask.nii.gz`
  (~1,455 subjects, **native TRACE/DWI space** — no cross-subject voxel
  comparison without registration)
- Mask variants per subject: `desc-lesion_mask` (union),
  `desc-lesionAcute_mask`, `desc-lesionChronic_mask`
- Atlas features need the source scan `sub-XXX/dwi/sub-XXX_rec-TRACE_dwi.nii.gz`
  per masked subject — fetch with
  `../../data/download.py --dataset soop --match _rec-TRACE_dwi.nii.gz`
  (~1 GB for all 1,715 subjects); subjects without it get NaN `aal_*`
  columns and drop out of the design matrix
- Raw imaging is NOT local (72 GB); fetch subsets with
  `../../data/download.py --dataset soop --match sub-XXX`
- Output: `features.csv` (gitignored), CV metrics on stdout

## Commands

```bash
uv sync
uv run pytest -q
uv run soop features --out features.csv   # build subject feature table
uv run soop train                         # CV benchmarks both targets
```

## Conventions

- Python is pinned `>=3.13,<3.14` — `antspyx` has no cp315 wheels and caps
  `numpy<2.4`/`scipy<1.16` (hence `numpy==2.3.5`)
- Masks are native-space → geometry features stay registration-free;
  `aal_*` region fractions come from affine MNI registration of the TRACE
  source. AAL3 is cerebrum-only — infratentorial lesions land in "outside
  atlas" (fractions sum to <1); upgrade path is a whole-brain atlas
  (e.g. AICHA) or nonlinear registration
- Larger N than ARC (~950 with mask + NIHSS) but acute-stage, cross-sectional
  outcomes — keep `dummy_baselines` alongside any new model
- `gs_rankin_6isdeath` encodes death as 6 — `train --exclude-class 6` treats
  it as missing rather than a class (CV bal_acc improves ~0.23→~0.27); decide
  per analysis which convention to report

## Validation

`uv run pytest -q` (14 tests) + `uv run soop train` must run against
`../../data/dataset/soop`. Atlas registration is exercised in CI
(`train-models.yaml`), not locally.
