"""Shared view cache and query parsers for `/api/view`, `/api/flow`, `/api/symbols` and `/api/app/*`.

The envelope without per-file symbols is built once per state of a run's data (`visual.inputs_stamp` plus verified
store sources), and up to `LEVELS` answers (views, flows, file symbols) are kept LRU under a single lock so concurrent
requests share one computation and never read stale data after a refresh.
"""
from __future__ import annotations

import json
import threading
from collections import OrderedDict
from pathlib import Path

from daodan.core import app_view

LEVELS = 64  # answers kept for one data state (open sets, flows, files' symbols), least recently asked dropped first


def listed(query: dict, name: str, why: str) -> list | None:
    """The JSON list of the query's `name`, None when absent; anything else is refused with `why`."""
    if query.get(name) is None:
        return None
    try:
        found = json.loads(query[name])
    except ValueError:
        raise ValueError(why) from None
    if not isinstance(found, list):
        raise ValueError(why)
    return found


def opened(query: dict) -> tuple[str, ...]:
    """The node ids of the query's `open` (a JSON list), sorted and once each."""
    groups = listed(query, "open", "open is a JSON list of node ids") or []
    if not all(isinstance(item, str) for item in groups):
        raise ValueError("open is a JSON list of node ids")
    return tuple(sorted(set(groups)))


def view_params(query: dict) -> tuple[tuple[str, ...] | None, tuple[str, ...], tuple[str, ...] | None, str, str | None]:
    """Parse and validate `levels`, `open`, `natures`, `mode` and `profile` for `app_view.view`."""
    raw_levels = listed(query, "levels", "levels is a JSON list of levels")
    shown = None if raw_levels is None else app_view.levels(raw_levels)
    groups = opened(query)
    natures = listed(query, "natures", "natures is a JSON list of natures")
    natures_key = None if natures is None else tuple(app_view.natures_asked(natures))
    mode = query.get("mode") or "highlight"
    if mode not in app_view.MODES:
        raise ValueError(f"mode is one of {', '.join(app_view.MODES)}")
    profile = app_view._check_profile(query.get("profile") or None)
    return shown, groups, natures_key, mode, profile


def _empty_symbols(_path: str) -> dict:
    return {"entities": [], "declarations": {}, "calls": [], "gaps": []}


class ViewCache:
    """Thread-safe cache for a single active run or `.daodan` file: envelope without symbols + up to `limit` answers."""

    def __init__(self, limit: int = LEVELS):
        self.limit = limit
        self._lock = threading.Lock()
        self._state: dict = {}

    def clear(self) -> None:
        with self._lock:
            self._state = {}

    def _built_locked(self, run_dir: Path) -> dict:
        from daodan.core import store_graph, visual
        stamp = (run_dir, visual.inputs_stamp(run_dir))
        if self._state.get("stamp") != stamp or not store_graph.sources_unchanged(self._state["sources"]):
            visual.settle(run_dir)  # the build writes what it derives: the stamp is of what it leaves
            stamp = (run_dir, visual.inputs_stamp(run_dir))
            with store_graph.capture_verified_sources() as sources:
                envelope = visual.build_envelope(run_dir, symbols=False)
            self._state = {"stamp": stamp, "envelope": envelope, "sources": sources, "answers": OrderedDict()}
        return self._state["envelope"]

    def _file_symbols_locked(self, run_dir: Path | None):
        if run_dir is None:
            return _empty_symbols
        from daodan.core import visual
        answers = self._state["answers"]

        def read(path: str) -> dict:
            if ("file", path) not in answers:
                answers[("file", path)] = visual.file_symbols(run_dir, path)
            return answers[("file", path)]
        return read

    def envelope(self, run_dir: Path) -> dict:
        """Build or return the symbol-less envelope of `run_dir` under the cache lock."""
        with self._lock:
            return self._built_locked(run_dir)

    def for_run(self, run_dir: Path, key: tuple, compute, *, overlay=None):
        """Compute and cache `compute(envelope, symbols_of)` for `run_dir` under `key`.

        `overlay`, when given, receives `(envelope, state)` under the lock and returns `(mark, applied_envelope)` so a
        `.daodan` project file's manual edits invalidate cached views when its head moves.
        """
        with self._lock:
            envelope = self._built_locked(run_dir)
            mark, effective = overlay(envelope, self._state) if overlay is not None else (None, envelope)
            answers = self._state["answers"]
            cache_key = (mark, *key)
            if cache_key not in answers:
                answers[cache_key] = compute(effective, self._file_symbols_locked(run_dir))
                while len(answers) > self.limit:
                    answers.popitem(last=False)
            answers.move_to_end(cache_key)
            return answers[cache_key]

    def for_project_file(self, path: Path, opened_db, key: tuple, compute):
        """Compute and cache `compute(envelope, symbols_of)` for an opened `.daodan` file with no live run."""
        from daodan.core import project_file, project_rows
        with self._lock:
            with opened_db(path) as db:
                mark = (db.execute("SELECT project_uuid FROM project").fetchone(), project_file.head(db))
                stamp = ("file", path, mark)
                if self._state.get("stamp") != stamp:
                    envelope = project_rows.to_envelope(db)
                    self._state = {"stamp": stamp, "envelope": envelope, "applied": envelope,
                                   "mark": mark, "answers": OrderedDict()}
            answers = self._state["answers"]
            cache_key = (mark, *key)
            if cache_key not in answers:
                answers[cache_key] = compute(self._state["applied"], _empty_symbols)
                while len(answers) > self.limit:
                    answers.popitem(last=False)
            answers.move_to_end(cache_key)
            return answers[cache_key]
