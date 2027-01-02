#!/usr/bin/env python3
# /// script
# requires-python = ">=3.12"
# ///
"""The second half of `find_modules`: per-module frameworks, libraries, services and tools from its map and facts.

Reads the stack step's record (`stack_recognition.ensure`: what the project's files show, recognized only by the pinned
stack-analyser release, which reads files and executes nothing of the project, before `find_modules`), then the module
graph and pre-map facts (`packages`, `configured_services`, `services`, `docker_builds`, `excluded`, `toolchains`) without
parsing a manifest again, and gives each module the technologies its files declare; the registry gives each entry's name,
category, type, site and mark. Every concrete, logical and virtual module receives its
languages, toolchains, frameworks, declared libraries (cataloged or not), external services and tools.
`configured_services` preserves Compose and CI declarations, including names and images outside the registry.
For build modules with a native package graph, `resolved_libraries` records the reachable external packages
and their exact versions. A resolved package can be conditional on a target or feature.
An entry with no `declared` sign, only lines of text that mention it, is no module's: it stays in `mentioned` with its
signs. Every sign carries its `source` and the `scan` (the pre-map's `inputs_digest`) that produced it: a successful scan replaces
the signs. A failed scanner can retain previous sites that still exist, labelled with their scan and a
`signs_kept` gap. Host mentions also require the same verified scanner inputs. `checkers` gives the scanner's status
and `gaps` what they could not establish. The process: docs/architecture/steps/03-recognize-stack.md.
"""
from __future__ import annotations

from collections import Counter
import hashlib
import json
from pathlib import Path

from daodan.core.build_units import _family
from daodan.core import confinement
from daodan.core import ecosystems
from daodan.core import graph_algorithms
from daodan.core import mercury
from daodan.core.module_derive import PREMAP_KIND_ECOSYSTEM, package_scopes
from daodan.core.module_inventory import _join
from daodan.core import modules
from daodan.core import premap
from daodan.core import python_manifests
from daodan.core import service_registry
from daodan.core import stack_recognition
from daodan.core import versions
from daodan.core.snapshot_store import inventory_digest, open_snapshot

SCHEMA, FILE = "daodan/technologies/v1", "technologies.json"
MATCHER_VERSION = 24  # Cache identity for recognition and attribution changes within the v1 output format.


def _versions_only(rel: str | None, row: dict) -> bool:
    """A package that stands in the file `rel` only to have its version, and the modules that use it are its `used_in`
    (`service_registry.step1_packages`), not the one holding the file. The file says it of a Gradle version catalog, of
    .NET central package versions and of the SDK versions of global.json, the package's `row` of a pnpm or Yarn catalog
    and of a file that pip takes only as a constraint: it has a `catalog`, takes its version from nowhere else, as a
    request does (`version_from`), and its file does not use it."""
    name = Path(rel or "").name
    return (name.endswith(".versions.toml") or name in ("Directory.Packages.props", "global.json")
            or bool(row.get("catalog")) and not row.get("version_from")
            and rel not in (service_registry._split_declared_in(place)[0] for place in row.get("used_in") or ()))


def module_declaration(sign: dict) -> bool:
    """A sign whose owning module declares the technology. The sign of a package has the `catalog` of a row that only
    gives versions (`derive`)."""
    return (sign.get("strength") == "declared" and bool(sign.get("path"))
            and not (sign.get("sign") == "package" and _versions_only(sign["path"], sign)))


def sites(signs: list[dict]) -> list[dict]:
    """One sign per site of a technology, its kind, file and line: the record keeps each source's sign. A sign without a
    line (the tool reading a file by itself, the name as written) is the site of a line of its file when the file has
    one for this technology (a declaration of the pre-map, the name as it keeps it); in a file with none, each name is a
    site. In the order of kind, file and line, a site with its line before one without."""
    lined = {(sign.get("sign"), sign.get("path")) for sign in signs if sign.get("line")}
    out = {}
    for sign in signs:
        where = (sign.get("sign"), sign.get("path"))
        if sign.get("line") or where not in lined:
            value = sign.get("value") if sign["sign"] == "host" or not sign.get("line") else None
            out.setdefault((*where, sign.get("line"), value), dict(sign))
    return sorted(out.values(), key=lambda s: (s["sign"], s["path"] or "", not s["line"], s["line"] or 0, s["value"]))


def path(manifest: Path) -> Path:
    return Path(manifest).with_name(FILE)


