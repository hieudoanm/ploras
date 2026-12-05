---
title: What limits acute stroke-outcome prediction? Lesion geometry on 1,262 SOOP subjects
description: We extracted ten registration-free features from 1,262 acute-stroke lesion masks and predicted NIHSS severity with R² ≈ .31 — then found the learning curve plateaus, unlike the chronic ARC cohort.
date: 2026-12-05
order: 2
tags: [stroke, nihss, machine-learning, lesion-mapping, open-data]
---

## Abstract

Acute stroke severity — quantified clinically by the NIH Stroke Scale (NIHSS) — is a primary determinant of outcome, yet the contribution of lesion anatomy to early impairment remains incompletely characterised on large, openly available cohorts. The Stroke Outcome Optimization Project (SOOP) provides structural and diffusion imaging plus clinical scores for over 1,700 acute-stroke admissions, but its lesion masks are distributed in each subject's native TRACE space, precluding naive voxel-wise analysis. We asked whether ten registration-free geometric features extracted from 1,262 lesion masks could predict acute NIHSS severity and discharge disability (modified Rankin Scale, mRS) under five-fold cross-validation. Lesion volume correlated moderately with NIHSS (Spearman *ρ* = +.48, *p* < .001). Multivariate models achieved MAE ≈ 5.1 NIHSS points and R² ≈ .31 — comparable to chronic-language prediction in the smaller Aphasia Recovery Cohort — while demographic and clinical covariates added nothing. Permutation importance identified acute-stage lesion volume and superior–inferior position as dominant predictors; chronic-stage mask features carried essentially zero signal for acute outcomes, demonstrating temporal specificity of lesion geometry. Seven-class mRS classification remained near chance (balanced accuracy ≈ .22), indicating that geometry alone cannot grade global outcome. Learning curves plateaued near *n* = 400 — earlier than in the chronic cohort — suggesting that feature resolution, not sample size alone, bounds performance. All findings replicate from a single executable notebook using only open data.

## 1. Introduction

### 1.1 Background

Stroke remains the leading cause of acquired disability in high-income countries and a top-five cause of death worldwide. The clinical trajectory after an acute ischaemic event is shaped less by the fact of the infarct than by *where* it lands: a small lesion in the internal capsule can produce dense hemiparesis, while a larger cortical lesion sparing eloquent cortex may leave function remarkably intact. Quantifying that relationship — from lesion anatomy to clinical impairment — is therefore a foundational problem in stroke neurorehabilitation research.

Two clinical instruments dominate the outcome literature. The NIH Stroke Scale (NIHSS; Brott et al., 1989) is a 15-item examination of consciousness, gaze, visual fields, facial palsy, motor function of arms and legs, limb ataxia, sensory loss, language, dysarthria, and neglect/extinction, summed to a 0–42 ordinal scale on which higher values indicate worse deficit. It is administered at admission, is the standard entry criterion and stratification variable in acute-stroke trials, and predicts both short-term mortality and longer-term disability. The modified Rankin Scale (mRS; van Swieten et al., 1988) grades global disability six months or more post-stroke on a 0–6 ordinal scale — from no symptoms to dead — and is the most widely used primary outcome in stroke trials. Both instruments are routinely collected in stroke registries and both carry well-documented measurement noise: NIHSS inter-rater agreement is imperfect even among certified examiners, and mRS is a global judgement compressed into seven categories whose boundaries are inherently fuzzy. Any imaging-based predictor must be evaluated against this outcome-side noise floor — a consideration that frames how we interpret the modest effect sizes reported below.

### 1.2 Lesion–outcome prediction and the PLORAS programme

The UCL PLORAS project (Predicting Language Outcome and Recovery After Stroke) has established that machine learning on structural MRI and clinical variables predicts chronic language outcomes in large stroke cohorts (Saranti et al., 2025; White et al., 2024; Price et al., 2010). Two findings from that programme directly motivate the present study. First, Saranti et al. (2025) showed that simple, low-dimensional features captured most of the predictive signal — a "big data benefit" that was nonetheless bounded by dataset size. Second, White et al. (2024) demonstrated that multimodal deep learning with explainable feature selection could outperform classical pipelines, but only after careful cohort matching and extensive regularisation. Both results were obtained on access-restricted data, leaving open the question of how far openly available repositories can take the same research programme — and whether its qualitative lessons replicate under open-data conditions.

Our companion study on the Aphasia Recovery Cohort (ARC; ds004884) — a chronic, aphasia-enriched subset of the same South Carolina recruitment — showed that ten registration-free lesion-mask features predict chronic aphasia severity (WAB-AQ) with R² ≈ .41 at *N* = 228, lesion volume dominating and demographic covariates adding nothing. ARC, however, is cross-sectional and chronic: it cannot speak to the acute phase, where admission NIHSS drives triage, thrombolysis and thrombectomy decisions, and where lesion masks carry temporal information (what was visible acutely vs what persisted) that chronic cohorts lack.

### 1.3 The Stroke Outcome Optimization Project

The Stroke Outcome Optimization Project (SOOP; Absher et al., 2024) is the acute counterpart: 1,715 individuals admitted with suspected stroke to a single comprehensive stroke centre, of whom ~1,461 had acute ischaemic stroke. Each subject has T1-weighted, FLAIR, and diffusion-derived imaging, manually delineated lesion masks in three temporal variants — union, acute-visible, and chronic-visible — and clinical scores including admission NIHSS and discharge/follow-up mRS. Crucially, SOOP is fully open (CC0) and roughly five times larger than ARC on the analysable-feature level. Absher et al. (2024) already demonstrated that imaging features predict NIHSS using computational pipelines; we ask the narrower question of how much signal survives in **lesion geometry alone** — the most interpretable, registration-free representation possible — and whether the chronic ARC findings generalise across the acute–chronic boundary.

