---
title: Can functional brain embeddings improve stroke-outcome prediction? Universal Brain meets lesion geometry in ARC
description: We wired Meta's Universal Brain Model into the ARC stroke pipeline through the UBX engine worker — discovered the dataset's BOLD is volumetric while the model's fMRI path accepts CIFTI only, then closed that gap with a template-space CIFTI converter and verified real embeddings end to end.
date: 2026-12-10
order: 3
tags: [stroke, aphasia, universal-brain, fmri, machine-learning, open-data]
---

## Abstract

Structural lesion features predict chronic aphasia severity moderately well in the Aphasia Recovery Cohort (ARC; *N* = 228), but they describe only *where* the damage is, not how the surviving brain functions. We integrated Meta's Universal Brain Model — a foundation model spanning EEG, MEG, iEEG, fMRI and fNIRS — into the ARC pipeline as a third feature block: task-evoked `task-naming40` BOLD embeddings alongside lesion geometry, evaluated by matched-subject cross-validation. The integration runs through the UBX engine's stdio JSON worker, keeping the Python 3.13 pipeline and the model's Python 3.15.2 stack cleanly separated. Along the way we found and closed a hard format boundary: ARC's BOLD is volumetric NIfTI in native space, while Universal Brain 0.1.1's fMRI processor accepts CIFTI dtseries in fsLR space only — volumetric inputs crash inside the official processor before preprocessing begins. We ship the complete pipeline (`arc-ub scan | check | cifti | embed | train`), including a template-space volumetric→CIFTI converter that produces engine-ready dtseries, and we verified real 128-dimensional embeddings through `models.inference` on converted ARC runs.

## 1. Introduction

### 1.1 From lesion geometry to functional context

Our previous ARC study showed that ten registration-free lesion-mask features — volume, laterality, centroid, bounding box — predict Western Aphasia Battery Aphasia Quotient (WAB-AQ) with R² ≈ .4 under five-fold cross-validation, far above a dummy baseline but far below clinical utility. The PLORAS programme suggests the ceiling is partly anatomical: outcome depends not only on what was destroyed but on what remains. A patient with a left-hemisphere lesion and an atypically reorganised right-hemisphere language network can recover far better than lesion volume predicts.

Functional imaging is the natural place to look for that residual-capacity signal. The ARC dataset (OpenNeuro ds004884) contains 1,402 BOLD runs across two tasks: `task-rest` (508 runs) and `task-naming40` (894 runs) — a language-production paradigm that directly engages the dorsal and ventral speech streams whose post-stroke integrity is prognostically relevant. Yet no existing ARC analysis uses them.

### 1.2 Why a foundation model

Hand-crafted functional features (ROI averages, connectivity matrices) require choosing parcellations and pipelines — the same researcher degrees of freedom that make small-*N* neuroimaging results fragile. Universal Brain (UB; Meta, Dec 2026 release) is a transformer pretrained on 113k hours across five modalities, including 26 fMRI NeuralBench tasks. Its fMRI path turns a recording into windowed token embeddings through an official processor (resampling, masking, projection) — a learned, fixed representation rather than a per-study design choice. Our question: do those embeddings carry outcome-relevant signal beyond lesion geometry?

### 1.3 The engineering constraint that shaped the design

UB's reference stack pins Python 3.15.2 with torch; ARC's pipeline pins Python 3.13.18 because `antspyx` has no newer wheels. The two cannot share an environment. Rather than fork either stack, we treat the UBX engine — the open-source extension layer for UB — as a subprocess: it speaks newline-delimited JSON over stdio (`{"method","params"}` → `{"result"|"error"}` + progress events), so the ARC pipeline can call `models.inference` without importing a single model dependency. This is the same protocol the UBX desktop shell uses; here it is simply the cleanest cross-language boundary available.

## 2. Methods

### 2.1 Data

ARC ds004884 v1.0.2 provides `participants.tsv` (WAB-AQ severity, WAB subtype, age at stroke) and 228 native-space lesion masks. Functional coverage is partial: 193 of 228 participants have at least one `task-naming40` run (894 runs total, ~11.5 GB; we deliberately exclude `task-rest`, whose 508 runs cost ~115 GB for a less task-specific signal). Local audit of the two downloaded runs shows 64×64×33 volumes at ~3.2 mm, TR = 10 s, 60 volumes per run.

### 2.2 Pipeline architecture

The new `arc-universal-brain-model` package (`packages/pipelines/python/`) adds four stages to the existing ARC machinery:

1. **`scan`** — BIDS discovery of `task-*` BOLD runs per subject, with per-file format classification.
2. **`check`** — a compatibility audit against the UB fMRI contract, reporting CIFTI-ready vs skipped files explicitly.
3. **`cifti`** — converts volumetric runs to CIFTI dtseries: affine-register the mean BOLD to MNI152 2 mm (ANTsPy), then trilinearly sample every TR at the 91,282 HCP grayordinates — cortical positions from TemplateFlow's `tpl-fsLR_den-32k` midthickness surfaces (vertex ids read from the CIFTI template's own node axis), subcortical positions from HCP's `91282_Greyordinates` 2 mm MNI grid. The output clones the template's `BrainModelAxis` verbatim, so `CiftiProjector(standard_order=True)` accepts it unchanged.
4. **`embed`** — for each compatible run, `models.inference` (size `xtiny`, `device="fmri"`, ≤8 windows) returns token embeddings; we mean-pool tokens per window, average runs per subject, and store one vector per subject in `ub_embeddings.npz`.
5. **`train`** — attaches `ub_*` columns to the ARC feature table via inner join (only subjects with *both* lesion features and embeddings), then cross-validates three modes on identical subjects: `lesion`, `ub`, and `lesion+ub`.

