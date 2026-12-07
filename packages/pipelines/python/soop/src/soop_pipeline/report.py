"""Result figures for the CV benchmarks, written as PNGs.

Four plots per run: predicted-vs-actual for each regressor, a confusion
matrix per classifier, feature relevance for the exported (CV-winning)
models, and the outcome/label distributions.
"""

from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.metrics import confusion_matrix

from . import model


def _importance(payload: dict) -> np.ndarray:
    """Feature importances (RF) or mean |coef| (linear) of the exported model."""
    est = payload["model"]
    if hasattr(est, "named_steps"):
        est = list(est.named_steps.values())[-1]
    if hasattr(est, "feature_importances_"):
        return np.asarray(est.feature_importances_)
    coef = np.asarray(est.coef_)
    return np.abs(coef).mean(axis=0) if coef.ndim > 1 else np.abs(coef)


def _save(fig: plt.Figure, path: Path) -> Path:
    fig.tight_layout()
    fig.savefig(path, dpi=130)
    plt.close(fig)
    return path


def write_report(
    df: pd.DataFrame,
    result: dict,
    out_dir: str | Path,
    covariates: list[str] | None = model.COVARIATE_COLUMNS,
    exclude: list[str] | None = None,
) -> list[Path]:
    """Write the four report figures into ``out_dir``; returns the paths."""
    covs = model._present_covariates(df, covariates)
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    written = []

    _, y_reg = model.regression_frame(df, covariates=covs)
    y_reg = np.asarray(y_reg, dtype=float)
    reg_cv = result["regression_cv"]
    reg_target = result["regressor"]["target"]

    fig, axes = plt.subplots(
        1, len(reg_cv), figsize=(5 * len(reg_cv), 4), squeeze=False
    )
    for ax, (name, res) in zip(axes[0], reg_cv.items()):
        pred = np.asarray(res["predictions"], dtype=float)
        lo = min(y_reg.min(), pred.min())
        hi = max(y_reg.max(), pred.max())
        ax.scatter(y_reg, pred, s=12, alpha=0.5)
        ax.plot([lo, hi], [lo, hi], "k--", lw=1)
        ax.set_title(f"{name}\nMAE={res['mae']:.2f} R²={res['r2']:.3f}")
        ax.set_xlabel(reg_target)
        ax.set_ylabel("predicted")
    written.append(_save(fig, out / "pred_vs_actual.png"))

    _, y_clf, classes = model.classification_frame(
        df, covariates=covs, exclude=exclude
    )
    y_clf = np.asarray(y_clf)
    clf_cv = result["classification_cv"]

    fig, axes = plt.subplots(
        1, len(clf_cv), figsize=(5 * len(clf_cv), 4.5), squeeze=False
    )
    for ax, (name, res) in zip(axes[0], clf_cv.items()):
        pred = np.asarray(res["predictions"])
        cm = confusion_matrix(y_clf, pred, labels=list(range(len(classes))))
        ax.imshow(cm, cmap="Blues")
        ax.set_xticks(range(len(classes)), classes, rotation=45, ha="right", fontsize=7)
        ax.set_yticks(range(len(classes)), classes, fontsize=7)
        ax.set_xlabel("predicted")
        ax.set_ylabel("actual")
        ax.set_title(
            f"{name}\nbal_acc={res['balanced_accuracy']:.3f} "
            f"f1={res['f1_macro']:.3f}"
        )
        for i in range(len(classes)):
            for j in range(len(classes)):
                if cm[i, j]:
                    ax.text(j, i, cm[i, j], ha="center", va="center", fontsize=7)
    written.append(_save(fig, out / "confusion_matrix.png"))

    fig, axes = plt.subplots(1, 2, figsize=(11, 4))
    for ax, key in zip(axes, ("regressor", "classifier")):
        payload = result[key]
        imp = _importance(payload)
        order = np.argsort(imp)[-25:]  # top-25 keeps aal_* features readable
        ax.barh(
            [payload["features"][i] for i in order],
            imp[order],
            color="#4c72b0",
        )
        ax.tick_params(axis="y", labelsize=7)
        ax.set_title(f"{payload['name']} ({payload['target']})")
    written.append(_save(fig, out / "feature_importance.png"))

    fig, axes = plt.subplots(1, 2, figsize=(10, 4))
    axes[0].hist(y_reg, bins=30, color="#4c72b0")
    axes[0].set_title(reg_target)
    axes[0].set_xlabel(reg_target)
    decoded = pd.Series(y_clf).map(dict(enumerate(classes)))
    counts = decoded.value_counts().sort_index()
    axes[1].bar(counts.index.astype(str), counts.values, color="#dd8452")
    axes[1].set_title(result["classifier"]["target"])
    axes[1].set_xlabel("class")
    written.append(_save(fig, out / "target_distribution.png"))

    return written