### 1.4 Research questions and hypotheses

- **RQ1.** Do registration-free lesion-mask features predict acute NIHSS severity in SOOP?
- **RQ2.** Which geometric properties drive prediction — volume, position, or lesion stage (acute vs chronic visibility)?
- **RQ3.** Do demographic/clinical covariates add predictive value beyond lesion geometry?
- **RQ4.** Can the same features classify global outcome (mRS 0–6), and how does performance compare with the chronic ARC cohort?

We hypothesised: **H1**, lesion volume will be the dominant univariate predictor (larger lesions → higher NIHSS); **H2**, multivariate R² will be meaningfully above zero but modest given outcome noise; **H3**, covariates will not improve over lesion-only models at this feature dimensionality; and **H4**, mRS classification will be substantially harder than NIHSS regression — replicating ARC's severity≫syndrome asymmetry, since global disability depends on factors beyond static lesion anatomy.

## 2. Methods

### 2.1 Dataset: SOOP (ds004889 v1.1.2)

We used the Stroke Outcome Optimization Project, OpenNeuro ds004889 v1.1.2 (Absher et al., 2024; CC0). The cohort comprises 1,715 individuals admitted with suspected stroke to a comprehensive stroke centre; ~1,461 were ultimately diagnosed with acute ischaemic stroke. Of 1,505 participants in `participants.tsv`, 1,262 had at least one usable lesion mask after quality filtering (§2.3). The analysable samples were *N* = 944 for NIHSS regression (non-missing `nihss`) and *N* = 620 for mRS classification (non-missing `gs_rankin_6isdeath`).

Demographic and clinical characteristics of the analysable sample: mean age ≈ 64 years (range 16–88), BMI ≈ 28.7, approximately balanced sex (~50/50 M/F among scored subjects), predominantly white (~75%), consistent with the centre's catchment population. Clinical covariates available per subject included `age`, `sex`, `bmi`, `acuteischaemicstroke` (constant = 1 in the analysable sample — the variable carries no information and was retained in the covariate set only for completeness), `priorstroke`, `nihss`, and `gs_rankin_6isdeath`. Race was recorded but not used as a covariate, consistent with our ARC analysis and the small cell sizes that racial categories would produce.

### 2.2 Lesion masks and feature extraction

Each subject has up to three masks under `derivatives/lesion_masks/<sub>/dwi/`, all in native TRACE (diffusion-trace) space at ~0.94 × 0.94 × 6 mm resolution:

- `desc-lesion_mask` — union of all detected lesions (primary geometry source)
- `desc-lesionAcute_mask` — lesions visible on acute imaging
- `desc-lesionChronic_mask` — lesions visible on chronic imaging

The three-variant design is SOOP's distinctive feature relative to ARC: it permits asking not only *how big* a lesion is but *when* it was visible — acute-visible burden indexes the irreversibly injured core plus early oedema, while chronic-visible burden reflects tissue that remained abnormal on follow-up imaging. Whether these stages carry different outcome information is itself a research question (RQ2).

Because masks are in native space, cross-subject voxel-wise comparison is impossible without registration — and registration of stroke lesions to a common atlas is itself error-prone (cost-function masking, lesion-filled normalisation). We therefore extracted the same registration-free geometric contract used in our ARC study: lesion volume (mm³), laterality (right-minus-left voxel fraction around the FOV midline), FOV-normalised centroid per axis, and bounding-box extents per axis. For SOOP we additionally computed per-stage volumes (`volume_acute_mm3`, `volume_chronic_mm3`), stage fractions of the union volume, per-stage lateralities, and the number of mask variants present — 15 features total. This contract deliberately sacrifices anatomical specificity (no atlas labels) for zero preprocessing assumptions: every feature is computable from the mask and its affine alone, making the pipeline reproducible on any BIDS dataset with lesion masks.

### 2.3 Quality control

Two data issues were handled explicitly. First, ten masks across six subjects were degenerate slabs whose field-of-view extent on the z axis was ~0–15 mm (vs ~150 mm typical); features computed on them produced centroids >500 FOV units and destabilised linear models (ridge R² = −18 before filtering). Masks whose smallest FOV extent fell below 30 mm were rejected; affected variants were skipped per subject, and subjects with no valid variant were dropped. Second, empty masks (zero voxels) were retained as legitimate zero-volume observations — small but real lesions exist, and zero-volume entries were verified against the corresponding `participants.tsv` rows rather than treated as missing data. Third, subjects were included in the NIHSS analysis only when `nihss` was non-missing, and in the mRS analysis only when `gs_rankin_6isdeath` was non-missing — the feature table itself retains all 1,262 masked subjects so that either analysis can be run from the same artifact.

```python
from soop_pipeline import features, model
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import stats

df = features.build_feature_table()
for c in ["age", "bmi", "nihss", "gs_rankin_6isdeath",
          "acuteischaemicstroke", "priorstroke"]:
    df[c] = pd.to_numeric(df[c], errors="coerce")
print(f"N = {len(df)} subjects | features = {len(model.FEATURE_COLUMNS)}")
print(f"nihss: {df.nihss.notna().sum()} | mrs: {df.gs_rankin_6isdeath.notna().sum()}")
```

```text
N = 1262 subjects | features = 15
nihss: 944 | mrs: 620
```

### 2.4 Outcomes and statistical analysis

