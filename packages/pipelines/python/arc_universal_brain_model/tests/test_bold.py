"""BIDS BOLD discovery + format classification (synthetic tree, no dataset)."""

from pathlib import Path

from arc_universal_brain_model import bold


def _mk(root: Path, rel: str) -> Path:
    p = root / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_bytes(b"x")
    return p


def test_find_bold_runs_groups_by_subject_and_task(tmp_path):
    _mk(tmp_path, "sub-01/ses-01/func/sub-01_ses-01_task-naming40_run-1_bold.nii.gz")
    _mk(tmp_path, "sub-01/ses-01/func/sub-01_ses-01_task-naming40_run-2_bold.nii.gz")
    _mk(tmp_path, "sub-01/ses-01/func/sub-01_ses-01_task-rest_run-1_bold.nii.gz")
    _mk(tmp_path, "sub-01/ses-01/func/sub-01_ses-01_task-naming40_run-1_bold.json")
    _mk(
        tmp_path,
        "sub-02/ses-01/func/sub-02_ses-01_task-naming40_acq-x_run-1_bold.dtseries.nii",
    )
    _mk(tmp_path, "sub-02/ses-01/anat/sub-02_ses-01_T1w.nii.gz")  # not func/

    runs = bold.find_bold_runs(tmp_path, task="naming40")

    assert sorted(runs) == ["sub-01", "sub-02"]
    assert len(runs["sub-01"]) == 2
    assert all(p.name.endswith(".nii.gz") for p in runs["sub-01"])
    assert runs["sub-02"][0].name.endswith(".dtseries.nii")
    # sidecars and other tasks excluded
    names = [p.name for v in runs.values() for p in v]
    assert not any(".json" in n or "task-rest" in n for n in names)


def test_find_bold_runs_empty(tmp_path):
    assert bold.find_bold_runs(tmp_path) == {}


def test_format_kind():
    assert bold.format_kind("x_task-t_run-1_bold.dtseries.nii") == "cifti"
    assert bold.format_kind("x_task-t_run-1_bold.dtseries.nii.gz") == "cifti"
    assert bold.format_kind("x_task-t_run-1_bold.nii.gz") == "volumetric"
    assert bold.format_kind("x_task-t_run-1_bold.nii") == "volumetric"
    assert bold.format_kind("x_task-t_run-1_bold.txt") == "other"


def test_audit_formats(tmp_path):
    _mk(tmp_path, "sub-01/ses-01/func/a_task-t_run-1_bold.nii.gz")
    _mk(tmp_path, "sub-01/ses-01/func/b_task-t_run-1_bold.dtseries.nii")
    runs = bold.find_bold_runs(tmp_path, task="t")
    assert bold.audit_formats(runs) == {"cifti": 1, "volumetric": 1, "other": 0}
