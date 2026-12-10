"""Outcome models comparing lesion-geometry vs Universal Brain embeddings.

Three feature configurations are cross-validated on the *same* subjects
(inner join of lesion-feature table and embedding matrix):

- ``lesion``      — ARC geometry features only (arc_pipeline design matrix)
- ``ub``          — UB embedding PCA components only
- ``lesion+ub``   — lesion features + UB embedding PCA components

PCA lives inside the CV pipeline (``ColumnTransformer``/``Pipeline``), so
components are fit per fold — no leakage. Model factories and metrics reuse
``arc_pipeline.model`` so numbers are comparable with ``arc train``.
"""

from __future__ import annotations

import numpy as np
import pandas as pd
from arc_pipeline import model as arc_model
from sklearn.compose import ColumnTransformer
from sklearn.decomposition import PCA
from sklearn.metrics import (
    accuracy_score,
    balanced_accuracy_score,
    f1_score,
    mean_absolute_error,
    r2_score,
)
from sklearn.model_selection import KFold, cross_val_predict
from sklearn.pipeline import Pipeline, make_pipeline
from sklearn.preprocessing import StandardScaler

UB_PREFIX = "ub_"
MIN_CLASS_COUNT = arc_model.MIN_CLASS_COUNT


def attach_embeddings(
    table: pd.DataFrame,
    subjects: list[str],
    X: np.ndarray,
) -> pd.DataFrame:
    """Inner-join ``ub_0..ub_{d-1}`` columns onto the feature table."""
    emb = pd.DataFrame(
        X.astype(np.float32),
        index=pd.Index(subjects, name="participant_id"),
        columns=[f"{UB_PREFIX}{i}" for i in range(X.shape[1])],
    )
    return table.join(emb, how="inner")


def ub_columns(df: pd.DataFrame) -> list[str]:
    return [c for c in df.columns if c.startswith(UB_PREFIX)]


def lesion_columns(df: pd.DataFrame, covariates: list[str] | None) -> list[str]:
    """Same column selection as ``arc_pipeline.model._cols``."""
    atlas = sorted(c for c in df.columns if c.startswith("aal_"))
    covs = [c for c in (covariates or []) if c in df.columns]
    present = [c for c in arc_model.FEATURE_COLUMNS if c in df.columns]
    return present + atlas + covs


def _numeric(df: pd.DataFrame, cols: list[str]) -> pd.DataFrame:
    return df[cols].apply(pd.to_numeric, errors="coerce")


def _complete_mask(data: pd.DataFrame, cols: list[str]) -> pd.Series:
    return data[cols].notna().all(axis=1)


def regression_data(
    df: pd.DataFrame, covariates: list[str] | None = None
) -> tuple[pd.DataFrame, pd.Series]:
    """Lesion-feature matrix + ``wab_aq`` target, complete cases only."""
    cols = lesion_columns(df, covariates)
    data = _numeric(df, cols).join(df["wab_aq"].astype(float))
    data = data[_complete_mask(data, cols) & data["wab_aq"].notna()]
    return data[cols], data["wab_aq"]


def classification_data(
    df: pd.DataFrame,
    target: str = "wab_type",
    covariates: list[str] | None = None,
    exclude: list[str] | None = None,
) -> tuple[pd.DataFrame, pd.Series, list[str]]:
    """Lesion-feature matrix + integer-coded labels (classes ≥ MIN_CLASS_COUNT)."""
    cols = lesion_columns(df, covariates)
    data = _numeric(df, cols).join(df[target].astype(str))
    data = data[_complete_mask(data, cols)]
    if exclude:
        data = data[~data[target].isin(exclude)]
    counts = data[target].value_counts()
    keep = sorted(counts[counts >= MIN_CLASS_COUNT].index.tolist())
    data = data[data[target].isin(keep)]
    codes = {c: i for i, c in enumerate(keep)}
    return data[cols], data[target].map(codes), keep