def _inputs(manifest: Path, facts: dict, stack: dict, *, readonly: bool = False):
    """Bind the projection to the graph of these facts, including an unpublished build model."""
    check = modules.graph_state if readonly else modules.ensure_structure
    report = check(manifest, record=facts if "sources" in facts else None)
    if report["state"] != "fresh":
        if readonly:
            return None, "", ".", None
        raise ValueError(f"module graph is {report['state']}: {report.get('reason', '')}")
    try:
        graph = modules.load_graph(Path(report["graph"]))
    except (OSError, ValueError):
        if readonly:
            return None, "", ".", None
        raise
    graph_digest = graph.get("inputs_digest")
    with open_snapshot(manifest) as store:
        root, target = store["root"], store.get("target") or "."
        # The verified stack inputs already bind the complete registry, including local edits.
        value = [inventory_digest(store), graph_digest, root, SCHEMA, MATCHER_VERSION, stack,
                 facts.get("inputs_digest"), facts.get("packages"), facts.get("package_graphs"), facts.get("node_declarations"),
                 # The timestamp schedules the next restore. Only the resulting facts affect the stack.
                 [{k: v for k, v in tree.items() if k != "observed_at"} for tree in facts.get("node_installations", ())]
                 if "node_installations" in facts else None,
                 facts.get("services"), facts.get("configured_services"), facts.get("workspace"),
                 facts.get("docker_builds"), facts.get("excluded"), facts.get("toolchains"), facts.get("units")]
    return hashlib.sha256(json.dumps(value, sort_keys=True).encode("utf-8")).hexdigest(), root, target, graph


def _references(graph: dict, units: list[dict]) -> dict[str, str]:
    """Build module id -> how the pre-map refers to its unit: the unit's name, or its root when no file names it or
    another unit has the same name. A module is the unit of its folder and ecosystem, or the folder's only unit."""
    units = [u for u in units if u["kind"] != "compose-service"]  # a service has no directory of its own
    count, by_root = Counter(u.get("name") for u in units), {}
    for unit in units:
        by_root.setdefault(unit["root"], []).append(unit)
    out = {}
    for module in graph["modules"]:
        if module["provenance"] != "build" or not module.get("members"):
            continue
        here = by_root.get(module["members"][0]["path"], [])
        families = {_family(e) for e in module.get("ecosystems") or ()}
        found = [u for u in here if _family(PREMAP_KIND_ECOSYSTEM.get(u["kind"], "")) in families] or here
        if len(found) == 1:
            out[module["id"]] = found[0]["name"] if found[0].get("name") and count[found[0]["name"]] == 1 \
                else found[0]["root"]
    return out


def _physical_owners(physical: list[dict]) -> dict[str, list[dict]]:
    owners: dict[str, list[dict]] = {}
    for owner in physical:
        if owner.get("manifests"):
            for rel in owner.get("files") or ():
                owners.setdefault(rel, []).append(owner)
    return owners


def _module_files(module: dict, physical: list[dict], *,
                  physical_owners: dict[str, list[dict]] | None = None) -> set[str]:
    files = set(module.get("files") or ()) | set(module.get("manifests") or ())
    if module["provenance"] not in modules.PHYSICAL:
        for ev in module.get("evidence") or ():
            if ev.get("resolved") and ev.get("path"):
                files.add(ev["path"])
        if physical_owners is not None:
            seen_owners: set[int] = set()
            for rel in module.get("files") or ():
                for owner in physical_owners.get(rel, ()):
                    if id(owner) not in seen_owners:
                        seen_owners.add(id(owner))
                        files.update(owner.get("manifests") or ())
        else:
            mod_files = set(module.get("files") or ())
            for owner in physical:
                if not mod_files.isdisjoint(owner.get("files") or ()):
                    files.update(owner.get("manifests") or ())
    return files


def _configured_services(facts: dict, excluded: tuple[str, ...]) -> list[dict]:
    """Service instances as declared, independent of registry membership and of any observed execution."""
    result = []
    for service in [*(facts.get("configured_services") or ()), *(facts.get("services") or ())]:
        site, name = service["declared_in"], service["name"]
        path, line = service_registry.service_site(service)
        if path and not service_registry._is_excluded(path, excluded):
            result.append({"name": name, "path": path, "declared_in": site,
                           **({"line": line} if line else {}),
                           **{key: service[key] for key in ("image", "profiles") if service.get(key)}})
    return sorted(result, key=lambda item: (item["path"], item.get("line", 0), item["declared_in"], item["name"]))


def requirements_of(facts: dict) -> dict[str, tuple]:
    """The requirements files of each Python project's folder, as the pre-map reads them."""
    return {u["root"]: (u.get("config") or {}).get("requirements", ())
            for u in facts.get("units", ()) if u["kind"] == "python-project"}


