---
title: What limits acute stroke-outcome prediction? Lesion geometry on 1,262 SOOP subjects
description: We extracted ten registration-free features from 1,262 acute-stroke lesion masks and predicted NIHSS severity with R² ≈ .31 — then found the learning curve plateaus, unlike the chronic ARC cohort.
date: 2026-12-05
order: 2
tags: [stroke, nihss, machine-learning, lesion-mapping, open-data]
---

Our [ARC study](/blog/arc-lesion-geometry/) showed that ten hand-crafted features from chronic stroke-lesion masks predict language impairment (WAB-AQ) with R² ≈ .41 at *N* = 228 — and that the learning curve was still rising. The obvious follow-up: does more data help? The Stroke Outcome Optimization Project (SOOP, OpenNeuro ds004889) is the acute-stage companion from the same recruitment — 1,715 admissions, ~1,461 ischaemic strokes, CC0.

This post is the SOOP counterpart: predict **acute** NIHSS severity and discharge mRS from lesion geometry alone.

## The data

SOOP gives each subject T1w, FLAIR, and diffusion-derived imaging plus manually delineated lesion masks in **three temporal variants** — union, acute-visible, chronic-visible — all in native TRACE space (~0.94 × 0.94 × 6 mm). Clinical scores include NIHSS (admission severity, 0–42) and mRS (global outcome, 0–6).

After quality filtering — ten masks across six subjects were degenerate slabs that produced absurd centroids — the analysable cohort was **1,262 subjects**: 944 with NIHSS, 620 with mRS.

## Same features, different outcome

We reused the ARC feature contract: volume, laterality vs the FOV midline, FOV-normalised centroid, bounding-box extents — plus SOOP-specific stage features (`volume_{acute,chronic}`, `frac_*`, `laterality_*`).

Univariately, lesion volume correlated with NIHSS at **Spearman ρ = +.478** (*p* ≈ 5×10⁻⁵⁵) — weaker than ARC's volume–WAB-AQ (*ρ* = −.71) but on a broader, noisier outcome. Chronic-stage volume was essentially uncorrelated (*ρ* = +.04, *p* = .27) — the first hint that lesion *stage* matters.

## Multivariate results

Five-fold CV, ridge + random forest vs a dummy baseline:

- **Ridge**: MAE = 5.07 NIHSS points, R² = .319
- **Random forest**: MAE = 5.10, R² = .313
- **Dummy**: MAE = 6.72, R² ≈ 0

![Predicted vs true NIHSS under cross-validation](/blog/soop-lesion-geometry/figure-1.png)

*Figure 1. Predicted vs. true NIHSS (5-fold CV, N = 944). MAE ≈ 5 points on the 0–42 scale — real signal, not decision-grade.*

Again linear ≈ nonlinear — the mapping is close to monotone. The ablation replicated ARC's covariate-null result, more mildly: covariates alone R² = .002, and adding them *reduced* R² .319 → .304.

## The interesting part: which features matter

Permutation importance produced the study's key finding:

![Permutation importance for NIHSS prediction](/blog/soop-lesion-geometry/figure-2.png)

*Figure 2. Permutation importance (mean R² drop). Acute-stage volume and superior–inferior position dominate; chronic features contribute ~nothing.*

- **`volume_acute_mm3`** — the single most important feature (R² drop .423)
- **`centroid_y`** — superior–inferior position, second (.398)
- Union `volume_mm3` third (.197)
- **Chronic-stage features ≈ 0** — `volume_chronic` .004, `frac_*` ~.002

Lesion masks are **not interchangeable across timepoints**: what was visible on acute imaging predicts acute severity; what persisted to chronic imaging carries no signal for it. Any pipeline pooling mask variants would dilute exactly the informative component.

## Does more data help? The plateau

![Learning curve for NIHSS prediction](/blog/soop-lesion-geometry/figure-3.png)

*Figure 3. Learning curve (ridge). R² plateaus at ~.30 from n = 400 — unlike ARC's still-rising curve.*

ARC's curve was still climbing at *N* = 228; SOOP's **plateaus at ~*n* = 400** (.30 → .31 from 400 to 944 subjects). Two readings:

1. **Feature resolution binds first** — TRACE masks at 6 mm slices are coarser than ARC's T2w masks, capping what geometry can express
2. **Outcome noise sets the ceiling** — NIHSS is a multi-domain clinical rating with known rater variability; WAB-AQ is a more focal psychometric test

