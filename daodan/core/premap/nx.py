"""Read resolved Nx targets, with the project's own Nx CLI in Daodan's container.

The official `nx show projects --json` and `nx show project <name> --json` include plugin-inferred targets.
They give a project root and target names, not source locations. Anchor a target to its project's inventory
manifest without a line. Use the workspace as the working directory for its qualified `nx run` command.
"""
from __future__ import annotations

import json
import posixpath
from pathlib import PurePosixPath, PureWindowsPath

from daodan.core import preparation
from daodan.core.premap import command_nodes


NAME, VERSION, RANK = "nx", "daodan/premap/v1", "model"
COMMAND_NODES = True
SCRIPT = "nx_model.mjs"
WORKSPACE = "nx.json"
COMMAND_MANIFESTS = (WORKSPACE,)
CLI = ("npx", "--no", "nx")
ENV = {"NX_DAEMON": "false", "NX_NO_CLOUD": "true", "npm_config_offline": "true"}


def commands(context):
    return [{"tool": NAME, "argv": ["node", f"{preparation.T}/{SCRIPT}"],
             "cwd": posixpath.dirname(file) or ".", "phase": "execute", "env": ENV}
            for file in sorted(context.inventory.files) if PurePosixPath(file).name == WORKSPACE] or None


def read(context, commands, results):
    listings, gaps = {}, []
    for query, answer in zip(commands, results):
        workspace = query["cwd"]
        marker = posixpath.normpath(posixpath.join(workspace, WORKSPACE))
        try:
            document = json.loads(answer["stdout"]) if answer["returncode"] == 0 else None
        except ValueError:
            document = None
        if not isinstance(document, dict) or not isinstance(document.get("projects"), list):
            said = (answer["stderr"] or answer["stdout"] or "").strip()[-400:]
            gaps.append({"kind": "model_failed", "path": marker,
                         "detail": f"Nx did not return its projects (status {answer['returncode']}): {said}"})
            continue
        gaps.extend({"kind": "model_partial", "path": marker, "detail": str(detail)}
                    for detail in document.get("gaps") or ())
        for project in document["projects"]:
            rooted = PureWindowsPath(project["root"]).anchor or ".." in PurePosixPath(project["root"]).parts
            root = posixpath.normpath(posixpath.join(workspace, project["root"]))
            anchor = next((rel for name in ("project.json", "package.json")
                           if (rel := posixpath.normpath(posixpath.join(root, name))) in context.inventory.headers), None)
            if rooted or not anchor:
                gaps.append({"kind": "command_origin_missing", "path": marker,
                             "detail": f"Nx project {project['name']!r} has no manifest in the workspace inventory"})
                continue
            listing = listings.setdefault(anchor, {"path": anchor, "nodes": [], "partial": True})
            for target in project["targets"]:
                label = f"{project['name']}:{target}"
                node = command_nodes.tool_node(anchor, anchor, None, label, [*CLI, "run", label])
                listing["nodes"].append({**node, "root": workspace})
    return {"facts": {"command_files": list(listings.values())}, "gaps": gaps}