def owned_files(unit: dict, physical: list[dict], requirements: dict[str, tuple], *,
                physical_owners: dict[str, list[dict]] | None = None) -> set[str]:
    """The files whose declarations are a module's: its own, the requirements of its Python folders and a compose
    service's sites."""
    owned = _module_files(unit, physical, physical_owners=physical_owners)
    if unit["provenance"] == "virtual":
        # The fallback tree contains files of projects whose model has not produced a build module.
        # Keep their declarations at project level until the model supplies an owner. Requirements
        # already have a home from pip includes. The same manifest pair selects the frozen uv model.
        for folder, files in requirements.items():
            if folder not in unit["paths"]:
                owned.difference_update(files)
        for folder in python_manifests.uv_projects(owned, owned):
            if folder not in unit["paths"]:
                owned.difference_update((f"{folder}/pyproject.toml", f"{folder}/uv.lock"))
    for folder in python_roots(unit):
        owned.update(requirements.get(folder, ()))
    if unit["kind"] == "compose-service":
        owned.update(site["path"] for site in unit["evidence"] if site.get("path"))
    return owned


def python_roots(module: dict) -> list[str]:
    """A requirements-only project can live in the virtual source tree. Other colocated builds do not own it."""
    if module["provenance"] == "virtual" or (module["provenance"] == "build" and "python" in module.get("ecosystems", ())):
        return module["paths"]
    return []


def python_environments(facts: dict) -> dict[str, str]:
    """A requirements file can be below the Python run that restores it."""
    return {path: run["root"] or "." for run in premap.python_runs(facts) for path in run["manifests"]}


def python_installed(module: dict, environment: dict, evidence: dict) -> list[dict]:
    """A run owns all its distributions. Nested members see only packages in their own dependency graph."""
    roots = python_roots(module)
    if not roots:
        return []
    shared: dict[str, set[str]] = {}
    for field in ("libraries", "resolved_libraries"):
        for item in evidence.get(field, ()):
            root = item.get("environment_root")
            if root and root not in roots and item["ecosystem"] == "pypi":
                shared.setdefault(root, set()).add(ecosystems.key("pypi", item["name"]))
    return [{"ecosystem": "pypi", "name": name, "version": version,
             "root": root, "source": environment["source"]}
            for root in [*roots, *shared]
            for name, version in sorted(environment["packages"].get(root, {}).items())
            if root not in shared or ecosystems.key("pypi", name) in shared[root]]


def runtime_stack(manifest: Path) -> dict:
    """Overlay Step 4 AI consolidations (`runnable`, `ui.json`) and installed Python evidence
    when reading, keeping raw tool declarations (`technologies`, `libraries`, `resolved_libraries`) intact."""
    record = ensure(manifest)
    packages: dict[str, list[dict]] = {}
    if manifest.with_name("engine-edges.sqlite").is_file():
        from daodan.core import engine_pass
        environment, _, _ = engine_pass.indexed_dependencies(manifest)
        if environment:
            graph = modules.load_graph(modules.graph_name(manifest))
            evidence = {unit["id"]: unit for unit in record["modules"]}
            packages = {m["id"]: python_installed(m, environment, evidence.get(m["id"], {})) for m in graph["modules"]}

    return reviewed_modules(manifest, record, packages)


REVIEW_FIELDS = ("module_category", "module_kind", "surfaces", "runnable", "ui_targets")


def reviewed_modules(manifest: Path, record: dict, packages: dict | None = None) -> dict:
    """Apply saved reviews to a stack or graph without rebuilding either one."""
    import posixpath
    from daodan.core import ui_context
    from daodan.core.delegated_tasks import runnable

    run_rec = runnable.recorded(manifest)
    classified = ({one["id"]: one for one in (run_rec.get("output") or {}).get("modules") or ()
                   if isinstance(one, dict) and one.get("id")}
                  if run_rec.get("state") == "ran" else {})
    ui_rec = ui_context.recorded(manifest)
    ui_by_root: dict[str, list[dict]] = {}
    if ui_rec.get("state") == "ran":
        for target in ui_rec.get("targets") or ():
            if isinstance(target, dict) and target.get("surface") and target.get("kind"):
                root = posixpath.normpath(str(target.get("root") or "."))
                ui_by_root.setdefault(root, []).append({
                    "surface": target["surface"],
                    "kind": target["kind"],
                    "technology": target.get("technology"),
                    "name": target.get("name"),
                    "provenance": "model",
                })

    def enrich(unit: dict) -> dict:
        out = dict(unit)
        installed = packages and packages.get(unit["id"])
        if installed:
            out["installed_libraries"] = [*unit.get("installed_libraries", ()), *installed]
        verdict = classified.get(unit["id"])
        if verdict is not None:
            if verdict.get("category") is not None:
                out["module_category"] = verdict["category"]
            if verdict.get("kind") is not None:
                out["module_kind"] = verdict["kind"]
            if isinstance(verdict.get("surfaces"), list):
                out["surfaces"] = list(verdict["surfaces"])
            if isinstance(verdict.get("runnable"), bool):
                out["runnable"] = verdict["runnable"]
            if isinstance(verdict.get("description"), str) and verdict["description"].strip():
                out["ai_description"] = verdict["description"].strip()
        roots = [posixpath.normpath(str(p or ".")) for p in (unit.get("paths") or ())]
        ui_hits = [item for r in roots for item in ui_by_root.get(r, ())]
        if ui_hits:
            out["ui_targets"] = ui_hits
        return out

    return {**record, **{key: [enrich(unit) for unit in record[key]] for key in ("modules", "units") if key in record}}


