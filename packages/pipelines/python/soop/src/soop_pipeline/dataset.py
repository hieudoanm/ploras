"""Dataset access for the Stroke Outcome Optimization Project (ds004889)."""

from __future__ import annotations

import json
import os
from pathlib import Path

import pandas as pd

# packages/pipelines/python/soop/src/soop_pipeline/dataset.py
#   -> pipelines/data/dataset/soop
DEFAULT_DATASET = Path(__file__).resolve().parents[4] / "data" / "dataset" / "soop"

PARTICIPANTS = "participants.tsv"
MASK_GLOB = "derivatives/lesion_masks/**/sub-*_desc-lesion*_mask.nii.gz"

OUTCOME_COLUMNS = ["nihss", "gs_rankin_6isdeath"]
COVARIATES = [
    "sex",
    "age",
    "race",
    "bmi",
    "acuteischaemicstroke",
    "priorstroke",
    "etiology",
]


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


def source_for_mask(mask_path: str | Path, root: str | os.PathLike | None = None) -> Path | None:
    """TRACE reconstruction a lesion mask was drawn on (``space-TRACE`` == ``rec-TRACE``).

    Returns ``None`` when the scan has not been fetched.
    """
    root = dataset_dir(root)
    subject = Path(mask_path).name.split("_")[0]
    src = root / subject / "dwi" / f"{subject}_rec-TRACE_dwi.nii.gz"
    return src if src.exists() else None


def mask_variant(path: Path) -> str:
    """``lesionAcute`` -> ``acute``, ``lesionChronic`` -> ``chronic``, else ``all``."""
    name = path.name
    if "lesionAcute" in name:
        return "acute"
    if "lesionChronic" in name:
        return "chronic"
    return "all"


def find_lesion_masks(
    root: str | os.PathLike | None = None,
) -> dict[str, dict[str, Path]]:
    """Map ``sub-XXXX`` -> {variant: mask path}.

    Variants: ``all`` (union ``desc-lesion_mask``), ``acute``
    (``desc-lesionAcute_mask``), ``chronic`` (``desc-lesionChronic_mask``).
    Not every subject has every variant.
    """
    masks: dict[str, dict[str, Path]] = {}
    for path in sorted(dataset_dir(root).glob(MASK_GLOB)):
        subject = path.name.split("_")[0]
        masks.setdefault(subject, {})[mask_variant(path)] = path
    return masks
