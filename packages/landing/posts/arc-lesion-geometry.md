---
title: Can lesion geometry alone predict post-stroke aphasia severity?
description: We trained interpretable models on 228 open stroke-lesion masks from the Aphasia Recovery Cohort and predicted chronic language impairment with R² ≈ .4 — without a single MRI scan.
date: 2026-12-05
order: 1
tags: [stroke, aphasia, machine-learning, lesion-mapping, open-data]
---

The [PLORAS project](https://www.ucl.ac.uk/brain-sciences/ploras) has shown that machine learning on structural MRI can predict language recovery after stroke — but its cohort is restricted. For our MSc project we asked a narrower, more honest question: **what can you do with completely open data?**

The answer, surprisingly, is "quite a lot." Using only the [Aphasia Recovery Cohort](https://openneuro.org/datasets/ds004884) (ARC, OpenNeuro ds004884) — clinical scores plus 228 lesion masks — we predicted chronic aphasia severity with an R² of about .4 using ten hand-crafted geometric features. No registered scans, no deep learning, no data access agreement.

This post is the write-up. The full study lives as an executable notebook in the repo.

## The data

ARC contains 230 chronic-stroke participants with aphasia. For each subject we had:

- **`participants.tsv`** — demographics plus the Western Aphasia Battery Aphasia Quotient (`wab_aq`, severity 0–100) and aphasia subtype (`wab_type`)
- **`derivatives/lesion_masks/`** — stroke-lesion NIfTI masks, one per imaging session

After filtering to subjects with both a mask and a valid WAB score, the analysable cohort was **228 participants** — a genuinely impaired sample (WAB-AQ from 5 to 100, median ~74), not a ceiling-dominated one.

The catch: masks live in each subject's **native T2w space**. There is no shared voxel grid, so you cannot do voxel-wise lesion-symptom mapping without registering every scan — a heavy preprocessing step we deliberately skipped for this first pass.

## Ten features, no registration

Instead of voxels, we extracted features that are meaningful regardless of scanner geometry:

| Feature                       | What it captures                                  |
| ----------------------------- | ------------------------------------------------- |
| `volume_mm3`                  | Total lesion volume (the classic predictor)       |
| `laterality`                  | Left/right asymmetry vs the field-of-view midline |
| `centroid_{x,y,z}`            | Lesion centre, normalized within the FOV          |
| `bbox_{x,y,z}_mm`             | Lesion extent along each axis                     |
| `n_masks`, `total_volume_mm3` | Session counts and multi-session volume           |

This is intentionally primitive — closer to the "simple features dominate" finding of Saranti et al. (2025) on PLORAS than to White et al.'s (2024) multimodal deep-learning pipeline.

## Severity prediction

We trained two models under five-fold cross-validation: ridge regression (linear) and a random forest (nonlinear), against a dummy baseline predicting the training-fold mean.

The headline result:

- **Ridge**: MAE = 17.75 WAB-AQ points, R² = .412
- **Random forest**: MAE = 17.60, R² = .390
- **Dummy baseline**: MAE = 24.6, R² ≈ 0

![Predicted vs true WAB-AQ under cross-validation](/blog/arc-lesion-geometry/figure-1.png)

*Figure 1. Predicted vs. true WAB-AQ severity (5-fold CV, N = 228). The compression toward the mean is expected under squared-error-optimal prediction.*

The near-identical performance of linear and nonlinear models is itself informative: the lesion→outcome mapping in this feature space looks close to monotone, dominated by a single variable.

### Lesion volume carries most of the signal

Univariately, lesion volume correlated with impairment at **Spearman ρ = −.706** (*p* ≈ 1×10⁻³⁶) — larger lesions, worse language. That single number explains most of the multivariate R².

Permutation importance on the random forest confirmed it: the two collinear volume features caused R² drops of .335 and .290 — read together, one volume effect. What came next was more interesting:

![Permutation importance of the ten geometric features](/blog/arc-lesion-geometry/figure-2.png)

*Figure 2. Permutation importance (mean R² drop) for the random-forest regressor. Volume dominates; the superior–inferior (y) axis outranks left–right.*

The **superior–inferior axis outranked the left–right axis** — counterintuitive for a classically left-lateralised function, but plausible because vertical position proxies the temporal–parietal language zone. Laterality contributed almost nothing (.006), though at N = 228 we can't distinguish a small true effect from noise.

### Covariates hurt

The most surprising result was the ablation. Age, sex, race, and time-post-stroke **alone were worse than predicting the mean** (R² = −.257). Adding them to lesion features *reduced* R² from .412 to .164.

This mirrors Saranti et al.'s (2025) PLORAS finding that simple features dominate — and suggests that at modest N, extra dimensions inject variance the model can't exploit.

## Is the model data-limited?

A subsample learning curve says yes — probably:

![Learning curve: mean CV R² by training-set size](/blog/arc-lesion-geometry/figure-3.png)

*Figure 3. Learning curve for the ridge regressor. R² is still rising at n = 200 — the cohort is likely on the steep part of the curve, not at an asymptote.*

Extrapolation is speculative, but if the trajectory holds, a ~500-subject ARC-equivalent cohort with the same features might reach R² ≈ .5–.6. Dataset size, not model capacity, is the binding constraint — the same conclusion Saranti et al. reached on PLORAS, now with open data.

## Subtype classification: much harder

Predicting *which* aphasia syndrome (Broca, Wernicke, Anomic, …) was a different story. The random forest reached accuracy = .622, but **balanced accuracy = only .364** — and the majority-class baseline already gets .440 accuracy by always predicting "Broca."

![Row-normalised confusion matrix for aphasia-subtype classification](/blog/arc-lesion-geometry/figure-4.png)

*Figure 4. Row-normalised confusion matrix (random forest, N = 193). Global and Wernicke cases were never correctly classified.*

Predictions collapsed onto the two dominant classes: Broca recovered well (recall .82), Anomic moderately, while Global (*n* = 14) and Wernicke (*n* = 7) were *never* correctly classified. Whether that's too little data, too coarse anatomy, or genuine lesion overlap between syndromes, these data can't say.

## What this means

- **Open data is viable for the question.** Lesion geometry alone explains ~40% of chronic severity variance — respectable for ten interpretable features and no imaging pipeline.
- **Severity ≠ syndrome.** The same features that predict *how impaired* someone is fail at *which kind* of aphasia they have — an important caution for clinical translation.
- **N is the bottleneck.** The learning curve and the covariate ablation both point the same way: more subjects will help more than better models.

### Limitations

Native-space masks mean our positional features are approximate (FOV midline ≠ anatomical midline). Cross-sectional chronic data can't speak to recovery trajectories. And 228 subjects is small for anything beyond the simplest models — deep learning would be malpractice here, not innovation.

## Reproduce it

Everything is in the repo: the dataset fetcher (`packages/pipelines/data/download.py`), the feature/model pipeline (`packages/pipelines/python/arc`), and the full manuscript as an executable notebook (`notebooks/paper.ipynb`) that regenerates every number and figure in this post.

The natural next steps are atlas-based parcellation once T1w scans are fetched, disconnectome features from the DWI data ARC already ships, and — the real prize — testing whether ARC-trained models transfer to PLORAS.

*Dataset: Aphasia Recovery Cohort, ds004884 v1.0.2 (Gibson et al., 2024, CC0). Code: github.com/hieudoanm/ploras.*

## References

Gibson, M., Newman-Norlund, R., Bonilha, L., Fridriksson, J., Hickok, G., Hillis, A. E., den Ouden, D.-B., & Rorden, C. (2024). The Aphasia Recovery Cohort, an open-source chronic stroke repository. *Scientific Data*, 11, 981. https://doi.org/10.1038/s41597-024-03819-7

Kertesz, A. (2006). *Western Aphasia Battery–Revised (WAB-R)*. Pearson.

Saranti, M., Neville, D., White, A., Rotshtein, P., Hope, T. M., Price, C. J., & Bowman, H. (2025). Predicting language outcome after stroke using machine learning: in search of the big data benefit. *NeuroImage: Clinical*, 103858. https://doi.org/10.1016/j.nicl.2025.103858

White, A., Saranti, M., Garcez, A. D. A., Hope, T. M., Price, C. J., & Bowman, H. (2024). Predicting recovery following stroke: deep learning, multimodal data and feature selection using explainable AI. *NeuroImage: Clinical*, 103638. https://doi.org/10.1016/j.nicl.2024.103638
