"""CV comparison smoke test on a synthetic feature table + embeddings."""

import numpy as np
import pandas as pd
import pytest

from arc_universal_brain_model import model


def _table(n: int = 40, seed: int = 0) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    idx = [f"sub-{i:04d}" for i in range(n)]
    df = pd.DataFrame(index=pd.Index(idx, name="participant_id"))
    for col in model.arc_model.FEATURE_COLUMNS:
        df[col] = rng.normal(size=n)
    df["age_at_stroke"] = rng.integers(20, 80, size=n).astype(float)
    df["wab_aq"] = rng.uniform(20, 100, size=n)
    df["wab_type"] = rng.choice(["Broca", "Anomic", "Conduction", "Wernicke"], size=n)
    return df


def test_attach_embeddings_inner_join():
    table = _table(10)
    subjects = ["sub-0000", "sub-0002", "sub-0005"]
    X = np.ones((3, 6), dtype=np.float32)
    df = model.attach_embeddings(table, subjects, X)
    assert list(df.index) == subjects
    assert "ub_0" in df.columns and "ub_5" in df.columns


def test_compare_runs_all_modes():
    table = _table(40)
    subjects = list(table.index)
    rng = np.random.default_rng(1)
    X = rng.normal(size=(len(subjects), 12)).astype(np.float32)

    results = model.compare(
        table,
        subjects,
        X,
        modes=("lesion", "ub", "lesion+ub"),
        n_components=4,
        n_splits=3,
    )
    assert results["n_subjects"] == 40
    assert results["token_dim"] == 12
    for kind in ("regression", "classification"):
        assert set(results[kind]) == {"lesion", "ub", "lesion+ub"}
        for mode_res in results[kind].values():
            assert set(mode_res["models"]) == {"ridge", "random_forest"} or set(
                mode_res["models"]
            ) == {"logistic", "random_forest"}
            for metrics in mode_res["models"].values():
                assert "predictions" in metrics


def test_ub_mode_requires_embeddings():
    table = _table(10)
    with pytest.raises(ValueError, match=r"ub_\*"):
        model.run_config(table, "ub", "regression")
