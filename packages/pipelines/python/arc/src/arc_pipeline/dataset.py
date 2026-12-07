"""Dataset access for the Aphasia Recovery Cohort (ds004884) local mirror.

Layout under ``<dataset>/`` (see ``../data/README.md``)::

    participants.tsv                     # one row per participant
    derivatives/lesion_masks/            # sub-*/ses-*/anat/*_desc-lesion_mask.nii.gz

Raw imaging is not committed; fetch subsets with ``../data/download.py``.
"""

from __future__ import annotations

import json
import os
from pathlib import Path

import pandas as pd

# packages/pipelines/python/arc/src/arc_pipeline/dataset.py
#   -> pipelines/data/dataset/arc
DEFAULT_DATASET = Path(__file__).resolve().parents[4] / "data" / "dataset" / "arc"

PARTICIPANTS = "participants.tsv"
MASK_GLOB = "derivatives/lesion_masks/**/sub-*_desc-lesion_mask.nii.gz"

OUTCOME_COLUMNS = ["wab_aq", "wab_type", "wab_days"]
COVARIATES = ["sex", "age_at_stroke", "race"]


def dataset_dir(path: str | os.PathLike | None = None) -> Path:
    """Resolve the dataset root: explicit arg > $PLORAS_DATASET > default."""
    return Path(path or os.environ.get("PLORAS_DATASET") or DEFAULT_DATASET)


def dataset_version() -> str | None:
    """Snapshot version from ``data/manifest/<name>.json``, if present."""
    manifest = (
        Path(__file__).resolve().parents[4]
        / "data"
        / "manifest"
        / f"{DEFAULT_DATASET.name}.json"
    )
    try:
        return json.loads(manifest.read_text()).get("version")
    except (OSError, json.JSONDecodeError):
        return None


def load_participants(root: str | os.PathLike | None = None) -> pd.DataFrame:
    """Participant table indexed by ``participant_id``."""
    df = pd.read_csv(dataset_dir(root) / PARTICIPANTS, sep="\t")
    return df.set_index("participant_id")


def find_lesion_masks(root: str | os.PathLike | None = None) -> dict[str, list[Path]]:
    """Map ``sub-XXXX`` -> all session lesion masks for that subject."""
    masks: dict[str, list[Path]] = {}
    for path in sorted(dataset_dir(root).glob(MASK_GLOB)):
        subject = path.name.split("_")[0]
        masks.setdefault(subject, []).append(path)
    return masks
