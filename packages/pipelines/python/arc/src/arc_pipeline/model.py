"""Cross-validated outcome models: WAB-AQ regression + aphasia-type classification."""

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
    "total_volume_mm3",
]
COVARIATE_COLUMNS = ["age_at_stroke"]  # sex/race are categorical — encoded in notebook
MIN_CLASS_COUNT = 5


def design_matrix(df: pd.DataFrame, extra: list[str] | None = None) -> pd.DataFrame:
    """Numeric feature matrix; drops rows with missing values."""
    cols = FEATURE_COLUMNS + (extra or [])
    X = df[cols].apply(pd.to_numeric, errors="coerce")
    return X.dropna()


def regression_cv(df: pd.DataFrame, target: str = "wab_aq", n_splits: int = 5):
    """Ridge + RandomForest CV predictions for ``target`` (default WAB-AQ)."""
    data = design_matrix(df).join(df["wab_aq"].astype(float))
    X, y = data[FEATURE_COLUMNS], data["wab_aq"]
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


def classification_cv(df: pd.DataFrame, target: str = "wab_type", n_splits: int = 5):
    """LogisticRegression + RandomForest CV on aphasia subtypes."""
    data = design_matrix(df).join(df[target].astype(str))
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
    y = df["wab_aq"].astype(float)
    kf = KFold(n_splits=5, shuffle=True, random_state=0)
    mae, r2s = [], []
    for tr, te in kf.split(y):
        pred = np.full(len(te), y.iloc[tr].mean())
        mae.append(mean_absolute_error(y.iloc[te], pred))
        r2s.append(r2_score(y.iloc[te], pred))
    types = df["wab_type"].astype(str)
    counts = types.value_counts()
    keep = counts[counts >= MIN_CLASS_COUNT].index
    types = types[types.isin(keep)]
    majority = types.mode().iloc[0]
    return {
        "aq_mae": float(np.mean(mae)),
        "aq_r2": float(np.mean(r2s)),
        "type_majority_accuracy": float((types == majority).mean()),
        "n_usable": int(len(df)),
    }
