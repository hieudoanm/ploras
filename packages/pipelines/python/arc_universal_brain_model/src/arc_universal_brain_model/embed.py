"""Per-subject Universal Brain embedding extraction.

For each subject's compatible BOLD runs, calls ``models.inference`` through
the UBX engine worker, mean-pools the returned token embeddings per run, then
averages run vectors into one subject embedding. Incompatible formats
(volumetric NIfTI — UB's fMRI path accepts CIFTI dtseries only) are skipped
and reported, never silently fed to the engine.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

import numpy as np

from . import bold
from .ubx import UbxWorker


def compatible_runs(
    runs: dict[str, list[Path]],
) -> tuple[dict[str, list[Path]], dict[str, list[Path]]]:
    """Split ``{subject: [paths]}`` into (cifti-ready, skipped)."""
    ready: dict[str, list[Path]] = {}
    skipped: dict[str, list[Path]] = {}
    for subject, paths in runs.items():
        for p in paths:
            if bold.format_kind(p) == "cifti":
                ready.setdefault(subject, []).append(p)
            else:
                skipped.setdefault(subject, []).append(p)
    return ready, skipped


def _run_vector(result: dict[str, Any]) -> np.ndarray:
    """Mean-pool one inference result's token embeddings → (token_dim,)."""
    pooled_path = result.get("pooled_path")
    if not pooled_path:
        raise RuntimeError("models.inference returned no pooled_path")
    pooled = np.load(pooled_path)  # (windows, token_dim) float32
    return pooled.mean(axis=0).astype(np.float32)


def embed_subjects(
    runs: dict[str, list[Path]],
    worker: UbxWorker,
    size: str = "xtiny",
    device: str = "fmri",
    max_windows: int = 8,
    max_runs_per_subject: int | None = None,
    subjects: list[str] | None = None,
    on_progress: Any = None,
) -> tuple[dict[str, np.ndarray], dict[str, Any]]:
    """Extract one embedding vector per subject with ≥1 compatible run.

    Returns ``(embeddings, report)`` where ``embeddings`` maps
    ``subject_id → (token_dim,) float32`` and ``report`` carries per-run
    metadata plus skip reasons for the CLI/notebook to display.
    """
    ready, skipped = compatible_runs(runs)
    wanted = set(subjects) if subjects else None
    embeddings: dict[str, np.ndarray] = {}
    report: dict[str, Any] = {
        "size": size,
        "device": device,
        "max_windows": max_windows,
        "runs": [],
        "skipped": {s: [str(p) for p in paths] for s, paths in skipped.items()},
        "errors": {},
    }

    for subject in sorted(ready):
        if wanted is not None and subject not in wanted:
            continue
        paths = ready[subject]
        if max_runs_per_subject is not None:
            paths = paths[:max_runs_per_subject]
        vectors = []
        for path in paths:
            entry = {"subject": subject, "path": str(path)}
            try:
                result = worker.infer(
                    path,
                    size=size,
                    device=device,
                    max_windows=max_windows,
                )
                vec = _run_vector(result)
                vectors.append(vec)
                entry.update(
                    ok=True,
                    windows=result.get("windows"),
                    token_dim=result.get("token_dim"),
                    pooled_path=result.get("pooled_path"),
                    modality_hint=result.get("modality_hint"),
                    modality_mismatch=result.get("modality_mismatch"),
                )
            except Exception as exc:  # noqa: BLE001 — report per-run, keep going
                entry.update(ok=False, error=f"{type(exc).__name__}: {exc}")
                report["errors"].setdefault(subject, []).append(str(exc))
            report["runs"].append(entry)
            if on_progress:
                on_progress(entry)
        if vectors:
            embeddings[subject] = np.mean(vectors, axis=0).astype(np.float32)

    dims = {v.shape[0] for v in embeddings.values()}
    if len(dims) > 1:
        raise RuntimeError(f"inconsistent embedding dims across subjects: {dims}")
    report["n_subjects"] = len(embeddings)
    report["token_dim"] = dims.pop() if dims else 0
    return embeddings, report


def save_embeddings(
    path: str | Path,
    embeddings: dict[str, np.ndarray],
    report: dict[str, Any] | None = None,
) -> Path:
    """Write ``{subjects, X, meta_json}`` npz; returns the path."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    subjects = sorted(embeddings)
    X = np.stack([embeddings[s] for s in subjects]) if subjects else np.zeros((0, 0))
    meta = json_dumps(report or {})
    np.savez_compressed(
        path,
        subjects=np.array(subjects),
        X=X.astype(np.float32),
        meta_json=np.array(meta),
    )
    return path


def load_embeddings(path: str | Path) -> tuple[list[str], np.ndarray]:
    """Read an embeddings npz → ``(subject_ids, X)``."""
    data = np.load(path, allow_pickle=False)
    subjects = [str(s) for s in data["subjects"]]
    return subjects, data["X"].astype(np.float32)


def json_dumps(obj: Any) -> str:
    import json

    return json.dumps(obj, indent=2, default=str)