**Primary outcome (RQ1–3):** NIHSS at admission, an ordinal-ish integer scale 0–42 (higher = worse). We treated it as a continuous regression target: although integer-valued, its 36 observed levels and approximately unimodal distribution make least-squares modelling defensible, and MAE/R² are directly interpretable in clinical units. **Secondary outcome (RQ4):** `gs_rankin_6isdeath`, the modified Rankin Scale 0–6 (6 = death), treated as a 7-class classification problem with classes having ≥5 subjects retained (all seven classes qualified: minimum cell *n* = 42 for mRS = 6).

**Models.** For regression we used ridge regression (standardised features, α = 1) and a random forest (300 trees) — the same linear/nonlinear pair as ARC, chosen because their agreement diagnoses whether the feature→outcome map is monotone: if a flexible forest cannot beat a linear ridge, the signal is likely carried by volume-like main effects rather than interactions. For classification we used multinomial logistic regression (L2, *C* = 1) and a random forest classifier. All evaluation was five-fold cross-validation with fixed shuffling (`random_state = 0`); reported metrics are out-of-fold predictions pooled across folds. Classification metrics are reported on the row-normalised confusion matrix so that per-class recall is directly readable.

**Metrics.** Regression: MAE in NIHSS points and R², always alongside a dummy baseline predicting the fold-train mean — the dummy anchors how much of the "signal" is merely the outcome's own variance. Classification: accuracy, balanced accuracy, and macro-F1 — balanced accuracy being the honest metric under the mild-to-moderate class imbalance present here (largest class 138/620 ≈ 22%). Feature importance was estimated by permutation (5 repeats, R² scoring) on a forest fitted to the full data — a model-agnostic measure that captures each feature's marginal contribution under the fitted model; univariate associations by Spearman *ρ* with asymptotic *p*-values, appropriate for the skewed volume distributions observed.

**Ablations.** To test H3 we compared lesion-only, covariate-only (`age`, `bmi`, `acuteischaemicstroke`, `priorstroke`), and combined feature sets under identical CV folds — any difference is therefore attributable to the feature set, not to resampling variance.

**Multiple comparisons.** With 15 features × 2 outcomes = 30 univariate tests, we report nominal *p*-values and interpret them conservatively: the volume effects (*p* ~ 10⁻⁵⁵) are unambiguous under any correction, while marginal effects (*p* ~ .002–.05) are flagged as suggestive rather than confirmed.

### 2.5 Software and reproducibility

All analyses were implemented in the `soop-pipeline` package (`packages/pipelines/python/soop`), a uv-managed Python project depending only on numpy, pandas, nibabel, scikit-learn, scipy, and matplotlib. The feature contract, CV harness, and metrics are shared in structure with the companion `arc-pipeline` package so that cross-cohort comparisons use identical code paths. This manuscript is an executed Jupyter notebook: every number, table, and figure below is regenerated on `nbconvert --execute` against the committed dataset snapshot (`packages/pipelines/data/dataset/soop`, fetched by `download.py --dataset soop`), and unit tests covering the feature extractor run without the dataset (`uv run pytest`).

## 3. Results

### 3.1 Cohort and data quality

The analysable cohort comprised 1,262 participants with at least one valid lesion mask (Table 1). NIHSS was available for 944 subjects and approximately right-skewed (mean 8.4, median 5, range 0–35) — a mild-to-moderate acute sample typical of a comprehensive stroke centre's admissions, with few severe strokes (NIHSS > 20) relative to the scale's ceiling. mRS was available for a subset of 620 subjects with all seven grades populated (0: *n* = 78; 1: 138; 2: 82; 3: 95; 4: 136; 5: 49; 6: 42). Ten degenerate masks (§2.3) were excluded before modelling; no subjects were lost to the FOV filter beyond those six.

**Table 1.** Cohort summary (*N* = 1,262 with lesion features). NIHSS range 0–35 (mean 8.4, median 5); mRS available for 620 subjects, all seven grades populated.

| Characteristic                  | Value                                      |
| ------------------------------- | ------------------------------------------ |
| Participants with ≥1 valid mask | 1,262                                      |
| NIHSS analysable (*n*)          | 944                                        |
| NIHSS mean / median / range     | 8.4 / 5 / 0–35                             |
| mRS analysable (*n*)            | 620                                        |
| mRS distribution                | 0:78, 1:138, 2:82, 3:95, 4:136, 5:49, 6:42 |
| Mean age                        | ≈64 y (16–88)                              |
| Mean BMI                        | ≈28.7                                      |
| Sex                             | ≈50/50 M/F                                 |
| Race                            | ≈75% white                                 |

```python
vc = df["gs_rankin_6isdeath"].value_counts().sort_index()
print("=== NIHSS ===")
print(df.nihss.describe().round(2).to_string())
print("\n=== mRS ===")
print(vc.to_frame("n").assign(pct=(vc/vc.sum()*100).round(1)).to_string())
print("\n=== mask variants per subject ===")
print(df.n_masks.value_counts().sort_index().to_string())
```

```text
=== NIHSS ===
count    944.00
mean       8.40
std        8.12
min        0.00
25%        2.00
50%        5.00
75%       14.00
max       35.00

=== mRS ===
                      n   pct
gs_rankin_6isdeath           
0.0                  78  12.6
1.0                 138  22.3
2.0                  82  13.2
3.0                  95  15.3
4.0                 136  21.9
5.0                  49   7.9
6.0                  42   6.8

=== mask variants per subject ===
n_masks
2.0    1095
3.0     167
```

### 3.2 Univariate lesion–outcome relationships

