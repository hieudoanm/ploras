"""BIDS functional scan discovery for the ARC dataset (ds004884).

Finds task BOLD runs under ``sub-*/ses-*/func/`` and classifies each file's
format for the Universal Brain fMRI contract (CIFTI dtseries only — volumetric
NIfTI is reported, not silently fed to the engine).
"""

from __future__ import annotations

from pathlib import Path

from arc_pipeline import dataset as arc_dataset

CIFTI_SUFFIXES = (
    ".dtseries.nii",
    ".dtseries.nii.gz",
    ".dscalar.nii",
    ".dscalar.nii.gz",
)
NIFTI_SUFFIXES = (".nii", ".nii.gz")


def dataset_dir(path: str | Path | None = None) -> Path:
    """ARC dataset root (same resolution as arc_pipeline)."""
    return arc_dataset.dataset_dir(path)


def is_cifti(path: str | Path) -> bool:
    """True for CIFTI dtseries/dscalar files — the only fMRI input UB accepts."""
    name = Path(path).name.lower()
    return name.endswith(CIFTI_SUFFIXES)


def format_kind(path: str | Path) -> str:
    """``"cifti"`` | ``"volumetric"`` | ``"other"`` for a BOLD file."""
    name = Path(path).name.lower()
    if name.endswith(CIFTI_SUFFIXES):
        return "cifti"
    if name.endswith(NIFTI_SUFFIXES):
        return "volumetric"
    return "other"


def find_bold_runs(
    root: str | Path | None = None,
    task: str = "naming40",
) -> dict[str, list[Path]]:
    """``{subject_id: [bold nii.gz paths]}`` for ``task-<task>`` runs, sorted.

    Matches BIDS filenames containing ``task-<task>`` and a NIfTI/CIFTI suffix
    under ``sub-*/ses-*/func/``. Sidecars (``.json``, ``_events.tsv``) are
    excluded — only image files are returned.
    """
    root = Path(root) if root else dataset_dir()
    runs: dict[str, list[Path]] = {}
    func_dirs = sorted(root.glob("sub-*/ses-*/func"))
    for func in func_dirs:
        subject = func.parent.parent.name
        for path in sorted(func.iterdir()):
            name = path.name.lower()
            if f"task-{task}" not in name:
                continue
            if not (name.endswith(NIFTI_SUFFIXES) or name.endswith(CIFTI_SUFFIXES)):
                continue
            runs.setdefault(subject, []).append(path)
    return {s: sorted(v) for s, v in sorted(runs.items())}


def audit_formats(runs: dict[str, list[Path]]) -> dict[str, int]:
    """Count files by ``format_kind`` across all runs."""
    counts = {"cifti": 0, "volumetric": 0, "other": 0}
    for paths in runs.values():
        for p in paths:
            counts[format_kind(p)] += 1
    return counts
