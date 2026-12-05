"""Cross-validated outcome models: NIHSS regression + mRS classification."""

from __future__ import annotations

import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor
from sklearn.linear_model import LogisticRegression, Ridge
from sklearn.metrics import (
    accuracy_score,
    balanced_accuracy_score,
    f1_score,
    mean_absolute_error,
    r2_score,
)
from sklearn.model_selection import KFold, cross_val_predict
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

FEATURE_COLUMNS = [
    "volume_mm3",
    "laterality",
    "centroid_x",
    "centroid_y",
    "centroid_z",
    "bbox_x_mm",
    "bbox_y_mm",
    "bbox_z_mm",
    "n_masks",
    "volume_acute_mm3",
    "volume_chronic_mm3",
    "frac_acute",
    "frac_chronic",
    "laterality_acute",
    "laterality_chronic",
]
COVARIATE_COLUMNS = ["age", "bmi", "acuteischaemicstroke", "priorstroke"]
MIN_CLASS_COUNT = 5


def design_matrix(df: pd.DataFrame, extra: list[str] | None = None) -> pd.DataFrame:
    """Numeric feature matrix; drops rows with missing values."""
    cols = FEATURE_COLUMNS + (extra or [])
    X = df[cols].apply(pd.to_numeric, errors="coerce")
    return X.dropna()


def regression_cv(df: pd.DataFrame, target: str = "nihss", n_splits: int = 5):
    """Ridge + RandomForest CV predictions for ``target`` (default NIHSS)."""
    data = (
        design_matrix(df)
        .join(df[target].astype(float))
        .dropna(subset=[target])
    )
    X, y = data[FEATURE_COLUMNS], data[target]
    kf = KFold(n_splits=n_splits, shuffle=True, random_state=0)

    results = {}
    for name, model in {
        "ridge": make_pipeline(StandardScaler(), Ridge(alpha=1.0)),
        "random_forest": RandomForestRegressor(n_estimators=300, random_state=0, n_jobs=-1),
    }.items():
        pred = cross_val_predict(model, X, y, cv=kf)
        results[name] = {
            "mae": float(mean_absolute_error(y, pred)),
            "r2": float(r2_score(y, pred)),
            "predictions": pred,
        }
    return results


def classification_cv(df: pd.DataFrame, target: str = "gs_rankin_6isdeath", n_splits: int = 5):
    """LogisticRegression + RandomForest CV on mRS grades 0–6."""
    data = (
        design_matrix(df)
        .join(df[target])
        .dropna(subset=[target])
    )
    data[target] = data[target].astype(int).astype(str)
    counts = data[target].value_counts()
    keep = counts[counts >= MIN_CLASS_COUNT].index
    data = data[data[target].isin(keep)]

    X, y = data[FEATURE_COLUMNS], data[target]
    kf = KFold(n_splits=n_splits, shuffle=True, random_state=0)

    results = {}
    for name, model in {
        "logistic": make_pipeline(StandardScaler(), LogisticRegression(max_iter=2000)),
        "random_forest": RandomForestClassifier(n_estimators=300, random_state=0, n_jobs=-1),
    }.items():
        pred = cross_val_predict(model, X, y, cv=kf)
        results[name] = {
            "accuracy": float(accuracy_score(y, pred)),
            "balanced_accuracy": float(balanced_accuracy_score(y, pred)),
            "f1_macro": float(f1_score(y, pred, average="macro")),
            "classes": sorted(keep.tolist()),
            "predictions": pred,
        }
    return results


def dummy_baselines(df: pd.DataFrame) -> dict[str, float]:
    """Reference scores predicting the training mean / majority class."""
    y = df["nihss"].astype(float).dropna()
    kf = KFold(n_splits=5, shuffle=True, random_state=0)
    mae, r2s = [], []
    for tr, te in kf.split(y):
        pred = np.full(len(te), y.iloc[tr].mean())
        mae.append(mean_absolute_error(y.iloc[te], pred))
        r2s.append(r2_score(y.iloc[te], pred))
    types = df["gs_rankin_6isdeath"].dropna()
    majority = types.mode().iloc[0]
    return {
        "nihss_mae": float(np.mean(mae)),
        "nihss_r2": float(np.mean(r2s)),
        "mrs_majority_accuracy": float((types == majority).mean()),
        "n_usable": int(len(df)),
    }
