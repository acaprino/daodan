"""The rows of `find_entry_points`: the routes and pages of its sources (`entry-points.json`), and the flow starts the pre-map
reads in manifests (Cargo and Python packaging, workflow triggers, Compose services), joined to definitions already in the snapshot."""
from __future__ import annotations

from functools import lru_cache
from pathlib import Path, PurePosixPath
import posixpath

from daodan.core.paths import inside
from daodan.core.snapshot_store import open_snapshot

PROJECT_FILES = {"python": "*.py"}  # the module a script's target names (`_python_paths`)


def service_and_workflow_entries(report, declared=()):
    """Recorded activation conditions identify the declaration even when no source handler is established."""
    rows = []
    def append(shape, label, declared_in, kind):
        file, _, anchor = declared_in.partition("#")
        site = f"{file}:{anchor[1:]}" if anchor.startswith("L") and anchor[1:].isdecimal() else file
        rows.append({"reader": "manifesto", "shape": shape, "label": label, "declared_in": declared_in,
                     "site": site, "symbol": f"{file}::<module>", **({"kind": kind} if kind else {}),
                     "gap": f"{declared_in}: the declaration does not identify a project handler"})

    for trigger in report.get("workflow_triggers", ()):
        name = trigger["event"]
        kind = {"schedule": "orario", "workflow_dispatch": "comando"}.get(name)
        if name in ("push", "pull_request", "pull_request_target", "create", "delete", "release"):
            kind = "evento del repository"
        append(f"github.on.{name}", trigger["label"], trigger["declared_in"], kind)
    for item in report.get("configured_services", ()):
        append("compose.services", item["name"], item["declared_in"], "avvio di un processo")
    known = {row["declared_in"] for row in (*declared, *rows)}
    for start in report.get("starts", ()):
        place = start.get("declared_in")
        if place and place not in known:
            label = start.get("mode") or start.get("runner") or "start"
            append("start", label, place, "avvio di un processo")
            known.add(place)
    return rows


def _python_paths(unit, parts):
    root = PurePosixPath(unit["root"])
    mapping = unit["config"].get("package_dir") or {}
    # setuptools.discovery.find_package_path uses host paths. Snapshot keys are POSIX even on Windows.
    for count in range(len(parts), -1, -1):
        package = ".".join(parts[:count])
        if package in mapping:
            stem = PurePosixPath(posixpath.normpath(str(root.joinpath(mapping[package], *parts[count:]))))
            if count == len(parts):
                return [str(stem / "__init__.py")]
            return [str(stem.with_suffix(".py")), str(stem / "__init__.py")]
    bases = [root] if mapping else unit.get("source_roots") or [root]
    stems = (PurePosixPath(base).joinpath(*parts) for base in bases)
    return [str(path) for stem in stems for path in (stem.with_suffix(".py"), stem / "__init__.py")]


def declarations(units, store):
    """Only the root function in the declared file can answer. Never import a Python package or build a crate."""
    @lru_cache(maxsize=64)
    def functions(path):
        if store.format == "sqlite":
            if not store.has_file(path):
                return None
            return store.connection.execute(
                "SELECT name,l0 FROM sem_declarations WHERE file=? AND scope='module' AND kind='function'", (path,)
            ).fetchall()
        entry = store.get_file(path)
        if entry is None:
            return None
        semantic = entry.get("semantic") or {}
        return [(d["name"], d["span"][0]) for d in semantic.get("declarations", ())
                if d.get("scope") == "module" and d["kind"] == "function"]

    def candidate(shape, label, declared_in, paths, function, target):
        row = {"reader": "manifesto", "shape": shape, "kind": "comando" if shape == "project.scripts" else
               "avvio di un processo", "declared_in": declared_in, "label": label, "handler_source": "manifesto"}
        files = [p for p in sorted(set(paths)) if functions(p) is not None]
        if len(files) == 1:
            matches = [line for name, line in functions(files[0]) if name == function]
            if len(matches) == 1:
                return {**row, "site": f"{files[0]}:{matches[0]}", "symbol": f"{files[0]}::{function}"}
        manifest = declared_in.split("#", 1)[0]
        return {**row, "site": manifest, "symbol": f"{manifest}::<module>",
                "gap": f"{declared_in}: no unique snapshot function for {target}"}

    rows = []
    for unit in units:
        root = PurePosixPath(unit["root"])
        config = unit.get("config") or {}
        if unit["kind"] == "cargo-crate":
            for item in config.get("targets", ()):
                if item["kind"] == "bin":
                    rows.append(candidate("cargo.bin", item["name"], unit["manifest"], [item["path"]], "main",
                                          f"{item['path']}::main"))
        if unit["kind"] != "python-project":
            continue
        for group, names in config.get("entry_points", {}).items():
            shape = f"project.{group}"
            for name, target in names.items():
                declared_in = config.get("declared_in", {}).get(name) or f"{root / 'pyproject.toml'}#{shape}.{name}"
                module, _, function = target.partition(":") if isinstance(target, str) else ("", "", "")
                parts = module.split(".")
                paths = []
                if all(part.isidentifier() for part in parts) and function.isidentifier():
                    paths = _python_paths(unit, parts)
                rows.append(candidate(shape, name, declared_in, paths, function, target))
    return rows


