"""Model JavaScript workspaces with the manager chosen by the project, in Kiri only."""
from __future__ import annotations

import json
import posixpath

from daodan.core import preparation
from daodan.core.build_units import _table
from daodan.core.module_inventory import _join
from daodan.core.premap import npm_lock, npm_start
from daodan.formats import register

# Yarn's own release line chooses the format. Berry emits NDJSON with relative
# dependency paths, Classic emits a single JSON object indexed by package name.
YARN = """case $(corepack yarn --version) in
  1.*) exec corepack yarn --silent workspaces info ;;
  '') exit 1 ;;
  *) exec corepack yarn workspaces list --verbose --json ;;
esac"""
# The restored copy is private to the model. Ask Bun to export its graph without
# installing modules or running lifecycle scripts. Return only workspace identities.
BUN = """bun install --lockfile-only --ignore-scripts --save-text-lockfile >&2 &&
exec bun -e 'const lock = Bun.JSONC.parse(await Bun.file("bun.lock").text());
const members = Object.keys(lock.workspaces);
const links = Object.entries(lock.packages).filter(([, p]) =>
  typeof p[0] === "string" && p[0].includes("@workspace:")).map(([name]) => name);
console.log(JSON.stringify({members, links}))'"""
PNPM_LIST = ["list", "--depth", "-1", "--json"]
PROBES = {"yarn": ["sh", "-c", YARN], "bun": ["sh", "-c", BUN],
          "pnpm": ["corepack", "pnpm", "--recursive", *PNPM_LIST]}


def scopes(inventory, documents):
    """Choose one manager per nearest root. Never ask npm to interpret another manager's lock."""
    if getattr(inventory, "_node_documents", None) is documents:
        return inventory._node_scopes
    named = npm_start.named(documents)
    native, ordinary = {}, []
    for folder in sorted(documents, key=lambda f: (f.count("/"), f)):
        root, manager = npm_start.scope(folder, inventory, named)
        if manager == "npm":
            ordinary.append(folder)
        else:
            native.setdefault((root, manager), []).append(folder)
    inventory._node_documents = documents
    inventory._node_scopes = ordinary, native
    return ordinary, native


def command(root, manager, *, workspace=True):
    env = {"DAODAN_WORKSPACE": manager, "COREPACK_ENABLE_DOWNLOAD_PROMPT": "0",
           "PATH": f"{preparation.T}/corepack/bin:{preparation.T}/bun/bin:{preparation.PATH}"}
    # A pnpm lock or version pin can belong to a single project. Recursive discovery
    # outside a declared workspace also visits unrelated nested packages.
    argv = ["corepack", "pnpm", *PNPM_LIST] if manager == "pnpm" and not workspace else PROBES[manager]
    return {"tool": "npm", "cwd": root, "phase": "prepare", "env": env, "argv": argv}


SCRIPT_LANGUAGES = {"javascript", "typescript", "jsx", "tsx"}
PROJECT_FILES = {"pnpm": "pnpm-workspace.yaml", "javascript": register.sources("javascript"),
                 "typescript": register.sources("typescript")}


def independent(context, documents, unlisted, failed):
    """Workspace lists cannot identify independent packages outside their scope.

    Require a dependency declaration and source owned by the nearest package. After a
    failed probe, accept only an independently locked root with a script or public entry.
    A local request can remain unresolved even when npm-start identifies an app.
    No membership, effective manager or links follow from this structural evidence.
    """
    if not unlisted and not failed:
        return []
    inventory = context.inventory
    starts = {row.get("root") for row in context.stated.get("starts", ()) if row.get("mode") in npm_start.MODES}
    candidates = set()
    for path in unlisted | failed:
        doc = documents[path]
        if "workspaces" in doc or _join(path, "pnpm-workspace.yaml") in inventory.headers:
            continue
        scripts = _table(doc.get("scripts"))
        if path in failed and not (any(isinstance(s, str) and s.strip() for s in scripts.values())
                                   or doc.get("exports") or doc.get("bin")):
            continue
        specs = [spec for _, _, spec in npm_lock.dependencies(doc)]
        build = scripts.get("build")
        app = path in starts and isinstance(build, str) and build.strip()
        if specs and (app or not any(spec.startswith("workspace:") for spec in specs)):
            candidates.add(path)
    if not candidates:
        return []
    owned = set()
    for file, header in inventory.headers.items():
        if header.get("language") not in SCRIPT_LANGUAGES:
            continue
        folder = posixpath.dirname(file) or "."
        while folder not in documents and folder != ".":
            folder = posixpath.dirname(folder) or "."
        if folder in candidates:
            owned.add(folder)
            if owned == candidates:
                break
    return sorted(owned)


