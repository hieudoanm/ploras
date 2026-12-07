"""``soop`` CLI — feature extraction and outcome modelling."""

from __future__ import annotations

import argparse
import json
import os
from pathlib import Path

from . import dataset, features, model

# Named sweep presets: covariates "default" = COVARIATE_COLUMNS, None =
# lesion features only, list = explicit subset; exclude = dropped classes.
SWEEP_PRESETS: list[tuple[str, dict]] = [
    ("default", {}),
    ("lesion-only", {"covariates": None}),
    ("no-death", {"exclude": ["6"]}),
    ("lesion-no-death", {"covariates": None, "exclude": ["6"]}),
]


def _load_table(args: argparse.Namespace):
    if getattr(args, "features", None):
        import pandas as pd

        return pd.read_csv(args.features, index_col=0)
    return features.build_feature_table(args.dataset, atlas=not args.no_atlas)


def cmd_features(args: argparse.Namespace) -> None:
    table = features.build_feature_table(args.dataset, atlas=not args.no_atlas)
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    table.to_csv(out)
    print(f"{len(table)} subjects -> {out}")
    print(f"columns: {', '.join(table.columns)}")


def cmd_train(args: argparse.Namespace) -> None:
    table = _load_table(args)
    print(f"usable subjects: {len(table)}")
    baselines = model.dummy_baselines(table)
    print(baselines)

    covariates = None if args.lesion_only else model.COVARIATE_COLUMNS
    exclude = args.exclude_class or None
    result = model.fit_final_models(
        table,
        covariates=covariates,
        exclude=exclude,
        n_splits=args.n_splits,
    )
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
        meta = _run_meta(args)
        meta["atlas_features"] = any(c.startswith("aal_") for c in table.columns)
        _save_models(result, args.save, args.onnx, baselines, meta)

    if args.report:
        from . import report

        for path in report.write_report(
            table, result, args.report, covariates=covariates, exclude=exclude
        ):
            print(f"wrote {path}")


def _resolve_config(cfg: dict):
    """Preset dict -> (covariates, exclude, n_splits) for fit_final_models."""
    return (
        cfg.get("covariates", model.COVARIATE_COLUMNS),
        cfg.get("exclude"),
        cfg.get("n_splits", 5),
    )


def cmd_sweep(args: argparse.Namespace) -> None:
    """Run every selected preset over one shared table and compare CV scores."""
    table = _load_table(args)
    print(f"usable subjects: {len(table)}")
    baselines = model.dummy_baselines(table)

    if args.configs:
        wanted = set(args.configs.split(","))
        unknown = wanted - {n for n, _ in SWEEP_PRESETS}
        if unknown:
            raise SystemExit(
                f"unknown configs: {sorted(unknown)} "
                f"(available: {', '.join(n for n, _ in SWEEP_PRESETS)})"
            )
        presets = [(n, c) for n, c in SWEEP_PRESETS if n in wanted]
    else:
        presets = SWEEP_PRESETS

    rows = []
    payloads = {}
    for name, cfg in presets:
        covariates, exclude, n_splits = _resolve_config(cfg)
        result = model.fit_final_models(
            table, covariates=covariates, exclude=exclude, n_splits=n_splits
        )
        meta = {
            "dataset": dataset.DEFAULT_DATASET.name,
            "dataset_version": dataset.dataset_version(),
            "git_sha": os.environ.get("GITHUB_SHA"),
            "config": name,
            "covariates": list(covariates) if covariates else [],
            "excluded_classes": exclude or [],
            "n_splits": n_splits,
            "atlas_features": any(c.startswith("aal_") for c in table.columns),
        }
        payload = _metrics_payload(result, baselines, meta)
        payloads[name] = payload

        reg = payload["regression"]
        clf = payload["classification"]
        rm = reg["models"][reg["selected"]]
        cm = clf["models"][clf["selected"]]
        rows.append(
            (
                name,
                reg["selected"],
                rm["mae"],
                rm["r2"],
                clf["selected"],
                cm["balanced_accuracy"],
                cm["f1_macro"],
                len(clf["classes"]),
            )
        )
        print(f"[{name}] done", flush=True)

    header = (
        f"{'config':<18} {'regressor':<14} {'MAE':>7} {'R2':>7} "
        f"{'classifier':<14} {'bal_acc':>8} {'f1':>7} {'k':>3}"
    )
    print(header)
    print("-" * len(header))
    for r in rows:
        print(
            f"{r[0]:<18} {r[1]:<14} {r[2]:>7.2f} {r[3]:>7.3f} "
            f"{r[4]:<14} {r[5]:>8.3f} {r[6]:>7.3f} {r[7]:>3}"
        )

    if args.json:
        out = Path(args.json)
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(
            json.dumps({"baselines": baselines, "configs": payloads}, indent=2)
            + "\n"
        )
        print(f"saved {out}")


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
    p_feat.add_argument(
        "--no-atlas",
        action="store_true",
        help="skip MNI/AAL region features (geometry features only)",
    )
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
        "--no-atlas",
        action="store_true",
        help="skip MNI/AAL region features when rebuilding the table",
    )
    p_train.add_argument(
        "--lesion-only",
        action="store_true",
        help="drop covariates (age/bmi/stroke history) from the design matrix",
    )
    p_train.add_argument(
        "--n-splits",
        type=int,
        default=5,
        help="CV folds (default: 5)",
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

    p_sweep = sub.add_parser(
        "sweep", help="run config presets over one table and compare CV scores"
    )
    p_sweep.add_argument(
        "--features",
        type=Path,
        default=None,
        metavar="CSV",
        help="reuse a features.csv instead of rebuilding the table",
    )
    p_sweep.add_argument(
        "--no-atlas",
        action="store_true",
        help="skip MNI/AAL region features when rebuilding the table",
    )
    p_sweep.add_argument(
        "--configs",
        default=None,
        metavar="NAMES",
        help="comma-separated preset names (default: all): "
        + ", ".join(n for n, _ in SWEEP_PRESETS),
    )
    p_sweep.add_argument(
        "--json",
        default=None,
        metavar="PATH",
        help="write full per-config metrics JSON to PATH",
    )
    p_sweep.set_defaults(func=cmd_sweep)

    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