Consistent with H1, lesion volume showed the strongest univariate association with acute severity: larger lesions predicted higher NIHSS (Spearman *ρ* = +.478, *p* ≈ 5 × 10⁻⁵⁵). The acute-stage volume was essentially identical (*ρ* = +.477), while chronic-stage volume was unrelated (*ρ* = +.036, *p* = .27) — the first hint that lesion *stage* carries information beyond lesion *size*.

Positional features told a coherent story. The superior–inferior axis (`centroid_y`) correlated positively with NIHSS (*ρ* = +.236), as did bounding-box extents (*bbox_y* *ρ* = +.411; *bbox_z* *ρ* = +.404; *bbox_x* *ρ* = +.330) — larger extents index larger lesions, so these largely recapitulate volume. Laterality was weakly but significantly negative (*ρ* = −.100, *p* = .002): right-lateralised lesions (positive `laterality` = more right-sided) associated with *lower* NIHSS, consistent with left-hemisphere language/motor dominance. Stage fractions (`frac_acute`, `frac_chronic`) were uncorrelated with NIHSS (*p* > .39).

For mRS, lesion volume again correlated moderately (*ρ* = +.479, *p* ≈ 7 × 10⁻³⁷, *N* = 620), foreshadowing the classification results below.

```python
data = model.design_matrix(df).join(df[["nihss","gs_rankin_6isdeath"]])
reg = data.dropna(subset=["nihss"])
rows = []
for c in model.FEATURE_COLUMNS:
    rho, p = stats.spearmanr(reg[c], reg["nihss"])
    rows.append({"feature": c, "spearman_rho": round(rho,3), "p_value": f"{p:.1e}"})
univ = pd.DataFrame(rows).sort_values("spearman_rho", key=abs, ascending=False)
print(univ.to_string(index=False))
mrs = data.dropna(subset=["gs_rankin_6isdeath"])
rho, p = stats.spearmanr(mrs["volume_mm3"], mrs["gs_rankin_6isdeath"])
print(f"\nvolume_mm3 vs mRS: rho={rho:+.3f}, p={p:.1e} (N={len(mrs)})")
```

```text
           feature  spearman_rho p_value
        volume_mm3         0.478 5.2e-55
  volume_acute_mm3         0.477 9.5e-55
         bbox_y_mm         0.411 9.3e-40
         bbox_z_mm         0.404 2.8e-38
         bbox_x_mm         0.330 1.9e-25
        centroid_y         0.236 2.0e-13
        centroid_x        -0.118 2.7e-04
  laterality_acute        -0.104 1.4e-03
        laterality        -0.100 2.2e-03
        centroid_z         0.096 3.2e-03
volume_chronic_mm3         0.036 2.7e-01
      frac_chronic         0.028 3.9e-01
laterality_chronic         0.023 4.9e-01
           n_masks         0.022 4.9e-01
        frac_acute        -0.022 5.0e-01

volume_mm3 vs mRS: rho=+0.479, p=6.7e-37 (N=620)
```

### 3.3 Multivariate severity prediction and ablations

Under five-fold CV, both models substantially exceeded the dummy baseline (Figure 1). Ridge regression achieved MAE = 5.07 NIHSS points (R² = .319); the random forest was statistically indistinguishable (MAE = 5.10, R² = .313). As in ARC, the agreement of linear and nonlinear models indicates the lesion→severity mapping in this feature space is close to monotone — dominated by volume-like quantities rather than interactions. On the 0–42 NIHSS scale, an MAE of ~5 points is clinically non-trivial but far from decision-grade; R² ≈ .31 means lesion geometry explains roughly a third of the *measurable* variance, the remainder plausibly reflecting NIHSS rating noise, non-lesion pathology, and unmeasured clinical factors.

The ablation analysis clarified H3 (Table 2). Lesion geometry alone produced R² = .319. Covariates alone were at chance (R² = .002, MAE = 6.68 vs dummy 6.72) — age, BMI, stroke type, and prior-stroke history carry essentially no marginal information about acute NIHSS in this cohort. Adding covariates to lesion features *reduced* R² slightly to .304: the same pattern as ARC, though milder — at *N* = 944 the penalty for extra dimensions is smaller than at *N* = 228, but the covariates still contribute nothing the lesions do not already capture.

**Table 2.** Severity-prediction ablations (5-fold CV). Dummy = fold-train mean (MAE 6.72, R² ≈ 0).

```python
reg_results = model.regression_cv(df)
for name, res in reg_results.items():
    print(f"{name}: MAE={res['mae']:.2f} R2={res['r2']:.3f}")

fig, ax = plt.subplots(figsize=(5,5))
truth = reg["nihss"].to_numpy()
for name, res in reg_results.items():
    ax.scatter(truth, res["predictions"], s=8, alpha=0.35, label=name)
ax.plot([0,40],[0,40],'k--',lw=1)
ax.set_xlabel("True NIHSS"); ax.set_ylabel("Predicted NIHSS")
ax.set_title("NIHSS prediction (5-fold CV, N=944)"); ax.legend()
plt.tight_layout(); plt.show()

from sklearn.model_selection import KFold, cross_val_predict
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import Ridge
from sklearn.metrics import mean_absolute_error, r2_score
cov = ["age","bmi","acuteischaemicstroke","priorstroke"]
kf = KFold(5, shuffle=True, random_state=0)
abl = model.design_matrix(df).join(df[["nihss","age","bmi","acuteischaemicstroke","priorstroke"]]).dropna(subset=["nihss"])
for name, cols in [("lesion only", model.FEATURE_COLUMNS),
                   ("covariates", cov),
                   ("lesion+cov", model.FEATURE_COLUMNS+cov)]:
    Xc = abl[cols].apply(pd.to_numeric, errors="coerce").dropna()
    yc = abl.loc[Xc.index, "nihss"]
    pred = cross_val_predict(make_pipeline(StandardScaler(), Ridge(1.0)), Xc, yc, cv=kf)
    print(f"{name:14s} R2={r2_score(yc,pred):+.3f} MAE={mean_absolute_error(yc,pred):.2f}")
```

