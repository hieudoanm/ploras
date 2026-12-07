"""``soop`` CLI — feature extraction and outcome modelling."""

from __future__ import annotations

import argparse
import json
import os
from pathlib import Path

from . import dataset, features, model


def cmd_features(args: argparse.Namespace) -> None:
    table = features.build_feature_table(args.dataset)
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    table.to_csv(out)
    print(f"{len(table)} subjects -> {out}")
    print(f"columns: {', '.join(table.columns)}")


def cmd_train(args: argparse.Namespace) -> None:
    if args.features:
        import pandas as pd

        table = pd.read_csv(args.features, index_col=0)
    else:
        table = features.build_feature_table(args.dataset)
    print(f"usable subjects: {len(table)}")
    baselines = model.dummy_baselines(table)
    print(baselines)

    covariates = None if args.lesion_only else model.COVARIATE_COLUMNS
    exclude = args.exclude_class or None
    result = model.fit_final_models(table, covariates=covariates, exclude=exclude)
    reg = result["regression_cv"]
    clf = result["classification_cv"]
    for name, res in reg.items():
        print(f"nihss ~ {name}: MAE={res['mae']:.2f} R2={res['r2']:.3f}")

    for name, res in clf.items():
        print(
            f"gs_rankin ~ {name}: acc={res['accuracy']:.3f} "
            f"bal_acc={res['balanced_accuracy']:.3f} f1={res['f1_macro']:.3f} "
            f"classes={res['classes']}"
        )

    if args.save:
        _save_models(result, args.save, args.onnx, baselines, _run_meta(args))

    if args.report:
        from . import report

        for path in report.write_report(
            table, result, args.report, covariates=covariates, exclude=exclude
        ):
            print(f"wrote {path}")


def _run_meta(args: argparse.Namespace) -> dict:
    return {
        "dataset": dataset.DEFAULT_DATASET.name,
        "dataset_version": dataset.dataset_version(),
        "git_sha": os.environ.get("GITHUB_SHA"),
        "covariates": [] if args.lesion_only else model.COVARIATE_COLUMNS,
        "excluded_classes": args.exclude_class or [],
    }


def _export_onnx(payload: dict, out: Path) -> None:
    import numpy as np
    from skl2onnx import to_onnx

    X_sample = np.zeros((1, len(payload["features"])), dtype=np.float32)
    options = (
        {id(payload["model"]): {"zipmap": False}}
        if payload["task"] == "classification"
        else None
    )
    onnx_model = to_onnx(
        payload["model"],
        X_sample,
        target_opset=12,
        options=options,
    )
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_bytes(onnx_model.SerializeToString())
    print(f"saved {out}")


def _metrics_payload(result: dict, baselines: dict, meta: dict) -> dict:
    def clean(cv: dict) -> dict:
        return {
            name: {k: v for k, v in res.items() if k != "predictions"}
            for name, res in cv.items()
        }

    return {
        "meta": meta,
        "note": "model selection uses the same CV folds as reporting "
        "(winner's-curse bias possible)",
        "baselines": baselines,
        "regression": {
            "target": result["regressor"]["target"],
            "selected": result["regressor"]["name"],
            "models": clean(result["regression_cv"]),
        },
        "classification": {
            "target": result["classifier"]["target"],
            "classes": result["classifier"]["classes"],
            "selected": result["classifier"]["name"],
            "models": clean(result["classification_cv"]),
        },
    }


def _save_models(
    result: dict, prefix: str, export_onnx: bool, baselines: dict, meta: dict
) -> None:
    import joblib

    prefix = Path(prefix)
    prefix.parent.mkdir(parents=True, exist_ok=True)

    metrics_path = prefix.with_name(f"{prefix.name}_metrics.json")
    metrics_path.write_text(
        json.dumps(_metrics_payload(result, baselines, meta), indent=2) + "\n"
    )
    print(f"saved {metrics_path}")

    for key in ("regressor", "classifier"):
        payload = result[key]
        joblib_path = prefix.with_name(f"{prefix.name}_{key}.joblib")
        joblib.dump(payload, joblib_path)
        print(
            f"saved {joblib_path} ({key}={payload['name']}, target={payload['target']})"
        )
        if export_onnx:
            _export_onnx(payload, joblib_path.with_suffix(".onnx"))


def main() -> None:
    parser = argparse.ArgumentParser(prog="soop", description=__doc__)
    parser.add_argument(
        "--dataset",
        type=Path,
        default=None,
        help="dataset root (default: ../data/dataset/soop or $PLORAS_DATASET)",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_feat = sub.add_parser("features", help="build the subject feature table")
    p_feat.add_argument("--out", default="features.csv")
    p_feat.set_defaults(func=cmd_features)

    p_train = sub.add_parser("train", help="cross-validated outcome models")
    p_train.add_argument(
        "--save",
        default=None,
        metavar="PREFIX",
        help="persist CV-winning models as PREFIX_regressor/_classifier.joblib",
    )
    p_train.add_argument(
        "--onnx",
        action="store_true",
        help="also export ONNX graphs next to the .joblib files",
    )
    p_train.add_argument(
        "--features",
        type=Path,
        default=None,
        metavar="CSV",
        help="reuse a features.csv instead of rebuilding the table",
    )
    p_train.add_argument(
        "--report",
        type=Path,
        default=None,
        metavar="DIR",
        help="write result figures (PNG) into DIR",
    )
    p_train.add_argument(
        "--lesion-only",
        action="store_true",
        help="drop covariates (age/bmi/stroke history) from the design matrix",
    )
    p_train.add_argument(
        "--exclude-class",
        action="append",
        default=[],
        metavar="LABEL",
        help="drop a classification label before modelling (repeatable; "
        "e.g. --exclude-class 6 treats mRS death as missing)",
    )
    p_train.set_defaults(func=cmd_train)

    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
