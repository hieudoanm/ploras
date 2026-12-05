# datasets — ARC (ds004884) + SOOP (ds004889)

Local mirrors of OpenNeuro snapshots. Each dataset has a
`manifest/<name>.json` (full file inventory with versioned S3 URLs) and a
gitignored `dataset/<name>/` mirror populated by `download.py`.

| Key    | Dataset                                        | Version | Size                   | Manifest             | Mirror dir      |
| ------ | ---------------------------------------------- | ------- | ---------------------- | -------------------- | --------------- |
| `arc`  | ds004884 — Aphasia Recovery Cohort (C-STAR)    | 1.0.2   | ~293 GB / 14,517 files | `manifest/arc.json`  | `dataset/arc/`  |
| `soop` | ds004889 — Stroke Outcome Optimization Project | 1.1.2   | ~72 GB / 16,838 files  | `manifest/soop.json` | `dataset/soop/` |

Both CC0. ARC citation: Gibson et al., *Sci Data* 11, 981 (2024),
doi:10.1038/s41597-024-03819-7. See the per-dataset sections below and
`download.py --help`.

## Layout

| Path                            | Tracked?            | Contents                                               |
| ------------------------------- | ------------------- | ------------------------------------------------------ |
| `manifest/arc.json`             | yes                 | ds004884 file inventory `{path, size, url}`            |
| `manifest/soop.json`            | yes                 | ds004889 file inventory `{path, size, url}`            |
| `download.py`                   | yes                 | Fetches subsets (or everything) into `dataset/<name>/` |
| `dataset/arc/`, `dataset/soop/` | **no** (gitignored) | Local snapshot mirrors                                 |

## Fetching data

`download.py` is a uv script (`uv run --script`, `requests` dep). It skips
files whose on-disk size already matches the manifest, writes via `.part`

- rename, and supports subset fetches:

```bash
./download.py --dataset arc                 # everything (~293 GB)
./download.py --dataset soop                # everything (~72 GB)
./download.py --dataset arc --match sub-M2001      # one subject
./download.py --dataset arc --match ses-1441/func  # one session's BOLD
./download.py --dataset arc --match derivatives    # just the lesion masks
```

Every file carries a versioned S3 URL, e.g.
`https://s3.amazonaws.com/openneuro.org/ds004884/<path>?versionId=<id>`.
Fetch a single file in Python:

```python
import json, urllib.request
m = json.load(open("manifest/soop.json"))
entry = next(f for f in m["files"] if f["path"].endswith("participants.tsv"))
urllib.request.urlretrieve(entry["url"], "dataset/soop/" + entry["path"])
```

For bulk downloads outside this script prefer the OpenNeuro snapshot flow
(<https://openneuro.org/datasets/ds004884/versions/1.0.2/download>) or
DataLad (`.datalad/` git-annex dataset).

## ARC (ds004884 v1.0.2) — Aphasia Recovery Cohort

BIDS 1.6.0 dataset: longitudinal MRI/fMRI/DWI of 230 chronic-stroke
participants with language impairment (C-STAR cohort, University of South
Carolina + collaborators). CC0.

- Source: <https://openneuro.org/datasets/ds004884/versions/1.0.2>
- Snapshot: ~293 GB / 14,517 files

`dataset/arc/` currently holds BIDS metadata + `derivatives/lesion_masks/`
(456 masks, ~5.7 MB); run `./download.py --dataset arc` to add the rest.

- `sub-M*/ses-*/anat/` — T1w, T2w, FLAIR, sbref (multi-run acquisitions)
- `sub-M*/ses-*/func/` — BOLD, tasks `naming40` + `rest` (+ events TSVs)
- `sub-M*/ses-*/dwi/` — diffusion (largest modality by file count)
- 230 subjects, 902 subject-sessions; many participants have multiple
  longitudinal sessions.

## SOOP (ds004889 v1.1.2) — Stroke Outcome Optimization Project

BIDS dataset of stroke-outcome data (clinical + imaging). CC0.

- Source: <https://openneuro.org/datasets/ds004889/versions/1.1.2>
- Snapshot: ~72 GB / 16,838 files

`dataset/soop/` mirrors the upstream BIDS tree (`README.md`,
`dataset_description.json`, `participants.tsv`/`.json`, `sub-*/`).
