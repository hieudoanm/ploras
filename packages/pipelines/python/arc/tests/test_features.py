"""Unit tests for feature extraction — synthetic masks, no dataset needed."""

from __future__ import annotations

import nibabel as nib
import numpy as np
import pandas as pd
import pytest

from arc_pipeline import features, model


def _write_mask(path, shape=(10, 10, 10), voxels=None, affine=None):
    data = np.zeros(shape, dtype=np.uint8)
    for idx in voxels or [(2, 2, 2), (3, 2, 2), (2, 3, 2)]:
        data[idx] = 1
    affine = affine if affine is not None else np.diag([2.0, 2.0, 2.0, 1.0])
    nib.save(nib.Nifti1Image(data, affine), path)
    return path


def test_mask_features_geometry(tmp_path):
    mask = _write_mask(tmp_path / "m.nii.gz")
    feats = features.mask_features(mask)

    # 3 voxels x 8 mm³ = 24 mm³
    assert feats["volume_mm3"] == pytest.approx(24.0)
    # all voxels at x < midline of FOV (FOV x: 0..20, mid=10; vox x=4,6,4)
    assert feats["laterality"] == pytest.approx(-1.0)
    # centroid normalized: x center of voxels = (4+6+4)/3=4.667mm -> /20
    assert feats["centroid_x"] == pytest.approx(4.667 / 20.0, abs=1e-3)
    assert "n_masks" not in feats  # single-mask fn has no aggregate keys


def test_subject_features_picks_largest(tmp_path):
    small = _write_mask(tmp_path / "small.nii.gz", voxels=[(1, 1, 1)])
    large = _write_mask(
        tmp_path / "large.nii.gz",
        voxels=[(2, 2, 2), (3, 2, 2), (2, 3, 2), (4, 4, 4)],
    )
    feats = features.subject_features([small, large])
    assert feats["n_masks"] == 2.0
    assert feats["volume_mm3"] == pytest.approx(32.0)  # 4 voxels x 8 mm³
    assert feats["total_volume_mm3"] == pytest.approx(40.0)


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
            "total_volume_mm3": rng.normal(5000, 1000, n),
            "wab_aq": np.zeros(n),
            "wab_type": "Anomic",
        }
    )
    df["wab_aq"] = 50 + 10 * df["volume_mm3"] / 5000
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
            "total_volume_mm3": rng.normal(5000, 1000, n),
            "wab_aq": rng.uniform(20, 100, n),
            "wab_type": rng.choice(["Broca", "Anomic", "Conduction"], n),
        }
    )
    res = model.classification_cv(df)
    assert set(res) == {"logistic", "random_forest"}
    assert res["logistic"]["accuracy"] > 0
