"""Ask the project manager for workspace units and links in Kiri.

npm query models ordinary npm packages in one process. Each distinct pnpm, Yarn or Bun root
gets one manager-specific probe (node_workspaces). npm-package-arg only decodes hosted Git names, and npm's config
says which registry a project's .npmrc sets for every package or for a scope.
Keep manifest entry files relative to the project, even when they name missing build output.
Only a script confirmed in the model supplies a corroborated command node.
"""
from __future__ import annotations

import json
import posixpath

from daodan.core.analysis_services import CommandResult, FactContext, FactResult, NativeCommand, quoted

from daodan.core import preparation
from daodan.core.premap import node_workspaces, npm_lock, npm_start
from daodan.core.premap.origins import EVERY, origin, registries, stated
from daodan.formats import register

NAME, VERSION, RANK = "npm", "bundled with Node", "model"  # the version that answers (`npm --version`) labels the facts
CACHE_KEYS = ("npm-registry-aliases-v2", "npm-command-files-v2", "npm-manager-gaps-v1", "npm-workspace-roots-v4",
              "npm-package-origins-v2")
COMMAND_NODES = True
COMMAND_MANIFESTS = ("package.json",)
# The sources are the files a package's entries name (`_usable_entry`).
PROJECT_FILES = {"npm": COMMAND_MANIFESTS, "pnpm": "pnpm-workspace.yaml", "javascript": register.sources("javascript"),
                 "typescript": register.sources("typescript")}
MODEL_FACETS = ("units", "workspace")
QUERY = ["npm", "query", ":root, .workspace"]
# The packages a `file:` dependency links to a folder of the project: outside any workspace npm lists them
# only here, and an edge to one is an edge between units.
LINKS = ["npm", "query", ":link", "--package-lock-only"]
QUERIES = {"lock": [*QUERY, "--package-lock-only"], "tree": QUERY, "links": LINKS}
NPM = f"{preparation.T}/node/lib/node_modules/npm"  # the npm of the pinned Node, the one `npm` runs
# npm answers a folder from the tree of its workspace's root, which npm's config names as `npm query` there does
# (`loadLocalPrefix`, with `@npmcli/map-workspaces`): `QUERIES` run once for each root, in its first folder (parents
# first: the root's own), and each other folder of the root prints that folder. A query's code is the one the runner's
# shell records for a command (`container.command_lines`): 128 + the number of the signal that ended it (137, the
# memory limit's kill: `premap._killed`), 127 where it did not start. `{folder: {query: {returncode, stdout, stderr}} |
# folder}`.
MODEL = ["node", "-e",
         "const { spawnSync } = require('node:child_process'), path = require('node:path'),"
         " { signals } = require('node:os').constants;"
         f"const Config = require('{NPM}/node_modules/@npmcli/config');"
         f"const {{ definitions, flatten, shorthands }} = require('{NPM}/node_modules/@npmcli/config/lib/definitions');"
         f"const queries = Object.entries({json.dumps(QUERIES)});"
         "(async () => {"
         "  const out = {}, asked = new Map();"
         "  for (const folder of process.argv.slice(1)) {"
         f"    const config = new Config({{ npmPath: '{NPM}', definitions, flatten, shorthands, argv: [],"
         "      cwd: path.resolve(folder) });"
         "    const prefix = await config.loadLocalPrefix().then(() => config.localPrefix, () => null);"
         "    if (asked.has(prefix)) { out[folder] = asked.get(prefix); continue; }"
         "    if (prefix) asked.set(prefix, folder);"
         "    out[folder] = Object.fromEntries(queries.map(([query, [command, ...args]]) => {"
         "      const { status, signal, stdout, stderr, error } = spawnSync(command, args, { cwd: folder,"
         "        encoding: 'utf8', maxBuffer: Infinity });"
         "      return [query, { returncode: signal ? 128 + signals[signal] : status ?? 127, stdout: stdout || '',"
         "        stderr: error ? error.message : stderr }];"
         "    }));"
         "  }"
         "  process.stdout.write(JSON.stringify(out));"
         "})();"]
