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


def regression_frame(df: pd.DataFrame, target: str = "nihss"):
    """Feature matrix + regression target, rows with missing values dropped."""
    data = design_matrix(df).join(df[target].astype(float)).dropna(subset=[target])
    return data[FEATURE_COLUMNS], data[target]


def regression_models() -> dict:
    return {
        "ridge": make_pipeline(StandardScaler(), Ridge(alpha=1.0)),
        "random_forest": RandomForestRegressor(
            n_estimators=300, random_state=0, n_jobs=-1
        ),
    }


def regression_cv(df: pd.DataFrame, target: str = "nihss", n_splits: int = 5):
    """Ridge + RandomForest CV predictions for ``target`` (default NIHSS)."""
    X, y = regression_frame(df, target)
    kf = KFold(n_splits=n_splits, shuffle=True, random_state=0)

    results = {}
    for name, model in regression_models().items():
        pred = cross_val_predict(model, X, y, cv=kf)
        results[name] = {
            "mae": float(mean_absolute_error(y, pred)),
            "r2": float(r2_score(y, pred)),
            "predictions": pred,
        }
    return results


def classification_frame(df: pd.DataFrame, target: str = "gs_rankin_6isdeath"):
    """Feature matrix + mRS grade labels restricted to classes with enough subjects."""
    data = design_matrix(df).join(df[target]).dropna(subset=[target])
    data[target] = data[target].astype(int).astype(str)
    counts = data[target].value_counts()
    keep = counts[counts >= MIN_CLASS_COUNT].index
    data = data[data[target].isin(keep)]
    return data[FEATURE_COLUMNS], data[target], sorted(keep.tolist())


def classification_models() -> dict:
    return {
        "logistic": make_pipeline(StandardScaler(), LogisticRegression(max_iter=2000)),
        "random_forest": RandomForestClassifier(
            n_estimators=300, random_state=0, n_jobs=-1
        ),
    }


def classification_cv(
    df: pd.DataFrame, target: str = "gs_rankin_6isdeath", n_splits: int = 5
):
    """LogisticRegression + RandomForest CV on mRS grades 0–6."""
    X, y, keep = classification_frame(df, target)
    kf = KFold(n_splits=n_splits, shuffle=True, random_state=0)

    results = {}
    for name, model in classification_models().items():
        pred = cross_val_predict(model, X, y, cv=kf)
        results[name] = {
            "accuracy": float(accuracy_score(y, pred)),
            "balanced_accuracy": float(balanced_accuracy_score(y, pred)),
            "f1_macro": float(f1_score(y, pred, average="macro")),
            "classes": keep,
            "predictions": pred,
        }
    return results


def fit_final_models(df: pd.DataFrame) -> dict:
    """Run the CV benchmarks, then refit the winners on all usable data.

    Returns the CV result dicts plus ``regressor``/``classifier`` payloads
    (``{"name", "model", "features", "target", "task", "classes"?}``) ready
    to persist. The classifier is fit on integer-encoded labels so the
    exported ONNX graph emits class indices; ``classes`` maps index → label.
    """
    reg_cv = regression_cv(df)
    clf_cv = classification_cv(df)

    Xr, yr = regression_frame(df)
    reg_name = max(reg_cv, key=lambda n: reg_cv[n]["r2"])
    regressor = regression_models()[reg_name].fit(Xr, yr)

    Xc, yc, classes = classification_frame(df)
    codes = {c: i for i, c in enumerate(classes)}
    clf_name = max(clf_cv, key=lambda n: clf_cv[n]["balanced_accuracy"])
    classifier = classification_models()[clf_name].fit(Xc, yc.map(codes))

    return {
        "regression_cv": reg_cv,
        "classification_cv": clf_cv,
        "regressor": {
            "name": reg_name,
            "model": regressor,
            "features": FEATURE_COLUMNS,
            "target": "nihss",
            "task": "regression",
        },
        "classifier": {
            "name": clf_name,
            "model": classifier,
            "features": FEATURE_COLUMNS,
            "target": "gs_rankin_6isdeath",
            "task": "classification",
            "classes": classes,
        },
    }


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
        "n_usable": len(df),
    }
