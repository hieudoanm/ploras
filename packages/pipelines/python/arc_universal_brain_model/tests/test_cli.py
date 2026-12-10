"""CLI argument wiring — ``--dataset`` is accepted both globally and after
``embed`` (the form the docs, hints and CI workflow all use)."""

from __future__ import annotations

import pytest

from arc_universal_brain_model import cli


@pytest.fixture
def captured(monkeypatch):
    box = {}

    def fake(args):
        box["args"] = args

    monkeypatch.setattr(cli, "cmd_embed", fake)
    return box


def _run(argv, monkeypatch):
    monkeypatch.setattr("sys.argv", ["arc-ub", *argv])
    cli.main()


def test_embed_dataset_after_subcommand(captured, monkeypatch):
    _run(["embed", "--dataset", "/tmp/ub_cifti", "--task", "naming40"], monkeypatch)
    assert captured["args"].dataset == "/tmp/ub_cifti"
    assert captured["args"].task == "naming40"


def test_embed_dataset_before_subcommand(captured, monkeypatch):
    _run(["--dataset", "/tmp/global", "embed"], monkeypatch)
    assert captured["args"].dataset == "/tmp/global"


def test_embed_dataset_subcommand_overrides_global(captured, monkeypatch):
    _run(
        ["--dataset", "/tmp/global", "embed", "--dataset", "/tmp/local"],
        monkeypatch,
    )
    assert captured["args"].dataset == "/tmp/local"


def test_embed_dataset_defaults_to_none(captured, monkeypatch):
    _run(["embed"], monkeypatch)
    assert captured["args"].dataset is None
