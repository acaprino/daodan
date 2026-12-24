"""Entries the browser found (`docs/architecture/steps/07-run-and-observe.md`, «Active surfaces»): the controls the exploration
pressed (`dynamic/app.py`, `explore.cjs`), kept as candidates of the source `observed`.

A control is an entry when the press did something (a function of the project ran, or the page sent a request) and no
static candidate stands for it: a static candidate of the same accessible name and the same event keeps the control
as it is, and so does a static candidate nobody pressed. The handler is the first function of the project the click's event reached, when the
exploration isolated it (Chrome's breakpoint on `click` with the dependencies blackboxed, `explore.cjs`) and it is a file
of the snapshot: `handler`, with `handler_confidence` `observed`. Otherwise the row lists the project functions that
ran (`observed_calls`) and says in `gap` that its handler is not isolated: coverage alone does not say which one the
click called. A control a press revealed (a menu's item) is an entry too, with `opened_by`: the names of the presses that show it.
The file is written beside the manifest by whoever ran the exploration.
"""
from __future__ import annotations

import json
import os
import posixpath
import tempfile
from pathlib import Path
from urllib.parse import urlsplit

FILE = "observed-controls.json"
KIND = "controllo dell'interfaccia"  # `entries.ENTRY_KINDS[0]`: the closed set of the classifier
CALLS = 10  # the project functions a row lists; the file keeps them all


def write(manifest: Path, apps: list[dict]) -> None:
    """The file beside `manifest`, whole or not at all: written apart and put in its place, so a reader, or a
    process that ends while it writes, never leaves half of it."""
    file = Path(manifest).with_name(FILE)
    descriptor, name = tempfile.mkstemp(prefix=f".{FILE}.", suffix=".partial", dir=file.parent)
    try:
        with os.fdopen(descriptor, "w", encoding="utf-8") as handle:
            handle.write(json.dumps({"apps": apps}))
        os.replace(name, file)
    finally:
        Path(name).unlink(missing_ok=True)


def exploration_digest(digest: str, record: dict) -> str:
    """The same snapshot may start a different application after a new resolution."""
    from daodan.core.module_inventory import _digest
    graphs = record.get("package_graphs")
    return _digest([digest, graphs]) if graphs else digest


def stored(manifest: Path, *, gaps: list | None = None) -> list[dict]:
    """Unfiltered rows for updating the working file. Readers use apps() for snapshot matching."""
    try:
        held = json.loads(Path(manifest).with_name(FILE).read_text(encoding="utf-8"))["apps"]
        valid = [one for one in held if isinstance(one, dict)] if isinstance(held, list) else []
        if not isinstance(held, list) or len(valid) != len(held):
            _unreadable(gaps)
        return valid
    except FileNotFoundError:
        return []
    except (OSError, ValueError, KeyError, TypeError):
        _unreadable(gaps)
        return []


def _unreadable(gaps):
    if gaps is not None:
        gaps.append({"kind": "observations_unreadable", "source": FILE,
                     "detail": "Could not validate browser observations against the snapshot and dependencies.",
                     "remedy": "Refresh the pre-map and repeat browser exploration in the container."})


def ordinary(row: dict) -> dict:
    return {k: v for k, v in row.items() if k not in ("passive", "passive_gap")}


def expire_passive(manifest: Path) -> None:
    """Even a skipped step or an interrupted launcher starts with no current verdict."""
    held = stored(manifest)
    if any("passive" in row or "passive_gap" in row for row in held):
        write(manifest, [ordinary(row) for row in held])


def apps(manifest: Path, digest: str, *, gaps: list | None = None) -> list[dict]:
    """Only controls observed on this snapshot with the current dependency graphs."""
    from daodan.core import premap
    held = stored(manifest, gaps=gaps)
    try:
        if held and premap.path(manifest).is_file():
            digest = exploration_digest(digest, premap.load_record(manifest))
        current = [one for one in held if one.get("digest") == digest]
    except (OSError, ValueError, KeyError, TypeError):
        _unreadable(gaps)
        return []
    if gaps is not None and len(current) != len(held):
        gaps.append({"kind": "observations_stale", "source": FILE, "count": len(held) - len(current),
                     "detail": "Excluded browser observations from a different snapshot or dependency resolution.",
                     "remedy": "Repeat browser exploration on this revision in the container."})
    return current


def rows(manifest: Path, static: list[dict], files: set[str], digest: str) -> list[dict]:
    """The candidates of the file beside `manifest` for the snapshot of `digest` (`apps`)."""
    return candidates(apps(manifest, digest), static, files)


def _project(source: str | None, files: set[str], folder: str) -> str | None:
    """The snapshot's path a script's source names: the longest tail of it that is a file of the snapshot, under the
    app's `folder` first (a dev server names a file from the app's root: `/src/a.ts` for `web/src/a.ts`); never a
    dependency's."""
    if not source or "node_modules" in source:
        return None
    parts = source.strip("/").split("/")
    for start in range(len(parts)):
        tail = "/".join(parts[start:])
        for path in ((f"{folder}/{tail}" if folder else tail), tail):
            if path in files:
                return path
    return None


def _split(url: str):
    try:
        return urlsplit(url)
    except ValueError:  # a mask stands in its address
        return None


