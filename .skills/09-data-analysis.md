# 09. Data analysis

## Purpose

Execute the prespecified analysis for [04 Research question](04-research-question.md) using the prepared data from [08 Data preparation](08-data-preparation.md). Separate confirmatory, sensitivity, and exploratory work.

## Analysis record

- Analysis ID/version: `[TODO]`
- Dataset version: `[TODO]`
- Code commit or archive: `[TODO]`
- Run date and environment: `[TODO]`
- Analyst/reviewer: `[TODO]`

## Primary analysis

- Target estimand: `[TODO]`
- Model and formula: `[TODO]`
- Predictors and transformations: `[TODO]`
- Reference/baseline model: `[TODO]`
- Validation/resampling: `[TODO]`
- Primary metric(s): `[TODO]`
- Uncertainty method and interval: `[TODO]`
- Decision threshold, if any: `[TODO]`

## Secondary and sensitivity analyses

| Analysis | Purpose  | Planned before results? | Result location |
| -------- | -------- | ----------------------- | --------------- |
| `[TODO]` | `[TODO]` | `[TODO]`                | `[TODO]`        |

Potential sensitivity checks include alternative outcome definitions, missing-data assumptions, exclusion of low-quality records, temporal splits, calibration methods, and subgroup performance. Use only analyses justified by the question and data.

## Analysis checklist

- [ ] Input and output versions are recorded.
- [ ] Random seeds and resampling folds are fixed or captured.
- [ ] No held-out information enters training or preprocessing.
- [ ] Convergence, warnings, and failed runs are retained.
- [ ] Performance is reported with uncertainty, not a single score alone.
- [ ] The final results table can be regenerated from code.

Next: [Findings interpretation](10-findings-interpretation.md).
