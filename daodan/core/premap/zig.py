"""List the top-level steps of each build.zig with Zig in Daodan's container."""
from __future__ import annotations

import posixpath

from daodan.core.analysis_services import CommandResult, FactContext, FactResult, NativeCommand, quoted

from daodan.core import preparation
from daodan.core.premap import command_nodes

NAME, VERSION, RANK = "zig", preparation.zig.VERSION, "model"
MANIFEST = "build.zig"
PROJECT_FILES = {"zig": (MANIFEST, preparation.zig.MANIFEST)}
COMMAND_NODES = True
MODEL_FACETS = ("units", "starts", "builds", "tests")
LIST = ["zig", "build", "--list-steps"]
NAME_WIDTH = 28  # Zig's printSteps writes each stdout line as two spaces, a padded name and a description.


def commands(context: FactContext) -> list[NativeCommand] | None:
    builds = [{"tool": NAME, "cwd": posixpath.dirname(file) or ".", "argv": LIST, "phase": "prepare"}
              for file in sorted(context.inventory.files) if posixpath.basename(file) == MANIFEST]
    return [{"tool": NAME, "cwd": ".", "argv": ["zig", "version"], "phase": "execute"}, *builds] if builds else None


def _steps(stdout: str) -> tuple[dict[str, str], bool]:
    """Read Zig's padded stdout fields, handling empty descriptions and wider padding while leaving ambiguous rows partial."""
    steps = {}
    partial = False
    boundary = 2 + NAME_WIDTH
    for row in stdout.splitlines():
        if not row.strip():
            continue
        if row[:2] != "  ":
            partial = True
            continue
        body = row[2:].rstrip(" ")
        if len(row) <= boundary:
            raw_name, desc = body, ""
        elif row[boundary] == " ":
            raw_name, desc = row[2:boundary].rstrip(" "), row[boundary + 1:].strip()
        elif "  " in body:
            raw_name, _, rest = body.partition("  ")
            desc = rest.strip()
        elif " " not in body.removesuffix(" (default)"):
            raw_name, desc = body, ""
        else:
            partial = True
            continue
        name = raw_name.removesuffix(" (default)")
        if not name or name.startswith("-") or name != name.strip() or not name.isprintable() or name in steps:
            partial = True
            continue
        steps[name] = desc
    return steps, partial


def read(context: FactContext, commands: list[NativeCommand], results: list[CommandResult]) -> FactResult | None:
    version = results[0]["stdout"].strip() if results[0]["returncode"] == 0 else None
    known = {unit["root"] for unit in (context.stated.get("units") or ()) if unit["kind"] == "zig-package"}
    units, starts, builds, tests, files, gaps = [], [], [], [], [], []
    for command, result in zip(commands[1:], results[1:]):
        cwd = command["cwd"]
        build = posixpath.normpath(posixpath.join(cwd, MANIFEST))
        if not version or result["returncode"] != 0:
            detail = quoted(result.get("stderr") or results[0].get("stderr"))[-300:]
            gaps.append({"kind": "model_failed", "path": build,
                         "detail": detail or f"zig build --list-steps exited with status {result['returncode']}"})
            continue
        steps, partial = _steps(result["stdout"] or "")
        if not {"install", "uninstall"} <= steps.keys():
            gaps.append({"kind": "model_failed", "path": build,
                         "detail": "zig build --list-steps did not return a recognisable list"})
            continue
        if partial:
            gaps.append({"kind": "model_partial", "path": build,
                         "detail": "zig build --list-steps returned rows with no unambiguous step name"})
        if cwd not in known:
            units.append({"kind": "zig-package", "root": cwd, "manifest": build})
        nodes = [{**command_nodes.tool_node(build, build, None, name, ["zig", "build", name]),
                  **({"description": description} if description else {})} for name, description in steps.items()]
        files.append({"path": build, "nodes": nodes, "partial": partial})
        builds.append({"root": cwd, "runner": NAME, "argv": ["zig", "build"], "declared_in": build})
        if "run" in steps:
            starts.append({"root": cwd, "mode": "run", "runner": NAME, "argv": ["zig", "build", "run"],
                           "declared_in": build, "port": None, "needs_build": False})
        if "test" in steps:
            tests.append({"root": cwd, "runner": NAME, "argv": ["zig", "build", "test"],
                          "declared_in": build, "args": []})
    facts = {k: v for k, v in (("units", units), ("starts", starts), ("builds", builds),
                               ("tests", tests), ("command_files", files)) if v}
    return {"version": version, "facts": facts, "gaps": gaps}
