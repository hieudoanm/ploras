"""Subprocess client for the UBX engine stdio JSONL worker.

Spawns ``uv run --project <engine> python -m universal_brain_engine.worker``
and speaks the documented protocol: requests ``{"id","method","params"}``,
responses ``{"id","result"|"error"}``, events ``{"event":{...}}`` interleaved
on stdout. One request is in flight at a time (the worker also serialises
per-request work internally, but our client stays sequential by design —
the encoder cache makes repeated ``models.inference`` calls cheap).

Engine project resolution order: explicit ``engine_project`` >
``$UBX_ENGINE_PROJECT`` > ``<repo>/../universal.brain.extensions/packages/engine``
(sibling checkout convention used across hieudoanm repos).
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import threading
from collections.abc import Callable
from pathlib import Path
from typing import Any, Self

EventCallback = Callable[[dict[str, Any]], None]


def default_engine_project() -> Path:
    """Sibling ``universal.brain.extensions`` checkout, if present."""
    # arc_universal_brain_model/ubx.py → src/arc_universal_brain_model → src →
    # arc_universal_brain_model → python → pipelines → packages → ploras →
    # hieudoanm/
    here = Path(__file__).resolve()
    sibling = here.parents[7] / "universal.brain.extensions" / "packages" / "engine"
    return sibling


def resolve_engine_project(engine_project: str | Path | None = None) -> Path:
    """Explicit arg > ``$UBX_ENGINE_PROJECT`` > sibling checkout."""
    raw = engine_project or os.environ.get("UBX_ENGINE_PROJECT")
    path = Path(raw).expanduser() if raw else default_engine_project()
    if not (path / "pyproject.toml").is_file():
        raise FileNotFoundError(
            f"UBX engine project not found at {path} — pass --engine-project "
            "or set UBX_ENGINE_PROJECT to a universal.brain.extensions "
            "packages/engine checkout"
        )
    return path


class UbxWorker:
    """One worker process; sequential request/response with event demux."""

    def __init__(self, engine_project: str | Path | None = None):
        project = resolve_engine_project(engine_project)
        uv = shutil.which("uv")
        if uv is None:
            raise RuntimeError("uv not on PATH — required to run the UBX engine")
        self.engine_project = project
        env = dict(os.environ)
        # Jupyter/notebook kernels export MPLBACKEND=module://matplotlib_inline…
        # which the engine venv cannot satisfy — force a headless backend.
        env["MPLBACKEND"] = "Agg"
        self._proc = subprocess.Popen(
            [
                uv,
                "run",
                "--project",
                str(project),
                "python",
                "-m",
                "universal_brain_engine.worker",
            ],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,
            text=True,
            bufsize=1,
            env=env,
        )
        self._next_id = 0
        self._lock = threading.Lock()
        self._on_event: EventCallback | None = None
        # Wait for the worker.ready event so early calls don't race startup.
        self._read_until(predicate=lambda obj: "event" in obj)

    # -- protocol ---------------------------------------------------------

    def _read_line(self) -> dict[str, Any]:
        assert self._proc.stdout is not None
        line = self._proc.stdout.readline()
        if not line:
            raise RuntimeError("UBX worker exited unexpectedly")
        return json.loads(line)

    def _read_until(
        self, predicate: Callable[[dict[str, Any]], bool]
    ) -> dict[str, Any]:
        while True:
            obj = self._read_line()
            if "event" in obj and self._on_event:
                self._on_event(obj["event"])
            if predicate(obj):
                return obj

    def set_event_callback(self, cb: EventCallback | None) -> None:
        self._on_event = cb

    def call(
        self,
        method: str,
        params: dict[str, Any] | None = None,
        on_event: EventCallback | None = None,
    ) -> Any:
        """Send one request and block until its response arrives."""
        with self._lock:
            req_id = self._next_id
            self._next_id += 1
            prev_cb = self._on_event
            if on_event is not None:
                self._on_event = on_event
            try:
                assert self._proc.stdin is not None
                self._proc.stdin.write(
                    json.dumps({"id": req_id, "method": method, "params": params or {}})
                    + "\n"
                )
                self._proc.stdin.flush()
                resp = self._read_until(lambda o: o.get("id") == req_id)
            finally:
                self._on_event = prev_cb
        if "error" in resp:
            raise RuntimeError(f"{method} failed: {resp['error']}")
        return resp.get("result")

    # -- typed helpers ----------------------------------------------------

    def infer(
        self,
        recording_path: str | Path,
        size: str = "xtiny",
        device: str = "fmri",
        starts: list[float] | None = None,
        duration: float | None = None,
        max_windows: int = 8,
        job_id: str | None = None,
        on_event: EventCallback | None = None,
    ) -> dict[str, Any]:
        """``models.inference`` — returns metadata incl. ``pooled_path``."""
        params: dict[str, Any] = {
            "recording_path": str(recording_path),
            "size": size,
            "device": device,
            "max_windows": max_windows,
        }
        if starts is not None:
            params["starts"] = starts
        if duration is not None:
            params["duration"] = duration
        if job_id is not None:
            params["job_id"] = job_id
        return self.call("models.inference", params, on_event=on_event)

    def status(self) -> Any:
        return self.call("models.status")

    def close(self) -> None:
        if self._proc.poll() is None:
            self._proc.stdin and self._proc.stdin.close()
            self._proc.terminate()
            try:
                self._proc.wait(timeout=10)
            except subprocess.TimeoutExpired:
                self._proc.kill()

    def __enter__(self) -> Self:
        return self

    def __exit__(self, *exc: object) -> None:
        self.close()
