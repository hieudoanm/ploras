# AGENTS.md — packages/pipelines/data

Local mirrors of OpenNeuro snapshots: **ds004884 v1.0.2** (ARC,
Aphasia Recovery Cohort, CC0) and **ds004889 v1.1.2** (SOOP, Stroke
Outcome Optimization Project, CC0). See `README.md` for layout and fetch
instructions.

## Rules

- **Never commit `dataset/`** — the snapshot mirrors (~293 GB arc, ~72 GB
  soop when fully fetched) are gitignored. Tracked payload is only the
  `manifest/*.json` files, `download.py`, and docs.
- `download.py` is a uv script (`uv run --script`, `requests` dep) —
  `--dataset arc|soop` selects the snapshot (default `arc`), fetches each
  file's versioned S3 URL into `dataset/<name>/`, skips files whose size
  already matches, resumes partial `.part` downloads via HTTP Range
  requests (safe to re-run), writes via `.part` + rename.
  `--match <substr>` filters paths, `--workers`/`--dir` tune the run.
- `manifest/*.json` files are generated, not hand-edited — regenerate via
  the OpenNeuro GraphQL API if a snapshot version changes:

  ```bash
  curl -s -X POST https://openneuro.org/crn/graphql \
    -H 'Content-Type: application/json' \
    -d '{"query":"{ snapshot(datasetId:\"ds004884\", tag:\"1.0.2\") { files(recursive:true) { filename size directory urls } } }"}'
  ```

  then map each non-directory file to `{path, size, url}` (url =
  `urls[0]`) and write `manifest/arc.json` (arc) or `manifest/soop.json`
  (soop), adding a `DATASETS` entry in `download.py` for new datasets.
- Datasets are BIDS — respect `dataset_description.json` and sidecar
  JSON conventions when writing loaders in `../python`.
