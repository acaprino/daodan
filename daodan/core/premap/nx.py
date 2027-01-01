"""Read resolved Nx workspace graph and targets, with the project's own Nx CLI in Daodan's container.

Runs `nx graph --file=...` (falling back to `nx show projects` + `nx show project <name>` on older Nx) to capture
plugin-inferred and declared targets, configurations, target `dependsOn`, inter-project dependencies, project types,
and serve/build/test targets (a `test` with `dependsOn`, or of a project no earlier source states a test for:
npm-tests reads its `test` script, and a target with no dependency runs once, through it). Where Nx's answer is that a
target with `dependsOn` runs the project's `test` script (`nx:run-script`, `script: test`), it runs in its place, and
the script is a `tests_run_elsewhere` gap: step 7 does not run it unless it starts Playwright or Bun
(`dynamic/javascript.PREPARED`). A target of its own executor runs beside it. A root script that runs `nx run-many` or
`nx affected` stays npm-tests' runner `npm`, run as written: the projects its flags select are Nx's answer to that
command (`--graph`), which no source asks for. Declaration lines come from `project.json` or `package.json` via
`command_nodes.json_lines`; inferred targets have `line: None`.
"""
from __future__ import annotations

import json
import posixpath
from pathlib import PurePosixPath, PureWindowsPath

from daodan.core.analysis_services import CommandResult, FactContext, FactResult, NativeCommand, quoted

from daodan.core import preparation
from daodan.core.premap import command_nodes


NAME, VERSION, RANK = "nx", "daodan/premap/v5", "model"
COMMAND_NODES = True
SCRIPT = "nx_model.mjs"
WORKSPACE = "nx.json"
COMMAND_MANIFESTS = (WORKSPACE,)
PROJECT_FILES = {"nxjs": (WORKSPACE, "project.json"), "npm": "package.json"}
MODEL_FACETS = ("units", "workspace", "starts", "builds", "tests")
CLI = ("npx", "--no", "nx")
ENV = {"NX_DAEMON": "false", "NX_NO_CLOUD": "true", "npm_config_offline": "true"}


def commands(context: FactContext) -> list[NativeCommand] | None:
    return [{"tool": NAME, "argv": ["node", f"{preparation.T}/{SCRIPT}"],
             "cwd": posixpath.dirname(file) or ".", "phase": "execute", "env": ENV}
            for file in sorted(context.inventory.files) if PurePosixPath(file).name == WORKSPACE] or None


def _norm_targets(raw) -> dict[str, dict]:
    """Accept both rich target dicts from v2 `nx_model.mjs` and legacy list-of-strings replays."""
    if isinstance(raw, dict):
        return {k: (v if isinstance(v, dict) else {}) for k, v in raw.items() if isinstance(k, str)}
    if isinstance(raw, list):
        return {name: {} for name in raw if isinstance(name, str)}
    return {}


def _target_line(lines: dict, anchor: str, target: str) -> int | None:
    if PurePosixPath(anchor).name == "project.json":
        return lines.get(("targets", target))
    return lines.get(("scripts", target)) or lines.get(("nx", "targets", target))


def _is_serve_target(project_type: str | None, name: str, spec: dict) -> bool:
    if name not in ("serve", "dev"):
        return False
    if project_type == "library" and name != "serve":
        return False
    if spec.get("executor") == "nx:noop":
        return False
    return project_type == "application" or name == "serve"