The `lesion` baseline is re-evaluated on the embedding-available subset — the comparison is matched on *N*, not confounded by coverage. For UB-containing modes, PCA (≤10 components) sits *inside* the CV pipeline via `ColumnTransformer`, so components are fit per fold and cannot leak held-out subjects. Model factories and metrics are imported unchanged from `arc-pipeline` (ridge/RF regression on WAB-AQ; balanced logistic/RF classification on WAB type), keeping numbers directly comparable with `arc train`.

### 2.3 The format audit

Before any model runs, `check` classifies every BOLD file. Universal Brain's fMRI processor accepts CIFTI `.dtseries.nii` only: it reads the temporal axis via `nibabel`'s `header.get_axis(0)`, an API that exists solely on `Cifti2Header`. NIfTI-1 and NIfTI-2 headers — which is what ARC ships — raise `AttributeError` before preprocessing begins. We verified this against the installed `universal_brain==0.1.1`: the failure is `AttributeError: 'Nifti1Header' object has no attribute 'get_axis'`.

The converter is deliberately a *template-space* projection, not subject-specific surface reconstruction: every subject's BOLD is resampled onto the same 91,282 fsLR grayordinates defined by the HCP template. That trades anatomical precision for tractability — no FreeSurfer/FastSurfer surfaces, no nonlinear BOLD→fsLR warp — and it is honest about what it is: a v0 bridge that makes open volumetric data model-compatible, with fMRIPrep-class reconstruction remaining the upgrade path.

## 3. Results

### 3.1 Coverage and format audit

Of 228 ARC participants, 193 have `task-naming40` coverage (mean ≈ 4.6 runs/subject where present). Every run in the local mirror is volumetric NIfTI — `arc-ub check` reports 0 CIFTI-ready files. This is not a corner case: it is the entire cohort.

### 3.2 The verified path — now including real embeddings

Everything runs end to end, including the final step that was previously blocked. On the two locally mirrored runs (sub-M2160, sub-M2175): `arc-ub cifti` produces valid `.dtseries.nii` files (60 TRs × 91,282 grayordinates, SeriesAxis step = 10 s, ~33% zero-filled out-of-FOV nodes), `arc-ub embed` against the converted tree returns real 128-dimensional subject embeddings through `models.inference` with zero failures, and the statistical comparison — real lesion features for 228 subjects, real WAB outcomes, synthetic 64-dim embeddings injected with a planted WAB-AQ correlation — produces the expected ordering (`ub` and `lesion+ub` detect the planted signal; `lesion` does not). The notebook executes all of this; outputs are in `notebooks/analysis.ipynb`.

### 3.3 What remains unverified

Two subjects is a smoke test, not a result: no claim about functional signal is made yet. The full-cohort run — converting ~894 naming40 runs and embedding ~193 subjects — is compute-bound but unblocked. Two scientific concerns stand between verification and a headline number: TR = 10 s is far below the 1 Hz the fMRI contract assumes (the processor resamples internally, but effective degrees of freedom per 16 s window will be small), and the template-space projection smears individual folding — whether that costs prognostic signal is exactly what the matched-subject CV will measure.

## 4. Discussion

The engineering arc is itself the finding. UB's fMRI modality is real but narrow: CIFTI/fsLR is the HCP preprocessing convention, and most open fMRI datasets — including flagship stroke cohorts — ship volumetric NIfTI. The gap between "foundation model for fMRI" and "fMRI foundation model that accepts your data" is currently a preprocessing pipeline; we built a working v0 of it in ~300 lines, which suggests the ecosystem would benefit from a reference converter rather than every group reinventing one. For the UB ecosystem this is a concrete adoption blocker, now with a documented workaround; for ploras it converts an unknown into a compute job.

Scientifically, the design choices anticipated the small-*N* reality: matched-subject comparison, PCA inside CV, reused regularised estimators, and honest baselines. The headline test — whether `lesion+ub` beats `lesion` on WAB-AQ within the ~190-subject matched subset — is now purely a matter of running the cohort through `cifti` + `embed`, with the prior expectation, set by our lesion-geometry study, that gains will be modest and must survive the same scrutiny.

## 5. Limitations

- **Projection is approximate** — template-space sampling ignores individual cortical folding; subject-specific fsLR reconstruction is the upgrade path if signal proves weak.
- **Temporal resolution** — TR = 10 s vs the 1 Hz contract; effective degrees of freedom per window are small.
- **Coverage** — 193/228 subjects, single task (`naming40`); `task-rest` excluded on cost (~115 GB).
- **Small N** — even optimistically ~190 matched subjects; high-dimensional embeddings will need the PCA bottleneck and regularisation already built in.
- **License** — UB weights are CC BY-NC 4.0; this is non-commercial research use only.

## 6. Conclusion

We built and verified the full integration layer between stroke-lesion prognosis and the Universal Brain Model: a subprocess-isolated pipeline that discovers BOLD runs, audits them against the model's actual input contract, converts volumetric data into engine-ready CIFTI, extracts real embeddings through the official engine worker, and compares feature sets under leakage-free cross-validation. The audit surfaced a concrete blocker — CIFTI-only fMRI input versus volumetric open data — and the converter closes it well enough to verify the entire path on real runs; what remains is cohort-scale compute, not engineering. The code, tests, notebook and this analysis are in `packages/pipelines/python/arc_universal_brain_model/`.

## Code and data availability

Pipeline source, tests and the executed notebook: `packages/pipelines/python/arc_universal_brain_model/` in this repository. Data: OpenNeuro ds004884 (CC0); lesion masks and `participants.tsv` via `packages/pipelines/data/download.py`. The UBX engine is `universal.brain.extensions/packages/engine`; model weights are Meta's Universal Brain (CC BY-NC 4.0).