def _resolved_libraries(graph: dict, member: int) -> list[dict]:
    """The external packages reachable from a workspace member, including that member's own dev dependencies."""
    nodes = graph["nodes"]
    manifest = nodes[member].get("manifest")
    # Cargo records target conditions on each member's edges, even when they select the same release.
    direct: dict[int, set[str]] = {}
    for edge in nodes[member]["dependencies"]:
        direct.setdefault(edge["to"], set()).add(edge.get("target") or "")

    def needs(index: int) -> list[int]:  # Cargo builds a dependency without that dependency's own development requirements
        return [edge["to"] for edge in nodes[index]["dependencies"] if edge.get("kind") != "dev"]

    result = []
    for index in graph_algorithms.reachable(direct, needs) - {member}:
        node = nodes[index]
        if "manifest" in node or node.get("local"):
            continue
        row = {"ecosystem": graph["ecosystem"], "name": node["name"], "version": node["version"],
               "direct": index in direct, "path": graph["path"],
               **({"declared_in": manifest} if manifest else {}),
               **({"sources": graph["sources"]} if graph.get("sources") else {}),
               **{field: node[field] for field in ("marker", "context", "target") if node.get(field)}}
        if index in direct and "requested_in" in node:
            row["requested_in"] = node["requested_in"]
        for target in direct.get(index, ("",)):
            result.append({**row, "target": target} if target else row)
    return sorted(result, key=lambda row: (not row["direct"], row["name"], row["version"] or "",
                                           row.get("marker", ""), row.get("target", "")))


def merge(found: list[dict], ran: set[str], previous: dict | None, scan: str, exists, registry: dict,
          stack_digest: str) -> tuple[list[dict], list[dict]]:
    """One scanner now owns all signs. Only a failed scan can inherit a previous observation."""
    if "stack-analyser" in ran or found:
        return [{**e, "signs": [{**s, "scan": scan} for s in e["signs"]]} for e in found], []
    known = {entry["id"]: entry for entry in registry["entries"]}
    kept, scans, gaps = {}, set(), []
    for old in [*(previous or {}).get("technologies", ()), *(previous or {}).get("mentioned", ())]:
        for sign in old.get("signs") or ():
            if sign.get("sign") == "host":
                if (not stack_digest or previous.get("stack_digest") != stack_digest
                        or sign.keys() != {"sign", "path", "line", "source", "strength", "value", "scan"}
                        or sign.get("source") != stack_recognition.HOST_SOURCE or sign["strength"] != "mentioned"
                        or type(sign["line"]) is not int or sign["line"] < 1 or not sign["path"]
                        or sign["value"] not in known.get(old["id"], {}).get("hosts", ())):
                    continue
            elif sign.get("source") != "stack-analyser":
                continue
            if not sign.get("path") or exists(sign["path"]):
                kept.setdefault(old["id"], []).append(sign)
                scans.add(sign.get("scan"))
    if kept:
        gaps.append({"kind": "signs_kept", "sources": ["stack-analyser"], "scans": sorted(scans, key=str)})
    return stack_recognition.entries_for(kept, known, gaps), gaps


def _placed(sign: dict, declared: dict, central: dict) -> dict:
    """`sign` with the line where the pre-map declares its package in its file (`declared_in`), when the tool read the
    file without one: the site of the module's technology. With the `catalog` too of a package that the file only gives
    versions of (`_versions_only`)."""
    if sign.get("sign") != "package":
        return sign

    def said(rows):
        return next((what for eco, key, what in rows.get(sign.get("path"), ())
                     if service_registry.package_key(eco, sign["value"]) == key), None)
    return {**sign, **({"line": line} if not sign.get("line") and (line := said(declared)) else {}),
            **({"catalog": catalog} if (catalog := said(central)) else {})}