# npm query returns Git shorthands as written. Use the same npm-package-arg npm installs with the pinned Node.
# The registries of a project's .npmrc come from npm's own config, which reads the workspace root's in a member: the root
# alone states them, for the folders inside it.
# `[[package, "@scope/" or "*", origin]]`, an origin with no path or credentials.
ORIGINS = ["node", "-e",
           f"const npa = require('{NPM}/node_modules/npm-package-arg'),"
           f" Config = require('{NPM}/node_modules/@npmcli/config');"
           f"const {{ definitions, flatten, shorthands }} = require('{NPM}/node_modules/@npmcli/config/lib/definitions');"
           "const pkg = JSON.parse(require('node:fs').readFileSync('package.json', 'utf8'));"
           "const origins = [];"
           f"for (const group of {json.dumps(npm_lock.DECLARED)}) "
           "for (const [name, spec] of Object.entries(pkg[group] || {})) {"
           "  if (typeof spec !== 'string') continue;"
           "  let arg; try { arg = npa.resolve(name, spec); } catch { continue; }"
           "  if (arg.hosted) origins.push([name, 'https://' + arg.hosted.domain]);"
           "}"
           "(async () => {"
           f"  const config = new Config({{ npmPath: '{NPM}', definitions, flatten, shorthands, argv: [],"
           "    cwd: process.cwd() });"
           "  await config.load();"
           "  const own = config.localPrefix === process.cwd() ? config.data.get('project').data : {};"
           "  for (const [key, url] of Object.entries(own)) {"
           f"    const packages = key === 'registry' ? '{EVERY}' : key.endsWith(':registry') && key.slice(0, -9) + '/';"
           "    if (packages && URL.canParse(url)) origins.push([packages, new URL(url).origin]);"
           "  }"
           "  process.stdout.write(JSON.stringify(origins));"
           "})();"]


def _join(folder: str, name: str) -> str:
    value = posixpath.normpath(name if folder == "." else f"{folder}/{name}")
    return "." if value in ("", ".") else value


def commands(context: FactContext) -> list[NativeCommand] | None:
    manifests = npm_lock.manifests(context)
    ordinary, native = node_workspaces.scopes(context.inventory, manifests)
    env = {"npm_config_update_notifier": "false"}
    batch = []
    if ordinary:
        batch.extend([{"tool": "npm", "argv": ["npm", "--version"], "cwd": ".", "env": env, "phase": "execute"},
                      {"tool": "npm", "argv": [*MODEL, *ordinary], "cwd": ".", "env": env, "phase": "execute"}])
    for root, manager in native:
        if manager in node_workspaces.PROBES:
            workspace = _join(root, "pnpm-workspace.yaml") in context.inventory.headers
            batch.append(node_workspaces.command(root, manager, workspace=workspace))
    batch.extend({"tool": "npm", "argv": ORIGINS, "cwd": folder, "env": env, "phase": "execute"}
                 for folder in sorted(manifests)
                 if npm_lock.needs_host_parser(manifests[folder]) or (context.root / folder / ".npmrc").is_file())
    return batch or None


def _strings(value) -> list[str]:
    if isinstance(value, str):
        return [value]
    if isinstance(value, dict):
        return [s for inner in value.values() for s in _strings(inner)]
    if isinstance(value, list):
        return [s for inner in value for s in _strings(inner)]
    return []


def _entries(node: dict, root: str) -> list[str]:
    declared = [*_strings(node.get("main")), *_strings(node.get("module")), *_strings(node.get("bin")),
                *_strings(node.get("exports"))]
    if isinstance(node.get("browser"), str):
        declared.append(node["browser"])
    return sorted({_join(root, path) for path in declared if not path.startswith(("http:", "https:"))})


def _unit(node, root):
    unit = {"name": node.get("name"), "kind": "npm-package", "root": root,
            "manifest": _join(root, "package.json")}
    if entries := _entries(node, root):
        unit["config"] = {"entry_files": entries}
    return unit


def _usable_entry(inventory, entries):
    """A public source entry is stronger evidence than an unrelated script beside it.

    Check only entries already in the inventory. Build outputs can still be absent.
    The package manager lists paths without parsing the files they expose.
    """
    from daodan.core import manifest_syntax

    present = False
    for path in entries:
        language = inventory.headers.get(path, {}).get("language")
        if language not in node_workspaces.SCRIPT_LANGUAGES:
            continue
        present = True
        text = inventory.text(path)
        try:
            manifest_syntax.tree(language, text)
        except ValueError:
            continue
        return True
    return not present


def _json(result):
    """What a command printed, or None when it gave nothing."""
    try:
        return json.loads(result["stdout"]) if result and result["returncode"] == 0 else None
    except ValueError:
        return None


