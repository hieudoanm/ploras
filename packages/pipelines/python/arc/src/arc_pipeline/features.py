"""Lesion-mask → feature extraction.

Masks are in each subject's native T2w space (see the ``.json`` sidecars),
so cross-subject voxel-wise comparison is not possible without registration.
V1 features are therefore geometry/volume-based and comparable across
subjects:

- ``volume_mm3``      — lesion volume in mm³
- ``laterality``      — (right − left) voxel fraction around the FOV midline
- ``centroid_*``      — lesion centroid as a fraction of the FOV extent
                        (0 = low edge, 1 = high edge per axis)
- ``bbox_*_mm``       — lesion bounding-box extents in mm
- ``n_masks``         — sessions with a mask (per-subject aggregate)

Atlas-region fractions (Harvard-Oxford etc.) require MNI registration and
are a planned extension once T1w scans are fetched on demand.
"""

from __future__ import annotations

from pathlib import Path

import nibabel as nib
import numpy as np
import pandas as pd

from .dataset import find_lesion_masks, load_participants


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

    homo = np.column_stack([coords, np.ones(len(coords))]) @ affine.T
    xyz = homo[:, :3]

    fov_lo, fov_hi = _fov_bounds(mask, affine)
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


def subject_features(paths: list[Path]) -> dict[str, float]:
    """Aggregate a subject's session masks: features of the largest lesion."""
    per_mask = [mask_features(p) for p in paths]
    best = max(per_mask, key=lambda f: f["volume_mm3"])
    best["n_masks"] = float(len(paths))
    best["total_volume_mm3"] = float(sum(f["volume_mm3"] for f in per_mask))
    return best


def _primary_masks(
    masks: dict[str, list[Path]], index: pd.Index
) -> dict[str, Path]:
    """Subject -> the largest-volume mask (same pick as ``subject_features``)."""
    out = {}
    for subject, paths in masks.items():
        if subject in index:
            out[subject] = max(paths, key=lambda p: mask_features(p)["volume_mm3"])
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
    for subject, paths in masks.items():
        if subject in participants.index:
            rows[subject] = subject_features(paths)

    features = pd.DataFrame.from_dict(rows, orient="index")
    table = participants.join(features, how="inner")
    table = table.dropna(subset=["wab_aq"])
    if atlas:
        from . import mni

        table = mni.add_atlas_features(
            table, _primary_masks(masks, table.index), root
        )
    return table
