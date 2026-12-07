"""Unit tests for mask -> source-scan mapping (no registration, no dataset)."""

from __future__ import annotations

from soop_pipeline import dataset


def test_source_for_mask_finds_trace(tmp_path):
    mask = (
        tmp_path
        / "derivatives/lesion_masks/sub-445/dwi/"
        "sub-445_space-TRACE_desc-lesion_mask.nii.gz"
    )
    mask.parent.mkdir(parents=True)
    mask.write_bytes(b"")

    src = tmp_path / "sub-445/dwi/sub-445_rec-TRACE_dwi.nii.gz"
    assert dataset.source_for_mask(mask, tmp_path) is None

    src.parent.mkdir(parents=True)
    src.write_bytes(b"")
    assert dataset.source_for_mask(mask, tmp_path) == src