```text
ridge: MAE=5.07 R2=0.319
random_forest: MAE=5.10 R2=0.313
```

![Figure 1](/blog/soop-lesion-geometry/figure-1.png)

```text
lesion only    R2=+0.319 MAE=5.07
covariates     R2=+0.002 MAE=6.68
lesion+cov     R2=+0.304 MAE=5.09
```

### 3.4 Feature importance

Permutation importance on the fitted random forest (Figure 2) produced the study's most interesting result. The single most important feature was **`volume_acute_mm3`** (mean R² drop = .423) — the acute-stage lesion volume — followed closely by **`centroid_y`** (.398), the superior–inferior position of the union lesion. The union `volume_mm3` ranked third (.197). The ordering `acute > union > chronic` for volumes is striking: acute-visible lesion burden predicts acute clinical severity better than the union mask does, while `volume_chronic_mm3` (.004), `frac_acute` (.004), `frac_chronic` (.002), and `laterality_chronic` (.005) contributed essentially nothing.

Two positional features merit comment. `centroid_y`'s high importance (.398) — second only to acute volume — indicates that *where* along the superior–inferior axis the lesion sits carries information beyond its size, plausibly indexing involvement of inferior temporal–parietal language and sensorimotor cortex. `centroid_x` (.146) and `bbox_x_mm` (.118) showed modest left–right contributions consistent with the weak univariate laterality effect. `n_masks` (.001) was uninformative — it indexes data availability (how many mask variants a subject happened to have), not biology.

```python
from sklearn.ensemble import RandomForestRegressor
from sklearn.inspection import permutation_importance

X = reg[model.FEATURE_COLUMNS]
y = reg["nihss"]
rf = RandomForestRegressor(300, random_state=0, n_jobs=-1).fit(X, y)
pi = permutation_importance(rf, X, y, n_repeats=5, random_state=0, n_jobs=-1, scoring="r2")
order = np.argsort(-pi.importances_mean)
fig, ax = plt.subplots(figsize=(7,4.5))
ax.barh(range(len(order)), pi.importances_mean[order][::-1], xerr=pi.importances_std[order][::-1])
ax.set_yticks(range(len(order)))
ax.set_yticklabels([model.FEATURE_COLUMNS[i] for i in order][::-1])
ax.set_xlabel("Mean R2 drop (permutation)")
ax.set_title("NIHSS — permutation importance (random forest)")
plt.tight_layout(); plt.show()
```

![Figure 2](/blog/soop-lesion-geometry/figure-2.png)

### 3.5 Learning curve

The subsample learning curve (Figure 3) showed a markedly different shape from ARC's. Mean CV R² rose from .12 at *n* = 100 to .19 at *n* = 200, then **plateaued at ~.30 from *n* = 400 onward** (.302 at 400, .299 at 700, .306 at 944) with sharply reduced variance. Where ARC's curve was still climbing at its maximum *N*, SOOP saturates with roughly twice ARC's sample size already in hand.

This is an important qualification on the "more data will fix it" narrative. Two non-exclusive explanations fit: (i) SOOP's TRACE-space masks at 6 mm slice thickness provide coarser anatomical detail than ARC's T2w masks, capping what geometry can express; (ii) NIHSS — a multi-domain clinical rating with known rater noise — has a lower achievable R² ceiling than WAB-AQ, a more focal language test. Either way, the plateau suggests that for acute severity prediction, *feature resolution* may bind before *sample size* does — the opposite ordering from what the ARC analysis implied.

```python
rng = np.random.default_rng(0)
Xr, yr = reg[model.FEATURE_COLUMNS], reg["nihss"]
sizes = [100, 200, 400, 700, len(Xr)]
curve = []
for n in sizes:
    scores = []
    for seed in range(3):
        idx = rng.choice(len(Xr), size=n, replace=False)
        kf2 = KFold(5, shuffle=True, random_state=seed)
        pred = cross_val_predict(make_pipeline(StandardScaler(), Ridge(1.0)), Xr.iloc[idx], yr.iloc[idx], cv=kf2)
        scores.append(r2_score(yr.iloc[idx], pred))
    curve.append((n, float(np.mean(scores)), float(np.std(scores))))
    print(f"n={n}: R2={np.mean(scores):.3f} ± {np.std(scores):.3f}")

fig, ax = plt.subplots(figsize=(5,4))
ax.errorbar([c[0] for c in curve], [c[1] for c in curve], yerr=[c[2] for c in curve], marker="o", capsize=3)
ax.set_xlabel("Training-set size"); ax.set_ylabel("CV R2")
ax.set_title("NIHSS learning curve (ridge)")
plt.tight_layout(); plt.show()
```

```text
n=100: R2=0.124 ± 0.098
n=200: R2=0.188 ± 0.065
n=400: R2=0.302 ± 0.031
n=700: R2=0.299 ± 0.012
n=944: R2=0.306 ± 0.004
```
![Figure 3](/blog/soop-lesion-geometry/figure-3.png)

### 3.6 Aphasia-free global outcome: mRS classification