def _live_file(root: Path, rel: str, left_out: tuple[str, ...]) -> bool:
    if service_registry._is_excluded(rel, left_out):
        return False
    try:
        target = confinement.safe_subpath(root, rel)
    except (OSError, ValueError):
        return False
    return target.is_file() and not target.is_symlink()


def derive(manifest: Path, registry: dict, facts: dict, *, recognized=None, inputs=None) -> dict:
    """The stack record of `manifest` from the registry, the stack step's record and the pre-map's `facts`; the signs of the
    sources the recogniser did not run come from the record beside `manifest`, as it is before this one replaces it
    (`merge`)."""
    if recognized is None:
        recognized = stack_recognition.ensure(manifest, registry)
    digest, root, target, graph = inputs or _inputs(manifest, facts, recognized)
    left_out = stack_recognition._left_out(facts)
    packages = service_registry.package_sites(manifest, facts)
    declared: dict[str, list[tuple[str, str, int]]] = {}  # a file -> (ecosystem, package key, line) the pre-map declares
    given, asked = {}, set()  # the packages a file only gives versions of, with the catalog, and those it asks for
    for eco, pkg_name, pkg_path, pkg_line, declaration in packages:
        if pkg_path:
            site = pkg_path, eco, service_registry.package_key(eco, versions.npm_alias_target(declaration) or pkg_name)
            if pkg_line:
                declared.setdefault(pkg_path, []).append((*site[1:], pkg_line))
            if declaration.get("catalog") and _versions_only(pkg_path, declaration):
                given[site] = declaration["catalog"]
            else:
                asked.add(site)
    central: dict[str, list[tuple[str, str, str]]] = {}  # a file -> (ecosystem, package key, catalog)
    for site, catalog in given.items():
        if site not in asked:
            central.setdefault(site[0], []).append((*site[1:], catalog))
    # The stack's perimeter is the snapshot's; what the pre-map leaves out besides (a submodule) is no sign of the project.
    found = [{**entry, "signs": [_placed(s, declared, central) for s in signs]} for entry in recognized["found"]
             if (signs := [s for s in entry["signs"] if not service_registry._is_excluded(s.get("path"), left_out)])]
    previous = None if recognized.get("ran") else stack_recognition.verified_record(path(manifest), SCHEMA)
    root_path = Path(root)
    merged, kept = merge(found, set(recognized.get("ran") or ()), previous,
                         facts.get("inputs_digest"), registry=registry, stack_digest=recognized["inputs_digest"],
                         exists=lambda rel: _live_file(root_path, rel, left_out))
    entries, mentioned = [], []
    for found in merged:
        entry = {k: v for k, v in found.items() if k != "source"}
        (entries if any(s["strength"] == "declared" for s in entry["signs"]) else mentioned).append(entry)
    entries_by_id = {e["id"]: e for e in entries}
    entry_order = {e["id"]: idx for idx, e in enumerate(entries)}
    configured = _configured_services(facts, left_out)
    configured_by_path: dict[str, list[dict]] = {}
    for service in configured:
        configured_by_path.setdefault(service["path"], []).append(service)
    locked, overridden, sources = {}, {}, {}
    for declaration in facts.get("node_declarations", ()):
        for row in declaration.get("locked", ()):
            if slot := versions.npm_lock_slot(row):
                # Multiple locks for the same request are ambiguous. Never choose by input order.
                locked[slot] = None if slot in locked else (row, declaration.get("sources"))
        sources[_join(declaration["root"], "package.json")] = declaration.get("sources", [])
    roots = {(lock["path"], edge["to"], edge.get("declared_in")) for lock in facts.get("node_lockfiles", ())
             for edge in lock["roots"]}
    for site, rule, row in mercury.overridden(facts):
        # Several selectors can lead to one slot. Keep all rules on the declaration and one release here.
        local = rule["selector"][-1]["name"]
        overridden.setdefault(site, {})[row["path"], row["location"]] = {
            **{k: row[k] for k in ("path", "location", "name", "version", "groups") if k in row},
            "ecosystem": "npm", "direct": (row["path"], row["location"], site) in roots, "role": "override", "declared_in": site,
            **({"alias": local} if local != row["name"] else {}), "sources": sources[site]}
    installations = {(Path(tree["root"]) / "package.json").as_posix(): tree
                     for tree in facts.get("node_installations", ())}
    resolved_members = {}
    for model in facts.get("package_graphs", ()):
        for i, node in enumerate(model["nodes"]):
            if "manifest" in node:
                resolved_members.setdefault(node["manifest"], []).append((model, i))
    requirements = requirements_of(facts)
    environments = python_environments(facts)
    raw_packages = [s for s in packages
                    if s[0] != "docker" and not service_registry._is_excluded(s[2], left_out)]
    known_pkg: dict[tuple[str, str | None], dict] = {}
    known_pypi_pkg: dict[tuple[str, str | None], dict] = {}
    declarations_by_path: dict[str, list[tuple[str, dict]]] = {}
    for entry in entries:
        for sign in entry["signs"]:
            if sign["sign"] == "package":
                known_pkg.setdefault((sign["value"].casefold(), sign["path"]), entry)
                known_pypi_pkg.setdefault((service_registry.package_key("pypi", sign["value"]), sign["path"]), entry)
        for sign in sites(entry["signs"]):
            if module_declaration(sign):
                declarations_by_path.setdefault(sign["path"], []).append((entry["id"], sign))

    physical = [m for m in graph["modules"] if m["provenance"] in modules.PHYSICAL]
    physical_owners = _physical_owners(physical)
    builders: dict[str, set[str]] = {}  # a manifest -> the units built from it
    for owner in physical:
        for rel in owner.get("manifests") or ():
            builders.setdefault(rel, set()).add(owner["id"])
    scoped = package_scopes(physical, facts.get("packages") or ())
    scoped_packages_by_unit: dict[str, list[tuple]] = {}
    unscoped_packages_by_path: dict[str | None, list[tuple]] = {}
    for eco, pkg_name, pkg_path, pkg_line, declaration in raw_packages:
        if _versions_only(pkg_path, declaration) or declaration.get("group") == "tools":  # a program of mise's is no library
            continue
        targets = scoped.get((eco, pkg_name, pkg_path))
        if targets is not None:
            for target_id, scoped_package in targets.items():
                scoped_packages_by_unit.setdefault(target_id, []).append(
                    (eco, pkg_name, pkg_path, pkg_line, declaration, scoped_package))
        else:
            unscoped_packages_by_path.setdefault(pkg_path, []).append(
                (eco, pkg_name, pkg_path, pkg_line, declaration, {}))
    refs = _references(graph, facts.get("units") or [])
    all_modules, units = [], []
    for unit in graph["modules"]:
        name = refs.get(unit["id"], unit["name"])  # the pre-map's reference; the module's names stay aliases
        named = {"id": unit["id"], "name": name,
                 "aliases": sorted({unit["name"], *(unit.get("aliases") or ())} - {name})}
        if unit.get("location") == "external":
            item = {
                **named, "kind": unit["kind"],
                "nature": unit.get("nature", "logical"), "provenance": unit["provenance"],
                "paths": unit["paths"], "languages": {}, "toolchains": [],
                "configured_services": [],
                "frameworks": [], "libraries": [], "services": [], "tools": [], "technologies": [], "technology_evidence": {},
            }
            all_modules.append(item)
            continue
        owned = owned_files(unit, physical, requirements, physical_owners=physical_owners)
        compose = unit["kind"] == "compose-service"
        local = [s for rel in sorted(owned & configured_by_path.keys())
                 for s in configured_by_path[rel] if not compose or s["name"] == unit["name"]]
        images = ({image for s in local if s.get("image")
                   and (image := service_registry.package_key("docker", s["image"]))} if compose else set())
        evidence = {}
        for rel in sorted(owned & declarations_by_path.keys()):
            for ident, sign in declarations_by_path[rel]:
                if (compose and sign["sign"] == "package"
                        and service_registry.package_key("docker", sign["value"]) not in images):
                    continue  # the same file also declares every sibling's image
                if ident not in evidence:
                    evidence[ident] = {"path": rel, **({"line": sign["line"]} if sign.get("line") else {})}
        matched = [entries_by_id[ident] for ident in sorted(evidence, key=entry_order.__getitem__)]
        frameworks = [e["id"] for e in matched if e.get("category") == "framework"]
        services = [e["id"] for e in matched if e.get("category") == "service"]
        tools = [e["id"] for e in matched if e.get("category") == "tool"]
        libraries, pins = {}, {}
        unit_packages = [
            *scoped_packages_by_unit.get(unit["id"], ()),
            *(row for rel in sorted(owned & unscoped_packages_by_path.keys())
              for row in unscoped_packages_by_path[rel]),
        ]
        for eco, pkg_name, pkg_path, pkg_line, declaration, scoped_package in unit_packages:
            version = declaration.get("version")
            package_name = versions.npm_alias_target(declaration)
            key = (eco, service_registry.package_key(eco, pkg_name), premap.package_variant(declaration),
                   pkg_path, declaration.get("group"), declaration.get("target"), declaration.get("alias"),
                   declaration.get("catalog"), version)
            previous = libraries.get(key)
            if previous and not (previous.get("optional") and not scoped_package.get("optional")):
                continue
            registry_name = package_name or pkg_name
            reg_entry = known_pkg.get((registry_name.casefold(), pkg_path)) or known_pkg.get(  # a fork, by the name it takes
                (declaration.get("alias", registry_name).casefold(), pkg_path))
            if reg_entry is None and ecosystems.canonical(eco) == "pypi":
                reg_entry = known_pypi_pkg.get((service_registry.package_key("pypi", registry_name), pkg_path))
            libraries[key] = {
                "ecosystem": eco, "name": pkg_name, "path": pkg_path, "line": pkg_line,
                **({"package_name": package_name} if package_name else {}),
                **{k: declaration[k] for k in ("marker", "sources", "group", "target", "alias", "role",
                                              "catalog", "version_from", "conflicts", "inherited") if declaration.get(k)},
                **{k: scoped_package[k] for k in ("declared_in", "optional") if k in scoped_package},
                **({"version": version} if version else {}),
                **({"id": reg_entry["id"], "title": reg_entry["name"]} if reg_entry else {}),
            }
            if eco == "npm" and (entry := locked.get((pkg_path, pkg_name))):
                pin, sources = entry
                pins[pin["path"], pin["location"]] = {**pin, "ecosystem": eco, "direct": True,
                                            **({"alias": pkg_name} if pin["name"] != pkg_name else {}),
                                            **({"sources": sources} if sources else {})}
        # What the module asks for, then what its dependencies need: who reads a part of the list reads the first ones.
        libs = sorted(libraries.values(), key=lambda x: (x.get("group") == "indirect", x["ecosystem"], x["name"].casefold()))
        item = {
            **named, "kind": unit["kind"],
            "nature": unit.get("nature", "concrete"), "provenance": unit["provenance"],
            "paths": unit["paths"], "languages": unit.get("languages", {}),
            "toolchains": unit.get("toolchains", []),
            "configured_services": local,
            "frameworks": frameworks, "libraries": libs, "services": services, "tools": tools,
            "technologies": [e["id"] for e in matched], "technology_evidence": evidence,
        }
        if unit["provenance"] in modules.PHYSICAL:
            paths = set(unit.get("manifests", ()))
            # An override belongs to the units built from its manifest, whatever their kind (an Nx or Angular project is
            # one). Sharing the folder gives no other unit a part in it, unless no model supplied its owner. A direct
            # declaration at the same slot retains precedence.
            for site in sorted(owned & overridden.keys()):
                if (unit["id"] in builders.get(site, (unit["id"],))
                        and not service_registry._is_excluded(site, left_out)):
                    for key, pin in overridden[site].items():
                        pins.setdefault(key, pin)
            manifests = paths | {lib["path"] for lib in libs if lib["ecosystem"] == "npm"}
            installed = [{"ecosystem": "npm", "source": "npm-installed", "root": tree["root"],
                          "path": rel, "observed_at": tree["observed_at"], **package}
                         for rel in sorted(manifests & installations.keys())
                         if not service_registry._is_excluded(rel, left_out)
                         for tree in [installations[rel]] for package in tree["installed"]]
            if installed:
                item["installed_libraries"] = installed
            for folder in python_roots(unit):
                paths.update(requirements.get(folder, ()))
            resolutions = [member for p in sorted(paths) if not service_registry._is_excluded(p, left_out)
                           for member in resolved_members.get(p, ())]
            if resolutions or pins:
                item["resolved_libraries"] = [*pins.values(), *(row for model, i in resolutions
                                                                  for row in _resolved_libraries(model, i))]
        for library in [*libs, *item.get("resolved_libraries", ())]:
            site = library.get("declared_in") or library["path"]
            if library["ecosystem"] == "pypi" and site in environments and environments[site] != Path(site).parent.as_posix():
                library["environment_root"] = environments[site]
        all_modules.append(item)
        if unit["provenance"] in modules.PHYSICAL:
            units.append(item)
    hints = [{**hint, "scan": facts.get("inputs_digest")} for hint in recognized.get("host_hints", ())
             if not service_registry._is_excluded(hint["path"], left_out)]
    return {"schema": SCHEMA, "manifest": manifest.as_posix(), "root": root, "target": target,
            **({"host_hints": hints} if hints else {}),
            "inputs_digest": digest, "stack_digest": recognized["inputs_digest"],
            "technologies": entries, "mentioned": mentioned, "units": units,
            "configured_services": configured, "image_registries": service_registry.image_registries(facts, left_out),
            "modules": all_modules,
            "checkers": recognized["checkers"], "gaps": [*recognized["gaps"], *kept]}


