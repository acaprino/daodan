"""Source: TypeScript's own reading of every tsconfig, `tsc --showConfig -p <file>`, run in Daodan's container.

`commands` describes one `tsc --showConfig` per `tsconfig*.json` of the snapshot, in its folder, then one `node -e`
over all of them that asks TypeScript's own API (`BASES`): both read JSON only, follow `extends`, and run nothing of
the project. Before them the runner's setup restores the project's
packages the project's own way, lifecycle scripts after (`container_runner.TOOLS`, `preparation.node_prepare`),
so an `extends` into `node_modules` or into a file a framework generates at install (SvelteKit's
`.svelte-kit/tsconfig.json`) is there. `read` gives each tsconfig to the unit of its nearest
folder holding a `project.json` (nx-project), a `deno.json` or `deno.jsonc` (deno-project) or a `package.json`
(npm-package): the unit's `config.tsconfig` lists its files (the folder's `tsconfig.json`, then the references it
names in their order, then the others) and `config.paths` merges their `compilerOptions.paths`, each target
resolved against the folder TypeScript resolves them from (`BASES`: its `baseUrl`, else the folder of the tsconfig
whose `paths` it keeps along `extends`; tsc shows an inherited `paths` as written), relative to the project's root.
A tsconfig tsc refuses (an `extends` no restore brought) is a `model_failed` gap; one no unit holds is a
`config_outside_units` gap; `paths` TypeScript gives no folder for are a `model_partial` gap.
"""
from __future__ import annotations

import json
import posixpath
from pathlib import PurePosixPath

from daodan.core.analysis_services import CommandResult, FactContext, FactResult, NativeCommand, quoted

from daodan.core import preparation
from daodan.core.premap import command_nodes

NAME, VERSION, RANK = "tsc", "6.0.3", "model"  # the one pin of the TypeScript `container_runner.TOOLS` installs,
# run when the project has none
CACHE_KEYS = ("tsc-paths-base-typescript-gives-v1",)
COMMAND_NODES = True
MODEL_FACETS = ("units", "builds")
# `--`: without it npx takes `tsc` as the value of `--no` and keeps `-b` and `-p <file>` for itself
# (`Unknown cli config "--b"`, the build never runs); the same line as `indexers/typescript.py`
CLI = ("npx", "--no", "--", "tsc")
OWNERS = (("project.json", "nx-project"), ("deno.json", "deno-project"), ("deno.jsonc", "deno-project"),
          ("package.json", "npm-package"))
PROJECT_FILES = {"typescript": "tsconfig*.json", **{
    technology: [name for name, kind in OWNERS if kind == owner] for technology, owner in (
        ("nxjs", "nx-project"), ("deno", "deno-project"), ("npm", "npm-package"))}}
# The folder TypeScript resolves each tsconfig's `paths` from (`getPathsBasePath`: `baseUrl`, else the folder of the
# file whose `paths` its precedence keeps along `extends`), from the root: `--showConfig` prints no internal option.
# Its TypeScript is the one `tsc` runs, the project's first, Daodan's after; no file list is read.
BASES = ["node", "-e",
         "const path = require('node:path'); const out = {};"
         "for (const file of process.argv.slice(1)) {"
         "  out[file] = null;"
         "  try {"
         "    const ts = require(require.resolve('typescript',"
         f"      {{paths: [path.dirname(path.resolve(file)), '{preparation.T}/npm/lib']}}));"
         "    const host = {...ts.sys, readDirectory: () => [], onUnRecoverableConfigFileDiagnostic() {}};"
         "    const parsed = ts.getParsedCommandLineOfConfigFile(file, {}, host);"
         "    const base = parsed && ts.getPathsBasePath(parsed.options, host);"
         "    if (base) out[file] = path.relative(process.cwd(), base).split(path.sep).join('/') || '.';"
         "  } catch (error) { console.error(`${file}: ${error.message}`); }"
         "} process.stdout.write(JSON.stringify(out));"]


def tsconfig_extends(text: str) -> list[str]:
    """The files a tsconfig JSON/JSONC file extends, as written, read from the tree-sitter `json` tree."""
    try:
        root, said, _ = command_nodes._tree("json", text)
    except LookupError:
        return []
    top = next((part for part in root.named_children if part.type == "object"), None)
    if top is None:
        return []
    fields = {key: value for key, value, _ in command_nodes._pairs(top, said)}
    return command_nodes.json_strings(fields.get("extends"), said)


def _parent(rel: str) -> str:
    return PurePosixPath(rel).parent.as_posix() if "/" in rel else "."


def _join(folder: str, name: str) -> str:
    return posixpath.normpath(name if folder == "." else f"{folder}/{name}")


def commands(context: FactContext) -> list[NativeCommand] | None:
    files = [rel for rel in context.inventory.files
             if PurePosixPath(rel).name.startswith("tsconfig") and rel.endswith(".json")]
    if not files:
        return None
    return [*({"tool": "tsc", "argv": ["tsc", "--showConfig", "-p", PurePosixPath(rel).name], "cwd": _parent(rel),
               "env": {}, "phase": "execute"} for rel in files),
            {"tool": "tsc", "argv": [*BASES, *files], "cwd": ".", "env": {}, "phase": "execute"}]


def _owner(context, rel: str):
    folder = _parent(rel)
    while True:
        for marker, kind in OWNERS:
            if _join(folder, marker) in context.inventory.headers:
                return folder, kind
        if folder == ".":
            return None
        folder = _parent(folder)


