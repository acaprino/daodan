"""Source: Lerna's own resolved workspace package list and dependency graph, run in Daodan's container.

Runs `./node_modules/.bin/lerna list --all --json` and `./node_modules/.bin/lerna list --all --graph` inside
each folder holding `lerna.json` (on the packages restored by `container_runner.TOOLS["lerna"]`). Neither command
executes project scripts or reaches the network.

`read` emits:
- `workspace` (`tool: "lerna"` with resolved member roots),
- `units` (`npm-package` with internal workspace `depends_on` edges from `--graph`),
- `command_files` anchored at `lerna.json` with `npx --no lerna run <script>` nodes for each script declared
  across member packages.
"""
from __future__ import annotations

import json
import posixpath
from pathlib import PurePosixPath

from daodan.core.analysis_services import CommandResult, FactContext, FactResult, NativeCommand, quoted

from daodan.core.premap import command_nodes, npm_lock

NAME, VERSION, RANK = "lerna", "daodan/premap/v2", "model"
COMMAND_NODES = True
WORKSPACE = "lerna.json"
COMMAND_MANIFESTS = (WORKSPACE,)
PROJECT_FILES = {None: WORKSPACE, "npm": "package.json"}
MODEL_FACETS = ("units", "workspace")
CLI = ("npx", "--no", "lerna")
ENV = {"NX_DAEMON": "false", "NX_NO_CLOUD": "true", "npm_config_offline": "true"}


def commands(context: FactContext) -> list[NativeCommand] | None:
    folders = sorted({PurePosixPath(rel).parent.as_posix() if "/" in rel else "."
                      for rel in context.inventory.files if PurePosixPath(rel).name == WORKSPACE},
                     key=lambda f: (f.count("/"), f))
    if not folders:
        return None
    specs = []
    for folder in folders:
        specs.append({"tool": NAME, "argv": ["./node_modules/.bin/lerna", "list", "--all", "--json"],
                      "cwd": folder, "env": ENV, "phase": "execute"})
        specs.append({"tool": NAME, "argv": ["./node_modules/.bin/lerna", "list", "--all", "--graph"],
                      "cwd": folder, "env": ENV, "phase": "execute"})
    return specs


def _rel_root(location: str, workspace: str) -> str | None:
    """Convert container absolute path (`/work/...`) or relative path into a project-relative POSIX root."""
    if not isinstance(location, str) or not location:
        return None
    if location == "/work":
        return "."
    if location.startswith("/work/"):
        rel = posixpath.normpath(location[len("/work/"):])
    elif location.startswith("/"):
        return None
    else:
        rel = posixpath.normpath(posixpath.join(workspace, location))
    return None if rel.startswith("..") else ("." if rel in ("", ".") else rel)


def read(context: FactContext, commands: list[NativeCommand], results: list[CommandResult]) -> FactResult | None:
    by_cwd: dict[str, dict[str, dict]] = {}
    for cmd, res in zip(commands, results):
        key = "graph" if "--graph" in cmd["argv"] else "json"
        by_cwd.setdefault(cmd["cwd"], {})[key] = res

    documents, _ = npm_lock.package_documents(context)
    workspaces, units, listings, gaps = [], [], [], []
    for workspace, answers in sorted(by_cwd.items()):
        marker = posixpath.normpath(posixpath.join(workspace, WORKSPACE))
        list_res = answers.get("json")
        try:
            items = json.loads(list_res["stdout"]) if list_res and list_res["returncode"] == 0 else None
        except ValueError:
            items = None
        if not isinstance(items, list):
            said = quoted((list_res or {}).get("stderr") or (list_res or {}).get("stdout"))[-400:]
            rc = (list_res or {}).get("returncode")
            gaps.append({"kind": "model_failed", "path": marker,
                         "detail": f"lerna list --all --json failed (status {rc}): {said}. "
                                   "Restore the local Lerna CLI and check its workspace configuration."})
            continue

        graph_res = answers.get("graph")
        try:
            graph = json.loads(graph_res["stdout"]) if graph_res and graph_res["returncode"] == 0 else None
        except ValueError:
            graph = None
        if not isinstance(graph, dict):
            gaps.append({"kind": "model_partial", "path": marker,
                         "detail": "Lerna returned no dependency graph. Check lerna list --all --graph in the container."})
            graph = {}

        member_names = {item["name"] for item in items if isinstance(item, dict) and isinstance(item.get("name"), str)}
        members: list[str] = []
        scripts_found: set[str] = set()
        for item in items:
            if not isinstance(item, dict) or not isinstance(item.get("name"), str):
                continue
            root = _rel_root(item.get("location", ""), workspace)
            if root is None:
                gaps.append({"kind": "model_partial", "path": marker,
                             "detail": f"Lerna returned no project-relative root for {item['name']}. Check its location."})
                continue
            pkg_rel = posixpath.normpath(posixpath.join(root, "package.json"))
            if pkg_rel not in context.inventory.headers:
                gaps.append({"kind": "model_partial", "path": pkg_rel,
                             "detail": "Lerna member outside the snapshot. Include its manifest and scan again."})
                continue
            members.append(root)
            name = item["name"]
            raw_deps = graph.get(name) if isinstance(graph.get(name), list) else []
            deps = sorted({d for d in raw_deps if isinstance(d, str) and d in member_names and d != name})
            unit = {"root": root, "kind": "npm-package", "name": name, "manifest": pkg_rel}
            if deps:
                unit["depends_on"] = deps
            units.append(unit)
            pkg = documents.get(root, {})
            if isinstance(pkg.get("scripts"), dict):
                scripts_found.update(k for k, v in pkg["scripts"].items() if isinstance(k, str) and isinstance(v, str))

        workspaces.append({"root": workspace, "tool": NAME, "members": sorted(set(members))})
        if scripts_found and marker in context.inventory.headers:
            nodes = []
            for script_name in sorted(scripts_found):
                node = command_nodes.tool_node(marker, marker, None, f"run:{script_name}",
                                               [*CLI, "run", script_name])
                nodes.append({**node, "root": workspace})
            listings.append({"path": marker, "nodes": nodes, "partial": True})

    facts = {k: v for k, v in (("units", units), ("workspace", workspaces), ("command_files", listings)) if v}
    return {"facts": facts, "gaps": gaps}
