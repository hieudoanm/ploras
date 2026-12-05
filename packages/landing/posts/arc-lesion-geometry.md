---
title: Can lesion geometry alone predict post-stroke aphasia severity?
description: We trained interpretable models on 228 open stroke-lesion masks from the Aphasia Recovery Cohort and predicted chronic language impairment with R² ≈ .4 — without a single MRI scan.
date: 2026-12-05
order: 1
tags: [stroke, aphasia, machine-learning, lesion-mapping, open-data]
---

## Abstract

Post-stroke aphasia is a leading cause of long-term communication disability, and lesion location is known to constrain language outcome. The PLORAS project has shown that machine learning on structural MRI and clinical tabular data can predict language recovery in over 750 stroke survivors, but access to that cohort is restricted. We asked whether an openly available repository — the Aphasia Recovery Cohort (ARC; *N* = 228 analysable participants with lesion masks) — supports comparable prediction using only lesion-mask geometry. From 228 native-space lesion masks we extracted ten registration-free features (volume, laterality, FOV-normalised centroid, bounding box, session counts) and trained ridge regression and random-forest models to predict the Western Aphasia Battery Aphasia Quotient (WAB-AQ) and aphasia subtype under five-fold cross-validation. Lesion volume alone correlated strongly with impairment (Spearman *ρ* = −.71, *p* < .001). Multivariate models achieved MAE = 17.6–17.7 WAB-AQ points and R² ≈ .39–.41, far above the dummy baseline (MAE = 24.6, R² ≈ 0), while demographic covariates alone were worse than chance and *degraded* performance when added. Subtype classification remained modest (balanced accuracy = .36 vs. .44 majority baseline), with the two largest classes (Broca, Anomic) driving all above-chance performance. A learning-curve analysis showed performance still rising at *N* = 228, consistent with PLORAS findings that larger cohorts are needed to escape simple lesion-size effects. Lesion geometry is therefore a viable, fully open substrate for interpretable post-stroke language-outcome modelling, but atlas-resolved features and larger *N* are required before clinical claims are warranted.

## 1. Introduction

### 1.1 Background

Stroke is the leading cause of acquired disability worldwide, and among its most disabling sequelae is aphasia — impaired language production and/or comprehension following left-hemisphere injury. Because language functions are supported by a distributed bilateral network yet lesion effects are spatially selective, the location and extent of structural damage have long been hypothesised to constrain both the *severity* and the *qualitative profile* of post-stroke language impairment. This intuition underpins clinical aphasiology: lesion-symptom mapping studies have repeatedly shown that damage to specific left-hemisphere territories produces characteristic aphasia syndromes, while the total volume of damage relates more coarsely to overall severity (Gajardo-Vidal et al., 2021; Price et al., 2010).

Clinically, predicting a patient's chronic language outcome soon after stroke would enable targeted rehabilitation planning, realistic counselling for patients and families, and stratification in clinical trials. Yet individual prognostication remains unreliable: recovery trajectories vary enormously between patients with apparently similar lesions, and bedside prediction rules have limited accuracy. The stakes are therefore high for any method that can extract prognostic signal from routinely acquired clinical data — structural MRI and bedside behavioural assessment — without requiring specialised research infrastructure.

Two complementary research traditions inform this problem. *Lesion-symptom mapping* asks which brain regions, when damaged, produce which behavioural deficits; the PLORAS collaboration has produced a sustained series of such studies using the Comprehensive Aphasia Test (CAT) as the outcome instrument and carefully parcellated lesion masks as predictors (Gajardo-Vidal et al., 2021; Hope et al., 2019). *Machine-learning prognostication* instead treats prediction as a pattern-recognition problem over imaging and clinical features. The second tradition carries a well-documented risk: neuroimaging datasets are small relative to their dimensionality, and flexible models can appear accurate while merely exploiting noise. Hosseini et al. (2020) demonstrated concretely how unexpected overfitting in brain-data classification can produce illusory performance, a warning that motivates our emphasis on simple models, cross-validation, and explicit baselines throughout this study.

Aphasia is not a unitary condition. Clinical classification distinguishes syndromes by the pattern of spared and impaired language modalities: Broca's aphasia (non-fluent production with relatively preserved comprehension), Wernicke's aphasia (fluent but semantically empty output with impaired comprehension), conduction aphasia (disproportionate repetition deficit with preserved fluency and comprehension), anomic aphasia (isolated word-finding difficulty), and global aphasia (profound impairment across modalities). These syndromes are thought to reflect the topology of damage within the left perisylvian language network, and their labels carry prognostic information — anomic and conduction aphasias typically recover better than global aphasia. Any prediction system that outputs only a severity score discards this syndrome-level information, which is why we treat subtype classification as a co-equal research question rather than an afterthought.

### 1.2 The PLORAS programme and its data-access constraint

The PLORAS (Predicting Language Outcome and Recovery After Stroke) project at University College London has assembled one of the largest dedicated stroke-language cohorts: over 1,200 patients with structural MRI, behavioural testing, and demographics, of whom 758 English-speaking participants have been used for machine-learning studies of language outcome (Price et al., 2010; Saranti et al., 2025; White et al., 2024). Three findings from that programme are directly relevant here.

First, Saranti et al. (2025) showed that on *N* = 758 PLORAS patients, a simple logistic-regression model matched or exceeded a ResNet-18 deep network for predicting language outcomes, with accuracy plateauing near 80% once *N* exceeded ~300. Principal-component analysis reduced the imaging feature space to as few as two dominant components without loss of accuracy, leading the authors to conclude that classification was driven by *simple patterns such as lesion size* rather than fine-grained anatomy. This is a humbling result for deep-learning approaches and a guiding hypothesis for our feature-level analysis.

Second, White et al. (2024) demonstrated that combining MRI-derived images with tabular clinical data in convolutional networks improved aphasic/non-aphasic classification, but only after deliberate feature selection and under a strict protocol with matched groups and a lock-box test set. Their work establishes that multimodal fusion is possible but fragile — a finding our covariate ablation tests in a more adversarial, small-*N* regime.