def _nodes(result) -> list | None:
    """npm's answer, or None when the command gave none."""
    nodes = _json(result)
    return nodes if isinstance(nodes, list) else None


def _local(nodes: list) -> list[dict]:
    """The nodes that are folders of the project, not installed packages."""
    return [n for n in nodes if isinstance(n, dict) and "node_modules/" not in f"/{n.get('location', '')}/"]


def _scripts(context, node: dict, root: str, manifest: dict, managers: dict) -> dict | None:
    from daodan.core.premap import command_nodes

    scripts, reported = manifest.get("scripts"), node.get("scripts")
    if not isinstance(scripts, dict) or not isinstance(reported, dict) or not reported:
        return None
    rel = _join(root, "package.json")
    manager = npm_start.runner(root, context.inventory, managers)
    declared, _, gaps = command_nodes.read(rel, context.inventory.text(rel), npm=manager)
    nodes = [command_nodes.tool_node(rel, rel, item["line"], item["name"], item["call"], declared=item)
             for item in declared if item["name"] in reported and reported[item["name"]] == scripts.get(item["name"])]
    return {"path": rel, "nodes": nodes, "partial": bool(gaps) or len(nodes) != len(declared)
            or len(nodes) != len(reported)}


def read(context: FactContext, commands: list[NativeCommand], results: list[CommandResult]) -> FactResult | None:
    from daodan.core import premap

    manifests = npm_lock.manifests(context)
    managers = npm_start.named(manifests)
    answers: dict[str, dict | str] = {}
    version = None
    declarations, statements, gaps, base = [], [], [], None
    units, workspaces, command_files, covered = [], [], [], set()
    _, native = node_workspaces.scopes(context.inventory, manifests)
    other_roots = {path for paths in native.values() for path in paths}
    unlisted, failed = set(), set()
    for command, result in zip(commands, results):
        if command["argv"] == ["npm", "--version"]:
            version = result["stdout"].strip() if result["returncode"] == 0 else None
            continue
        manager = command.get("env", {}).get("DAODAN_WORKSPACE")
        if manager:
            root = command["cwd"]
            group = {path: manifests[path] for path in native.get((root, manager), ())}
            try:
                members, missing = node_workspaces.read(command, result, group, context.inventory)
            except (KeyError, TypeError, ValueError, RecursionError, AttributeError):
                if len(group) == 1 and root in group and npm_start.locked_manager(root, context.inventory) == manager:
                    failed.add(root)
                gaps.extend({"kind": "model_failed", "path": folder,
                             "detail": f"{manager} workspace model unavailable. Check the manager and lockfile."}
                            for folder in group)
                continue
            gaps.extend(missing)
            unlisted.update(group.keys() - members.keys())
            for path, links in members.items():
                unit = _unit(manifests[path], path)
                unit.update(manager=manager, depends_on=links)
                units.append(unit)
            covered.update(members)
            children = sorted(set(members) - {root})
            if children:
                yaml = _join(root, "pnpm-workspace.yaml")
                manifest = yaml if manager == "pnpm" and yaml in context.inventory.headers else _join(root, "package.json")
                workspaces.append({"tool": manager, "root": root, "manifest": manifest, "members": children})
            continue
        if command["argv"] == ORIGINS:
            origins = _nodes(result)
            if origins is None:
                gaps.append({"kind": "model_partial", "path": _join(command["cwd"], "package.json"),
                             "detail": "npm-package-arg could not resolve hosted Git names, or npm's config a .npmrc. "
                                       "Check the dependencies and retry with the bundled Node in the container."})
            elif origins:
                pairs = [(name, origin(url)) for name, url in origins]
                declarations.append({"root": command["cwd"], **registries(pairs)})
                statements += stated("npm", command["cwd"], pairs)
            continue
        said, base = _json(result), result.get("root")  # `MODEL`
        if isinstance(said, dict):
            answers = said
            # A query the run's memory limit killed: the gap of a killed command, on each folder it is the answer of.
            asked = [(folder, query, answer) for folder, own in said.items()
                     for query, answer in (own if isinstance(own, dict) else said[own]).items()]
            gaps += premap._killed([{"tool": "npm", "argv": QUERIES[q], "cwd": folder} for folder, q, _ in asked],
                                   [{**answer, "memory": result.get("memory")} for _, _, answer in asked])
        else:
            stderr = quoted(result["stderr"])[-400:]
            gaps += [{"kind": "model_failed", "path": folder, "detail": f"npm's config and npm query did not answer. "
                      f"Check the bundled npm and retry. {stderr}"} for folder in command["argv"][len(MODEL):]]
    for folder in sorted(answers, key=lambda f: (f.count("/"), f)):
        if folder in covered:
            continue
        # A folder of a root `MODEL` asked elsewhere: npm answers it from that tree, which then lists no package here.
        said = answers[folder] if isinstance(answers[folder], dict) else None
        nodes, mode = None, None
        for mode in ("lock", "tree") if said else ():
            result = said.get(mode)
            nodes = _nodes(result)
            if nodes and _local(nodes):
                break
        if not nodes or not _local(nodes):
            asked = said or answers[answers[folder]]
            stderr = "; ".join(quoted(asked[m]["stderr"])[-200:] for m in ("lock", "tree"))
            gaps.append({"kind": "model_failed", "path": folder,
                         "detail": f"npm query returned no local package. Check package.json and retry. {stderr}"})
            continue

        def place(node: dict) -> str:
            """The node's folder: npm answers for the whole workspace even from a member's folder."""
            if base and isinstance(node.get("path"), str):
                value = posixpath.relpath(node["path"], base)
                return "." if value in ("", ".") else value
            return _join(folder, node.get("location") or ".")

        # Without the lockfile nothing is installed: npm then links no workspace, so it states no member and no
        # edge between units (silence there would read as "none"). The same holds for the edges when the links
        # did not answer.
        locked = mode == "lock"
        local = _local(nodes)
        linked = _nodes(answers[folder].get("links")) if locked else None
        names = {n.get("name") for n in local + _local(linked or []) if n.get("name")}
        for node in local:
            root = place(node)
            if root in covered or root in other_roots:
                continue
            covered.add(root)
            unit = _unit(node, root)
            if linked is not None:
                unit["depends_on"] = sorted({dep for _, dep, spec in npm_lock.dependencies(node)
                                             if dep in names and not npm_lock.is_alias(spec)})
            units.append(unit)
            if root in manifests:
                listing = _scripts(context, node, root, manifests[root], managers)
                if listing is not None:
                    command_files.append(listing)
        if locked and linked is None:
            gaps.append({"kind": "model_partial", "path": folder,
                         "detail": "npm query :link did not answer. Check the lockfile and retry to get local links."})
        manager = npm_start.runner(folder, context.inventory, managers)
        specs = [spec for _, _, spec in npm_lock.dependencies(manifests.get(folder, {}))]
        # `workspace:` is no npm protocol: with no lockfile or packageManager naming it, the manager is another one
        if manager == "npm" and any(spec.startswith("workspace:") for spec in specs):
            manager = "another package manager (pnpm, Yarn or Bun), as its workspace: links say,"
        other = f"{manager} manages this folder, and npm query reads neither its lockfile nor its workspace"
        if not locked and any(spec.startswith(("file:", "link:", "workspace:")) for spec in specs):
            gaps.append({"kind": "model_partial", "path": folder, "detail": (
                f"{other}: the local links (file:, link:, workspace:) between units are not read." if manager != "npm"
                else "npm query could not resolve local links. Supply the package lockfile and retry.")})
        root_node = next((n for n in local if not n.get("location")), None)
        if root_node is None or not root_node.get("workspaces"):
            continue
        top = place(root_node)
        if not locked:
            gaps.append({"kind": "model_partial", "path": top, "detail": (
                f"{other}: its members and the links between them are not read." if manager != "npm"
                else "npm query answered without the lockfile. Supply it to resolve workspace members.")})
        elif not any(w["root"] == top for w in workspaces):
            workspaces.append({"tool": "npm", "root": top,
                               "members": sorted(place(n) for n in local if n.get("location") and place(n) not in other_roots)})
    for folder in node_workspaces.independent(context, manifests, unlisted, failed):
        unit = _unit(manifests[folder], folder)
        if not _usable_entry(context.inventory, unit.get("config", {}).get("entry_files", ())):
            continue  # retain the manager's gap and all source files
        unit.setdefault("config", {})["independent"] = True
        units.append(unit)
    facts = {"units": units, "workspace": workspaces, "command_files": command_files}
    if declarations:
        facts["node_declarations"] = declarations
    if statements:
        facts["package_origins"] = statements
    if native:
        version = "+".join(([version] if version else []) + sorted({m for _, m in native if m in node_workspaces.PROBES}))
    return {"version": version, "facts": facts, "gaps": gaps}