def _read(manifest: Path, digest: str, installations=()) -> dict | None:
    record = stack_recognition.verified_record(path(manifest), SCHEMA)
    if (record.get("inputs_digest") == digest
            and "checkers" in record and "configured_services" in record):
        # Reuse the attribution but show the time of the latest identical installation in the current view.
        if installations:
            times = {tree["root"]: tree["observed_at"] for tree in installations}
            for group in ("units", "modules"):
                for unit in record.get(group, ()):
                    for library in unit.get("installed_libraries", ()):
                        if library.get("source") == "npm-installed" and library["root"] in times:
                            library["observed_at"] = times[library["root"]]
        return record
    return None


def recorded(manifest: Path) -> dict:
    """The record the stack step last wrote beside `manifest`, as written (`ensure` derives it, this only reads): empty
    when there is none, or not of this schema."""
    try:
        target = path(manifest).absolute()
        confinement.reject_link_chain(target)
        target = target.resolve()
        read = confinement.read_source(target.parent, target, stack_recognition.MAX_RECORD_BYTES)
        if read is None:
            return {"technologies": []}
        record = json.loads(read[1])
    except (OSError, ValueError, RecursionError):
        return {"technologies": []}
    ok = isinstance(record, dict) and record.get("schema") == SCHEMA and isinstance(record.get("technologies"), list)
    return record if ok else {"technologies": []}