def _preprocessor(
    mode: str,
    lesion_cols: list[str],
    n_components: int,
) -> Pipeline | ColumnTransformer | None:
    """Feature block for ``mode``; PCA is inside CV (per-fold fit)."""
    ub_cols = [c for c in lesion_cols if c.startswith(UB_PREFIX)]
    base_cols = [c for c in lesion_cols if not c.startswith(UB_PREFIX)]
    k = max(1, min(n_components, len(ub_cols)))
    ub_block = Pipeline(
        [("scale", StandardScaler()), ("pca", PCA(n_components=k, random_state=0))]
    )
    if mode == "lesion":
        return None
    if mode == "ub":
        return ub_block
    if mode == "lesion+ub":
        return ColumnTransformer(
            [
                ("lesion", "passthrough", base_cols),
                ("ub", ub_block, ub_cols),
            ]
        )
    raise ValueError(f"unknown mode '{mode}' (expected lesion|ub|lesion+ub)")


def run_config(
    df: pd.DataFrame,
    mode: str,
    kind: str,
    n_components: int = 10,
    n_splits: int = 5,
    covariates: list[str] | None = None,
    exclude: list[str] | None = None,
    target: str = "wab_type",
) -> dict:
    """CV metrics for one (mode, task) on df's complete cases.

    ``kind`` is ``"regression"`` (wab_aq) or ``"classification"`` (wab_type).
    Returns ``{"models": {name: metrics}, "n": int, "classes"?: list}``.
    """
    if kind == "regression":
        X_base, y = regression_data(df, covariates)
        factories = arc_model.regression_models()
        classes = None
    else:
        X_base, y, classes = classification_data(df, target, covariates, exclude)
        factories = arc_model.classification_models()

    ub_cols = ub_columns(df)
    all_cols = list(X_base.columns) + ub_cols
    if mode in ("ub", "lesion+ub") and not ub_cols:
        raise ValueError(f"mode '{mode}' needs ub_* embedding columns in df")
    X = pd.concat([X_base, _numeric(df, ub_cols).reindex(X_base.index)], axis=1)[
        all_cols
    ].dropna()
    y = y.loc[X.index]
    if mode == "lesion":
        X = X[[c for c in X.columns if not c.startswith(UB_PREFIX)]]

    pre = _preprocessor(mode, all_cols, n_components)
    kf = KFold(n_splits=n_splits, shuffle=True, random_state=0)

    out: dict = {"n": len(X), "models": {}}
    if classes is not None:
        out["classes"] = classes
    for name, model in factories.items():
        est = make_pipeline(pre, model) if pre is not None else model
        pred = cross_val_predict(est, X, y, cv=kf)
        if kind == "regression":
            metrics = {
                "mae": float(mean_absolute_error(y, pred)),
                "r2": float(r2_score(y, pred)),
            }
        else:
            metrics = {
                "accuracy": float(accuracy_score(y, pred)),
                "balanced_accuracy": float(balanced_accuracy_score(y, pred)),
                "f1_macro": float(f1_score(y, pred, average="macro")),
            }
        metrics["predictions"] = pred
        out["models"][name] = metrics
    return out


def compare(
    table: pd.DataFrame,
    emb_subjects: list[str],
    emb_X: np.ndarray,
    modes: tuple[str, ...] = ("lesion", "ub", "lesion+ub"),
    n_components: int = 10,
    n_splits: int = 5,
    covariates: list[str] | None = None,
    exclude: list[str] | None = None,
) -> dict:
    """Run all modes × both tasks on the embedding-available subjects."""
    df = attach_embeddings(table, emb_subjects, emb_X)
    results: dict = {"n_subjects": len(df), "token_dim": int(emb_X.shape[1])}
    for kind in ("regression", "classification"):
        results[kind] = {
            mode: run_config(
                df, mode, kind, n_components, n_splits, covariates, exclude
            )
            for mode in modes
        }
    return results