Either way: for acute severity, more subjects of the same kind won't push R² much higher. The "big data benefit" has a measurement-defined ceiling.

## mRS classification: near chance

Seven-class outcome classification was hard, replicating ARC's severity≫syndrome asymmetry:

![Row-normalised mRS confusion matrix](/blog/soop-lesion-geometry/figure-4.png)

*Figure 4. mRS confusion (random forest, N = 620). Predictions concentrate on central grades; extremes fail.*

RF: accuracy .255, balanced accuracy .216 vs majority baseline .223 — essentially chance on the honest metric. mRS = 1 (near-independent) was best recovered (recall .41); mRS = 0 recall .09; mRS = 6 (death, *n* = 42) recall .19 — death depends on complications and care, not lesion anatomy.

## SOOP vs ARC vs PLORAS

| | SOOP (acute) | ARC (chronic) |
|---|---|---|
| N (analysable) | 1,262 (944 NIHSS) | 228 (WAB-AQ) |
| Target | NIHSS 0–42 / mRS 0–6 | WAB-AQ 0–100 / aphasia subtype |
| Best R² | .32 | .41 |
| Learning curve | **plateaus ~n=400** | still rising at n=228 |
| Covariates | no help (R² .32→.30) | hurt (R² .41→.16) |
| Classification | ~chance (7-class mRS) | ~chance (5-class subtype) |

The contrast is the finding: **bigger N did not yield bigger R²**. SOOP's plateau suggests its binding constraint is anatomical resolution or outcome noise — ARC's rising curve suggests its constraint may genuinely be sample size. Two open cohorts, two different bottlenecks — exactly the kind of boundary condition the PLORAS "big data benefit" narrative needed.

## Limitations

Native-space masks with approximate midlines; 6 mm slice thickness caps z-resolution; single-centre cohort; cross-sectional — neither dataset addresses recovery *trajectory*, the actual PLORAS target. mRS = 6 conflates death with disability.

## Reproduce it

Everything is committed: `packages/pipelines/data/download.py --dataset soop` fetches the snapshot, `packages/pipelines/python/soop` holds the pipeline (`soop features|train`, 5/5 tests), and `notebooks/paper.ipynb` regenerates every number and figure above.

Next steps: MNI atlas parcellation (both pipelines), DWI/ADC features to test whether the plateau is geometry-specific, SOOP→ARC transfer learning, and ordinal mRS modelling.

*Dataset: SOOP, ds004889 v1.1.2 (Absher et al., 2024, CC0). Code: github.com/hieudoanm/ploras.*

## References

Absher, J., Goncher, S., Newman-Norlund, R., Perkins, N., Yourganov, G., Vargas, J., Sivakumar, S., Parti, N., Sternberg, S., Teghipco, A., Gibson, M., Wilson, S., Bonilha, L., & Rorden, C. (2024). The stroke outcome optimization project: Acute ischemic strokes from a comprehensive stroke center. *Scientific Data*, 11, 839. https://doi.org/10.1038/s41597-024-03667-5

Brott, T., Adams, H. P., Olinger, C. P., Marler, J. R., Barsan, W. G., Biller, J., Eberlein, S. M., Hertzberg, V., Johnston, S. C., Love, M. B., Monday, B., & Spilker, J. (1989). Measurements of acute cerebral infarction: A clinical examination scale. *Stroke*, 20(7), 864–870. https://doi.org/10.1161/01.STR.20.7.864

Gibson, M., Newman-Norlund, R., Bonilha, L., Fridriksson, J., Hickok, G., Hillis, A. E., den Ouden, D.-B., & Rorden, C. (2024). The Aphasia Recovery Cohort, an open-source chronic stroke repository. *Scientific Data*, 11, 981. https://doi.org/10.1038/s41597-024-03819-7

Saranti, M., Neville, D., White, A., Rotshtein, P., Hope, T. M., Price, C. J., & Bowman, H. (2025). Predicting language outcome after stroke using machine learning: in search of the big data benefit. *NeuroImage: Clinical*, 103858. https://doi.org/10.1016/j.nicl.2025.103858

van Swieten, J. C., Koudstaal, P. J., Visser, M. C., Schouten, H. J., & van Gijn, J. (1988). Interobserver agreement for the assessment of handicap in stroke patients. *Stroke*, 19(5), 604–607. https://doi.org/10.1161/01.STR.19.5.604