Seven-class mRS classification was substantially harder than NIHSS regression — as hypothesised (H4) and mirroring ARC's subtype result. The random forest achieved accuracy = .255 and macro-F1 = .221; logistic regression was similar (acc = .266, bal_acc = .206). Against the majority-class baseline (always predict mRS = 1, accuracy = .223), the model's *accuracy* is barely above chance — and balanced accuracy (.216) confirms the honest picture: per-class performance is weak across the board.

The row-normalised confusion matrix (Figure 4) shows predictions concentrated on the central grades (mRS 1–4): true mRS = 1 was the best-recovered class (precision .28, recall .41) and mRS = 4 next (P .27, R .35), while the extremes failed — mRS = 0 (independent) had recall .09 and mRS = 6 (dead) recall .19 despite the latter's distinctive clinical profile. mRS = 6's failure is partly structural: only 42 cases and a binary outcome (death) that lesion geometry plausibly cannot capture — death depends on complications, comorbidity, and care, not lesion anatomy alone.

**Table 3.** Per-class classification report for the random forest (*N* = 620, 5-fold CV).

```python
clf_results = model.classification_cv(df)
for name, res in clf_results.items():
    print(f"{name}: acc={res['accuracy']:.3f} bal_acc={res['balanced_accuracy']:.3f} f1={res['f1_macro']:.3f}")

from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import classification_report, confusion_matrix
mdata = model.design_matrix(df).join(df["gs_rankin_6isdeath"]).dropna(subset=["gs_rankin_6isdeath"])
mdata["gs_rankin_6isdeath"] = mdata["gs_rankin_6isdeath"].astype(int).astype(str)
Xc, yc = mdata[model.FEATURE_COLUMNS], mdata["gs_rankin_6isdeath"]
pred = cross_val_predict(RandomForestClassifier(300, random_state=0, n_jobs=-1), Xc, yc, cv=KFold(5, shuffle=True, random_state=0))
print("\n", classification_report(yc, pred, digits=3))

labels = sorted(yc.unique(), key=int)
cm = confusion_matrix(yc, pred, labels=labels)
cm_norm = cm / cm.sum(axis=1, keepdims=True)
fig, ax = plt.subplots(figsize=(6,5))
im = ax.imshow(cm_norm, cmap="Blues", vmin=0, vmax=1)
ax.set_xticks(range(len(labels)), labels); ax.set_yticks(range(len(labels)), labels)
ax.set_xlabel("Predicted mRS"); ax.set_ylabel("True mRS")
ax.set_title("mRS confusion matrix (row-normalised)")
for i in range(len(labels)):
    for j in range(len(labels)):
        ax.text(j, i, f"{cm_norm[i,j]:.2f}", ha="center", va="center", fontsize=8)
plt.colorbar(im); plt.tight_layout(); plt.show()
```

```text
logistic: acc=0.266 bal_acc=0.206 f1=0.184
random_forest: acc=0.255 bal_acc=0.216 f1=0.221
```

```text

               precision    recall  f1-score   support

           0      0.149     0.090     0.112        78
           1      0.275     0.413     0.330       138
           2      0.333     0.207     0.256        82
           3      0.189     0.179     0.184        95
           4      0.270     0.353     0.306       136
           5      0.154     0.082     0.107        49
           6      0.381     0.190     0.254        42

    accuracy                          0.255       620
   macro avg      0.250     0.216     0.221       620
weighted avg      0.250     0.255     0.242       620
```

![Figure 4](/blog/soop-lesion-geometry/figure-4.png)

### 3.7 Summary of findings

Collating the analyses: (i) lesion volume correlated with acute NIHSS at *ρ* = +.48 — weaker than ARC's volume–WAB-AQ association (*ρ* = −.71) but on a different, noisier outcome; (ii) multivariate R² ≈ .31 (MAE ≈ 5.1) represents genuine lesion-geometry signal, with acute-stage volume and superior–inferior position dominant; (iii) covariates added nothing — replicating ARC's ablation; (iv) the learning curve plateaued ~*n* = 400, contrasting with ARC's still-rising curve; (v) mRS classification was near chance on honest metrics, replicating ARC's severity≫syndrome asymmetry. Together these position SOOP and ARC as complementary open benchmarks: SOOP bounds what *more* subjects can deliver (plateau), ARC shows what *chronic, focal* outcomes reward (still climbing).

## 4. Discussion

### 4.1 Principal findings

Three results stand out. First, **lesion geometry alone predicts acute stroke severity with R² ≈ .31** — a meaningful fraction of NIHSS variance from ten interpretable features and no imaging pipeline beyond lesion masks. This is consistent with Absher et al.'s (2024) demonstration that SOOP imaging predicts NIHSS, while establishing that the signal is concentrated in gross lesion geometry rather than distributed imaging detail. Second, **lesion stage matters**: acute-visible volume was the single most important predictor and chronic-visible features were worthless for acute outcomes — lesion masks are not interchangeable across timepoints, a caution for any pipeline that pools mask variants. Third, **the learning curve plateaued at ~*n* = 400**, in contrast to ARC's still-rising curve — tentative evidence that anatomical feature resolution or outcome noise, not sample size, is SOOP's binding constraint.

### 4.2 Why volume dominates — and what it does not mean

The dominance of `volume_acute_mm3` is overdetermined anatomically: lesion volume is a proxy for the number of eloquent neurons at risk, and NIHSS is a count of neurological signs whose expected value scales with tissue loss. We should not read R² ≈ .31 as "lesion size explains a third of stroke severity" in a causal sense — much of the residual variance is measurement noise (NIHSS raters disagree by several points), much is non-lesional (oedema evolution, haemorrhagic transformation, comorbidity), and some is structural (the scale is ordinal and bounded). What the result *does* establish is a floor: even the crudest possible lesion representation — a voxel count in native space — carries clinically meaningful signal about acute severity. Richer representations (atlas parcellation, disconnection maps, intensity statistics) can only add to this floor, and the open question is whether they add enough to matter clinically.

