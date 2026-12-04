# 08. Data preparation

## Purpose

Transform source data into analysis-ready datasets while preserving a traceable link to the raw sources. Preparation decisions must not use held-out outcomes in a way that causes leakage.

## Dataset layers

1. **Raw/source:** read-only, access-controlled material from [07 Data collection](07-data-collection.md).
2. **Curated:** standardized variables with documented mappings and quality flags.
3. **Analysis:** versioned derivation, inclusion, and split logic used by [09 Data analysis](09-data-analysis.md).

Locations and identifiers: `[TODO]`.

## Data dictionary

| Variable | Source field | Type/unit | Derivation | Valid range | Missing code | Role     |
| -------- | ------------ | --------- | ---------- | ----------- | ------------ | -------- |
| `[TODO]` | `[TODO]`     | `[TODO]`  | `[TODO]`   | `[TODO]`    | `[TODO]`     | `[TODO]` |

## Preparation rules

- De-identification and linkage: `[TODO]`
- Duplicate handling: `[TODO]`
- Date/time normalization: `[TODO]`
- Unit and coding harmonization: `[TODO]`
- Outcome scoring: `[TODO]`
- Outlier and impossible-value handling: `[TODO]`
- Missingness summary and mechanism assumptions: `[TODO]`
- Imputation/encoding/scaling: `[TODO]`
- Train/validation/test split: `[TODO]`
- Leakage checks: `[TODO]`

Do not overwrite source values. Keep a change log with input version, output version, code version, date, and reviewer.

## Preparation acceptance checklist

- [ ] Row counts reconcile with the collection flow.
- [ ] Inclusion/exclusion counts are reproducible.
- [ ] Units, score direction, and instrument versions are verified.
- [ ] Missingness and quality flags are retained.
- [ ] Splits are fixed and documented.
- [ ] A second person or independent check reviewed critical transformations.

Next: [Data analysis](09-data-analysis.md).