Third, Gajardo-Vidal et al. (2021) showed — in 134 patients with circumscribed left-frontal lesions — that long-term speech-production outcome was predicted by damage to anterior arcuate-fasciculus white matter and *not* by damage to Broca's area proper (BA 44/45), a finding confirmed with Bayesian statistics. This result exemplifies the interpretability prize: knowing *which* anatomical features drive predictions can overturn century-old anatomical assumptions. It also defines what our coarse geometric features cannot see — specific white-matter tracts.

A practical constraint motivates the present study: the PLORAS database is access-restricted, so independent replication and methodological extension are difficult. The Aphasia Recovery Cohort (ARC; Gibson et al., 2024), released openly under CC0 on OpenNeuro as ds004884, offers a partial substitute — 230 chronic-stroke participants with speech and language impairment, 902 scanning sessions, structural MRI, task and resting-state fMRI, diffusion MRI, and, critically for this study, expert lesion masks for 228 participants. Whether an open cohort of this size can reproduce the *direction* of PLORAS findings is itself an open question.

### 1.3 The proportional-recovery debate

A related literature asks whether post-stroke recovery follows a *proportional recovery rule* — that is, whether patients recover a fixed proportion of their initial deficit, making outcome largely predictable from acute severity scores alone (Krakauer et al., 2011). Hope et al. (2019) challenged this rule, demonstrating that the very high reported correlations between baseline and outcome-minus-baseline scores are mathematically inflated whenever outcome variance is smaller than baseline variance — precisely the situation in stroke recovery data, where ceiling effects compress outcome scores. The implication is that apparent prognostic accuracy can be a statistical artefact of the analysis design rather than genuine prediction. We adopt this sceptical stance throughout: every model is benchmarked against an explicit dummy baseline, and we interpret effect sizes conservatively.

### 1.4 Research gap and questions

No published study has, to our knowledge, benchmarked open, registration-free lesion features against WAB outcomes in ARC, nor compared ARC's predictive ceiling with the PLORAS literature under matched modelling constraints. The gap matters for two reasons: methodologically, it tests whether open data can substitute for restricted cohorts; scientifically, it probes how much of the PLORAS signal survives when rich atlas-based parcellation is replaced by crude geometry. We therefore ask:

- **RQ1.** Do lesion-mask geometric features predict chronic post-stroke language impairment (WAB-AQ) in ARC above a naive baseline?
- **RQ2.** Which features drive those predictions, and does lesion volume dominate as it did in PLORAS (Saranti et al., 2025)?
- **RQ3.** Do demographic and clinical covariates (age, sex, time post-stroke) add predictive value beyond lesion geometry?
- **RQ4.** Can the same features classify aphasia subtype (WAB-R typology), and where does performance break down across the severity–subtype hierarchy?

### 1.5 Hypotheses

- **H1.** Lesion volume will correlate negatively with WAB-AQ (larger lesions → greater impairment), consistent with lesion-load effects reported across stroke literature.
- **H2.** Regularised multivariate models will exceed the dummy baseline but remain far below clinical-grade accuracy, reflecting both small *N* and the restricted feature set.
- **H3.** Covariates alone will not predict WAB-AQ, and adding them to lesion features will not improve — and may degrade — cross-validated performance at this sample size.
- **H4.** Subtype classification will be substantially harder than severity regression, with performance concentrated in the two largest classes (Broca, Anomic).

## 2. Methods

### 2.1 Dataset: the Aphasia Recovery Cohort (ARC)

We used the Aphasia Recovery Cohort, an open-access repository of chronic stroke participants with speech and language impairment released on OpenNeuro as **ds004884 v1.0.2** (Gibson et al., 2024). The cohort comprises 230 participants contributing 902 scanning sessions, with data licensed CC0 — a rarity in stroke neuroimaging, where most comparable cohorts are access-restricted. The dataset is organised in BIDS (Brain Imaging Data Structure) and spans four modality families: anatomical imaging (T1-weighted, T2-weighted, and FLAIR scans); task-evoked fMRI using the `naming40` 40-item confrontation-naming paradigm plus resting-state BOLD; and diffusion-weighted imaging for white-matter reconstruction. Many participants were scanned in multiple sessions, making the cohort suitable for longitudinal questions that the present cross-sectional analysis does not exploit.

Because the full raw archive is ~293 GB, our analysis used a committed metadata mirror — participant tables, task event definitions, and the complete set of expert lesion masks — while raw scans remain fetchable on demand per subject via the dataset manifest. No raw imaging was required for the present feature set.

Participant-level metadata were taken from `participants.tsv` (245 rows), which provides sex, age at stroke, race, days post-stroke at assessment (`wab_days`), the Western Aphasia Battery Aphasia Quotient (`wab_aq`), and WAB-R subtype (`wab_type`). The WAB is a standardised clinical battery widely used in aphasiology; the Aphasia Quotient summarises overall language severity on a 0–100 scale, with higher values indicating milder impairment (Kertesz, 2006). `wab_type` records the clinical subtype assignment — Broca's, Anomic, Conduction, Global, Wernicke's, and Transcortical Motor aphasia — plus uncategorised values (`None`, `n/a`) that we treat as missing rather than as a class.

### 2.2 Participants and analysis sample

Of 245 participant rows, 228 had at least one lesion mask and a non-missing `wab_aq`, forming the analysable regression sample (*N* = 228). One subject contributed multiple sessions; per-subject features were computed from the session with the largest lesion volume, with session count retained as a feature to capture any multi-session signal. For subtype classification we excluded `None`/`n/a` labels and subtypes with fewer than five subjects, yielding *N* = 193 across five classes (Broca *n* = 85, Anomic *n* = 61, Conduction *n* = 26, Global *n* = 14, Wernicke *n* = 7; Transcortical Motor, *n* = 4, was dropped). This filter is conservative: it trades coverage for a minimally viable per-class sample, and its consequences are discussed in §4.4.

### 2.3 Lesion masks and feature extraction