def evidence(manifest):
    """Load and validate the pre-map and the record of the entry points once for all of their flow-entry readers."""
    from daodan.core import entry_points, premap
    from daodan.core.entry_points import noir
    manifest = Path(manifest)
    try:
        # `load_record` validates schema and snapshot binding while still accepting caller-selected source subsets and legacy records.
        report = premap.load_record(manifest)
    except (OSError, KeyError, TypeError, ValueError) as error:
        return [], [noir.unavailable(error), {"kind": "declared_entries_unavailable", "source": "manifesto",
                    "detail": str(error), "remedy": premap.Unavailable.remedy}]
    try:
        found = entry_points.read_record(manifest)
    except (OSError, KeyError, TypeError, ValueError) as error:
        routes, gaps = [], [noir.unavailable(error)]
    else:
        if "declared_entries" in found and found["binding"].get("premap") == entry_points._premap_inputs(report):
            return entry_points.rows(found)
        routes, gaps = entry_points.rows({**found, "declared_entries": [], "declaration_gaps": []})
    # Compatibility with snapshots made before step 6 persisted the manifest rows.
    with open_snapshot(manifest) as store:
        rows, missing = from_premap(report, store)
    return routes + rows, gaps + missing


def from_premap(report, store):
    """Consume only step 4 facts and the snapshot. Never launch or copy a command here."""
    from daodan.core.entry_points import FRAMEWORK_SOURCES
    from daodan.core.premap import mercury_ci, mercury_ci_files, module_graph, python_build
    gaps = []
    for source in FRAMEWORK_SOURCES:  # what a source tells from the pre-map alone, with no command (`react_router.stated_gaps`)
        gaps += source.stated_gaps(report) if hasattr(source, "stated_gaps") else []
    rows = report.get("declared_entries")
    if rows is None:
        # Cargo targets in older reports already identify the path. No need for another Cargo run.
        rows = declarations(report.get("units", ()), store)
    else:
        rows = [dict(row) for row in rows]
    sources = {s["source"]: s for s in report.get("sources", ())}
    separate_ci = any(name.partition("@")[0] == mercury_ci.NAME for name in sources)
    unavailable = {"source_unavailable", "source_failed", "model_not_run"}
    for gap in report.get("gaps", ()):
        source = gap.get("source", "").partition("@")[0]
        kind, path = gap.get("kind"), gap.get("path", "")
        if source in {"cargo", python_build.NAME} and kind in unavailable | {"model_failed"}:
            gaps.append(gap)
        elif source == module_graph.NAME and kind in unavailable | {"compose_not_read"}:
            gaps.append(gap)
        elif source == mercury_ci.NAME or (source == "renovate" and not separate_ci):
            # Saved maps can still have a second workflow command on the legacy reader.
            ran_ci = source == mercury_ci.NAME or sources.get(gap["source"], {}).get("commands", 2) > 1
            if (kind == "model_failed" and mercury_ci_files.in_workflows(path)) or (kind in unavailable and ran_ci):
                gaps.append(gap)
    if any(s.startswith("python-build@") and s != f"python-build@{python_build.VERSION}" for s in sources):
        detail = "the saved Python reader did not verify package-directory mappings"
        gaps.append({"kind": "declared_entries_unavailable", "source": "python-build",
                     "detail": detail, "remedy": "refresh the pre-map for this snapshot"})
        for row in rows:
            if row["shape"] in {"project.scripts", "project.gui-scripts"}:
                file = row["declared_in"].partition("#")[0]
                row.update(site=file, symbol=f"{file}::<module>", gap=detail)
    return rows + service_and_workflow_entries(report, rows), gaps
