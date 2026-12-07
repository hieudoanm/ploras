"""Unit tests for the modelling layer — synthetic frames, no dataset needed."""

from __future__ import annotations

import pandas as pd

from arc_pipeline import model


def _frame(n_per_class: int = 8) -> pd.DataFrame:
    """Synthetic feature table: 3 aphasia types plus a rare and n/a row."""
    rows = []
    types = ["Anomic", "Broca", "Wernicke"]
    for i in range(n_per_class * len(types)):
        rows.append(
            {
                **{c: float(i + 1) for c in model.FEATURE_COLUMNS},
                "age_at_stroke": 50.0 + i,
                "wab_aq": float(50 + i % 40),
                "wab_type": types[i % len(types)],
            }
        )
    rows.append({**rows[0], "wab_type": "Global"})
    rows.append({**rows[0], "wab_type": "n/a"})
    return pd.DataFrame(rows)


def test_regression_frame_includes_covariates():
    X, y = model.regression_frame(_frame())
    assert list(X.columns) == model.FEATURE_COLUMNS + model.COVARIATE_COLUMNS
    assert len(y) > 0


def test_regression_frame_lesion_only():
    X, _ = model.regression_frame(_frame(), covariates=None)
    assert list(X.columns) == model.FEATURE_COLUMNS


def test_classification_frame_exclude():
    _, _, keep = model.classification_frame(_frame(), exclude=["Global"])
    assert "Global" not in keep


def test_fit_final_models_payload():
    result = model.fit_final_models(_frame())
    for key in ("regressor", "classifier"):
        payload = result[key]
        assert payload["features"] == model.FEATURE_COLUMNS + model.COVARIATE_COLUMNS


def test_fit_final_models_n_splits():
    result = model.fit_final_models(_frame(), n_splits=3)
    assert "regressor" in result and "classifier" in result


def test_sweep_presets_resolve():
    from arc_pipeline import cli

    for name, cfg in cli.SWEEP_PRESETS:
        covariates, exclude, n_splits = cli._resolve_config(cfg)
        assert n_splits >= 2, name
        assert covariates is None or isinstance(covariates, list), name
        assert exclude is None or isinstance(exclude, list), name


def test_write_report(tmp_path):
    from arc_pipeline import report

    df = _frame()
    result = model.fit_final_models(df)
    written = report.write_report(df, result, tmp_path)
    assert sorted(p.name for p in written) == [
        "confusion_matrix.png",
        "feature_importance.png",
        "pred_vs_actual.png",
        "target_distribution.png",
    ]
    assert all(p.stat().st_size > 0 for p in written)


def test_design_matrix_includes_atlas_columns():
    df = _frame()
    df["aal_Insula_L"] = 0.1
    df["aal_Temporal_Sup_L"] = 0.2
    X = model.design_matrix(df, model.COVARIATE_COLUMNS)
    assert "aal_Insula_L" in X.columns and "aal_Temporal_Sup_L" in X.columns
    # atlas columns slot between lesion features and covariates
    assert list(X.columns) == (
        model.FEATURE_COLUMNS
        + ["aal_Insula_L", "aal_Temporal_Sup_L"]
        + model.COVARIATE_COLUMNS
    )