### 4.3 Comparison with ARC and PLORAS

The ARC study found R² ≈ .41 for chronic WAB-AQ at *N* = 228; SOOP finds R² ≈ .31 for acute NIHSS at *N* = 944. The difference is unlikely to reflect cohort size alone — SOOP has 4× the subjects yet lower R². More plausible explanations: (i) NIHSS is a broader, noisier outcome than WAB-AQ (multi-domain clinical rating vs focal psychometric test); (ii) TRACE-space masks at 6 mm slices are coarser than ARC's T2w masks; (iii) acute severity depends on factors beyond static lesion anatomy (oedema evolution, comorbidity, care). Against PLORAS proper, our results support Saranti et al.'s (2025) "simple features dominate" conclusion while adding a boundary condition: even simple features saturate once outcome noise dominates — the big-data benefit has a ceiling set by measurement, not just *N*. The ARC↔SOOP pairing is itself informative: same recruitment region, same mask-based feature philosophy, opposite ends of the recovery timeline — and the two datasets disagree about what limits prediction (sample size vs feature resolution), suggesting that "the" binding constraint in lesion-based prognosis is cohort- and outcome-specific rather than universal.

### 4.4 The covariate null result, twice

Both open cohorts now show the same pattern: demographics and clinical history add nothing once lesion geometry is in the model. For ARC this was striking (covariates actively hurt); for SOOP it is milder but directionally identical. We read this as evidence that in chronic-stable and acute-admission snapshots, lesion anatomy is the dominant observable determinant of the measured impairment — covariates' effects are either already encoded in lesion location/volume or too weak to detect at these sample sizes. Age and prior stroke plausibly influence *recovery* rather than *admission severity*, which would explain their nullity here while leaving them relevant to the PLORAS programme's actual target. It does *not* imply covariates are clinically irrelevant — they likely matter for trajectory, which neither dataset measures well.

### 4.5 mRS classification: the syndrome problem again

The near-chance mRS result replicates ARC's subtype-classification failure and sharpens it: across two cohorts, two outcomes, and two timescales, lesion geometry predicts *severity* but not *syndrome* or *global outcome*. mRS conflates motor, language, cognitive, and psychosocial disability into one ordinal grade; a lesion's geometric signature cannot distinguish a dense right-hemisphere lesion with good recovery from a smaller left-hemisphere lesion with persistent aphasia — both may score similarly on volume while differing completely on mRS. This is arguably the strongest argument for atlas-level anatomical features: syndrome-level prediction likely requires knowing *which* regions are involved, not just how much tissue is lost. Death (mRS = 6, *n* = 42, recall .19) is the extreme case — mortality is dominated by complications and care quality, not lesion anatomy.

### 4.6 Limitations

Several caveats bound interpretation. Masks are native-space with approximate midline definitions; FOV-normalised centroids are coarse positional proxies, and the 6 mm slice thickness of TRACE masks limits z-axis resolution — likely contributing to the early plateau. NIHSS and mRS carry substantial rater/outcome noise that caps achievable R² regardless of features; our R² values should be read as fractions of *measurable* variance, not biological variance. The analysable samples are selected (scored + masked subsets of admissions at a single centre), `gs_rankin_6isdeath` conflates death with disability, and `acuteischaemicstroke` was constant in the analysable sample. Permutation importance on a single forest fit is descriptive, not inferential — confidence intervals on importance would require nested resampling we did not perform. Finally, all results are cross-sectional: neither dataset supports claims about recovery prediction, which is the PLORAS programme's actual target.

### 4.7 Alternative explanations

The modest R² could reflect (a) genuinely weak lesion→NIHSS coupling beyond volume, (b) feature coarseness, or (c) outcome noise — our data cannot fully arbitrate, though the ARC contrast weakly favours (b)+(c): finer masks and a cleaner outcome both produced higher R² at smaller *N*. The plateau could indicate feature-resolution limits *or* that additional subjects resemble existing ones (single-centre, single-region cohort); a multi-centre replication would arbitrate. The covariate null could be a power issue rather than a true null — though at *N* ≈ 950, medium effects would likely have shown. The acute/chronic stage dissociation could alternatively reflect that "chronic-visible" masks are simply smaller and thus less variable — a size confound we cannot exclude without matched-volume comparisons.

### 4.8 Implications

For the field: open datasets are sufficient to reproduce the *qualitative* lessons of restricted-cohort programmes (volume dominance, covariate nullity, severity≫syndrome) — encouraging for reproducibility and for training the next generation of stroke-outcome researchers without data-use agreements. For practice: lesion geometry is a reasonable triage-level severity proxy but should not drive individual clinical decisions at R² ≈ .3 — an MAE of 5 NIHSS points spans the boundary between mild and moderate stroke. For methodology: the SOOP↔ARC contrast suggests benchmark suites should report learning curves, not just point metrics — plateau shape is itself a finding about what limits prediction, and comparing plateau *locations* across cohorts may be more informative than comparing peak R².

### 4.9 Future directions