def read(context: FactContext, commands: list[NativeCommand], results: list[CommandResult]) -> FactResult | None:
    shown, gaps, bases, said = {}, [], {}, ""
    for command, result in zip(commands, results):
        if command["argv"][:len(BASES)] == BASES:
            try:
                answer = json.loads(result["stdout"]) if result["returncode"] == 0 else None
            except ValueError:
                answer = None
            bases = answer if isinstance(answer, dict) else {}
            said = quoted(result["stderr"] or ("" if bases else result["stdout"]))[-400:]
            continue
        rel = _join(command["cwd"], command["argv"][-1])
        data = None
        if result["returncode"] == 0:
            try:
                data = json.loads(result["stdout"])
            except ValueError:
                pass
        if isinstance(data, dict):
            shown[rel] = data
        else:
            gaps.append({"kind": "model_failed", "path": rel,
                         "detail": f"tsc --showConfig: {quoted(result['stderr'] or result['stdout'])[-400:]}"})
    units: dict[tuple, dict] = {}
    for rel in sorted({_join(c["cwd"], c["argv"][-1]) for c in commands if c["argv"][:len(BASES)] != BASES}):
        owner = _owner(context, rel)
        if owner is None:
            gaps.append({"kind": "config_outside_units", "path": rel,
                         "detail": "no package.json, deno.json or project.json above this tsconfig: no unit holds it"})
            continue
        folder, kind = owner
        unit = units.setdefault(owner, {"root": folder, "kind": kind, "config": {"tsconfig": []}})
        unit["config"]["tsconfig"].append(rel)
    builds, listings = [], []
    for (folder, _), unit in units.items():
        order = unit["config"]["tsconfig"]
        first = [r for r in order if PurePosixPath(r).name == "tsconfig.json" and _parent(r) == folder]
        references = []
        external_refs = []
        for start in first:
            refs_of_start = []
            for reference in (shown.get(start) or {}).get("references") or []:
                ref_path = reference.get("path", "") if isinstance(reference, dict) else ""
                if not isinstance(ref_path, str) or not ref_path:
                    continue
                target = _join(_parent(start), ref_path)
                target = target if target.endswith(".json") else _join(target, "tsconfig.json")
                refs_of_start.append(target)
                if target in order and target not in references:
                    references.append(target)
                elif target not in order and target not in external_refs:
                    external_refs.append(target)
            if refs_of_start:
                builds.append({"root": folder, "runner": CLI[0], "argv": [*CLI, "-b"],
                               "declared_in": f"{start}#references"})
        unit["config"]["tsconfig"] = first + references + sorted(r for r in order if r not in first and r not in references)
        if external_refs:
            unit["config"]["references"] = external_refs
        paths = {}
        for rel in unit["config"]["tsconfig"]:
            options = (shown.get(rel) or {}).get("compilerOptions") or {}
            if not isinstance(options.get("paths"), dict):
                continue
            base = bases.get(rel)
            if not isinstance(base, str):
                gaps.append({"kind": "model_partial", "path": rel,
                             "detail": "TypeScript gave no folder its `paths` resolve from, so its aliases are not "
                                       f"stated{f': {said}' if said else ''}"})
                continue
            for key, targets in options["paths"].items():
                paths.setdefault(key, [_join(base, t) for t in targets if isinstance(t, str)])
        if paths:
            unit["config"]["paths"] = paths

    for rel in sorted(shown):
        if rel not in context.inventory.headers:
            continue
        data = shown[rel]
        name = PurePosixPath(rel).name
        cwd = _parent(rel)
        try:
            lines, partial = command_nodes.json_lines(context.inventory.text(rel) or "{}"), False
        except (ValueError, LookupError):
            lines, partial = {}, True
            gaps.append({"kind": "model_partial", "path": rel,
                         "detail": "JSON declaration lines unavailable for tsconfig."})
        refs = [r.get("path", "") for r in (data.get("references") or []) if isinstance(r, dict) and r.get("path")]
        if refs:
            label = "build" if name == "tsconfig.json" else f"build:{name}"
            argv = [*CLI, "-b"] if name == "tsconfig.json" else [*CLI, "-b", name]
            line = lines.get(("references",)) or 1
            needs = [_join(cwd, p) if p.endswith(".json") else _join(_join(cwd, p), "tsconfig.json") for p in refs]
            node = command_nodes.tool_node(rel, rel, line, label, argv, needs=needs)
        else:
            no_emit = bool((data.get("compilerOptions") or {}).get("noEmit"))
            prefix = "typecheck" if no_emit else "compile"
            label = prefix if name == "tsconfig.json" else f"{prefix}:{name}"
            argv = [*CLI, "--noEmit", "-p", name] if no_emit else [*CLI, "-p", name]
            line = lines.get(("compilerOptions",)) or 1
            node = command_nodes.tool_node(rel, rel, line, label, argv)
        listings.append({"path": rel, "nodes": [{**node, "root": cwd}], "partial": partial})

    builds.sort(key=lambda item: (item["root"], item["declared_in"]))
    facts = {k: v for k, v in (("units", list(units.values())), ("builds", builds), ("command_files", listings)) if v}
    if "units" not in facts:
        facts["units"] = []
    return {"facts": facts, "gaps": gaps}
