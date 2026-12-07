"""Lesion-mask → feature extraction for SOOP (ds004889).

Masks live in each subject's native TRACE (DWI) space — same caveat as
ARC: no cross-subject voxel comparison without registration, so V1
features are geometry/volume-based and comparable across subjects.

Each subject can carry up to three mask variants (see
``dataset.find_lesion_masks``):

- ``all``     — union mask ``desc-lesion_mask`` (primary geometry source)
- ``acute``   — ``desc-lesionAcute_mask``
- ``chronic`` — ``desc-lesionChronic_mask``

Base features (from the union mask, same contract as ``arc_pipeline``):

- ``volume_mm3``      — lesion volume in mm³
- ``laterality``      — (right − left) voxel fraction around the FOV midline
- ``centroid_*``      — lesion centroid as a fraction of the FOV extent
- ``bbox_*_mm``       — lesion bounding-box extents in mm

Stage features (per-variant volumes and left/right asymmetry):

- ``volume_{acute,chronic}_mm3`` — per-stage volumes
- ``frac_{acute,chronic}``       — stage volume / union volume
- ``laterality_{acute,chronic}`` — per-stage laterality (0 when absent)
- ``n_masks``                   — number of variants present (1–3)

Atlas-region fractions require MNI registration and are a planned
extension once T1w scans are used for normalization.
"""

from __future__ import annotations

from pathlib import Path

import nibabel as nib
import numpy as np
import pandas as pd

from .dataset import find_lesion_masks, load_participants

STAGE_VARIANTS = ("acute", "chronic")

# Some SOOP masks are degenerate slabs (FOV extent ~0–15 mm on z vs the
# usual ~150 mm). Features computed on them explode (centroid_z > 500),
# so masks whose smallest FOV extent is below this are rejected.
MIN_FOV_EXTENT_MM = 30.0


def load_mask(path: str | Path) -> tuple[np.ndarray, np.ndarray]:
    """Return ``(binary_mask, affine)`` for a ``.nii.gz`` lesion mask."""
    img = nib.load(path)
    return np.asarray(img.dataobj) > 0, np.asarray(img.affine)


def _fov_bounds(mask: np.ndarray, affine: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Physical-space min/max corners of the image FOV."""
    dims = np.array(mask.shape, dtype=float)
    lo = affine[:3, 3]
    hi = lo + affine[:3, :3] @ dims
    return np.minimum(lo, hi), np.maximum(lo, hi)


def mask_features(path: str | Path) -> dict[str, float]:
    """Feature vector for a single lesion mask."""
    mask, affine = load_mask(path)
    pixdim = np.linalg.norm(affine[:3, :3], axis=0)  # column norms = voxel sizes
    coords = np.argwhere(mask).astype(float)

    if len(coords) == 0:
        return {
            "volume_mm3": 0.0,
            "laterality": 0.0,
            "centroid_x": 0.0,
            "centroid_y": 0.0,
            "centroid_z": 0.0,
            "bbox_x_mm": 0.0,
            "bbox_y_mm": 0.0,
            "bbox_z_mm": 0.0,
        }

    fov_lo, fov_hi = _fov_bounds(mask, affine)
    if float(np.min(fov_hi - fov_lo)) < MIN_FOV_EXTENT_MM:
        return {}

    homo = np.column_stack([coords, np.ones(len(coords))]) @ affine.T
    xyz = homo[:, :3]
    mid_x = 0.5 * (fov_lo[0] + fov_hi[0])

    right = float(np.count_nonzero(xyz[:, 0] > mid_x))
    left = float(np.count_nonzero(xyz[:, 0] < mid_x))
    span = right + left

    centroid = xyz.mean(axis=0)
    norm_centroid = (centroid - fov_lo) / np.maximum(fov_hi - fov_lo, 1e-6)
    bbox = xyz.max(axis=0) - xyz.min(axis=0)

    return {
        "volume_mm3": float(mask.sum()) * float(np.prod(pixdim)),
        "laterality": (right - left) / span if span else 0.0,
        "centroid_x": float(norm_centroid[0]),
        "centroid_y": float(norm_centroid[1]),
        "centroid_z": float(norm_centroid[2]),
        "bbox_x_mm": float(bbox[0]),
        "bbox_y_mm": float(bbox[1]),
        "bbox_z_mm": float(bbox[2]),
    }


def subject_features(masks: dict[str, Path]) -> dict[str, float]:
    """Aggregate a subject's mask variants into one feature row.

    Geometry comes from the ``all`` (union) mask when present, else the
    largest available variant. Stage volumes/lateralities are added for
    ``acute`` and ``chronic`` when those masks exist.
    """
    if not masks:
        return {}

    per_variant = {
        key: feats for key, path in masks.items() if (feats := mask_features(path))
    }
    if not per_variant:
        return {}

    primary_key = (
        "all"
        if "all" in per_variant
        else max(per_variant, key=lambda k: per_variant[k]["volume_mm3"])
    )
    base = per_variant[primary_key]
    union_volume = base["volume_mm3"]

    feats = dict(base)
    feats["n_masks"] = float(len(per_variant))
    for variant in STAGE_VARIANTS:
        stage = per_variant.get(variant)
        if stage is None:
            feats[f"volume_{variant}_mm3"] = 0.0
            feats[f"frac_{variant}"] = 0.0
            feats[f"laterality_{variant}"] = 0.0
            continue
        feats[f"volume_{variant}_mm3"] = stage["volume_mm3"]
        feats[f"frac_{variant}"] = (
            stage["volume_mm3"] / union_volume if union_volume else 0.0
        )
        feats[f"laterality_{variant}"] = stage["laterality"]
    return feats


def _primary_masks(
    masks: dict[str, dict[str, Path]], index: pd.Index
) -> dict[str, Path]:
    """Subject -> union mask, else the largest-volume variant."""
    out = {}
    for subject, variants in masks.items():
        if subject not in index:
            continue
        if "all" in variants:
            out[subject] = variants["all"]
            continue
        scored = {
            k: f for k, p in variants.items() if (f := mask_features(p))
        }
        if scored:
            out[subject] = variants[
                max(scored, key=lambda k: scored[k]["volume_mm3"])
            ]
    return out


def build_feature_table(
    root: str | Path | None = None, atlas: bool = True
) -> pd.DataFrame:
    """Participant covariates/outcomes joined with lesion features.

    ``atlas=True`` adds ``aal_*`` region fractions via MNI registration;
    subjects without a fetched source scan keep NaN atlas columns.
    """
    participants = load_participants(root)
    masks = find_lesion_masks(root)

    rows = {}
    for subject, variants in masks.items():
        if subject in participants.index:
            feats = subject_features(variants)
            if feats:
                rows[subject] = feats

    features = pd.DataFrame.from_dict(rows, orient="index")
    table = participants.join(features, how="inner")
    if atlas:
        from . import mni

        table = mni.add_atlas_features(
            table, _primary_masks(masks, table.index), root
        )
    return table
