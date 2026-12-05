"""``arc`` CLI — feature extraction and outcome modelling."""

from __future__ import annotations

import argparse
from pathlib import Path

import pandas as pd

from . import features, model


def cmd_features(args: argparse.Namespace) -> None:
    table = features.build_feature_table(args.dataset)
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    table.to_csv(out)
    print(f"{len(table)} subjects -> {out}")
    print(f"columns: {', '.join(table.columns)}")


def cmd_train(args: argparse.Namespace) -> None:
    table = features.build_feature_table(args.dataset)
    print(f"usable subjects: {len(table)}")
    print(model.dummy_baselines(table))

    reg = model.regression_cv(table)
    for name, res in reg.items():
        print(f"wab_aq ~ {name}: MAE={res['mae']:.2f} R2={res['r2']:.3f}")

    clf = model.classification_cv(table)
    for name, res in clf.items():
        print(
            f"wab_type ~ {name}: acc={res['accuracy']:.3f} "
            f"bal_acc={res['balanced_accuracy']:.3f} f1={res['f1_macro']:.3f} "
            f"classes={res['classes']}"
        )


def main() -> None:
    parser = argparse.ArgumentParser(prog="arc", description=__doc__)
    parser.add_argument(
        "--dataset",
        type=Path,
        default=None,
        help="dataset root (default: ../data/dataset/arc or $PLORAS_DATASET)",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_feat = sub.add_parser("features", help="build the subject feature table")
    p_feat.add_argument("--out", default="features.csv")
    p_feat.set_defaults(func=cmd_features)

    p_train = sub.add_parser("train", help="cross-validated outcome models")
    p_train.set_defaults(func=cmd_train)

    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
