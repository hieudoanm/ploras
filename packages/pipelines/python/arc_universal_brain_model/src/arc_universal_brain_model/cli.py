"""``arc-ub`` CLI — scan / check / embed / train."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import pandas as pd
from arc_pipeline import features as arc_features
from arc_pipeline import model as arc_model

from . import bold, cifti, embed, model
from .ubx import UbxWorker


def _fmt_table(rows: list[list[str]]) -> str:
    widths = [max(len(r[i]) for r in rows) for i in range(len(rows[0]))]
    return "\n".join(
        "  ".join(cell.ljust(w) for cell, w in zip(row, widths)) for row in rows
    )


def cmd_scan(args: argparse.Namespace) -> None:
    runs = bold.find_bold_runs(args.dataset, task=args.task)
    counts = bold.audit_formats(runs)
    rows = [
        ["task", args.task],
        ["subjects_with_runs", str(len(runs))],
        ["total_runs", str(sum(len(v) for v in runs.values()))],
    ]
    rows += [[f"format_{k}", str(v)] for k, v in counts.items()]
    print(_fmt_table(rows))
    if args.json:
        import json

        print(json.dumps({s: [str(p) for p in v] for s, v in runs.items()}, indent=2))


def cmd_check(args: argparse.Namespace) -> None:
    """Per-file UB-compatibility audit — the CIFTI gate, made visible."""
    runs = bold.find_bold_runs(args.dataset, task=args.task)
    ready, skipped = embed.compatible_runs(runs)
    n_ready = sum(len(v) for v in ready.values())
    n_skip = sum(len(v) for v in skipped.values())
    print(
        f"task={args.task}: {n_ready} CIFTI-ready run(s) across "
        f"{len(ready)} subject(s); {n_skip} skipped (volumetric/other) "
        f"across {len(skipped)} subject(s)"
    )
    if args.verbose:
        for subject, paths in sorted(skipped.items()):
            for p in paths:
                print(f"  skip {subject}: {p.name} ({bold.format_kind(p)})")
    if n_skip and not n_ready:
        print(
            "\nVolumetric BOLD needs conversion first: "
            "`arc-ub cifti` writes CIFTI dtseries, then "
            "`arc-ub embed --dataset <out-dir>` (see README).",
            file=sys.stderr,
        )


def cmd_embed(args: argparse.Namespace) -> None:
    runs = bold.find_bold_runs(args.dataset, task=args.task)
    wanted = args.subjects.split(",") if args.subjects else None
    with UbxWorker(args.engine_project) as worker:
        embeddings, report = embed.embed_subjects(
            runs,
            worker,
            size=args.size,
            device=args.device,
            max_windows=args.max_windows,
            max_runs_per_subject=args.max_runs,
            subjects=wanted,
            on_progress=lambda e: print(
                f"  {'ok ' if e.get('ok') else 'ERR'} {e['subject']} "
                f"{Path(e['path']).name}"
                + (f" — {e.get('error')}" if e.get("error") else ""),
                flush=True,
            ),
        )
    out = Path(args.out)
    embed.save_embeddings(out, embeddings, report)
    n_err = sum(len(v) for v in report["errors"].values())
    print(
        f"{report['n_subjects']} subject embedding(s), "
        f"dim={report['token_dim']} -> {out} "
        f"({len(report['runs'])} runs attempted, {n_err} failed, "
        f"{len(report['skipped'])} subjects with only incompatible files)"
    )


def cmd_cifti(args: argparse.Namespace) -> None:
    """Convert volumetric BOLD runs to CIFTI dtseries under ``--out-dir``.

    Output mirrors the BIDS ``sub-*/ses-*/func/`` layout, so the result can
    be fed straight back in: ``arc-ub embed --dataset <out-dir>``.
    """
    root = bold.dataset_dir(args.dataset)
    runs = bold.find_bold_runs(args.dataset, task=args.task)
    wanted = set(args.subjects.split(",")) if args.subjects else None
    out_root = Path(args.out_dir) if args.out_dir else root / "derivatives" / "ub_cifti"
    n_done = n_skip = n_fail = 0
    for subject, paths in runs.items():
        if wanted and subject not in wanted:
            continue
        for src in paths:
            if bold.format_kind(src) != "volumetric":
                continue
            rel = src.relative_to(root)
            stem = src.name.split(".nii")[0]
            out_path = out_root / rel.parent / f"{stem}.dtseries.nii"
            if out_path.exists() and not args.force:
                n_skip += 1
                continue
            try:
                meta = cifti.bold_to_cifti(src, out_path, work_dir=out_root / "_work")
            except Exception as exc:  # noqa: BLE001 — one bad run must not kill the batch
                n_fail += 1
                print(f"  ERR {subject} {src.name}: {exc}", file=sys.stderr)
                continue
            n_done += 1
            print(
                f"  ok  {subject} {src.name} -> {out_path.name} "
                f"(T={meta['shape'][0]}, TR={meta['tr_s']}s)",
                flush=True,
            )
    print(
        f"cifti: {n_done} converted, {n_skip} already present, "
        f"{n_fail} failed -> {out_root}"
    )
    if n_done:
        print(f"next: arc-ub embed --dataset {out_root} --task {args.task}")


def _load_table(args: argparse.Namespace) -> pd.DataFrame:
    if args.features:
        return pd.read_csv(args.features, index_col=0)
    atlas = not args.no_atlas
    return arc_features.build_feature_table(args.dataset, atlas=atlas)


def cmd_train(args: argparse.Namespace) -> None:
    table = _load_table(args)
    subjects, X = embed.load_embeddings(args.embeddings)
    covariates = None if args.lesion_only else arc_model.COVARIATE_COLUMNS
    results = model.compare(
        table,
        subjects,
        X,
        modes=tuple(args.modes.split(",")),
        n_components=args.n_components,
        n_splits=args.n_splits,
        covariates=covariates,
        exclude=args.exclude_class or None,
    )
    print(
        f"matched subjects: {results['n_subjects']}  embedding dim: {results['token_dim']}"
    )
    for kind in ("regression", "classification"):
        res = results[kind]
        print(f"\n{kind} (n={next(iter(res.values()))['n']})")
        models = list(next(iter(res.values()))["models"])
        table_rows = [["model"] + list(res.keys())]
        for mname in models:
            line = [mname]
            for mode_name in res:
                mt = results[kind][mode_name]["models"][mname]
                if kind == "regression":
                    line.append(f"MAE {mt['mae']:.2f} / R² {mt['r2']:.3f}")
                else:
                    line.append(
                        f"bal-acc {mt['balanced_accuracy']:.3f} / f1 {mt['f1_macro']:.3f}"
                    )
            table_rows.append(line)
        print(_fmt_table(table_rows))


def main() -> None:
    parser = argparse.ArgumentParser(prog="arc-ub", description=__doc__)
    parser.add_argument(
        "--dataset",
        default=None,
        help="ARC dataset root (default: $PLORAS_DATASET or ../data/dataset/arc)",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_scan = sub.add_parser("scan", help="count BOLD runs per subject/task")
    p_scan.add_argument("--task", default="naming40")
    p_scan.add_argument("--json", action="store_true")
    p_scan.set_defaults(func=cmd_scan)

    p_check = sub.add_parser("check", help="audit BOLD files for UB compatibility")
    p_check.add_argument("--task", default="naming40")
    p_check.add_argument("--verbose", action="store_true")
    p_check.set_defaults(func=cmd_check)

    p_cifti = sub.add_parser(
        "cifti", help="convert volumetric BOLD runs to CIFTI dtseries"
    )
    p_cifti.add_argument("--task", default="naming40")
    p_cifti.add_argument("--subjects", default=None, help="comma-separated sub-IDs")
    p_cifti.add_argument(
        "--out-dir",
        default=None,
        help="output root mirroring sub-*/ses-*/func/ "
        "(default: <dataset>/derivatives/ub_cifti)",
    )
    p_cifti.add_argument(
        "--force", action="store_true", help="reconvert existing outputs"
    )
    p_cifti.set_defaults(func=cmd_cifti)

    p_embed = sub.add_parser("embed", help="run UB inference → subject embeddings")
    p_embed.add_argument(
        "--dataset",
        default=argparse.SUPPRESS,
        help="ARC dataset root (also accepted before the subcommand)",
    )
    p_embed.add_argument("--task", default="naming40")
    p_embed.add_argument(
        "--size", default="xtiny", choices=["xtiny", "tiny", "small", "base"]
    )
    p_embed.add_argument("--device", default="fmri")
    p_embed.add_argument("--max-windows", type=int, default=8)
    p_embed.add_argument("--max-runs", type=int, default=None)
    p_embed.add_argument("--subjects", default=None, help="comma-separated sub-IDs")
    p_embed.add_argument("--engine-project", default=None)
    p_embed.add_argument("--out", default="ub_embeddings.npz")
    p_embed.set_defaults(func=cmd_embed)

    p_train = sub.add_parser("train", help="CV-compare lesion vs UB vs both")
    p_train.add_argument("--features", default=None, help="features.csv (index_col=0)")
    p_train.add_argument("--no-atlas", action="store_true")
    p_train.add_argument("--embeddings", required=True)
    p_train.add_argument("--n-components", type=int, default=10)
    p_train.add_argument("--n-splits", type=int, default=5)
    p_train.add_argument("--modes", default="lesion,ub,lesion+ub")
    p_train.add_argument("--lesion-only", action="store_true")
    p_train.add_argument("--exclude-class", default=None)
    p_train.set_defaults(func=cmd_train)

    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
