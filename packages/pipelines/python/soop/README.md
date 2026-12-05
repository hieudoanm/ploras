# soop-pipeline — acute stroke outcome prediction (ds004889 SOOP)

Lesion-mask → clinical-outcome models on the Stroke Outcome Optimization
Project (OpenNeuro ds004889 v1.1.2, CC0): the **acute-stage companion** to
the Aphasia Recovery Cohort (ARC, ds004884) used by `../arc`.

| | SOOP (this package) | ARC (`../arc`) |
| --- | --- | --- |
| OpenNeuro | ds004889 v1.1.2 | ds004884 v1.0.2 |
| Stage | **Acute** stroke | Chronic stroke |
| Subjects | 1,715 enrolled (~1,455 with lesion masks) | 230 participants |
| Imaging | T1w, FLAIR, DWI (ADC + TRACE) | T1w/T2w/FLAIR + task/rest BOLD + DWI |
| Lesion masks | `derivatives/lesion_masks/` — union + acute + chronic variants, native TRACE space | `derivatives/lesion_masks/` — one mask per session, native T2w space |
| Outcomes | `nihss` (stroke severity 0–42), `gs_rankin_6isdeath` (mRS 0–6) | `wab_aq` (aphasia severity), `wab_type` (subtype) |
| Analysis N | ~949 with mask + NIHSS | 228 |

## Quickstart

```bash
uv sync
uv run soop features --out features.csv   # subject × feature table
uv run soop train                         # CV benchmarks (NIHSS + mRS)
uv run pytest -q
```

Dataset root resolves via `--dataset`, `$PLORAS_DATASET`, or the default
`../../data/dataset/soop`. Fetch missing data with
`../../data/download.py --dataset soop [--match SUBSTR]`.

## Targets

- **`nihss`** — NIH Stroke Scale at admission (0–42, higher = worse).
  ~1,106 non-missing; ~949 overlap with lesion masks. Regression target.
- **`gs_rankin_6isdeath`** — modified Rankin Scale (0–6; 6 = death).
  ~738 non-missing, all seven grades well-populated (43–167 per class).
  Ordinal classification target.

## Features

Same registration-free geometry contract as `arc_pipeline`, computed per
mask variant and aggregated per subject:

- Union-mask geometry: `volume_mm3`, `laterality`, `centroid_{x,y,z}`,
  `bbox_{x,y,z}_mm`
- Stage breakdown: `volume_{acute,chronic}_mm3`, `frac_{acute,chronic}`,
  `laterality_{acute,chronic}`, `n_masks`

Because SOOP is acute and ~4× larger than ARC, it is the natural test-bed
for the "dataset size is the binding constraint" hypothesis from the ARC
study — and a candidate source of pre-training data for chronic-outcome
models.
