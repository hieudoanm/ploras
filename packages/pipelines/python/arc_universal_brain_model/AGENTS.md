# AGENTS.md — packages/pipelines/python/arc_universal_brain_model

`arc-universal-brain-model` uv project: ARC (ds004884) lesion geometry +
Universal Brain fMRI embeddings → WAB outcome prediction. Companion to
`arc-pipeline` (same cohort, reuses its dataset/features/model modules) —
adds a functional-imaging feature block via the UBX engine worker.

## Structure

- `src/arc_universal_brain_model/bold.py` — BIDS `task-*` BOLD discovery;
  `format_kind` classifies `cifti` vs `volumetric` (UB fMRI = CIFTI only)
- `src/arc_universal_brain_model/cifti.py` — volumetric BOLD → CIFTI
  dtseries: ANTs affine to MNI152, grayordinate sampling at the 91,282
  HCP nodes (template-space approximation — see README caveats)
- `src/arc_universal_brain_model/ubx.py` — subprocess client for the UBX
  engine stdio JSONL worker; engine project resolves arg >
  `$UBX_ENGINE_PROJECT` > sibling `universal.brain.extensions` checkout
- `src/arc_universal_brain_model/embed.py` — `models.inference` per run →
  pooled mean → subject mean → `ub_embeddings.npz`
- `src/arc_universal_brain_model/model.py` — matched-subject CV comparison
  (`lesion` / `ub` / `lesion+ub`); PCA inside CV pipelines, no leakage
- `src/arc_universal_brain_model/cli.py` — `arc-ub scan|check|cifti|embed|train`
- `tests/` — synthetic unit tests (no dataset/UBX needed)
- `notebooks/analysis.ipynb` — executable walkthrough

## Data contract

- Input: `../../data/dataset/arc/` (same root as `arc-pipeline`);
  `participants.tsv` + `sub-*/ses-*/func/` BOLD runs
- UB fMRI contract: CIFTI `.dtseries.nii` in fsLR space ONLY. ARC ships
  volumetric NIfTI → `cifti` converts to `derivatives/ub_cifti/` (mirrors
  BIDS layout, so `embed --dataset <out-dir>` works unchanged);
  `check` still reports raw ARC runs as volumetric
- Output: `ub_embeddings.npz` + stdout CV tables; nothing committed

## Conventions

- Python `==3.13.18` (antspyx pin, same as arc/soop); engine runs in its own
  py3.15.2 env via subprocess — never import `universal_brain*` here
- Path dep on `../arc` (`arc-pipeline`, editable) — reuse, don't duplicate
- Sequential worker calls only (encoder cache amortises model load);
  per-run errors are collected in `report["errors"]`, not fatal
- UB weights CC BY-NC 4.0 — non-commercial use only

## Commands

```bash
uv sync
uv run pytest -q
uv run arc-ub scan --task naming40
uv run arc-ub check --task naming40 --verbose
uv run arc-ub cifti --task naming40
uv run arc-ub embed --dataset ../../data/dataset/arc/derivatives/ub_cifti \
    --task naming40 --size xtiny --out ub_embeddings.npz
uv run arc-ub train --embeddings ub_embeddings.npz
```

## Validation

`uv run pytest -q` must pass; `scan`/`check`/`cifti` must run against
`../../data/dataset/arc`. `embed`/`train` verified end-to-end on the two
local naming40 runs (sub-M2160, sub-M2175); the full-cohort CI path
(dataset download → cifti → lane-sharded embed → merge → train) lives in
`.github/workflows/train-models.yaml` (`train-arc-ub` job, manual
dispatch, ~6 h budget).