def _yarn(text):
    try:
        document = json.loads(text)
    except json.JSONDecodeError:
        rows = [json.loads(line) for line in text.splitlines() if line.strip()]
    else:
        if not isinstance(document, dict):
            raise ValueError("invalid Yarn model")
        if not isinstance(document.get("location"), str):
            return {entry["location"]: [document[dep]["location"] for dep in entry["workspaceDependencies"]]
                    for entry in document.values()}
        rows = [document]
    return {entry["location"]: entry["workspaceDependencies"] for entry in rows}


def _pnpm(text, base, root, inventory, manifests):
    if not base:
        raise ValueError("missing container root")
    here = posixpath.join(base, root)
    members = {posixpath.relpath(row["path"], here): [] for row in json.loads(text)}
    importers = npm_lock.pnpm_importers(inventory, root)
    for folder, links in members.items():
        importer = _table(importers.get(folder))
        for field in npm_lock.DECLARED:
            for name, dep in _table(importer.get(field)).items():
                version = dep.get("version") if isinstance(dep, dict) else dep
                if isinstance(version, str) and version.startswith("link:"):
                    target = posixpath.normpath(posixpath.join(folder, version.removeprefix("link:")))
                    # A stale link for a different request cannot prove this dependency.
                    if target in members and manifests.get(_join(root, target), {}).get("name") == name:
                        links.append(target)
    return members


def read(command, answer, manifests, inventory):
    """Return only exact inventoried paths and unique, confirmed local links. Never echo tool diagnostics."""
    manager, root = command["env"]["DAODAN_WORKSPACE"], command["cwd"]
    if answer.get("returncode") != 0:
        raise ValueError("manager unavailable")
    text = answer["stdout"]
    if manager == "yarn":
        raw = _yarn(text)
    elif manager == "pnpm":
        raw = _pnpm(text, answer.get("root"), root, inventory, manifests)
        if "--recursive" not in command["argv"] and set(raw) != {"."}:
            raise ValueError("unexpected pnpm project scope")
    else:
        lock = json.loads(text)
        raw = {path or ".": [] for path in lock["members"]}
    if not raw:
        raise ValueError("empty workspace")
    if root in manifests:
        raw.setdefault(".", [])
    paths, names, gaps = {}, {}, []
    for relative in raw:
        if (not isinstance(relative, str) or relative.startswith("/")
                or posixpath.normpath(relative) != relative or ".." in relative.split("/")):
            raise ValueError("unavailable member")
        path = _join(root, relative)
        if path not in manifests:
            gaps.append({"kind": "model_partial", "path": path,
                         "detail": f"{manager} listed a member outside this workspace's readable manifests."})
            continue
        paths[relative] = path
        name = manifests[path].get("name")
        if name:
            if not isinstance(name, str):
                raise ValueError("invalid workspace name")
            # The manager identifies members by path. The graph resolves dependencies by
            # name, so only that name becomes ineligible when two paths share it.
            names[name] = None if name in names else path
    if not paths:
        raise ValueError("unavailable member")
    members = {}
    bun_links = set(lock["links"]) if manager == "bun" else set()
    for relative, edges in raw.items():
        if relative not in paths:
            continue
        path = paths[relative]
        own = manifests[path].get("name")
        if own and names[own] is None:
            gaps.append({"kind": "model_partial", "path": path,
                         "detail": f"{manager} listed multiple packages with this name. Name-based links are ambiguous."})
        targets = {manifests[paths[dep]].get("name") for dep in edges if dep in paths}
        declared = list(npm_lock.dependencies(manifests[path]))
        explicit = {name for _, name, spec in declared if spec.startswith("workspace:")}
        targets.update(explicit & bun_links)
        links = {name for _, name, spec in declared if name in targets and names.get(name) not in (None, path)
                 and not npm_lock.is_alias(spec)}
        if len(links) < len(set(edges)) or explicit - links:
            gaps.append({"kind": "model_partial", "path": path,
                         "detail": f"{manager} did not confirm every local dependency. Check the workspace and lock."})
        members[path] = sorted(links)
    for folder in sorted(manifests.keys() - members.keys()):
        gaps.append({"kind": "model_partial", "path": folder,
                     "detail": f"{manager} did not list this package. Check workspace scope and exclusions."})
    return members, gaps
