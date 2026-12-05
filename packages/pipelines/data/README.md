# ds004884 — Aphasia Recovery Cohort (ARC) Dataset (v1.0.2)

BIDS 1.6.0 dataset from OpenNeuro: longitudinal MRI/fMRI/DWI of 230
chronic-stroke participants with language impairment (C-STAR cohort,
University of South Carolina + collaborators). CC0.

- Source: <https://openneuro.org/datasets/ds004884/versions/1.0.2>
- Citation: Gibson et al., *Sci Data* 11, 981 (2024),
  doi:10.1038/s41597-024-03819-7
- Snapshot size: ~293 GB / 14,517 files — **never committed** (see
  `.gitignore`).

## Layout

| Path | Tracked? | Contents |
| --- | --- | --- |
| `manifest.json` | yes | Full 14,517-file inventory: `{path, size, url}` per file |
| `download.py` | yes | Fetches any subset (or everything) into `dataset/arc/` |
| `dataset/arc/` | **no** (gitignored) | Local mirror of the snapshot — currently holds BIDS metadata + `derivatives/lesion_masks/` (456 masks, ~5.7 MB); run `download.py` to add the rest |

`dataset/arc/` mirrors the upstream BIDS tree: `README.txt`,
`dataset_description.json`, `participants.tsv`/`.json`, `CHANGES`,
task JSON/TSV, `derivatives/`, and (once fetched) `sub-M*/ses-*/`.

## Dataset structure (for `packages/pipelines/python`)

- `sub-M*/ses-*/anat/` — T1w, T2w, FLAIR, sbref (multi-run acquisitions)
- `sub-M*/ses-*/func/` — BOLD, tasks `naming40` + `rest` (+ events TSVs)
- `sub-M*/ses-*/dwi/` — diffusion (largest modality by file count)
- 230 subjects, 902 subject-sessions; many participants have multiple
  longitudinal sessions.

## Fetching data

Every file in `manifest.json` carries a versioned S3 URL, e.g.

```
https://s3.amazonaws.com/openneuro.org/ds004884/<path>?versionId=<id>
```

Download into `dataset/arc/` with the bundled script — it resumes on re-run
and supports subset fetches:

```bash
./download.py                        # everything (~293 GB)
./download.py --match sub-M2001      # one subject
./download.py --match ses-1441/func  # one session's BOLD
./download.py --match derivatives    # just the lesion masks
```

Or fetch a single file in Python:

```python
import json, urllib.request
m = json.load(open("manifest.json"))
entry = next(f for f in m["files"] if f["path"].endswith("participants.tsv"))
urllib.request.urlretrieve(entry["url"], "dataset/arc/" + entry["path"])
```

For bulk downloads outside this script prefer the OpenNeuro snapshot flow
(<https://openneuro.org/datasets/ds004884/versions/1.0.2/download>) or
DataLad (`.datalad/` git-annex dataset).