def _path(url: str) -> str:
    # Older saved explorations can still contain login queries.
    parts = _split(url)
    return parts.path if parts else url


def _asked(url: str) -> str:
    """A request's address as a row names it: the path of one over HTTP, the whole of any other scheme's (the command of a
    window, `ipc://localhost/greet`)."""
    parts = _split(url)
    return parts.path if parts and parts.scheme in ("", "http", "https") else url


def _walk(controls: list[dict]):
    """The controls of a page and, under each, those its press revealed (a menu's items, a dialog's buttons)."""
    for control in controls:
        yield control
        yield from _walk(control.get("revealed") or [])


def call_tree(edges: list[dict], roots: tuple[str, ...] = ()) -> list[dict]:
    """The call tree rooted at the handler (and any server-side entry callers), `caller -> callee` with the snapshot
    reference (`reference_id`), from the joined call edges of a pressed control (`T3.B.17`). Cycle-safe."""
    if not edges:
        return []
    by_caller: dict[str, list[dict]] = {}
    seen_edges: set[tuple] = set()
    callees: set[str] = set()
    for edge in sorted(edges, key=lambda item: (item.get("file") or "", item.get("line") or 0,
                                                item.get("reference_id") or 0, item.get("callee") or "")):
        caller, callee, ref = edge.get("caller"), edge.get("callee"), edge.get("reference_id")
        if not caller or not callee:
            continue
        key = (caller, callee, ref)
        if key in seen_edges:
            continue
        seen_edges.add(key)
        by_caller.setdefault(caller, []).append(edge)
        callees.add(callee)

    def build(edge: dict, path: frozenset[str]) -> dict:
        callee = edge["callee"]
        children = [] if callee in path else [build(child, path | {callee}) for child in by_caller.get(callee, ())]
        return {
            "caller": edge["caller"], "callee": callee,
            **({"caller_name": edge["caller_name"]} if edge.get("caller_name") else {}),
            **({"callee_name": edge["callee_name"]} if edge.get("callee_name") else {}),
            "reference_id": edge.get("reference_id"),
            "file": edge.get("file"), "line": edge.get("line"),
            **({"verdict": edge["verdict"]} if edge.get("verdict") else {}),
            **({"calls": children} if children else {}),
        }

    ordered_roots = list(dict.fromkeys([
        *(root for root in roots if root in by_caller),
        *(caller for caller in by_caller if caller not in callees),
    ]))
    visited: set[str] = set()

    def collect(caller: str) -> list[dict]:
        nodes = [build(edge, frozenset({caller})) for edge in by_caller.get(caller, ())]
        stack = list(nodes)
        visited.add(caller)
        while stack:
            item = stack.pop()
            visited.add(item["callee"])
            stack.extend(item.get("calls") or ())
        return nodes

    tree = [node for root in ordered_roots for node in collect(root)]
    for caller in list(by_caller):
        if caller not in visited:
            tree.extend(collect(caller))
    return tree


def candidates(apps: list[dict], static: list[dict], files: set[str]) -> list[dict]:
    # a row the static reader lost (an event on a component, a prop given to a child) is no candidate it has: a control
    # of the same name is what recovers it
    known = {((row.get("label") or "").strip().lower(), row.get("event")) for row in static
             if row.get("label") and not (row.get("component_gap") or row.get("forwarded"))}
    found = []
    for app in apps:
        folder = posixpath.dirname(str(app.get("declared_in") or "").partition("#")[0])
        for page in app.get("pages", []):
            for control in _walk(page.get("controls", [])):
                if control.get("state") != "pressed":
                    continue
                ran = sorted({(rel, call["line"], call["name"]) for call in control.get("calls", [])
                              if call.get("line") and (rel := _project(call.get("source"), files, folder))})
                requests = list(dict.fromkeys(f"{item['method']} {_asked(item['url'])}" for item in control.get("requests", [])))
                joined = control.get("joined") or []
                if not ran and not requests and not joined:
                    continue  # nothing the press did is seen: not an entry
                if ((control["name"] or "").strip().lower(), "click") in known:
                    continue  # the static reader has it
                caught = control.get("handler") or {}
                place = _project(caught.get("source") or caught.get("url"), files, folder) if caught.get("line") else None
                tree = call_tree(joined, (control["handler_id"],) if control.get("handler_id") else ())
                found.append({
                    "status": "candidate", "reader": "observed", "shape": "control", "kind": KIND,
                    "site": _path(page["url"]), "label": control["name"], "event": "click", "role": control["role"],
                    "occurrence": control.get("occurrence", 0), "declared_in": app.get("declared_in"),
                    **({"opened_by": control["opened_by"]} if control.get("opened_by") else {}),
                    "observed_calls": [f"{rel}:{line} {name}" for rel, line, name in ran[:CALLS]], "requests": requests,
                    **({"calls": tree} if tree else {}),
                    **({"handler": f"{place}:{caught['line']} {caught['name']}", "handler_confidence": "observed",
                        "at": {"file": place, "line": caught["line"], "name": caught["name"],
                               **({"start": caught["start"]} if caught.get("start") else {})}} if place else
                       {} if tree else
                       {"gap": f"the handler is not isolated: the press ran {len(ran)} project functions and sent "
                               f"{len(requests)} requests, and the coverage does not record which function the click "
                               "called"})})
    return found