def externals(graph: dict, record: dict) -> list[dict]:
    """The services of others by id: the stack step's technologies (`record`) and the external modules of the module
    `graph`. A technology gives its name, kind, type and the files that declare it (`paths`); a module adds the files it
    cites, its own name (`module`, what the links call the node) and its `status`. The brief shows this list and the
    links (`flows._external_nodes`) hold it as nodes."""
    out = {found["id"]: {"id": found["id"], "name": found["name"], "kind": found["kind"],
                         "type": found["type"] or "altro", "from": ["registry"],
                         "paths": sorted({s["path"] for s in found["signs"] if s["strength"] == "declared" and s["path"]})}
           for found in record["technologies"]}
    for module in graph["modules"]:
        if module.get("location") == "external":
            ident = modules.slug(module["name"])
            cited = {str(e.get("path") if isinstance(e, dict) else e).split("#")[0] for e in module.get("evidence", [])}
            entry = out.setdefault(ident, {"id": ident, "name": module["name"], "kind": None, "type": "altro",
                                           "from": [], "paths": []})
            entry.update({"from": sorted({*entry["from"], "modules"}), "paths": sorted({*entry["paths"], *cited}),
                          "module": module["name"], "status": module.get("status")})
    return list(out.values())


def fresh(manifest: Path, *, facts: dict | None = None) -> dict | None:
    """Return the record checked against the current graph, stack and pre-map, without reopening it."""
    manifest = Path(manifest).resolve()
    if not path(manifest).is_file():
        return None
    stack = stack_recognition.fresh(manifest)
    if stack is None:
        return None
    if facts is None:
        try:
            facts = premap.current(manifest)
        except premap.Unavailable:
            return None
    digest = _inputs(manifest, facts, stack, readonly=True)[0]
    return _read(manifest, digest, facts.get("node_installations")) if digest else None


def state(manifest: Path, *, facts: dict | None = None) -> str:
    if fresh(manifest, facts=facts):
        return "fresh"
    return "stale" if path(manifest).is_file() else "missing"


def ensure(manifest: Path, *, facts: dict | None = None, recognized: dict | None = None) -> dict:
    """Refresh the technology projection using supplied facts or an existing, current pre-map."""
    manifest = Path(manifest).resolve()
    if facts is None:
        facts = premap.current(manifest)
    registry = service_registry.load()
    stack = recognized if recognized is not None else stack_recognition.ensure(manifest, registry)
    inputs = _inputs(manifest, facts, stack)
    record = _read(manifest, inputs[0], facts.get("node_installations"))
    if record is None:
        record = derive(manifest, registry, facts, recognized=stack, inputs=inputs)
        stack_recognition.publish_record(path(manifest), record)
    return record