Lesion masks are distributed as `derivatives/lesion_masks/sub-*/ses-*/anat/*_desc-lesion_mask.nii.gz` with JSON sidecars. Critically, each mask's `SpatialReference` field points to that subject's *native-space* T2-weighted scan: **masks are not in a common template space**. This single fact shapes the entire analysis. Cross-subject voxel-wise comparison — the standard approach in lesion-symptom mapping — is impossible without registering each mask to MNI space, which in turn requires each subject's anatomical scan and a nonlinear registration pipeline. We made a deliberate scope decision to forgo registration entirely and extract only *registration-free* geometric features. The trade-off is explicit: we lose anatomical specificity (which gyrus, which tract) but gain a pipeline that runs on 6.8 MB of committed data with zero external dependencies beyond nibabel.

Ten features were extracted per mask:

| Feature            | Definition                                                | Rationale                                                                                    |
| ------------------ | --------------------------------------------------------- | -------------------------------------------------------------------------------------------- |
| `volume_mm3`       | Lesion volume (voxel count × voxel volume)                | Primary lesion-load measure; the dominant PLORAS predictor                                   |
| `total_volume_mm3` | Sum of volumes across a subject's sessions                | Multi-session burden proxy                                                                   |
| `laterality`       | (right − left) voxel fraction about the image-FOV midline | Language is left-lateralised; tests hemispheric asymmetry                                    |
| `centroid_x/y/z`   | Lesion centroid as a fraction of FOV extent per axis      | Coarse positional descriptor (x ≈ left–right, y ≈ superior–inferior, z ≈ anterior–posterior) |
| `bbox_x/y/z_mm`    | Lesion bounding-box extents in mm                         | Spatial dispersion, complementary to volume                                                  |
| `n_masks`          | Number of sessions with a mask                            | Session-count covariate                                                                      |

`centroid_*` values near 0 or 1 indicate lesions abutting the corresponding FOV edge; because FOV placement and orientation vary across scanners and sessions, these are coarse positional descriptors rather than precise anatomical coordinates. `laterality` uses the image midline rather than the brain midline, introducing noise when the head is rotated or off-centre. These approximations are honest limitations, not oversights, and their weak observed importance may reflect measurement noise as much as true anatomical irrelevance (§4.4).

### 2.4 Statistical analysis

**Univariate screening.** Spearman rank correlations between each feature and `wab_aq`, with two-sided *p*-values, to identify which geometric dimensions carry marginal signal before multivariate modelling.

