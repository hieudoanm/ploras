# arc-pipeline — ARC lesion→outcome analysis

Predicts chronic post-stroke language outcomes (WAB-AQ severity,
`wab_type` subtype) from lesion-mask geometry on the **Aphasia Recovery
Cohort** (OpenNeuro ds004884) — the open stand-in for the access-restricted
PLORAS dataset. See `../README.md` for the project brief and
`notebooks/paper.ipynb` for the paper-structured manuscript.

## Layout

- `src/arc_pipeline/dataset.py` — participants.tsv + lesion-mask index;
  dataset root resolves via arg > `$PLORAS_DATASET` >
  `../../data/dataset/arc`
- `src/arc_pipeline/features.py` — native-space mask → geometry features
  (volume, laterality, normalized centroid, bbox)
- `src/arc_pipeline/model.py` — 5-fold CV: Ridge/RF regression on
  `wab_aq`, LogReg/RF classification on `wab_type`
- `src/arc_pipeline/cli.py` — `arc features|train`
- `tests/` — synthetic-mask unit tests (no dataset needed)
- `notebooks/` — `analysis.ipynb` (pipeline walkthrough),
  `paper.ipynb` (paper-structured manuscript)

## Commands

```bash
uv sync
uv run pytest -q
uv run arc features --out features.csv
uv run arc train
uv run --with nbconvert jupyter nbconvert --to notebook --execute --inplace notebooks/paper.ipynb
```

Dataset: `../../data/dataset/arc/` (BIDS mirror; raw imaging fetched on
demand via `../../data/download.py --match sub-XXX`).
