"""Source: Bazel's own model of the build, `bazel query` and `bazel mod graph`, where a workspace is declared.

`commands` describes, for Daodan's container, in the top folder holding MODULE.bazel, WORKSPACE or
WORKSPACE.bazel: `bazel query` of every library, binary and test rule of `//...` as streamed JSON protos, and,
with a MODULE.bazel, `bazel mod graph --output=json` for the root module. Both reach the registries: Bazel
fetches the module graph and the rules its BUILD files load, and loading them runs Starlark. `read` turns each
rule into a `bazel-target` unit named by its label, rooted at its package, with the BUILD file that declares it,
its rule class, its source files, `defines` and `local_defines`, and its `deps` inside the workspace as edges;
the root module is a `bazel-module` unit (its `bazel_dep`s are libraries: never stated); the packages form the
workspace. A query that failed is a `model_failed` gap.
"""
from __future__ import annotations

import json
import posixpath
from pathlib import PurePosixPath

from daodan.core.analysis_services import CommandResult, FactContext, FactResult, NativeCommand, quoted

from daodan.core.premap import command_nodes
from daodan.core.paths import outermost
from daodan.core.test_runners import BAZEL_RUNNER

NAME, VERSION, RANK = "bazel", "9.3.1", "model"
COMMAND_NODES = True
MODEL_FACETS = ("units", "workspace", "starts", "builds", "tests", "package_graphs")
DOWNLOAD = (("https://github.com/bazelbuild/bazel/releases/download/9.3.1/bazel-9.3.1-linux-x86_64",
             "7f775b54bbec487efaf0f49ccda1d2ed02cd34f582edfdd6aeeec76e39ef585c"),)  # what the runner carries
WORKSPACES = ("MODULE.bazel", "WORKSPACE", "WORKSPACE.bazel")
PROJECT_FILES = {"bazel": (*WORKSPACES, "BUILD", "BUILD.bazel", "*.bzl", "*.MODULE.bazel", "REPO.bazel",
                           "MODULE.bazel.lock", ".bazelrc", ".bazelignore")}
STARTUP = ["bazel", "--max_idle_secs=5"]  # the server ends once the commands are done
QUERY = 'kind(".*_(library|binary|test) rule", //...)'
SOURCES = ("srcs", "hdrs")
DEFINES = ("defines", "local_defines")


def _folder(rel: str) -> str:
    return PurePosixPath(rel).parent.as_posix() if "/" in rel else "."


def commands(context: FactContext) -> list[NativeCommand] | None:
    marks = {rel for rel in context.inventory.files if PurePosixPath(rel).name in WORKSPACES}
    folders = sorted({_folder(rel) for rel in marks}, key=lambda f: (f.count("/"), f))
    tops = outermost(folders)
    out = []
    for top in tops:
        out.append({"tool": "bazel", "argv": [*STARTUP, "query", QUERY, "--output=streamed_jsonproto",
                                              "--keep_going"], "cwd": top, "env": {}, "phase": "prepare"})
        if posixpath.join(top, "MODULE.bazel").removeprefix("./") in marks:
            out.append({"tool": "bazel", "argv": [*STARTUP, "mod", "graph", "--output=json"], "cwd": top,
                        "env": {}, "phase": "prepare"})
    return out or None


def _label_path(label: str, top: str) -> str | None:
    """`//pkg:file` (or `@@//pkg:file`) as the file's path from the project's root; None for another repository."""
    label = label.removeprefix("@@")
    if not label.startswith("//"):
        return None
    package, _, name = label[2:].partition(":")
    path = posixpath.normpath(posixpath.join(top, package, name or PurePosixPath(package).name))
    return None if path.startswith("/") or path == ".." or path.startswith("../") else path


def _mod_graph_nodes(module: dict, mod_path: str | None = None) -> list[dict]:
    """Flatten `bazel mod graph --output=json` tree into indexed `package_graphs` nodes."""
    order: list[str] = []
    meta: dict[str, dict] = {}
    edges: dict[str, set[str]] = {}
    visited: set[str] = set()

    def walk(item: dict) -> str | None:
        if not isinstance(item, dict):
            return None
        key = item.get("key") or item.get("name")
        name = item.get("name") or (key.split("@", 1)[0] if isinstance(key, str) else None)
        if not isinstance(key, str) or not isinstance(name, str) or not name:
            return None
        if key not in meta:
            version = item.get("version") or (key.split("@", 1)[1] if "@" in key else "")
            meta[key] = {"name": name, "version": version}
            edges[key] = set()
            order.append(key)
        elif not meta[key]["version"] and item.get("version"):
            meta[key]["version"] = item["version"]
        deps = item.get("dependencies") or ()
        if deps and key not in visited:
            visited.add(key)
            for child in deps:
                child_key = walk(child)
                if child_key and child_key != key:
                    edges[key].add(child_key)
        return key

    root_key = walk(module)
    index = {key: i for i, key in enumerate(order)}
    nodes = []
    for key in order:
        entry = {**meta[key], "dependencies": [{"to": index[dep]} for dep in sorted(edges[key], key=index.__getitem__)]}
        if key == root_key and mod_path:
            entry["manifest"] = mod_path
        nodes.append(entry)
    return nodes


