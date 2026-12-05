# AGENTS.md — packages/pipelines/data

Local mirror of OpenNeuro **ds004884 v1.0.2** (Aphasia Recovery Cohort,
CC0). See `README.md` for layout and fetch instructions.

## Rules

- **Never commit `dataset/arc/`** — the snapshot mirror (~293 GB when fully
  fetched) is gitignored. Tracked payload is only `manifest.json`,
  `download.py`, and docs.
- `download.py` is a uv script (`uv run --script`, `requests` dep) —
  reads `manifest.json`, fetches each file's versioned S3 URL into
  `dataset/arc/`, skips files whose size already matches (safe to re-run),
  writes via `.part` + rename. `--match <substr>` filters paths,
  `--workers`/`--dir` tune the run.
- `manifest.json` is generated, not hand-edited — regenerate via the
  OpenNeuro GraphQL API if the snapshot version changes:

  ```bash
  curl -s -X POST https://openneuro.org/crn/graphql \
    -H 'Content-Type: application/json' \
    -d '{"query":"{ snapshot(datasetId:\"ds004884\", tag:\"1.0.2\") { files(recursive:true) { filename size directory urls } } }"}'
  ```

  then map each non-directory file to `{path, size, url}` (url =
  `urls[0]`).

- The dataset is BIDS 1.6.0 — respect `dataset_description.json` and
  sidecar JSON conventions when writing loaders in `../python`.
