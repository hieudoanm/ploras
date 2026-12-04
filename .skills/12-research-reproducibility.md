# 12. Research reproducibility

## Purpose

Preserve enough provenance for an appropriately authorized person to reproduce the documented preparation and analysis, while respecting privacy, consent, licensing, and data-governance constraints.

## Reproducibility package

| Artifact                                | Identifier/version        | Location/access | Status   |
| --------------------------------------- | ------------------------- | --------------- | -------- |
| Protocol and amendments                 | `[TODO]`                  | `[TODO]`        | `[TODO]` |
| Search strategies/exports               | `[TODO]`                  | `[TODO]`        | `[TODO]` |
| Data dictionary                         | `[TODO]`                  | `[TODO]`        | `[TODO]` |
| De-identification/linkage specification | `[TODO]`                  | `[TODO]`        | `[TODO]` |
| Preparation code                        | `[TODO]`                  | `[TODO]`        | `[TODO]` |
| Analysis code                           | `[TODO]`                  | `[TODO]`        | `[TODO]` |
| Environment lockfile/container          | `[TODO]`                  | `[TODO]`        | `[TODO]` |
| Synthetic/example data                  | `[TODO / not applicable]` | `[TODO]`        | `[TODO]` |
| Results and report tables               | `[TODO]`                  | `[TODO]`        | `[TODO]` |

## Provenance requirements

For every released result, record:

- Source dataset identifier and access date.
- Preparation and analysis code versions.
- Software, package, and operating-system versions.
- Configuration, random seeds, and execution command.
- Reviewer and date of verification.
- Known deviations, failed runs, and limitations.

## Access and privacy

Participant-level data must remain in the approved environment unless an explicit agreement permits release. If data cannot be shared, provide the data schema, synthetic examples, access process, and executable code where feasible. Remove secrets, credentials, identifiers, and uncontrolled exports from the repository.

## Reproduction test

- [ ] A clean environment can install the declared dependencies.
- [ ] A documented command regenerates key tables/figures from authorized inputs.
- [ ] Checksums or immutable identifiers match expected artifacts.
- [ ] Outputs are compared using tolerances defined in advance.
- [ ] Independent reviewer confirms the run and records discrepancies.

## Final handoff

Reproducibility owner: `[TODO]`  
Archive or DOI: `[TODO]`  
Retention period: `[TODO]`  
Access request process: `[TODO]`  
Known limitations of the package: `[TODO]`

This page closes the workflow, but updates should be made whenever the protocol, code, data access, or report changes. Return to the relevant numbered page and record the change before updating the package.
