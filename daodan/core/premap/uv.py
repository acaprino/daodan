"""Source: uv's model of a Python project from its `uv.lock`, never locking again (`--frozen`), offline.

`commands` describes, for Daodan's container, in each folder holding a `uv.lock` beside a `pyproject.toml`:
`uv export --frozen --all-packages --no-hashes --format pylock.toml` (the local packages with their
directories: units and workspace members) and `uv tree --frozen --depth 1 --universal` (each member's direct
dependencies: those that are local packages are the edges between units). `UV_OFFLINE` and no interpreter: uv reads
the lock and writes nothing in the project. `--universal` is uv's tree for every Python and platform the lock covers;
without it uv filters the tree by an interpreter of the project's `requires-python` and, finding none, stops ("No
interpreter found for Python >=3.14", Bank of Anthos on Modal, 28 November 2026): the command would need the
project's Python installed only to read its lock. Registries are the origins the exported lock fetches from: each
package's index, its files, its git source or its archive. `origins` reads where each package comes from in the lock
itself, for `python_build`, which states it without a container: the export leaves out the packages of the extras and of
the groups that uv does not install by default.
"""
from __future__ import annotations

import posixpath
from pathlib import PurePosixPath
import re
import tomllib

from daodan.core.analysis_services import CommandResult, FactContext, FactResult, NativeCommand, quoted

from daodan.core import ecosystems, python_manifests
from daodan.core.paths import inside
from daodan.core.premap.origins import LOCAL, registries, source, whole

NAME, VERSION, RANK = "uv", "0.11.28", "model"  # pinned by the pre-map; the container brings this release
CACHE_KEYS = ("locked-uv-and-tox-models-v9",)
ENV = {"UV_OFFLINE": "1", "UV_PYTHON_DOWNLOADS": "never", "UV_NO_PROGRESS": "1"}
EXPORT = ["uv", "export", "--frozen", "--all-packages", "--no-hashes", "--format", "pylock.toml"]
TREE = ["uv", "tree", "--frozen", "--depth", "1", "--universal"]
# uv 0.11.28 has no structured tree output (uv-cli/src/lib.rs, DisplayTreeArgs). In uv-resolver/src/lock/export/
# pylock_toml.rs leaves dependencies empty and cyclonedx_json.rs merges optional and group edges. Read the
# terminal lines from lock/tree.rs instead. A package without a locked version has no " v..." suffix.
LINE = re.compile(r"(?P<prefix>[├└]── )?(?P<name>[A-Za-z0-9][A-Za-z0-9._-]*)(?:\[[^\]]+\])?(?P<version> v\S+)?"
                  r"(?: \((?P<kind>group|extra): [^)]+\))?(?: \(\*\))?")


VIRTUAL = ""  # in `_tree`, the root of a workspace that is no package: its dependency groups (`zizmor v1 (group: dev)`)


def _tree(text: str, known: set[str] | None = None) -> dict[str, list[str]]:
    """`{root package: [direct dependency]}` from `uv tree --depth 1`. A root that carries `(group: ...)` is a dependency
    group of a root with no `[project]`, not a package: it goes under `VIRTUAL`, while its children are transitive."""
    out, current = {}, None
    for line in text.splitlines():
        match = LINE.fullmatch(line)
        if not match:
            current = None
            continue
        if not match.group("prefix"):
            if match.group("kind") == "group":
                out.setdefault(VIRTUAL, []).append(match.group("name"))
                current = None
            elif match.group("version") or known is None or match.group("name") in known:
                current = match.group("name")
                out.setdefault(current, [])
            else:
                current = None
        elif current is not None:
            out[current].append(match.group("name"))
    return out


def _links(dependencies, local, trees, ambiguous):
    """Only the tree supplies edges. Only this export can qualify them by directory."""
    names = sorted({d for d in dependencies if (d in local or d in trees) and d not in ambiguous})
    roots = {d: next(iter(local[d])) for d in names if d in local}
    return {"depends_on": names, **({"dependency_roots": roots} if roots else {})}


def origins(text: str) -> list:
    """The packages of a `uv.lock` and where each comes from: an index, a repository, an archive or a path."""
    pairs, packages = [], tomllib.loads(text).get("package")
    for package in map(python_manifests.table, packages if isinstance(packages, list) else ()):
        said = python_manifests.table(package.get("source"))
        if said and isinstance(package.get("name"), str):
            url = next((said[key] for key in ("registry", "git", "url") if key in said), None)
            pairs.append((ecosystems.key("pypi", package["name"]), source(url) or LOCAL))
    return whole("pypi", pairs)


