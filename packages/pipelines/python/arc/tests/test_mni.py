"""Unit tests for mask -> source-scan mapping (no registration, no dataset)."""

from __future__ import annotations

from arc_pipeline import dataset


def test_source_for_mask_finds_t2w(tmp_path):
    mask = (
        tmp_path
        / "derivatives/lesion_masks/sub-M1/ses-2/anat/"
        "sub-M1_ses-2_acq-spc3_run-3_T2w_desc-lesion_mask.nii.gz"
    )
    mask.parent.mkdir(parents=True)
    mask.write_bytes(b"")

    src = (
        tmp_path
        / "sub-M1/ses-2/anat/sub-M1_ses-2_acq-spc3_run-3_T2w.nii.gz"
    )
    assert dataset.source_for_mask(mask, tmp_path) is None

    src.parent.mkdir(parents=True)
    src.write_bytes(b"")
    assert dataset.source_for_mask(mask, tmp_path) == src


def test_source_for_mask_outside_masks_tree(tmp_path):
    stray = tmp_path / "elsewhere.nii.gz"
    stray.write_bytes(b"")
    assert dataset.source_for_mask(stray, tmp_path) is None