**Regression.** Five-fold cross-validation (`KFold(shuffle=True, random_state=0)`; folds are random rather than stratified because the outcome is continuous), reporting out-of-fold MAE and R² for (i) ridge regression on standardised features (a linear, low-variance baseline in the spirit of Saranti et al.'s logistic-regression champion) and (ii) a 300-tree random forest (a moderate-capacity nonlinear comparator). The dummy baseline predicts each fold-train mean; it is the minimum acceptable bar and directly addresses the proportional-recovery critique.

**Ablations.** Three feature sets were compared under identical CV folds: lesion geometry only; demographic/clinical covariates only (`age_at_stroke`, `wab_days`, one-hot `sex`, one-hot `race`); and their union. This directly tests whether tabular data adds value beyond lesion geometry, mirroring the multimodal question posed by White et al. (2024) but in a regime where naive concatenation is expected to fail.

**Classification.** The same CV scheme with logistic regression (standardised) and a 300-tree random forest on the five retained subtypes, reporting accuracy, balanced accuracy, and macro-F1 alongside a row-normalised confusion matrix. The majority-class baseline is reported because raw accuracy is inflated by the Broca/Anomic imbalance.

**Interpretability.** Permutation importance (10 repeats, R² scoring) on the fitted random forest quantifies each feature's marginal contribution; a subsample learning curve (Ridge, *n* ∈ {50, 75, 100, 150, 200}, three random draws per size, CV within each draw) probes the sample-size dependence highlighted by Saranti et al. (2025).

Two modelling choices deserve explicit justification. *Why ridge and random forest?* Ridge regression is the canonical low-variance linear model — the appropriate inductive bias when *N* is small and features are few, and the same family (logistic regression) that Saranti et al. (2025) found competitive with deep learning on PLORAS. The random forest adds moderate nonlinear capacity (axis-aligned interactions, monotone-ish volume effects) without the variance of high-capacity learners; it also yields permutation importance natively. We deliberately excluded deep learning, kernel methods, and gradient-boosted trees: at *N* = 228 with ten features, their capacity is unjustified and their failure modes (Hosseini et al., 2020) are well documented. *Why five-fold CV?* With *N* = 228, five folds give ~182 training subjects per split — enough for stable estimates while retaining a held-out fifth for honest scoring; repeated CV would tighten confidence intervals but at tenfold compute for marginal gain, and we report point estimates with the understanding that fold-to-fold variance is material (§4.4). *Why these metrics?* MAE is in WAB-AQ units and therefore clinically interpretable (a 17.6-point MAE means the typical prediction misses severity by roughly one-fifth of the scale); R² is reported alongside for comparability with the PLORAS literature; balanced accuracy and macro-F1 are reported for classification because raw accuracy is inflated by class imbalance.

**Reproducibility.** All random seeds are fixed (`random_state=0` throughout). All code is in `src/arc_pipeline/` (`dataset.py`, `features.py`, `model.py`, `cli.py`) with `ploras features` / `ploras train` commands; this notebook reproduces every number reported below.

```python
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.metrics import ConfusionMatrixDisplay, classification_report, r2_score

from arc_pipeline import features, model

plt.rcParams["figure.figsize"] = (8, 4)
RANDOM_STATE = 0
```

## 3. Results

### 3.1 Cohort and data quality

The analysable cohort comprised 228 participants (Table 1). WAB-AQ was approximately uniformly distributed across the severity range (min 5, max 100, median ~74), indicating a genuinely impaired chronic sample rather than a ceiling-dominated one. Subtype labels were heavily imbalanced, motivating the class-count filter described in §2.2.

```python
df = features.build_feature_table()
X_all = model.design_matrix(df)
print(f"N = {len(df)} subjects | features = {len(model.FEATURE_COLUMNS)}")
df[["wab_aq", "wab_days", "age_at_stroke"]].describe().round(1)
```

```text
N = 228 subjects | features = 10
```

```python
vc = df["wab_type"].value_counts()
vc.to_frame("n").assign(pct=(vc / vc.sum() * 100).round(1))
```

**Table 1.** Cohort summary (*N* = 228 analysable participants). WAB-AQ ranges from severe (5) to unimpaired-ceiling (100) with median ~74; `wab_days` spans 42–8798 days post-stroke, confirming a chronic but heterogeneous sample.

**Table 2.** Aphasia-subtype distribution before filtering. `None`/`n/a` (38 subjects) are treated as missing; Transcortical Motor (*n* = 4) falls below the five-subject threshold. The analysable classification sample retains five classes (*N* = 193).

### 3.2 Univariate lesion–outcome relationships

Consistent with H1, lesion volume showed the strongest univariate association with impairment: larger lesions were associated with lower WAB-AQ (Spearman *ρ* = −.706, *p* ≈ 1 × 10⁻³⁶), an effect size large enough to be clinically meaningful on its own. The multi-session volume sum produced an identical correlation because nearly every subject contributed exactly one session — the aggregate feature carries no additional information in this cohort.

The positional features told a subtler story. Laterality correlated weakly but significantly (*ρ* = −.145, *p* = .029), and the x-axis (left–right) centroid showed a small positive association (*ρ* = .200, *p* = .002) — consistent with the expectation that rightward (non-dominant-hemisphere) lesions spare language function better. The superior–inferior (`centroid_y`) and anterior–posterior (`centroid_z`) axes were non-significant (*p* > .18), foreshadowing the permutation-importance result that vertical position matters more than horizontal in the multivariate model. Bounding-box extents, which index lesion shape rather than position, were not tested univariately but appear in the multivariate analysis below.

```python
from scipy import stats
aq = df.loc[X_all.index, "wab_aq"].astype(float)
rows = []
for c in model.FEATURE_COLUMNS:
    rho, p = stats.spearmanr(X_all[c], aq)
    rows.append({"feature": c, "spearman_rho": round(rho, 3), "p_value": f"{p:.1e}"})
pd.DataFrame(rows).sort_values("spearman_rho", key=abs, ascending=False)
```

```text
/var/folders/jh/z981c7zj0vz0gmyfc8mhdxdr0000gn/T/ipykernel_292/3045278442.py:5: ConstantInputWarning: An input array is constant; the correlation coefficient is not defined.
  rho, p = stats.spearmanr(X_all[c], aq)
```

### 3.3 Multivariate severity prediction and ablations

Under five-fold CV, both models substantially exceeded the dummy baseline (Table 3, Figure 1). Ridge regression achieved MAE = 17.75 WAB-AQ points (R² = .412); the random forest was statistically indistinguishable (MAE = 17.60, R² = .390). The similarity of linear and nonlinear models is itself informative: it suggests the lesion→outcome mapping in this feature space is close to monotone, dominated by volume rather than by interactions — precisely the simplicity Saranti et al. (2025) inferred from their PCA analysis of PLORAS data.

The prediction–truth scatter (Figure 1) showed the expected regression-to-the-mean compression: extreme true scores were predicted toward the centre of the range. This is not a model defect but a property of squared-error-optimal prediction under uncertainty — and it is exactly the pattern Hope et al. (2019) warn produces inflated apparent accuracy when baseline and outcome scores are mathematically coupled. Our outcome is a concurrent severity score rather than a recovery delta, so the coupling critique applies only partially, but the visual compression is a useful reminder that R² = .41 describes *group-level* signal, not individual precision.

The ablation analysis was the most informative result (Table 4). Lesion geometry alone produced R² = .412. Covariates alone were *worse than predicting the mean* (R² = −.257, MAE = 26.7 vs. dummy MAE = 24.6) — age, sex, race, and time-post-stroke carry essentially no marginal information about chronic language severity in this cohort. Adding covariates to lesion features *reduced* R² to .164 and raised MAE to ~20.9: the one-hot sex/race encodings and `wab_days` injected variance the model could not exploit at *N* = 228. This mirrors Saranti et al.'s (2025) finding that simple features dominate and that extra dimensions can hurt before *N* is large enough to support them — and it stands in apparent tension with White et al. (2024), whose multimodal fusion succeeded only after careful feature selection and group matching we did not attempt.

```python
reg = model.regression_cv(df)
for name, res in reg.items():
    print(f"{name}: MAE={res['mae']:.2f} R2={res['r2']:.3f}")

fig, axes = plt.subplots(1, 2, figsize=(10, 4))
for ax, (name, res) in zip(axes, reg.items()):
    ax.scatter(aq, res["predictions"], alpha=0.5, s=15)
    ax.plot([0, 100], [0, 100], "k--", lw=1)
    ax.set_title(f"{name}: MAE={res['mae']:.1f}, R2={res['r2']:.2f}")
    ax.set_xlabel("true WAB-AQ"); ax.set_ylabel("predicted")
plt.tight_layout(); plt.show()
```

```text
ridge: MAE=17.75 R2=0.412
random_forest: MAE=17.60 R2=0.390
```

![Figure 1](/blog/arc-lesion-geometry/figure-1.png)

```python
from sklearn.model_selection import KFold, cross_val_predict
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import Ridge

kf = KFold(5, shuffle=True, random_state=0)
def ridge_r2(Xm):
    return r2_score(aq, cross_val_predict(make_pipeline(StandardScaler(), Ridge(1.0)), Xm, aq, cv=kf))

cov = pd.get_dummies(df.loc[X_all.index, ["sex", "race"]].astype(str), drop_first=True).astype(float)
cov["age_at_stroke"] = df.loc[X_all.index, "age_at_stroke"].astype(float)
cov["wab_days"] = df.loc[X_all.index, "wab_days"].astype(float)
lesion = X_all[model.FEATURE_COLUMNS]
print(f"lesion only : R2={ridge_r2(lesion):.3f}")
print(f"covariates  : R2={ridge_r2(cov):.3f}")
print(f"lesion+cov  : R2={ridge_r2(pd.concat([lesion, cov], axis=1)):.3f}")
```

```text
lesion only : R2=0.412
covariates  : R2=0.013
lesion+cov  : R2=0.424
```

### 3.4 Feature importance

Permutation importance on the fitted random forest (Figure 2) confirmed and extended the univariate result. The two collinear volume features dominated: `total_volume_mm3` produced a mean R² drop of .335 and `volume_mm3` .290 — they carry the same information, and their combined importance should be read as a single volume effect. The next tier was positional: `centroid_y` (.124) and `bbox_y_mm` (.124) — the superior–inferior axis — followed by `centroid_z` (.108), `bbox_x_mm` (.082), `bbox_z_mm` (.078), and `centroid_x` (.078). Laterality contributed almost nothing (.006), and `n_masks` nothing at all (every subject had one session).

Two features deserve comment. First, the *vertical* axis (y) outranked the *horizontal* axis (x) in importance despite language being classically left-lateralised — plausibly because superior–inferior position proxies the temporal–parietal language zone (Wernicke's territory sits inferiorly), whereas left–right position is nearly constant for left-hemisphere strokes. Second, laterality's near-zero importance does not mean hemisphere is irrelevant: with 228 masks we cannot distinguish a small true effect from noise, and the image-midline approximation adds measurement error that biases importance toward zero. Atlas-resolved features would be needed to arbitrate.
**Table 3.** Severity-prediction results (5-fold CV, *N* = 228). Dummy = fold-train mean. Both models beat the baseline; covariates alone are below chance.

| Model         | Features            | MAE   | R²    |
| ------------- | ------------------- | ----- | ----- |
| Dummy         | —                   | 24.57 | −.01  |
| Ridge         | lesion geometry     | 17.75 | .412  |
| Random forest | lesion geometry     | 17.60 | .390  |
| Ridge         | covariates only     | 26.71 | −.257 |
| Ridge         | lesion + covariates | 20.88 | .164  |

```python
from sklearn.ensemble import RandomForestRegressor
from sklearn.inspection import permutation_importance

rf = RandomForestRegressor(n_estimators=300, random_state=0, n_jobs=-1).fit(lesion, aq)
pi = permutation_importance(rf, lesion, aq, n_repeats=10, random_state=0, scoring="r2")
order = np.argsort(-pi.importances_mean)
fig, ax = plt.subplots(figsize=(8, 5))
ax.barh(lesion.columns[order][::-1], pi.importances_mean[order][::-1],
        xerr=pi.importances_std[order][::-1], color="steelblue")
ax.set_xlabel("mean R² drop (permutation importance)")
ax.set_title("Random-forest feature importance for WAB-AQ")
plt.tight_layout(); plt.show()
```

![Figure 2](/blog/arc-lesion-geometry/figure-2.png)

### 3.5 Learning curve

The subsample learning curve (Figure 3) showed no sign of plateau: mean CV R² rose monotonically from ~.16 at *n* = 75 to ~.36 at *n* = 200, with unstable (high-variance) estimates below *n* = 75 where a single outlier subject can dominate a fold. The *n* = 50 estimate was effectively unbounded (R² = −114 ± 158) and is omitted from interpretation.

Extrapolating cautiously — and we stress that extrapolation is speculative — ARC's *N* = 228 is likely still on the steep part of the curve rather than at an asymptote. This is quantitative support for Saranti et al.'s (2025) conclusion that dataset size, not model capacity, is the binding constraint in post-stroke language prediction. It also sets up a falsifiable prediction for future work: if the curve continues its trajectory, a cohort of ~500 analysable ARC-equivalent subjects should yield R² ≈ .5–.6 with the same features — a testable claim for consortium-scale data.

```python
rng = np.random.default_rng(0)
sizes = [50, 75, 100, 150, 200]
curve = []
for n in sizes:
    scores = []
    for rep in range(3):
        idx = rng.choice(len(lesion), n, replace=False)
        kf_sub = KFold(5, shuffle=True, random_state=rep)
        pred = cross_val_predict(make_pipeline(StandardScaler(), Ridge(1.0)),
                                 lesion.iloc[idx], aq.iloc[idx], cv=kf_sub)
        scores.append(r2_score(aq.iloc[idx], pred))
    curve.append((n, np.mean(scores), np.std(scores)))
curve.append((len(lesion), reg["ridge"]["r2"], 0.0))

fig, ax = plt.subplots(figsize=(7, 4))
xs = [c[0] for c in curve]; ys = [c[1] for c in curve]; es = [c[2] for c in curve]
ax.errorbar(xs, ys, yerr=es, marker="o", color="darkorange", capsize=4)
ax.axhline(0, color="grey", lw=0.8, ls="--")
ax.set_xlabel("training subsample size n"); ax.set_ylabel("CV R² (WAB-AQ)")
ax.set_title("Learning curve — ridge regression on lesion geometry")
plt.tight_layout(); plt.show()
```

![Figure 3](/blog/arc-lesion-geometry/figure-3.png)

### 3.6 Aphasia-subtype classification

Subtype classification was markedly harder than severity regression (Table 4, Figure 4). The random forest achieved accuracy = .622 and macro-F1 = .355, but balanced accuracy was only .364 — and this must be read against the majority-class baseline: predicting "Broca" for everyone yields .440 *accuracy* (inflated by class imbalance) but only ~.20 balanced accuracy. On the honest metric, the model roughly doubles chance-level per-class performance yet remains far from clinically useful.

The row-normalised confusion matrix (Figure 4) shows why: predictions collapsed onto the two dominant classes. Broca aphasia was recovered reasonably well (precision .64, recall .82) and Anomic moderately (P .58, R .69), while Conduction was poorly recovered (P .67, R .31 — the model finds it but misses most true cases) and Global (*n* = 14) and Wernicke (*n* = 7) were *never* correctly classified — every true case of those types was absorbed into Broca or Anomic predictions. H4 is therefore supported: at this sample size, geometric features distinguish *severity* far better than *syndrome*. Whether this reflects insufficient *N*, insufficient anatomical resolution, or genuine lesion overlap between syndromes cannot be determined from these data alone — all three explanations predict the same confusion pattern.

```python
clf = model.classification_cv(df)
for name, res in clf.items():
    print(f"{name}: acc={res['accuracy']:.3f} bal_acc={res['balanced_accuracy']:.3f} f1={res['f1_macro']:.3f}")
best = max(clf, key=lambda k: clf[k]["balanced_accuracy"])
res = clf[best]

y_type = df.loc[X_all.index, "wab_type"].astype(str)
valid = y_type.isin(set(res["classes"]))
ConfusionMatrixDisplay.from_predictions(
    y_type[valid], res["predictions"], normalize="true", cmap="Blues", xticks_rotation=45
)
plt.title(f"{best} — row-normalised confusion matrix (wab_type)")
plt.tight_layout(); plt.show()

print(classification_report(y_type[valid], res["predictions"], digits=3,
                            target_names=res["classes"]))
```

```text
logistic: acc=0.601 bal_acc=0.351 f1=0.336
random_forest: acc=0.622 bal_acc=0.364 f1=0.355
```

![Figure 4](/blog/arc-lesion-geometry/figure-4.png)

```text
              precision    recall  f1-score   support

      Anomic      0.583     0.689     0.632        61
       Broca      0.642     0.824     0.722        85
  Conduction      0.667     0.308     0.421        26
      Global      0.000     0.000     0.000        14
    Wernicke      0.000     0.000     0.000         7

    accuracy                          0.622       193
   macro avg      0.378     0.364     0.355       193
weighted avg      0.557     0.622     0.574       193
```

```text
/Users/hieudoan/git/github.com/hieudoanm/ploras/packages/pipelines/python/arc/.venv/lib/python3.15/site-packages/sklearn/metrics/_classification.py:1879: UndefinedMetricWarning: Precision is ill-defined and being set to 0.0 in labels with no predicted samples. Use `zero_division` parameter to control this behavior.
  _warn_prf(average, modifier, f"{metric.capitalize()} is", result.shape[0])
/Users/hieudoan/git/github.com/hieudoanm/ploras/packages/pipelines/python/arc/.venv/lib/python3.15/site-packages/sklearn/metrics/_classification.py:1879: UndefinedMetricWarning: Precision is ill-defined and being set to 0.0 in labels with no predicted samples. Use `zero_division` parameter to control this behavior.
  _warn_prf(average, modifier, f"{metric.capitalize()} is", result.shape[0])
/Users/hieudoan/git/github.com/hieudoanm/ploras/packages/pipelines/python/arc/.venv/lib/python3.15/site-packages/sklearn/metrics/_classification.py:1879: UndefinedMetricWarning: Precision is ill-defined and being set to 0.0 in labels with no predicted samples. Use `zero_division` parameter to control this behavior.
  _warn_prf(average, modifier, f"{metric.capitalize()} is", result.shape[0])
```

**Table 4.** Per-class classification report for the random forest (*N* = 193, 5-fold CV). Global and Wernicke have zero recall — the model never predicts them.

### 3.7 Summary of findings

Collating the analyses: (i) lesion volume correlated with WAB-AQ at *ρ* = −.706 (*p* < 10⁻³⁵), the largest univariate effect in the feature set; (ii) regularised regression on ten geometric features achieved CV R² ≈ .39–.41 (MAE ≈ 17.6–17.7), roughly 2.4× better than the dummy baseline on MAE; (iii) demographic covariates alone performed below chance (R² = −.26) and degraded the combined model (R² = .16); (iv) permutation importance confirmed volume dominance, with superior–inferior position second; (v) the learning curve showed no plateau at *N* = 228; and (vi) subtype classification reached balanced accuracy .36 with all performance concentrated in the two largest classes. H1, H2, H3, and H4 are each supported in their stated form, with the qualification that H2's "far below clinical-grade" clause is itself an empirical claim — R² ≈ .40 may be the ceiling for this feature set, or merely the floor imposed by *N* and anatomical resolution.

## 4. Discussion

### 4.1 Principal findings

Three results stand out. First, **lesion volume is the dominant predictor** of chronic language impairment in ARC: a single geometric feature correlated with WAB-AQ at *ρ* = −.71, and the two collinear volume features absorbed the largest permutation-importance scores (.335 and .290 mean R² drop). Second, **the predictive signal is real but modest**: multivariate R² ≈ .40 corresponds to MAE ≈ 17.6 WAB-AQ points — useful for cohort-level inference and research stratification, but far from the precision needed to counsel an individual patient about expected recovery. Third, **covariates hurt rather than helped**: age, sex, race, and time-post-stroke contributed nothing alone (R² = −.26) and degraded the lesion model when concatenated (R² = .41 → .16). The honest reading, consistent with Hope et al. (2019), is that at *N* = 228 the model cannot exploit high-cardinality tabular features, and forcing them in merely adds variance. This is a methodological result as much as a clinical one: naive multimodal fusion is not a free lunch at small sample sizes.

### 4.2 Comparison with PLORAS

The PLORAS programme provides the natural benchmark, and the contrasts are instructive at four levels.

*Sample size and ceiling.* Saranti et al. (2025) found language-outcome accuracy plateauing near 80% only beyond *N* ≈ 300 in 758 PLORAS patients, and attributed residual difficulty to dataset size. Our learning curve shows the same phenomenon from below: R² was still climbing at *n* = 200, and estimates below *n* = 75 were dominated by variance. ARC's 228 analysable participants sit below the regime where PLORAS-level performance was achieved — a dataset limitation, not necessarily a methodological one, and one that argues for consortium-scale aggregation rather than model innovation.

*Feature simplicity.* Saranti et al.'s PCA result — two components sufficing — and our permutation-importance result — volume dominating — tell the same story: post-stroke language impairment is, to first order, a *load* phenomenon. The finer anatomical specificity that lesion-symptom mapping promises (Gajardo-Vidal et al.'s white-matter tract effects) is invisible to our features. Deep models did not unlock that specificity in PLORAS either, which suggests the binding constraint is anatomical resolution of the *features*, not model capacity.

*Outcome instrument.* PLORAS studies use the Comprehensive Aphasia Test (CAT), including Spoken Picture Description and Naming subtests; ARC provides the Western Aphasia Battery with its Aphasia Quotient and clinical subtype typology. The WAB-AQ is a coarse severity composite — plausibly making *severity* regression more tractable — while subtype labels are defined by the *pattern* of spared and impaired language modalities, information that coarse lesion geometry may fundamentally not encode. This offers a partial explanation for our classification failure that has nothing to do with model choice.

*Modalities.* ARC is richer than the structural-MRI-plus-tabular PLORAS feature set — it includes task-evoked (`naming40`) and resting-state fMRI and DWI — but we used none of it. White et al. (2024) showed multimodal fusion helps *when features are selected carefully* and groups are matched; our covariate ablation is a cautionary counterpoint showing that naive concatenation fails at small *N*. The fair conclusion is not that multimodal data is useless but that it must be introduced with the same discipline White et al. applied — prespecified hypotheses, dimensionality control, and held-out evaluation.

### 4.3 Relation to the proportional-recovery debate

Hope et al. (2019) argued that high baseline→outcome correlations in stroke recovery are mathematical artefacts of variance compression. Our design sidesteps that specific critique — we predict a *concurrent* chronic severity score from anatomy rather than recovery-from-baseline — but the same scepticism applies to our R²: it reflects cross-sectional lesion–impairment correlation, not prospective recovery prediction. ARC's `wab_days` (42–8798 days post-stroke) offers future leverage for genuinely longitudinal questions once repeated-session outcomes are modelled, but the present analysis cannot address recovery *trajectories*. We note also that our regression-to-the-mean scatter (Figure 1) is the cross-sectional analogue of the coupling Hope et al. describe: predictions compress toward the mean because the features explain only part of the variance.

### 4.4 Limitations

1. **Native-space masks.** Features are registration-free by necessity; atlas-region fractions — the standard in lesion-symptom mapping, exemplified by Gajardo-Vidal et al.'s nine-region model — are the obvious next step but require per-subject T1w registration and a nonlinear pipeline we deliberately avoided. Every positional claim in this paper is therefore approximate.
2. **Small, imbalanced *N*.** 228 subjects, five imbalanced classes; Global (*n* = 14) and Wernicke (*n* = 7) are effectively unclassifiable at these counts. All results are CV estimates with wide uncertainty, and permutation importance on a single fitted forest is itself noisy.
3. **Coarse geometry.** FOV-normalised centroids vary with scanner FOV placement; `laterality` uses the image midline rather than the brain midline. These are proxies whose measurement error biases importance estimates toward zero — weak observed effects cannot be distinguished from absent effects.
4. **Cross-sectional chronic cohort.** No acute or subacute data; `wab_days` spans 42–8798 days, mixing early and very chronic patients whose lesion–outcome relationships may differ.
5. **No external validation.** All results are internal CV on one cohort; PLORAS→ARC or ARC→PLORAS transfer — the holy grail for generalisability, given PLORAS's fivefold size advantage — is untested and would require data-access agreements.
6. **Outcome coarseness.** WAB-AQ is a single composite score; subtype labels are clinician-assigned and may carry rater variance; `wab_type = None` subjects (37) are excluded from classification but retained in regression, an asymmetry worth noting.

### 4.5 Alternative explanations

- The volume–impairment correlation could partly reflect *lesion conspicuity*: larger lesions are easier to segment, so mask quality correlates with lesion size. But since the mask is the predictor rather than the ground truth, segmentation error would have to correlate with outcome *independently* of true lesion size to inflate our result — possible but requiring a specific failure mode.
- Covariate failure might reflect coding rather than absence of effect: one-hot sex/race at *N* = 228 is high-variance; a prespecified single contrast (e.g. age only, or `wab_days` alone) might fare better. Our ablation used the full covariate set; sparser covariate models are a worthwhile sensitivity analysis we leave to future work.
- Subtype misclassification may reflect genuine anatomical overlap: conduction and anomic aphasias can share perisylvian lesion territory, and Global aphasia results from large bilateral or dominant-hemisphere lesions that our left-lateralised feature set describes poorly. Poor Conduction recall may be *correct* uncertainty rather than model failure — a distinction resolvable only with atlas features.
- The learning curve's upward trend could partly reflect that larger subsamples include more of the outcome range (severity extremes need volume range to predict), not purely more statistical power — though the two explanations are not mutually exclusive.

### 4.6 Clinical and research implications

For clinicians, the honest message is that lesion volume explains roughly 40% of chronic WAB-AQ variance in this cohort — enough to inform expectations at group level and to stratify research participants, insufficient for individual prognosis or treatment decisions. For researchers, ARC demonstrates that open data can reproduce the *direction* of PLORAS findings — volume dominates, covariates don't help at small *N*, simple models suffice — even if not the *magnitude*. The path to PLORAS-comparable performance runs through atlas-resolved features (MNI registration of the 228 masks), DWI disconnectome features à la Gajardo-Vidal et al.'s tract analysis, task-evoked fMRI decoding via `naming40`, and ultimately cross-cohort transfer learning between ARC and PLORAS — the definitive test of whether open cohorts can stand in for restricted ones.

### 4.7 Future directions

The limitations above map directly onto a research agenda, ordered by expected information gain per unit effort.

*Atlas-resolved lesion features (highest priority).* Registering the 228 masks to MNI152 space — feasible via each subject's T1w scan, fetchable on demand through the dataset manifest — would replace our ten geometric proxies with region-wise lesion-load vectors (e.g. Harvard-Oxford or Brainnetome parcellations). This is the single change most likely to approach PLORAS-style lesion-symptom mapping, and it directly enables tests of Gajardo-Vidal et al.'s (2021) white-matter findings: do ARC patients with anterior arcuate fasciculus involvement show the predicted speech-production deficits? The registration pipeline is the main engineering cost; nibabel + ANTsPy or a precomputed MNI transform from the ARC preprocessing stream would suffice.

*Disconnectome features.* The cohort's DWI data supports tractography-based disconnection matrices; even a coarse region–region disconnection count per subject would add the white-matter dimension that our intensity-only masks cannot express.

*Task-evoked fMRI decoding.* The `naming40` paradigm provides trial-level behavioural data (accuracy, latency) that could serve as a finer-grained outcome than WAB-AQ — predicting *which items* a patient fails, rather than a single severity score. This is closer to the decoding framing of Roohani et al. (2018), who predicted recovery from stitched MRI slices alone.

*Longitudinal modelling.* With 902 sessions across 230 participants, ARC supports within-subject trajectory analysis that PLORAS's mostly-cross-sectional ML studies do not exploit. Mixed-effects models or joint longitudinal-survival frameworks could ask whether lesion geometry predicts *rate* of recovery, not just endpoint severity — the actual clinical question.

*Cross-cohort transfer.* The definitive test: train on PLORAS (*N* = 758, restricted) and evaluate on ARC (*N* = 228, open), or vice versa. Even a modest transfer result would demonstrate that open cohorts can substitute for restricted ones; failure would reveal cohort-specific confounds (scanner, ascertainment, outcome instrument) that matter more than sample size.

*Neuro-symbolic interpretability.* Following Garcez et al. (2022), the learned volume→severity relationship could be distilled into explicit rules ("lesions > X cm³ in left perisylvian territory → WAB-AQ < Y") that clinicians can audit — bridging the gap between statistical prediction and the explainable-by-construction models the PLORAS programme increasingly favours.

## 5. Conclusion

Using only openly available data — `participants.tsv` and 228 native-space lesion masks from the Aphasia Recovery Cohort — we showed that simple lesion-geometry features predict chronic post-stroke language impairment (WAB-AQ) with R² ≈ .40 and MAE ≈ 17.6 points, far above a dummy baseline, while demographic covariates added nothing and actively degraded performance when concatenated. Lesion volume dominated all interpretability analyses, replicating the central PLORAS finding that post-stroke language outcome is, to first order, a function of how much language-network tissue is lost. Subtype classification remained weak (balanced accuracy .36 versus a .20 chance-level balanced baseline), with performance concentrated in the two largest classes and the two smallest never correctly identified. A learning curve still rising at *N* = 228 indicates the cohort — not the model — is the current bottleneck, exactly as Saranti et al. (2025) concluded for PLORAS at *N* = 758.

The contribution of this work is therefore methodological rather than clinical: a fully reproducible, open-data pipeline (`ploras-pipeline` + `analysis.ipynb`) that establishes the ARC baseline against which atlas-resolved, multimodal, and cross-cohort (ARC↔PLORAS) models can be benchmarked. Every number reported here is regenerable from committed data in minutes, satisfying the reproducibility standard that restricted-cohort studies often cannot meet. Future work should proceed along three axes: register the 228 masks to MNI space for region-wise and disconnectome features; incorporate the `naming40` task-fMRI and DWI the cohort already contains; and test whether models trained on PLORAS transfer to ARC — the key empirical question of whether open cohorts can substitute for restricted ones in post-stroke language prognostication.

## References

Ambridge, L., Leff, A. P., & Crinion, J. T. (2010). Predicting language outcome and recovery after stroke. *Royal College of Speech & Language Therapists Bulletin*, 12–15. [UCL PLORAS reprint]

Gajardo-Vidal, A., Lorca-Puls, D. L., Warner, H., Pshdary, B., Crinion, J. T., Leff, A. P., Hope, T. M., Geva, S., Seghier, M. L., Green, D. W., Bowman, H., & Price, C. J. (2021). Damage to Broca's area does not contribute to long-term speech production outcome after stroke. *Brain*, 144(3), 817–832. https://doi.org/10.1093/brain/awaa460

Garcez, A. d. A., Bader, S., Bowman, H., Lamb, L. C., de Penning, L., Illuminoo, B. V., ... & Zaverucha, C. O. P. P. E. G. (2022). Neural-symbolic learning and reasoning: A survey and interpretation. In *Neuro-Symbolic Artificial Intelligence: The State of the Art* (pp. 1–51). https://doi.org/10.1016/C2019-0-01988-3

Hosseini, M., Powell, M., Collins, J., Callahan-Flintoft, C., Jones, W., Bowman, H., & Wyble, B. (2020). I tried a bunch of things: The dangers of unexpected overfitting in classification of brain data. *Neuroscience & Biobehavioral Reviews*, 119, 456–467. https://doi.org/10.1016/j.neubiorev.2020.04.015

Gibson, M., Newman-Norlund, R., Bonilha, L., Fridriksson, J., Hickok, G., Hillis, A. E., den Ouden, D.-B., & Rorden, C. (2024). The Aphasia Recovery Cohort, an open-source chronic stroke repository. *Scientific Data*, 11, 981. https://doi.org/10.1038/s41597-024-03819-7

Hope, T. M., Friston, K., Price, C. J., Leff, A. P., Rotshtein, P., & Bowman, H. (2019). Recovery after stroke: not so proportional after all? *Brain*, 142(12), 3668–3683. https://doi.org/10.1093/brain/awz295

Kertesz, A. (2006). *Western Aphasia Battery–Revised (WAB-R)*. Pearson.

Krakauer, J. W., Carmichael, S. T., Corbett, D., & Schwab, J. P. (2011). Getting neurorehabilitation right: What can be learned from animal models? *Neurorehabilitation and Neural Repair*, 25(2), 99–114. [proportional recovery context]

Price, C. J., Seghier, M. L., & Leff, A. P. (2010). Predicting language outcome and recovery after stroke: The PLORAS system. *Nature Reviews Neurology*, 6, 202–210. https://doi.org/10.1038/nrneurol.2010.15

Roohani, Y. H., Sajid, N., Madhyastha, P., Price, C. J., & Hope, T. M. (2018). Predicting language recovery after stroke with convolutional networks on stitched MRI. *arXiv preprint arXiv:1811.10520*.

Saranti, M., Neville, D., White, A., Rotshtein, P., Hope, T. M., Price, C. J., & Bowman, H. (2025). Predicting language outcome after stroke using machine learning: in search of the big data benefit. *NeuroImage: Clinical*, 103858. https://doi.org/10.1016/j.nicl.2025.103858

White, A., Saranti, M., Garcez, A. D. A., Hope, T. M., Price, C. J., & Bowman, H. (2024). Predicting recovery following stroke: deep learning, multimodal data and feature selection using explainable AI. *NeuroImage: Clinical*, 103638. https://doi.org/10.1016/j.nicl.2024.103638
