"""Embedding aggregation + npz roundtrip with a fake worker (no UBX needed)."""

import numpy as np

from arc_universal_brain_model import embed


class FakeWorker:
    """Duck-typed UbxWorker: returns pooled_path pointing at a temp npy."""

    def __init__(self, dim: int = 8, windows: int = 3):
        self.dim = dim
        self.windows = windows
        self.calls = []

    def infer(self, recording_path, size="xtiny", device="fmri", **kw):
        self.calls.append(str(recording_path))
        pooled = np.random.default_rng(0).normal(size=(self.windows, self.dim))
        path = recording_path.parent / "fake_pooled.npy"
        np.save(path, pooled.astype(np.float32))
        return {
            "pooled_path": str(path),
            "windows": self.windows,
            "token_dim": self.dim,
            "modality_hint": "fmri",
            "modality_mismatch": False,
        }


def _runs(tmp_path):
    cifti = tmp_path / "sub-01" / "ses-1" / "func"
    cifti.mkdir(parents=True)
    (cifti / "sub-01_task-t_run-1_bold.dtseries.nii").write_bytes(b"x")
    (cifti / "sub-01_task-t_run-2_bold.dtseries.nii").write_bytes(b"x")
    vol = tmp_path / "sub-02" / "ses-1" / "func"
    vol.mkdir(parents=True)
    (vol / "sub-02_task-t_run-1_bold.nii.gz").write_bytes(b"x")
    return {
        "sub-01": sorted(cifti.iterdir()),
        "sub-02": sorted(vol.iterdir()),
    }


def test_compatible_runs_splits_cifti_from_volumetric(tmp_path):
    ready, skipped = embed.compatible_runs(_runs(tmp_path))
    assert list(ready) == ["sub-01"] and len(ready["sub-01"]) == 2
    assert list(skipped) == ["sub-02"]


def test_embed_subjects_averages_runs(tmp_path):
    worker = FakeWorker(dim=8)
    embeddings, report = embed.embed_subjects(_runs(tmp_path), worker)

    assert list(embeddings) == ["sub-01"]
    assert embeddings["sub-01"].shape == (8,)
    assert embeddings["sub-01"].dtype == np.float32
    assert len(worker.calls) == 2  # both runs attempted
    assert report["n_subjects"] == 1
    assert report["token_dim"] == 8
    assert len(report["skipped"]) == 1  # sub-02 volumetric skipped


def test_embed_subjects_subject_filter(tmp_path):
    worker = FakeWorker(dim=8)
    embeddings, _ = embed.embed_subjects(_runs(tmp_path), worker, subjects=["sub-02"])
    assert embeddings == {}  # sub-02 has no compatible runs
    assert worker.calls == []


def test_save_load_embeddings_roundtrip(tmp_path):
    emb = {
        "sub-01": np.ones(4, dtype=np.float32),
        "sub-02": np.zeros(4, dtype=np.float32),
    }
    path = embed.save_embeddings(tmp_path / "e.npz", emb, {"n_subjects": 2})
    subjects, X = embed.load_embeddings(path)
    assert subjects == ["sub-01", "sub-02"]
    assert X.shape == (2, 4)
    np.testing.assert_allclose(X[0], 1.0)


def test_embed_subjects_per_run_error_isolated(tmp_path):
    class BadThenGood(FakeWorker):
        def infer(self, recording_path, **kw):
            if "run-1" in str(recording_path):
                raise RuntimeError("boom")
            return super().infer(recording_path, **kw)

    embeddings, report = embed.embed_subjects(_runs(tmp_path), BadThenGood(dim=8))
    # run-2 still succeeded → subject embedding exists despite run-1 failure
    assert "sub-01" in embeddings
    assert report["errors"]["sub-01"]