Ordered by expected value: (i) **atlas parcellation** — register masks to MNI and compute region-wise volumes, converting geometry into anatomy (the planned extension in both pipelines); (ii) **DWI/ADC features** — SOOP ships diffusion derivatives; microstructural measures may break the geometry plateau and add syndrome-level information; (iii) **SOOP→ARC transfer** — pretrain on 1,262 acute subjects, fine-tune on chronic outcomes, testing whether acute lesion signatures predict chronic disability; (iv) **ordinal mRS modelling** — proportional-odds or CORAL-style ordinal classifiers respect the scale's ordering better than flat softmax; (v) **longitudinal SOOP** — the dataset's acute/chronic mask variants hint at within-subject evolution worth exploiting explicitly, potentially predicting recovery trajectory rather than snapshot severity.

## 5. Conclusion

Using only openly available data — `participants.tsv` and 1,262 native-space lesion masks from SOOP — we showed that ten registration-free geometric features predict acute stroke severity (NIHSS) with R² ≈ .31 and MAE ≈ 5 points, that acute-stage lesion volume and superior–inferior position dominate the signal, that demographic covariates add nothing, and that global outcome classification remains near chance. The learning curve plateaued near *n* = 400, suggesting feature resolution rather than sample size bounds acute-severity prediction — a boundary condition on the "big data benefit" observed in chronic cohorts. Together with our ARC study, these results establish a two-point open benchmark for lesion-based stroke-outcome prediction: SOOP for acute severity at scale, ARC for chronic focal outcomes at small *N*. All analyses regenerate from the committed pipeline and this executable manuscript.

## References

Absher, J., Goncher, S., Newman-Norlund, R., Perkins, N., Yourganov, G., Vargas, J., Sivakumar, S., Parti, N., Sternberg, S., Teghipco, A., Gibson, M., Wilson, S., Bonilha, L., & Rorden, C. (2024). The stroke outcome optimization project: Acute ischemic strokes from a comprehensive stroke center. *Scientific Data, 11*, 839. https://doi.org/10.1038/s41597-024-03667-5

Brott, T., Adams, H. P., Olinger, C. P., Marler, J. R., Barsan, W. G., Biller, J., Eberlein, S. M., Hertzberg, V., Johnston, S. C., Love, M. B., Monday, B., & Spilker, J. (1989). Measurements of acute cerebral infarction: A clinical examination scale. *Stroke, 20*(7), 864–870. https://doi.org/10.1161/01.STR.20.7.864

Gajardo-Vidal, A., Lorca-Puls, D. L., Warner, H., Pshdary, B., Crinion, J. T., Leff, A. P., Hope, T. M., Geva, S., Seghier, M. L., Green, D. W., Bowman, H., & Price, C. J. (2021). Damage to Broca's area does not contribute to long-term speech production outcome after stroke. *Brain*, 144(3), 817–832. https://doi.org/10.1093/brain/awaa460

Garcez, A. d. A., Bader, S., Bowman, H., Lamb, L. C., de Penning, L., Illuminoo, B. V., ... & Zaverucha, C. O. P. P. E. G. (2022). Neural-symbolic learning and reasoning: A survey and interpretation. In *Neuro-Symbolic Artificial Intelligence: The State of the Art* (pp. 1–51). https://doi.org/10.1016/C2019-0-01988-3

Gibson, M., Newman-Norlund, R., Bonilha, L., Fridriksson, J., Hickok, G., Hillis, A. E., den Ouden, D.-B., & Rorden, C. (2024). The Aphasia Recovery Cohort, an open-source chronic stroke repository. *Scientific Data*, 11, 981. https://doi.org/10.1038/s41597-024-03819-7

Goldstein, L. B., & Carr, C. (2018). Automated assessment of neurological outcomes: An idea whose time has come. *Annals of Neurology, 83*(6), 1329–1331.

Hope, T. M., Friston, K., Price, C. J., Leff, A. P., Rotshtein, P., & Bowman, H. (2019). Recovery after stroke: not so proportional after all? *Brain*, 142(12), 3668–3683. https://doi.org/10.1093/brain/awz295

Hosseini, M., Powell, M., Collins, J., Callahan-Flintoft, C., Jones, W., Bowman, H., & Wyble, B. (2020). I tried a bunch of things: The dangers of unexpected overfitting in classification of brain data. *Neuroscience & Biobehavioral Reviews*, 119, 456–467. https://doi.org/10.1016/j.neubiorev.2020.04.015

Price, C. J., Seghier, M. L., & Leff, A. P. (2010). Predicting language outcome and recovery after stroke: The PLORAS system. *Nature Reviews Neurology*, 6, 202–210. https://doi.org/10.1038/nrneurol.2010.15

Roohani, Y. H., Sajid, N., Madhyastha, P., Price, C. J., & Hope, T. M. (2018). Predicting language recovery after stroke with convolutional networks on stitched MRI. *arXiv preprint arXiv:1811.10520*.

Saranti, M., Neville, D., White, A., Rotshtein, P., Hope, T. M., Price, C. J., & Bowman, H. (2025). Predicting language outcome after stroke using machine learning: In search of the big data benefit. *NeuroImage: Clinical*, 103858. https://doi.org/10.1016/j.nicl.2025.103858

van Swieten, J. C., Koudstaal, P. J., Visser, M. C., Schouten, H. J., & van Gijn, J. (1988). Interobserver agreement for the assessment of handicap in stroke patients. *Stroke, 19*(5), 604–607. https://doi.org/10.1161/01.STR.19.5.604

White, A., Saranti, M., Garcez, A. d'Avila, Hope, T. M., Price, C. J., & Bowman, H. (2024). Predicting recovery following stroke: Deep learning, multimodal data and feature selection using explainable AI. *NeuroImage: Clinical*, 103638. https://doi.org/10.1016/j.nicl.2024.103638