def _rule_location(location: str, root: str | None) -> tuple[str | None, int | None]:
    parts = location.rsplit(":", 2)
    path = parts[0]
    line = int(parts[1]) if len(parts) == 3 and parts[1].isdigit() else None
    if root and posixpath.isabs(path):
        manifest = posixpath.relpath(posixpath.normpath(path), posixpath.normpath(root))
    else:
        manifest = posixpath.normpath(path)
    if manifest.startswith("/") or manifest == ".." or manifest.startswith("../"):
        return None, line
    return manifest, line


def read(context: FactContext, commands: list[NativeCommand], results: list[CommandResult]) -> FactResult | None:
    units, workspaces, starts, builds, tests, graphs, gaps = [], [], [], [], [], [], []
    listings: dict[str, dict] = {}
    for command, result in zip(commands, results):
        top, what = command["cwd"], command["argv"][len(STARTUP)]
        if result["returncode"] != 0 and not (what == "query" and result["returncode"] == 3 and result["stdout"]):
            gaps.append({"kind": "model_failed", "path": top,
                         "detail": f"bazel {what}: {quoted(result['stderr'])[-300:]}"})
            continue
        if what == "mod":
            module = json.loads(result["stdout"])
            mod_path = posixpath.join(top, "MODULE.bazel").removeprefix("./")
            units.append({"name": module.get("name") or None, "kind": "bazel-module", "root": top,
                          "manifest": mod_path,
                          "source_roots": [], "depends_on": [], "config": {}})
            if not module.get("name"):  # a MODULE.bazel that declares no module(name = ...)
                gaps.append({"kind": "model_partial", "path": mod_path, "detail": "bazel mod: the module has no name",
                             "remedy": "Declare module(name = ...) in MODULE.bazel."})
            mod_nodes = _mod_graph_nodes(module, mod_path)
            if mod_nodes:
                graphs.append({"ecosystem": NAME, "path": mod_path, "nodes": mod_nodes})
            continue
        if result["returncode"] == 3:  # --keep_going: some packages did not load
            gaps.append({"kind": "model_partial", "path": top,
                         "detail": f"bazel query: {quoted(result['stderr'])[-300:]}"})
        rules = [json.loads(line)["rule"] for line in result["stdout"].splitlines() if line.strip()]
        labels = {rule["name"].removeprefix("@@") for rule in rules if rule["name"].removeprefix("@@").startswith("//")}
        members = []
        test_labels = []
        for rule in rules:
            label = rule["name"].removeprefix("@@")
            if not label.startswith("//"):
                continue
            values = {a["name"]: a.get("stringListValue") or [] for a in rule.get("attribute", [])
                      if a.get("explicitlySpecified")}
            package, _, target_name = label[2:].partition(":")
            folder = posixpath.normpath(posixpath.join(top, package)) if package else top
            sources = sorted({p for key in SOURCES for src in values.get(key, [])
                              for p in [_label_path(src, top)] if p})
            rule_class = rule["ruleClass"]
            config = {"rule": rule_class, "sources": sources}
            defines = sorted({d for key in DEFINES for d in values.get(key, [])})
            if defines:
                config["build_tags"] = defines
            manifest, line = _rule_location(rule["location"], result.get("root"))
            if manifest is None:
                continue
            deps = sorted(d for raw in values.get("deps", []) if (d := raw.removeprefix("@@")) in labels)
            members.append(folder)
            units.append({"name": label, "kind": "bazel-target", "root": folder,
                          "manifest": manifest,
                          "source_roots": sorted({_folder(s) for s in sources}),
                          "depends_on": deps, "config": config})
            listing = listings.setdefault(manifest, {"path": manifest, "nodes": [], "partial": False})
            if rule_class.endswith("_binary"):
                listing["nodes"].append({**command_nodes.tool_node(manifest, manifest, line, target_name,
                                                                   [NAME, "run", label], needs=deps or None),
                                         "root": top})
                listing["nodes"].append({**command_nodes.tool_node(manifest, manifest, line, f"build:{target_name}",
                                                                   [NAME, "build", label], needs=deps or None),
                                         "root": top})
                starts.append({"root": folder, "mode": "run", "runner": NAME, "argv": [NAME, "run", label],
                               "declared_in": f"{manifest}:{line}" if line else manifest,
                               "port": None, "needs_build": True})
                builds.append({"root": folder, "runner": NAME, "argv": [NAME, "build", label],
                               "declared_in": f"{manifest}:{line}" if line else manifest})
            elif rule_class.endswith("_test"):
                test_labels.append(label)
                listing["nodes"].append({**command_nodes.tool_node(manifest, manifest, line, f"test:{target_name}",
                                                                   [NAME, "test", label], needs=deps or None),
                                         "root": top})
            else:
                listing["nodes"].append({**command_nodes.tool_node(manifest, manifest, line, f"build:{target_name}",
                                                                   [NAME, "build", label], needs=deps or None),
                                         "root": top})
        if members:
            workspaces.append({"tool": "bazel", "root": top, "members": sorted(set(members))})
        if test_labels:
            ws_file = next((posixpath.join(top, w).removeprefix("./") for w in WORKSPACES
                            if posixpath.join(top, w).removeprefix("./") in getattr(context.inventory, "headers", ())),
                           posixpath.join(top, "MODULE.bazel").removeprefix("./"))
            tests.append({"root": top, "runner": BAZEL_RUNNER, "declared_in": ws_file, "count": len(test_labels)})
    facts = {key: value for key, value in (
        ("units", units), ("workspace", workspaces), ("starts", starts), ("builds", builds),
        ("tests", tests), ("package_graphs", graphs), ("command_files", list(listings.values()))
    ) if value}
    return {"facts": facts, "gaps": gaps}
