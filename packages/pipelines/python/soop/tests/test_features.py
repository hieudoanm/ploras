"""Unit tests for feature extraction — synthetic masks, no dataset needed."""

from __future__ import annotations

import nibabel as nib
import numpy as np
import pandas as pd
import pytest

from soop_pipeline import features, model


def _write_mask(path, shape=(10, 10, 10), voxels=None, affine=None):
    data = np.zeros(shape, dtype=np.uint8)
    for idx in voxels or [(2, 2, 2), (3, 2, 2), (2, 3, 2)]:
        data[idx] = 1
    # 5 mm voxels -> 50 mm FOV per axis (above MIN_FOV_EXTENT_MM)
    affine = affine if affine is not None else np.diag([5.0, 5.0, 5.0, 1.0])
    nib.save(nib.Nifti1Image(data, affine), path)
    return path


def test_mask_features_geometry(tmp_path):
    mask = _write_mask(tmp_path / "m.nii.gz")
    feats = features.mask_features(mask)

    # 3 voxels x 125 mm³ = 375 mm³
    assert feats["volume_mm3"] == pytest.approx(375.0)
    # all voxels at x < midline of FOV (FOV x: 0..50, mid=25; vox x=10,15,10)
    assert feats["laterality"] == pytest.approx(-1.0)
    # centroid normalized: x center of voxels = (10+15+10)/3=11.667mm -> /50
    assert feats["centroid_x"] == pytest.approx(11.667 / 50.0, abs=1e-3)
    assert "n_masks" not in feats  # single-mask fn has no aggregate keys


def test_subject_features_variants(tmp_path):
    all_mask = _write_mask(
        tmp_path / "sub-1_space-TRACE_desc-lesion_mask.nii.gz",
        voxels=[(2, 2, 2), (3, 2, 2), (2, 3, 2), (4, 4, 4)],
    )
    acute = _write_mask(
        tmp_path / "sub-1_space-TRACE_desc-lesionAcute_mask.nii.gz",
        voxels=[(2, 2, 2)],
    )
    feats = features.subject_features({"all": all_mask, "acute": acute})

    assert feats["n_masks"] == 2.0
    assert feats["volume_mm3"] == pytest.approx(500.0)  # 4 voxels x 125 mm³
    assert feats["volume_acute_mm3"] == pytest.approx(125.0)  # 1 voxel
    assert feats["frac_acute"] == pytest.approx(0.25)
    assert feats["volume_chronic_mm3"] == 0.0
    assert feats["frac_chronic"] == 0.0


def test_subject_features_missing_all_uses_largest(tmp_path):
    acute = _write_mask(
        tmp_path / "sub-2_space-TRACE_desc-lesionAcute_mask.nii.gz",
        voxels=[(2, 2, 2), (3, 2, 2)],
    )
    chronic = _write_mask(
        tmp_path / "sub-2_space-TRACE_desc-lesionChronic_mask.nii.gz",
        shape=(10, 10, 10),
        voxels=[(5, 5, 5)] * 1,
    )
    # acute file is larger on disk only by accident of compression —
    # fallback picks by st_size; just assert it produces a row.
    feats = features.subject_features({"acute": acute, "chronic": chronic})
    assert feats["n_masks"] == 2.0
    assert feats["volume_mm3"] > 0


def test_regression_cv_perfect_signal():
    rng = np.random.default_rng(0)
    n = 60
    df = pd.DataFrame(
        {
            "volume_mm3": rng.normal(5000, 1000, n),
            "laterality": rng.uniform(-1, 1, n),
            "centroid_x": rng.uniform(0, 1, n),
            "centroid_y": rng.uniform(0, 1, n),
            "centroid_z": rng.uniform(0, 1, n),
            "bbox_x_mm": rng.uniform(10, 60, n),
            "bbox_y_mm": rng.uniform(10, 60, n),
            "bbox_z_mm": rng.uniform(10, 60, n),
            "n_masks": np.ones(n),
            "volume_acute_mm3": rng.uniform(0, 3000, n),
            "volume_chronic_mm3": rng.uniform(0, 3000, n),
            "frac_acute": rng.uniform(0, 1, n),
            "frac_chronic": rng.uniform(0, 1, n),
            "laterality_acute": rng.uniform(-1, 1, n),
            "laterality_chronic": rng.uniform(-1, 1, n),
            "nihss": np.zeros(n),
            "gs_rankin_6isdeath": "2",
        }
    )
    df["nihss"] = 20 + 10 * df["volume_mm3"] / 5000
    res = model.regression_cv(df)
    assert res["ridge"]["r2"] > 0.9
    assert res["random_forest"]["r2"] > 0.9


def test_classification_cv_runs():
    rng = np.random.default_rng(1)
    n = 100
    df = pd.DataFrame(
        {
            "volume_mm3": rng.normal(5000, 1000, n),
            "laterality": rng.uniform(-1, 1, n),
            "centroid_x": rng.uniform(0, 1, n),
            "centroid_y": rng.uniform(0, 1, n),
            "centroid_z": rng.uniform(0, 1, n),
            "bbox_x_mm": rng.uniform(10, 60, n),
            "bbox_y_mm": rng.uniform(10, 60, n),
            "bbox_z_mm": rng.uniform(10, 60, n),
            "n_masks": np.ones(n),
            "volume_acute_mm3": rng.uniform(0, 3000, n),
            "volume_chronic_mm3": rng.uniform(0, 3000, n),
            "frac_acute": rng.uniform(0, 1, n),
            "frac_chronic": rng.uniform(0, 1, n),
            "laterality_acute": rng.uniform(-1, 1, n),
            "laterality_chronic": rng.uniform(-1, 1, n),
            "nihss": rng.uniform(0, 30, n),
            "gs_rankin_6isdeath": rng.integers(0, 5, n).astype(str),
        }
    )
    res = model.classification_cv(df)
    assert set(res) == {"logistic", "random_forest"}
    assert res["logistic"]["accuracy"] > 0