def commands(context: FactContext) -> list[NativeCommand] | None:
    folders = sorted(python_manifests.uv_roots(context.inventory), key=lambda f: (f.count("/"), f))
    return [{"tool": "uv", "argv": argv, "cwd": folder, "env": ENV, "phase": "execute"}
            for folder in folders for argv in (EXPORT, TREE)] or None


def read(context: FactContext, commands: list[NativeCommand], results: list[CommandResult]) -> FactResult | None:
    answers = {(c["cwd"], c["argv"][1]): r for c, r in zip(commands, results)}
    gaps, units, workspaces, covered, unanswered = [], [], [], set(), []
    for folder in sorted({c["cwd"] for c in commands}, key=lambda f: (f.count("/"), f)):
        if folder in covered:
            continue
        failed = [f"uv {verb}: {quoted(answers[(folder, verb)]['stderr'])[-300:]}" for verb in ("export", "tree")
                  if answers[(folder, verb)]["returncode"] != 0]
        if failed:
            gaps.append({"kind": "model_failed", "path": folder, "cause": "uv command failed",
                         "detail": "; ".join(failed), "remedy": "Check the uv lockfile and diagnostics."})
        export = answers[(folder, "export")]
        if export["returncode"] != 0:
            unanswered.append(folder)
            continue
        try:
            lock = tomllib.loads(export["stdout"])
        except (tomllib.TOMLDecodeError, ValueError) as error:
            unanswered.append(folder)
            gaps.append({"kind": "model_failed", "path": folder, "cause": "invalid uv export output",
                         "detail": f"uv export: {error}", "remedy": "Check the uv lockfile and diagnostics."})
            continue
        packages = [p for p in lock.get("packages") or [] if isinstance(p, dict)]
        local: dict[str, set[str]] = {}
        for package in packages:
            if isinstance(directory := package.get("directory"), dict):
                path = posixpath.normpath(posixpath.join(folder, directory["path"]))
                local.setdefault(package["name"], set()).add(path)
        ambiguous = {name for name, paths in local.items() if len(paths) > 1}
        for name in sorted(ambiguous):
            gaps.append({"kind": "model_partial", "path": folder,
                         "detail": f"uv exported multiple directories for {name}. Its tree cannot distinguish them."})
        hosts = registries([(p["name"], source(url)) for p in packages for url in [p.get("index"), *(
            t.get("url") for t in [p.get("vcs"), p.get("archive"), p.get("sdist"), *(p.get("wheels") or [])]
            if isinstance(t, dict))]])
        tree = answers[(folder, "tree")]
        trees = _tree(tree["stdout"], set(local)) if tree["returncode"] == 0 else {}
        virtual = trees.pop(VIRTUAL, None)
        for name in sorted(set(local) | set(trees)):
            for unit_root in sorted(local.get(name, {folder})):
                covered.add(unit_root)
                unit = {"name": name, "kind": "python-project", "root": unit_root,
                        "manifest": str(PurePosixPath(unit_root) / "pyproject.toml"), **hosts}
                if tree["returncode"] == 0 and name not in ambiguous:
                    unit.update(_links(trees.get(name, ()), local, trees, ambiguous))
                units.append(unit)
        directories = {path for paths in local.values() for path in paths}
        if virtual is not None and folder not in directories:  # the root names no package: one unit, with no name
            covered.add(folder)
            units.append({"kind": "python-project", "root": folder, **hosts,
                          "manifest": "pyproject.toml" if folder == "." else f"{folder}/pyproject.toml",
                          **_links(virtual, local, trees, ambiguous)})
        members = sorted(directories - {folder})
        if members:
            workspaces.append({"tool": "uv", "root": folder, "members": members})
    if context is not None:
        answered = {unit["manifest"] for unit in units}
        workspace_roots = {str(PurePosixPath(item["root"]) / "pyproject.toml") for item in workspaces}
        for rel in sorted(python_manifests.uv_manifests(context.inventory) - answered - workspace_roots):
            asked = [folder for folder in {c["cwd"] for c in commands} if inside(rel, folder)]
            if asked and max(asked, key=lambda folder: (folder != ".", folder.count("/"))) in unanswered:
                continue  # the failed command of the closest uv root is the cause, already stated
            gaps.append({"kind": "model_failed", "path": rel,
                         "cause": "missing uv project", "detail": "uv did not report this project.",
                         "remedy": "Check workspace membership and refresh uv.lock."})
    return {"facts": {"units": units, "workspace": workspaces}, "gaps": gaps}
