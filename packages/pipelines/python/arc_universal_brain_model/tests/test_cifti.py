"""CIFTI conversion helpers — synthetic volumes, no registration/network."""

from pathlib import Path

import nibabel as nib
import numpy as np
import pytest

from arc_universal_brain_model import cifti


def _bold(path: Path, tr: float = 2.5, shape=(8, 8, 8, 4)) -> Path:
    data = np.random.rand(*shape).astype(np.float32)
    img = nib.Nifti1Image(data, np.eye(4))
    img.header.set_zooms((1.0, 1.0, 1.0, tr))
    nib.save(img, path)
    return path


def test_bold_tr_s_from_pixdim(tmp_path):
    p = _bold(tmp_path / "b_bold.nii.gz", tr=10.0)
    assert cifti.bold_tr_s(p) == pytest.approx(10.0)


def test_sample_grayordinates_constant_volume():
    vol = np.full((8, 8, 8, 3), 7.0, dtype=np.float32)
    img = nib.Nifti1Image(vol, np.eye(4))
    coords = np.array([[2.0, 3.0, 4.0]] * cifti.CIFTI_N_NODES)
    out = cifti.sample_grayordinates(img, coords)
    assert out.shape == (3, cifti.CIFTI_N_NODES)
    assert np.allclose(out, 7.0)


def test_sample_grayordinates_out_of_fov_is_zero():
    vol = np.ones((4, 4, 4, 2), dtype=np.float32)
    img = nib.Nifti1Image(vol, np.eye(4))
    coords = np.array([[100.0, 100.0, 100.0]] * cifti.CIFTI_N_NODES)
    out = cifti.sample_grayordinates(img, coords)
    assert np.all(out == 0.0)


@pytest.mark.skipif(
    not (cifti.DEFAULT_CACHE / cifti.COORDS_NAME).exists(),
    reason="CIFTI template cache not populated (needs network once)",
)
def test_write_dtseries_roundtrip(tmp_path):
    data = np.random.rand(5, cifti.CIFTI_N_NODES).astype(np.float32)
    out = cifti.write_dtseries(tmp_path / "x.dtseries.nii", data, tr_s=2.0)
    img = nib.load(out)
    assert img.shape == (5, cifti.CIFTI_N_NODES)
    assert img.header.get_axis(0).step == pytest.approx(2.0)
    assert img.header.get_axis(1).size == cifti.CIFTI_N_NODES
    np.testing.assert_allclose(np.asarray(img.dataobj), data, atol=1e-4)