def read(context: FactContext, commands: list[NativeCommand], results: list[CommandResult]) -> FactResult | None:
    listings, units, workspaces, starts, builds, tests, gaps = {}, [], [], [], [], [], []
    tested = {test["root"] for test in context.stated.get("tests", ())}
    scripts = {test.get("declared_in") for test in context.stated.get("tests", ())}
    for query, answer in zip(commands, results):
        workspace = query["cwd"]
        marker = posixpath.normpath(posixpath.join(workspace, WORKSPACE))
        try:
            document = json.loads(answer["stdout"]) if answer["returncode"] == 0 else None
        except ValueError:
            document = None
        if not isinstance(document, dict) or not isinstance(document.get("projects"), list):
            said = quoted(answer["stderr"] or answer["stdout"])[-400:]
            gaps.append({"kind": "model_failed", "path": marker,
                         "detail": f"Nx did not return its projects (status {answer['returncode']}): {said}. "
                                   "Check nx.json and restore the local Nx CLI in the container."})
            continue
        gaps.extend({"kind": "model_partial", "path": marker, "detail": quoted(str(detail))[-400:]}
                    for detail in document.get("gaps") or ())
        members = []
        for project in document["projects"]:
            rooted = PureWindowsPath(project["root"]).anchor or ".." in PurePosixPath(project["root"]).parts
            root = posixpath.normpath(posixpath.join(workspace, project["root"]))
            pkg_rel = posixpath.normpath(posixpath.join(root, "package.json"))
            proj_rel = posixpath.normpath(posixpath.join(root, "project.json"))
            anchor = next((rel for rel in (proj_rel, pkg_rel) if rel in context.inventory.headers), None)
            if rooted or not anchor:
                gaps.append({"kind": "command_origin_missing", "path": marker,
                             "detail": f"Nx project {project['name']!r} has no manifest in the workspace inventory"})
                continue
            members.append(root)
            name = project["name"]
            project_type = project.get("projectType")
            targets = _norm_targets(project.get("targets"))
            deps = sorted({dep for dep in (project.get("dependsOn") or ()) if isinstance(dep, str)})
            unit_kind = "npm-package" if pkg_rel in context.inventory.headers else "nx-project"
            unit_manifest = pkg_rel if unit_kind == "npm-package" else proj_rel
            unit = {"root": root, "kind": unit_kind, "name": name, "manifest": unit_manifest}
            if deps:
                unit["depends_on"] = deps
            units.append(unit)

            try:
                lines, lines_partial = command_nodes.json_lines(context.inventory.text(anchor) or "{}"), False
            except (ValueError, LookupError):
                lines, lines_partial = {}, True
                gaps.append({"kind": "model_partial", "path": anchor,
                             "detail": "JSON declaration lines unavailable for Nx targets."})
            listing = listings.setdefault(anchor, {"path": anchor, "nodes": [], "partial": False})
            if lines_partial:
                listing["partial"] = True
            for target, spec in targets.items():
                label = f"{name}:{target}"
                line = _target_line(lines, anchor, target)
                if line is None:
                    listing["partial"] = True
                needs = [d for d in (spec.get("dependsOn") or ()) if isinstance(d, str)]
                node = command_nodes.tool_node(anchor, anchor, line, label, [*CLI, "run", label],
                                               needs=needs or None)
                listing["nodes"].append({**node, "root": workspace})
                for cfg in spec.get("configurations") or ():
                    if isinstance(cfg, str) and cfg:
                        cfg_label = f"{label}:{cfg}"
                        cfg_line = lines.get(("targets", target, "configurations", cfg))
                        cfg_node = command_nodes.tool_node(anchor, anchor, cfg_line, cfg_label,
                                                           [*CLI, "run", cfg_label])
                        listing["nodes"].append({**cfg_node, "root": workspace})

            build_target = "build" if "build" in targets else ("vite:build" if "vite:build" in targets else None)
            if build_target and targets[build_target].get("executor") != "nx:noop":
                builds.append({"root": root, "runner": CLI[0], "argv": [*CLI, "run", f"{name}:{build_target}"],
                               "declared_in": f"{anchor}#targets.{build_target}"})
            serve_target = next((t for t in ("serve", "dev")
                                 if t in targets and _is_serve_target(project_type, t, targets[t])), None)
            if serve_target:
                port = (targets[serve_target].get("options") or {}).get("port")
                starts.append({"root": root, "mode": "dev", "runner": CLI[0],
                               "argv": [*CLI, "run", f"{name}:{serve_target}"],
                               "declared_in": f"{anchor}#targets.{serve_target}",
                               "port": port if isinstance(port, int) else None, "needs_build": False})
            test = targets.get("test")  # with no `dependsOn` it runs what the `test` script npm-tests states runs
            if test is not None and test.get("executor") != "nx:noop" and (root not in tested or test.get("dependsOn")):
                tests.append({"root": root, "runner": NAME, "argv": [*CLI, "run", f"{name}:test"],
                              "declared_in": f"{anchor}#targets.test", "args": []})
                runs_script = (test.get("executor") == "nx:run-script"
                               and (test.get("options") or {}).get("script") == "test")
                if (script := f"{pkg_rel}#scripts.test") in scripts and test.get("dependsOn") and runs_script:
                    gaps.append({"kind": "tests_run_elsewhere", "path": script,
                                 "detail": f"{script}: Nx runs project {name}'s tests with `npx --no nx run "
                                           f"{name}:test`, after the targets it depends on; step 7 does not run the "
                                           "script again unless it starts Playwright or Bun"})
        workspaces.append({"root": workspace, "tool": NAME, "members": sorted(set(members))})
    facts = {k: v for k, v in (("units", units), ("workspace", workspaces), ("starts", starts), ("builds", builds),
                               ("tests", tests), ("command_files", list(listings.values()))) if v}
    return {"facts": facts, "gaps": gaps}
