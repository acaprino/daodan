"""Derivation of the module graph from one snapshot: build units merged per
directory, declared and proposed modules verified, identities, file ownership
and the edges between modules. Deterministic for the same inputs.

A module's `nature` (NATURES) is how concrete it is, not the nature of a node of the map (`node_model.NATURES`,
derived): the envelope turns it into `concrete` (`node_model.concrete`). It keeps its name because renaming it touches
the cache and a dozen tests with no new reader."""
from __future__ import annotations

import json
from pathlib import Path, PurePosixPath

from daodan.core import ecosystems, snapshot
from daodan.core.build_units import ECOSYSTEMS, _dependency_name, _family, _read_units
from daodan.core.module_inventory import EMPTY_DIRECTORY, _Inventory, _digest, _dirname, _is_address, _join, slug
from daodan.core.paths import holders, inside
from daodan.core.module_records import DECLARED_FILE, _evidence, _member, load_ledger, validate_modules
from daodan.core.snapshot_store import logical_digest
from daodan.formats import register

SCHEMA = "daodan/module-graph/v1"
PROVENANCES = ("build", "declared", "proposed", "virtual")
PHYSICAL = ("build", "virtual")
NATURES = ("concrete", "logical", "virtual")
STATUSES = ("confirmed", "inferred", "incomplete")
MAX_EDGE_EVIDENCE = 20
OUTSIDE = "outside the project"  # what a gap says in the place of an address (`_is_address`)
VIRTUAL_BUILD_KINDS = frozenset({"go-workspace", "stack-workspace", "pnpm-workspace",
                                 "lerna-workspace", "melos-workspace", "angular-workspace", "workspace-member",
                                 "gradle-build"})
WORKSPACE_PACKAGE_KINDS = frozenset({"cargo-workspace", "uv-workspace", "npm-workspace", "deno-workspace",
                                     "dart-workspace"})
ECOSYSTEM_TOOLS: dict[str, tuple[str, ...]] = {
    "npm": ("npm", "node"), "pnpm": ("pnpm", "node"), "lerna": ("npm", "node"), "nx": ("nx", "node"),
    "angular": ("npm", "node"), "deno": ("deno",), "python": ("python",), "cargo": ("cargo", "rust"),
    "go": ("go",), "maven": ("maven", "java"), "gradle": ("gradle", "java"), "sbt": ("sbt", "scala", "java"),
    "dotnet": ("dotnet",), "msbuild": ("msbuild",), "composer": ("composer", "php"),
    "bundler": ("bundler", "ruby"), "rubygems": ("rubygems", "ruby"), "pub": ("pub", "dart"),
    "melos": ("melos", "dart"), "swiftpm": ("swift",), "mix": ("mix", "elixir"), "cmake": ("cmake",),
    "meson": ("meson",), "bazel": ("bazel",), "make": ("make",), "autotools": ("autotools",), "ant": ("ant", "java"),
    "cabal": ("cabal", "ghc"), "stack": ("stack", "ghc"), "terraform": ("terraform",), "zig": ("zig",),
    "julia": ("julia",), "dune": ("dune", "ocaml"), "buf": ("buf",),
}
JVM_TOOLS = ("java", "kotlin", "scala", "gradle", "maven", "android-sdk", "android-build-tools")
INHERITED_TOOLS: dict[str, tuple[str, ...]] = {  # per family, the other tools a module takes from an enclosing folder
    "gradle": JVM_TOOLS, "maven": JVM_TOOLS, "dotnet": ("dotnet", "dotnet-target", "c#"),
    "npm": ("node", "npm", "pnpm", "yarn", "bun", "typescript"), "python": ("uv",),
}
LANGUAGE_TOOLS: dict[str, str] = {
    "python": "python", "javascript": "node", "typescript": "typescript", "tsx": "typescript", "jsx": "node",
    "rust": "rust", "go": "go", "java": "java", "kotlin": "kotlin", "scala": "scala", "csharp": "c#",
    "c": "c", "cpp": "c++", "ruby": "ruby", "php": "php", "swift": "swift", "dart": "dart", "elixir": "elixir",
}
PREMAP_KIND_ECOSYSTEM: dict[str, str] = {
    "npm-package": "npm", "deno-project": "deno", "angular-project": "angular", "nx-project": "nx",
    "python-project": "python", "cargo-crate": "cargo", "go-module": "go", "maven-module": "maven",
    "gradle-project": "gradle", "sbt-project": "sbt", "ant-project": "ant", "dotnet-project": "dotnet",
    "msbuild-project": "msbuild",
    "clojure-project": "clojure",
    "cmake-project": "cmake", "cmake-target": "cmake", "meson-target": "meson", "bazel-target": "bazel", "bazel-module": "bazel",
    "make-target": "make", "autotools-project": "autotools", "composer-package": "composer", "gem": "rubygems",
    "bundler-project": "bundler", "pub-package": "pub", "swift-package": "swiftpm", "mix-project": "mix",
    "cabal-package": "cabal", "dune-project": "dune", "zig-package": "zig", "julia-package": "julia",
    "terraform-module": "terraform", "buf-module": "buf", "compose-service": "docker-compose",
}


def _is_runtime_file(rel: str) -> bool:
    name = PurePosixPath(rel).name
    return (name == "Dockerfile" or name.endswith(".Dockerfile")
            or (name.startswith(("docker-compose", "compose")) and name.endswith((".yml", ".yaml")))
            or (name.startswith("requirements") and name.endswith(".txt")))


def _build_nature(kinds: list[str], named: bool) -> str:
    kind_set = set(kinds)
    if kind_set <= VIRTUAL_BUILD_KINDS:
        return "virtual"
    if not named and kind_set <= (VIRTUAL_BUILD_KINDS | WORKSPACE_PACKAGE_KINDS):
        return "virtual"
    return "concrete"


def _module_languages(headers: dict, files: list[str], excluded_paths: list[str] = (),
                      manifests: set[str] = frozenset()) -> dict[str, int]:
    counts: dict[str, int] = {}
    for rel in files:
        if rel in manifests or any(inside(rel, ex) for ex in excluded_paths):
            continue
        lang = (headers.get(rel) or {}).get("language")
        if lang:
            key = "html" if lang == "markup" else lang
            counts[key] = counts.get(key, 0) + 1
    return dict(sorted(counts.items()))


def _baseline_tools(module: dict) -> list[tuple[str, str | None]]:
    """(tool, default_declared_in) required by a module's ecosystems, languages and runtime files."""
    if module.get("location") == "external":
        return []
    manifest = module["manifests"][0] if module.get("manifests") else (module["files"][0] if module.get("files") else None)
    found: dict[str, str | None] = {}
    for eco in module.get("ecosystems") or ():
        for tool in ECOSYSTEM_TOOLS.get(eco, ()):
            found.setdefault(tool, manifest)
    for lang in module.get("languages") or {}:
        if lang in LANGUAGE_TOOLS:
            found.setdefault(LANGUAGE_TOOLS[lang], manifest)
    for rel in module.get("files") or ():
        name = PurePosixPath(rel).name
        if name == "Dockerfile" or name.endswith(".Dockerfile") or (
                name.startswith(("docker-compose", "compose")) and name.endswith((".yml", ".yaml"))):
            found.setdefault("docker", rel)
    return list(found.items())


def attach_toolchains(modules: list[dict], stated: list[dict] = ()) -> None:
    """Resolve and attach `toolchains` to each module, inheriting from enclosing build/workspace roots."""
    from daodan.core.preparation.base import imaged, project_first, released, stated_for

    physical_roots = sorted({m["members"][0]["path"] for m in modules if m["provenance"] in PHYSICAL and m["members"]},
                            key=lambda d: (-1 if d == "." else len(d)), reverse=True)

    def owner_dir(item: dict, rel_file: str) -> str:
        if "/wrapper/" in f"/{rel_file}":  # gradle/wrapper/... or .mvn/wrapper/... speaks for the root above it
            prefix = rel_file.split("gradle/wrapper/", 1)[0] if "gradle/wrapper/" in rel_file else rel_file.split(".mvn/wrapper/", 1)[0]
            return prefix.rstrip("/") or "."
        folder = stated_for(item)
        folder = _dirname(rel_file) if folder == "." and not item.get("root") else folder
        return next((root for root in physical_roots if inside(folder, root)), folder)

    def nearness(item: dict) -> tuple[int, bool, bool]:
        """The order of `preparation.base.nearest_toolchains`, among the files one module answers for: what is stated for
        its own folder before the folders below it, and in one folder a file of the project before the image of a
        container, with what names no release to take last."""
        parts = PurePosixPath(stated_for(item)).parts
        # a build tool's wrapper and the developer's container speak for the folder above theirs
        depth = (parts.index(".devcontainer") if ".devcontainer" in parts else
                 len(parts) - 2 if parts[-1:] == ("wrapper",) else len(parts))
        return depth, not released(item), imaged(item)

    def shown(item: dict) -> dict:
        return {key: item.get(key) for key in ("tool", "version", "declared_in")}

    by_dir: dict[str, list[dict]] = {}
    by_file: dict[str, list[dict]] = {}
    for item in sorted(stated, key=nearness):
        rel_file = str(item.get("declared_in") or "").split("#", 1)[0]
        if item.get("tool") and rel_file:
            by_file.setdefault(rel_file, []).append(item)
            by_dir.setdefault(owner_dir(item, rel_file), []).append(item)

    physical_files = [(m, set(m.get("files") or ())) for m in modules if m["provenance"] in PHYSICAL]
    for module in modules:
        if module.get("location") == "external":
            module["toolchains"] = []
            continue
        baseline = dict(_baseline_tools(module))
        chosen: dict[str, dict] = {}
        if module["provenance"] in PHYSICAL and module.get("members"):
            mod_dir = module["members"][0]["path"]
            ancestors = sorted([d for d in by_dir if inside(mod_dir, d)],
                               key=lambda d: (-1 if d == "." else len(d)), reverse=True)
            relevant = set(baseline) | {t for eco in module.get("ecosystems", ()) for t in
                                        ECOSYSTEM_TOOLS.get(eco, ()) + INHERITED_TOOLS.get(_family(eco), ())}
            for item in project_first((item for anc in ancestors for item in by_dir[anc]
                                       if anc == mod_dir or item["tool"] in relevant or not relevant), mod_dir):
                chosen.setdefault(item["tool"], shown(item))
        else:
            mod_files = set(module.get("files") or ())
            for item in project_first(item for rel in module.get("files") or () for item in by_file.get(rel, ())):
                chosen.setdefault(item["tool"], shown(item))
            owners = [m for m, m_files in physical_files if not mod_files.isdisjoint(m_files)]
            for owner in owners:
                for entry in owner.get("toolchains") or ():
                    if entry["tool"] in baseline:
                        chosen.setdefault(entry["tool"], dict(entry))
        for tool, default_decl in baseline.items():
            chosen.setdefault(tool, {"tool": tool, "version": None, "declared_in": default_decl})
        module["toolchains"] = [chosen[k] for k in sorted(chosen)]


def _review_paths(inventory: _Inventory, files: set[str]) -> list[str]:
    """Member files, collapsed to a directory only when every inventoried file in it is a member."""
    paths: list[str] = []
    for directory in sorted({_dirname(f) for f in files if _dirname(f) != "."}, key=lambda d: (d.count("/"), d)):
        if not any(inside(directory, p) for p in paths) and set(inventory.files_under([directory])) <= files:
            paths.append(directory)
    paths.extend(f for f in sorted(files) if not any(inside(f, p) for p in paths))
    return paths


def _call_edges(store, symbol_owner: dict[str, dict[str, list[str]]], file_owner: dict[str, list[str]]) -> list[dict]:
    """Resolved calls between members of different modules, from the semantic store."""
    from daodan.core.semantic_store import _ImpactIndex, install_edge_view, semantic_reader

    def owners(row):
        file, name = row[1], row[2]
        found = set(file_owner.get(file, []))
        for module_id, names in symbol_owner.get(file, {}).items():
            if any(name == n or name.startswith(n + ".") for n in names):
                found.add(module_id)
        return sorted(found)

    calls = []
    with semantic_reader(store) as db:
        install_edge_view(db, store)
        index = _ImpactIndex(db)
        # Observations can supply several destinations for one call. Union by reference and declaration
        # keeps a static and an observed witness of the same end from counting twice.
        for file, line, caller_id, target in db.execute(
                "WITH ends AS (SELECT id,target_id FROM effective_references WHERE kind='call' AND resolution='resolved' "
                "UNION SELECT id,target_id FROM effective_observations) "
                "SELECT r.file,r.l0,r.caller,e.target_id FROM effective_references r JOIN ends e ON e.id=r.id "
                "WHERE r.kind='call' ORDER BY r.file,r.l0,r.c0,r.l1,r.c1,r.id,e.target_id"):
            caller = index.caller(caller_id, file, line)
            callee = index.symbol_for_declaration(target) if target else None
            if caller is None or callee is None:
                continue
            for source in owners(caller):
                for destination in owners(callee):
                    if source != destination:
                        calls.append({"source": source, "target": destination, "path": file, "line": line,
                                      "caller": caller[2], "callee": f"{callee[1]}::{callee[2]}"})
    return calls


def _empty_unit(directory: str) -> dict:
    return {"directory": directory, "name": None, "aliases": [], "kinds": [], "ecosystems": [],
            "description": None, "manifests": [], "evidence": [], "declarations": {}, "dependencies": set(),
            "versions": {}, "sdks": {}, "path_dependencies": [], "patterns": [], "registered_by": []}


def _merge_units(units: list[dict]) -> dict[tuple[str, str, str | None], dict]:
    """Complementary manifests share a unit. Independent build systems do not."""
    by_directory: dict[tuple[str, str, str | None], dict] = {}
    for unit in sorted(units, key=lambda u: (u["directory"].count("/"), u["directory"], u["path"])):
        key = (unit["directory"], _family(unit["ecosystem"]), unit.get("slot"))
        merged = by_directory.setdefault(key, _empty_unit(unit["directory"]))
        if unit["dependencies"]:
            merged["declarations"].setdefault(unit["path"], set()).update(unit["dependencies"])
        if merged["name"] is None:
            merged["name"] = unit["name"]
        elif unit["name"] and unit["name"] != merged["name"] and unit["name"] not in merged["aliases"]:
            merged["aliases"].append(unit["name"])
        merged["aliases"].extend(a for a in unit["aliases"] if a not in merged["aliases"])
        merged["kinds"].append(unit["kind"])
        merged["ecosystems"].append(unit["ecosystem"])
        merged["description"] = merged["description"] or unit["description"]
        merged["manifests"].append(unit["path"])
        merged["evidence"].append({"path": unit["path"], "line": unit["line"]})
        merged["dependencies"].update(unit["dependencies"])
        merged["versions"].setdefault(unit["path"], {}).update(unit["versions"])
        if unit.get("sdks"):
            merged["sdks"][unit["path"]] = unit["sdks"]
        merged["path_dependencies"].extend(unit["path_dependencies"])
        merged["patterns"].extend((pattern, unit["path"]) for pattern in unit["members"])
    return by_directory


def _register_members(inventory: _Inventory, by_directory: dict, gaps: list[dict]) -> None:
    """Workspace member patterns: each member unit records the workspace that registers it."""
    for key, merged in list(by_directory.items()):
        directory, family, _ = key
        excluded_members = {d for pattern, _ in merged["patterns"] if pattern.startswith("!")
                            for d in inventory.glob_directories(directory, pattern[1:])}
        for pattern, manifest in dict.fromkeys(p for p in merged["patterns"] if not p[0].startswith("!")):
            found = [directory] if _join(directory, pattern) == directory else inventory.glob_directories(directory, pattern)
            if not found and not any(ch in pattern for ch in "*?["):
                where = OUTSIDE if _is_address(pattern) else pattern
                gaps.append({"kind": "member_missing", "path": manifest,
                             "detail": f"workspace member {where}: {inventory.absence(_join(directory, pattern))}"})
            for member in found:
                if member in excluded_members:
                    continue
                member_key = (member, family, None)
                if member_key not in by_directory:
                    if any(ch in pattern for ch in "*?[") and not (
                            "pnpm" in merged["ecosystems"] and _join(member, "package.json") in inventory.headers):
                        continue  # pnpm can explicitly register a package pending its model
                    by_directory[member_key] = {**_empty_unit(member), "kinds": ["workspace-member"],
                                                "ecosystems": [merged["ecosystems"][0]]}
                site = {"path": manifest, "line": inventory.line_of(manifest, pattern)}
                by_directory[member_key]["registered_by"].append((key, site))
                by_directory[member_key]["evidence"].append(site)


def _children(directories) -> dict[str, list[str]]:
    """Nearest ancestor in the directory set. Only direct children exclude files from a parent's ownership."""
    children = {d: [] for d in directories}
    children.setdefault(".", [])
    for directory in sorted(children):
        for parent in PurePosixPath(directory).parents:
            if parent.as_posix() in children:
                children[parent.as_posix()].append(directory)
                break
    return children


def _build_module(inventory: _Inventory, merged: dict, excluded: list[str]) -> dict:
    name = merged["name"] or PurePosixPath(merged["directory"]).name or PurePosixPath(inventory.root).name
    basename = PurePosixPath(merged["directory"]).name
    if basename and basename != name and basename not in merged["aliases"]:
        merged["aliases"].append(basename)
    kinds = sorted(set(merged["kinds"]))
    named = merged["name"] is not None
    return {
        "id": "", "name": name, "named": named, "nature": _build_nature(kinds, named),
        "aliases": sorted(dict.fromkeys(merged["aliases"])), "provenance": "build",
        "kind": kinds[0] if len(kinds) == 1 else "+".join(kinds),
        "location": "internal", "ecosystems": sorted(set(merged["ecosystems"])), "description": merged["description"],
        "responsibility": "", "members": [{"id": merged["directory"], "kind": "directory",
                                           "path": merged["directory"], "resolved": True}],
        "excluded": excluded, "manifests": sorted(merged["manifests"]),
        "registered_by": sorted({key[0] for key, _ in merged["registered_by"]}), "registrations": merged["registered_by"],
        "evidence": merged["evidence"], "dependencies": sorted(merged["dependencies"]),
        "declarations": {path: sorted(names) for path, names in merged["declarations"].items()},
        "versions": merged["versions"],  # manifest -> dependency -> its version requirement: the pre-map's, not modules.json's
        "sdks": merged["sdks"],  # manifest -> the SDKs pub's `sdk:` source names: the pre-map's toolchains
        "path_dependencies": merged["path_dependencies"], "conflicts": [], "gaps": [], "status": "confirmed",
    }


def _virtual_source_tree(inventory: _Inventory, build_modules: list[dict]) -> list[dict]:
    """An implicit `source-tree` virtual module at `.` when source or runtime files lie outside all build modules."""
    build_dirs = sorted({m["members"][0]["path"] for m in build_modules if m["members"]})
    if "." in build_dirs:
        return []
    excluded = _children(build_dirs)["."]
    read_manifests = {mf for m in build_modules for mf in m["manifests"]} | {DECLARED_FILE}
    uncovered = [rel for rel in inventory.files
                 if rel not in read_manifests and not any(inside(rel, d) for d in excluded)]
    meaningful = [rel for rel in uncovered if (inventory.headers.get(rel) or {}).get("language") or _is_runtime_file(rel)]
    if not meaningful:
        return []
    root_name = PurePosixPath(inventory.root).name or "root"
    first = meaningful[0]
    return [{
        "id": "", "name": root_name, "named": False, "nature": "virtual", "aliases": [],
        "provenance": "virtual", "kind": "source-tree", "location": "internal", "ecosystems": [],
        "description": None, "responsibility": "",
        "members": [{"id": ".", "kind": "directory", "path": ".", "resolved": True}],
        "excluded": excluded, "manifests": [], "registered_by": [], "registrations": [],
        "evidence": [{"path": first, "line": 1}], "dependencies": [], "external": [],
        "path_dependencies": [], "conflicts": [], "gaps": [], "status": "confirmed",
    }]


def _verified_module(inventory: _Inventory, store, provenance: str, record: dict, symbols: bool = True) -> dict:
    """A declared or proposed module with every member and evidence resolved against the snapshot."""
    members = [_member(inventory, store, text, symbols) for text in record["members"]]
    evidence = [_evidence(inventory, text) for text in record["evidence"]]
    module_gaps = [{"kind": "member_missing", "detail": f"{m['id']}: {m['reason']}"} for m in members if not m["resolved"]]
    module_gaps.extend({"kind": "evidence_missing", "detail": f"{e['path']}: {e['reason']}"} for e in evidence if not e["resolved"])
    if not evidence:
        module_gaps.append({"kind": "evidence_missing", "detail": "no evidence cited"})
    # What anchors the module to the snapshot: its members, or for an external one the files binding to it.
    anchors = evidence if record["location"] == "external" else members
    if not evidence or not any(a["resolved"] for a in anchors):
        status = "incomplete"
    elif provenance == "declared":
        status = "confirmed" if all(a["resolved"] for a in anchors) else "incomplete"
    else:
        status = "inferred"
    return {
        "id": "", "name": record["name"], "named": True, "nature": "logical", "aliases": [],
        "provenance": provenance, "kind": record["kind"],
        "location": record["location"], "ecosystems": [], "description": None, "responsibility": record["responsibility"],
        "members": members, "excluded": [], "manifests": [DECLARED_FILE] if provenance == "declared" else [],
        "registered_by": [], "evidence": evidence, "dependencies": [], "path_dependencies": [],
        "conflicts": [], "gaps": module_gaps, "status": status,
    }


def _declared_modules(inventory: _Inventory, store, ledger: list[dict] | None, gaps: list[dict],
                      symbols: bool = True) -> list[dict]:
    """Declared and proposed modules, every member verified."""
    declared: list[dict] = []
    if DECLARED_FILE in inventory.headers:
        try:
            declared = validate_modules(json.loads(inventory.text(DECLARED_FILE)), source=DECLARED_FILE)
        except ValueError as error:
            gaps.append({"kind": "modules_unreadable", "path": DECLARED_FILE, "detail": str(error)})
    proposals = load_ledger(Path(store.path)) if ledger is None else ledger
    declared_names = {slug(r["name"]) for r in declared}
    for record in proposals:
        if slug(record["name"]) in declared_names:
            gaps.append({"kind": "proposal_superseded", "detail": f"proposal {record['name']} is now declared in {DECLARED_FILE}"})
    return [_verified_module(inventory, store, provenance, record, symbols)
            for provenance, records in (("declared", declared),
                                        ("proposed", [r for r in proposals if slug(r["name"]) not in declared_names]))
            for record in records]


def _assign_identities(modules: list[dict]) -> None:
    counts: dict[str, int] = {}
    for module in modules:
        counts[slug(module["name"])] = counts.get(slug(module["name"]), 0) + 1
    taken: set[str] = set()
    for module in modules:
        key = slug(module["name"]) or "unnamed"
        anchor = module["members"][0]["path"] if module["provenance"] in PHYSICAL else module["provenance"]
        identity = key if counts[slug(module["name"])] == 1 and key not in taken else f"{key}@{anchor}"
        while identity in taken:
            identity += "+"
        module["id"] = identity
        taken.add(identity)


def _measure_modules(inventory: _Inventory, modules: list[dict], excluded_paths: list[str] = ()) -> None:
    """Shared members, files, review paths, languages, coverage and the members digest of every module."""
    claims: dict[str, list[str]] = {}
    for module in modules:
        if module["provenance"] not in PHYSICAL:
            for member in module["members"]:
                if member["resolved"]:
                    claims.setdefault(member["id"], []).append(module["id"])
    for module in modules:
        module["conflicts"] = []
        for member in module["members"]:
            others = [o for o in claims.get(member["id"], []) if o != module["id"]]
            if others and member["resolved"]:
                module["conflicts"].append({"kind": "shared_member", "member": member["id"], "others": others})
        files = set()
        for member in module["members"]:
            if not member["resolved"]:
                continue
            files.update(inventory.files_under([member["path"]], module["excluded"]) if member["kind"] == "directory"
                         else [member["path"]])
        if module["provenance"] == "virtual":
            read_manifests = {mf for m in modules if m["provenance"] == "build" for mf in m["manifests"]} | {DECLARED_FILE}
            files -= read_manifests
        module["files"] = sorted(files)
        module["paths"] = (sorted(m["path"] for m in module["members"]) if module["provenance"] in PHYSICAL
                           else _review_paths(inventory, files))
        module["languages"] = _module_languages(inventory.headers, module["files"], excluded_paths,
                                                set(module.get("manifests") or ()))
        module["coverage"] = {"members": len(module["members"]),
                              "resolved": sum(1 for m in module["members"] if m["resolved"]),
                              "files": len(files),
                              "source_files": sum(1 for f in files if inventory.headers[f].get("language"))}
        module["members_digest"] = _digest([[m["id"], m.get("hash"), inventory.hash(m["path"])] for m in module["members"]]
                                           + [module["files"]])


def _ownership(inventory: _Inventory, modules: list[dict], by_id: dict, gaps: list[dict]):
    """Ownership of files: the most specific directory or file member; symbols on their own."""
    file_owner: dict[str, list[str]] = {}
    specific: dict[str, tuple[int, list[str]]] = {}
    symbol_owner: dict[str, dict[str, list[str]]] = {}
    for module in modules:
        for member in module["members"]:
            if not member["resolved"]:
                continue
            if member["kind"] == "symbol":
                symbol_owner.setdefault(member["path"], {}).setdefault(module["id"], []).append(member["symbol"])
            elif member["kind"] == "file":
                file_owner.setdefault(member["path"], []).append(module["id"])
            else:
                for rel in inventory.files_under([member["path"]], module["excluded"]):
                    depth = -1 if member["path"] == "." else len(member["path"])
                    if module["provenance"] in PHYSICAL:
                        if rel not in specific or depth > specific[rel][0]:
                            specific[rel] = (depth, [module["id"]])
                        elif depth == specific[rel][0]:
                            specific[rel][1].append(module["id"])
                    else:
                        file_owner.setdefault(rel, []).append(module["id"])
    ambiguous_owners = set()
    for rel, (_, owners) in specific.items():
        if len(owners) == 1:
            file_owner.setdefault(rel, []).extend(owners)
        else:
            ambiguous_owners.add(tuple(sorted(owners)))
    for owners in sorted(ambiguous_owners):
        gaps.append({"kind": "ownership_ambiguous", "path": by_id[owners[0]]["members"][0]["path"],
                     "detail": "Directory scope cannot distinguish build ownership: " + ", ".join(owners)})
    return {rel: sorted(set(ids)) for rel, ids in file_owner.items()}, symbol_owner


class _Edges:
    """Edges keyed by kind, source and target, each with bounded evidence."""

    def __init__(self, by_id: dict):
        self.by_id = by_id
        self.edges: dict[str, dict] = {}

    def add(self, kind, source, target, status, evidence) -> None:
        # Physical units and responsibility modules are two layers: a build/virtual unit
        # holds a module's files (`owned_by` in the query), it does not call it.
        # An external module sits outside both layers, so `uses` reaches it from either.
        if kind != "uses" and (self.by_id[source]["provenance"] in PHYSICAL) != (self.by_id[target]["provenance"] in PHYSICAL):
            return
        key = f"{kind}:{source}->{target}"
        record = self.edges.setdefault(key, {"id": key, "kind": kind, "source": source, "target": target,
                                             "status": status, "evidence": [], "evidence_total": 0})
        if evidence is None:
            return
        record["evidence_total"] += 1
        if evidence not in record["evidence"] and len(record["evidence"]) < MAX_EDGE_EVIDENCE:
            record["evidence"].append(evidence)

    def status(self, source: str, target: str) -> str:
        """`confirmed` only between two confirmed modules."""
        return "confirmed" if self.by_id[source]["status"] == self.by_id[target]["status"] == "confirmed" else "inferred"

    def listed(self) -> list[dict]:
        return [self.edges[k] for k in sorted(self.edges)]


def _names_by_package(units: list[dict], build_by_key: dict) -> dict[tuple[str, str], set[str]]:
    by_name: dict[tuple[str, str], set[str]] = {}
    # Query aliases (including directory basenames) are not package identities.
    for unit in units:
        family = _family(unit["ecosystem"])
        module_id = build_by_key[(unit["directory"], family, unit.get("slot"))]
        for name in [unit["name"], *unit["aliases"]]:
            if name:
                by_name.setdefault((family, _dependency_name(name, family)), set()).add(module_id)
    return by_name


def _declaration_path(module: dict, name: str) -> str | None:
    return next((path for path, names in module["declarations"].items() if name in names),
                module["manifests"][0] if len(module["manifests"]) == 1 else None)


def _path_dependency_edges(module: dict, inventory: _Inventory, family: str, build_by_key: dict, by_name: dict,
                           edges: _Edges) -> tuple[set[str], set[str]]:
    """Dependencies with a source: the names resolved locally and those that must not be matched by name."""
    path_names = set()  # settled by path; a path that holds no unit leaves its name a declared dependency
    outside = set()
    for item in module["path_dependencies"]:
        if item.get("git") or item.get("remote"):
            outside.add(_dependency_name(item["name"], family))
            continue
        if item["path"]:
            target = build_by_key.get((item["path"], family, item.get("slot")))
            targets = {target} if target else set()
        else:
            targets = by_name.get((family, _dependency_name(item["name"], family)), set())
            if item.get("workspace"):
                workspace = {module["members"][0]["path"], *module["registered_by"]}
                targets = {t for t in targets if workspace.intersection(
                    {edges.by_id[t]["members"][0]["path"], *edges.by_id[t]["registered_by"]})}
        targets = targets - {module["id"]}
        path = _declaration_path(module, item["name"])
        site = {"path": path, "line": inventory.line_of(path, item["name"])} if path else None
        if len(targets) == 1:
            edges.add("declares", module["id"], next(iter(targets)), "confirmed", site)
        elif len(targets) > 1:
            module["gaps"].append({"kind": "dependency_ambiguous", "detail": f"{item['name']}: several build units match"})
        elif build_by_key.get((item["path"], family, item.get("slot"))) != module["id"]:
            where = OUTSIDE if _is_address(item["path"] or "") else item["path"] or "no path"
            module["gaps"].append({"kind": "dependency_unresolved",
                                   "detail": f"{item['name']} -> {where}: no build unit there"})
            outside.add(_dependency_name(item["name"], family))  # no substitute by name at another location
            continue
        path_names.add(_dependency_name(item["name"], family))
    return path_names, outside


def _build_edges(inventory: _Inventory, modules: list[dict], units: list[dict], build_by_key: dict,
                 edges: _Edges) -> None:
    """`declares` between build units from their manifests, `contains` from workspace registrations."""
    by_name = _names_by_package(units, build_by_key)
    for module in modules:
        if module["provenance"] != "build":
            continue
        family = _family(module["ecosystems"][0])
        external = []
        path_names, outside = _path_dependency_edges(module, inventory, family, build_by_key, by_name, edges)
        for name in module["dependencies"]:
            normalized = _dependency_name(name, family)
            if normalized in outside:  # conditional sources can include both a local path and a registry
                external.append(name)
                continue
            if normalized in path_names:
                continue
            targets = by_name.get((family, normalized), set()) - {module["id"]}
            if len(targets) == 1:
                path = _declaration_path(module, name)
                edges.add("declares", module["id"], next(iter(targets)), "confirmed",
                          {"path": path, "line": inventory.line_of(path, name)} if path else None)
            elif not targets:
                external.append(name)
            else:
                module["gaps"].append({"kind": "dependency_ambiguous", "detail": f"{name}: several build units match"})
        module["external"] = external
        for parent, site in module.pop("registrations"):
            if parent in build_by_key and build_by_key[parent] != module["id"]:
                edges.add("contains", build_by_key[parent], module["id"], "confirmed", site)


def _import_edges(store, file_owner: dict, symbol_owner: dict, edges: _Edges) -> None:
    """`imports` from resolved imports between files of different modules."""
    resolved_imports = snapshot.resolved_imports(store)
    for importer in sorted(resolved_imports):
        entry = None
        sources = file_owner.get(importer, [])
        if not sources:
            continue
        for specifier, targets in sorted(resolved_imports[importer].items()):
            for target in targets:
                if target == importer:
                    continue
                if entry is None:
                    entry = store.get_file(importer) or {}
                line = next((i["span"][0] for i in entry.get("semantic", {}).get("imports", [])
                             if i.get("module") == specifier and i.get("span")), None)
                named = {n.split(" as ", 1)[0].strip() for b in entry.get("import_bindings", [])
                         if b.get("from") and b.get("module") == specifier for n in b.get("names", [])}
                destinations = set(file_owner.get(target, []))
                destinations.update(mid for mid, names in symbol_owner.get(target, {}).items() if set(names) & named)
                for source in sources:
                    for destination in sorted(destinations):
                        if source != destination:
                            edges.add("imports", source, destination, edges.status(source, destination),
                                      {"path": importer, "line": line, "imported": target})


def _uses_edges(modules: list[dict], edges: _Edges) -> None:
    """`uses` from the files that bind to an external module, as its evidence cites them."""
    externals = [module for module in modules if module["location"] == "external"]
    if not externals:
        return
    owners_by_file: dict[str, list[dict]] = {}
    for owner in modules:
        for rel in owner.get("files") or ():
            owners_by_file.setdefault(rel, []).append(owner)
    for module in externals:
        for site in module["evidence"]:
            if not site["resolved"]:
                continue
            for owner in owners_by_file.get(site["path"], ()):
                if owner["id"] != module["id"]:
                    status = "confirmed" if owner["status"] == module["status"] == "confirmed" else "inferred"
                    edges.add("uses", owner["id"], module["id"], status, {"path": site["path"], "line": site["line"]})


def _module_edges(store, inventory: _Inventory, modules: list[dict], units: list[dict], build_by_key: dict,
                  file_owner: dict, symbol_owner: dict, by_id: dict, gaps: list[dict], symbols: bool = True) -> list[dict]:
    edges = _Edges(by_id)
    if build_by_key is not None:
        _build_edges(inventory, modules, units, build_by_key, edges)
    if symbols:  # `imports` and `calls` join what `parse` reads to the modules: they are `connect`'s, not `scan`'s
        _import_edges(store, file_owner, symbol_owner, edges)
    if symbols and (symbol_owner or len(modules) > 1):
        try:
            for call in _call_edges(store, symbol_owner, file_owner):
                edges.add("calls", call["source"], call["target"], edges.status(call["source"], call["target"]),
                          {"path": call["path"], "line": call["line"], "caller": call["caller"], "callee": call["callee"]})
        except ValueError as error:
            gaps.append({"kind": "calls_unavailable", "detail": str(error)})
    _uses_edges(modules, edges)
    return edges.listed()


def status_counts(modules: list[dict]) -> dict:
    return {s: sum(1 for m in modules if m["status"] == s) for s in STATUSES}


def _coverage_summary(inventory: _Inventory, modules: list[dict], edge_list: list[dict]) -> dict:
    return {
        "files": len(inventory.files), "ecosystems": ECOSYSTEMS,
        "modules": {p: sum(1 for m in modules if m["provenance"] == p) for p in PROVENANCES},
        "natures": {n: sum(1 for m in modules if m["nature"] == n) for n in NATURES},
        "statuses": status_counts(modules),
        "edges": {k: sum(1 for e in edge_list if e["kind"] == k) for k in ("declares", "contains", "imports", "calls", "uses")},
    }


def _graph(store, inventory: _Inventory, modules: list[dict], edge_list: list[dict], gaps: list[dict]) -> dict:
    return {
        "schema": SCHEMA,
        "binding": {"manifest": str(Path(store.path).resolve()), "logical_digest": logical_digest(store),
                    "root": store["root"], "target": store["target"], "git": store.get("git")},
        "modules": modules,
        "edges": edge_list,
        "coverage": _coverage_summary(inventory, modules, edge_list),
        "gaps": gaps,
        "notes": [
            "Build units come from manifests and model tools; virtual modules cover workspaces and source trees outside "
            "manifests; declared modules come from codebase-modules.json; proposed modules stay inferred until declared.",
            "Static edges prove no runtime behavior; a missing call edge proves no independence (lexical resolver).",
        ],
    }


def _build_units(inventory: _Inventory):
    """The manifests' units merged per directory, the workspaces that register them, one build module each."""
    # The pre-map and the published graph share a single verified inventory for this step.
    if not hasattr(inventory, "_declarations"):
        inventory._declarations = _read_units(inventory)
    units, unread = inventory._declarations
    gaps = list(unread)
    by_directory = _merge_units(units)
    _register_members(inventory, by_directory, gaps)
    children = _children(d for d, *_ in by_directory)
    return units, by_directory, [_build_module(inventory, m, children[m["directory"]]) for m in by_directory.values()], gaps


def build_graph(inventory: _Inventory) -> dict:
    """The build modules with their `declares` and `contains` edges and their gaps, `ownership_ambiguous` among
    them, in memory: what the pre-map reads (`premap.module_graph`), never `modules.json`, which
    `modules.sync_with_premap` writes from the pre-map."""
    units, by_directory, modules, gaps = _build_units(inventory)
    _assign_identities(modules)
    by_id = {m["id"]: m for m in modules}
    _ownership(inventory, modules, by_id, gaps)
    edges = _Edges(by_id)
    _build_edges(inventory, modules, units, {key: m["id"] for key, m in zip(by_directory, modules)}, edges)
    return {"modules": modules, "edges": edges.listed(), "gaps": gaps,
            "packages": [p for unit in units for p in unit.get("packages", ())]}


def derive(store, *, ledger: list[dict] | None = None, edges: bool = True, inventory=None) -> dict:
    """Derive the module graph of a snapshot; deterministic for the same inputs. With `edges=False` no symbol is read
    and the graph has no `imports` and `calls` edges."""
    inventory = inventory or _Inventory(store)
    units, by_directory, build_modules, gaps = _build_units(inventory)
    modules = [*build_modules, *_virtual_source_tree(inventory, build_modules),
               *_declared_modules(inventory, store, ledger, gaps, edges)]
    _assign_identities(modules)
    by_id = {m["id"]: m for m in modules}
    _measure_modules(inventory, modules)
    attach_toolchains(modules)
    file_owner, symbol_owner = _ownership(inventory, modules, by_id, gaps)
    build_by_key = {key: module["id"] for key, module in zip(by_directory, build_modules)}
    edge_list = _module_edges(store, inventory, modules, units, build_by_key, file_owner, symbol_owner, by_id, gaps,
                              edges)
    modules.sort(key=lambda m: m["id"])
    for module in modules:
        module.pop("path_dependencies", None)
        module.pop("versions", None)
        module.pop("declarations", None)
        module.pop("sdks", None)
    return _graph(store, inventory, modules, edge_list, gaps)


def complete_edges(store, graph: dict, ledger: list[dict], *, inventory=None) -> dict:
    """Resolve symbol members against the snapshot, keeping the physical scopes published by sync."""
    inventory = inventory or _Inventory(store)
    gaps = []
    modules = [dict(m) for m in graph["modules"] if m["provenance"] in PHYSICAL]
    declared = _declared_modules(inventory, store, ledger, gaps, True)
    ids = {(m["provenance"], m["name"]): m["id"] for m in graph["modules"] if m["provenance"] not in PHYSICAL}
    for module in declared:
        if (module["provenance"], module["name"]) not in ids:
            raise ValueError("snapshot or ledger changed during derivation; retry")
        module["id"] = ids[(module["provenance"], module["name"])]
    modules.extend(declared)
    _measure_modules(inventory, modules)
    by_id = {m["id"]: m for m in modules}
    files, symbols = _ownership(inventory, modules, by_id, gaps)
    edges = _module_edges(store, inventory, modules, [], None, files, symbols, by_id, gaps)
    return {"modules": modules, "edges": edges, "gaps": gaps}


def premap_digest(premap_record: dict) -> str | None:
    """Fingerprint the pre-map facts attached to the module graph."""
    if not premap_record:
        return None
    return _digest({key: premap_record.get(key) for key in (
        "inputs_digest", "units", "workspace", "packages", "package_graphs", "excluded", "toolchains", "gaps")})


_WORKSPACE_FILE = {"go": "go.work", "cargo": "Cargo.toml", "npm": "package.json", "uv": "pyproject.toml",
                   "lerna": "lerna.json", "nx": "nx.json", "sbt": "build.sbt", "maven": "pom.xml"}
# A source of any language, or a file `_is_runtime_file` takes, makes the module of what no build holds.
PROJECT_FILES = {
    None: (DECLARED_FILE, _WORKSPACE_FILE["lerna"], *register.sources(*register.LINGUIST_NAMES)),
    "docker": ("Dockerfile", "*.Dockerfile"),
    "docker-compose": ("docker-compose*.yml", "docker-compose*.yaml", "compose*.yml", "compose*.yaml"),
    "pip": "requirements*.txt",
    **{technology: _WORKSPACE_FILE[tool] for technology, tool in (
        ("golang", "go"), ("cargo", "cargo"), ("npm", "npm"), ("python", "uv"), ("nxjs", "nx"), ("sbt", "sbt"),
        ("maven", "maven"))},
}


def _workspace_file(workspace: dict, inventory: _Inventory) -> str | None:
    name = _WORKSPACE_FILE.get(workspace["tool"])
    path = workspace.get("manifest") or (name and _join(workspace["root"], name))
    return path if path in inventory.headers else None


def _workspace_family(workspace: dict) -> str:
    return _family("python" if workspace["tool"] == "uv" else workspace["tool"])


def package_scopes(modules, packages) -> dict[tuple[str, str, str], dict[str, dict]]:
    """A shared declaration can serve several modules. Match its most specific owning root, never guess between colocated units."""
    roots: dict[str, list[tuple[str, tuple[str, ...]]]] = {}
    scopes = {}
    for module in modules:
        if module["provenance"] in PHYSICAL:
            excluded = tuple(module.get("excluded") or ())
            for root in module["paths"]:
                roots.setdefault(PurePosixPath(root).as_posix(), []).append((module["id"], excluded))
    for package in packages:
        if "root" not in package:
            continue
        site = package["declared_in"]
        owners = scopes.setdefault((package["ecosystem"], package["name"], site.partition("#")[0]), {})
        folder = PurePosixPath(package["root"]).as_posix()
        ids: set[str] = set()
        for candidate in (folder, *(parent.as_posix() for parent in PurePosixPath(folder).parents)):
            entries = roots.get(candidate)
            if not entries:
                continue
            matched = {ident for ident, excluded in entries if not any(inside(folder, ex) for ex in excluded)}
            if matched:
                ids = matched
                break
        if len(ids) == 1:
            ident = next(iter(ids))
            if ident not in owners or owners[ident].get("optional"):
                owners[ident] = package
    return scopes


def _technical_units(units, inventory, module_roots=()):
    """A requirements list needs Python source outside any nested project. A nested project's files cannot promote its parent."""
    items = list(units)
    unit_roots: set[str] | None = None
    owned_code: set[str] | None = None
    for unit in items:
        if not unit.get("name") and "manifest" not in unit:
            continue
        if unit["kind"] == "python-project":
            sources = {s.partition("@")[0] for s in unit.get("sources", ())}
            if sources == {"requirements"}:
                if owned_code is None:
                    unit_roots = set(module_roots) | {
                        u.get("root") or "." for u in items
                        if (u.get("name") or "manifest" in u) and u.get("kind") != "compose-service"}
                    owned_code = set()
                    for rel, header in inventory.headers.items():
                        if header.get("language") == "python" and rel.endswith(".py"):
                            matches = holders(_dirname(rel)) & unit_roots
                            if matches:
                                owned_code.add(max(matches, key=lambda d: (-1 if d == "." else len(d))))
                if (unit.get("root") or ".") not in owned_code:
                    continue
        yield unit


def enrich_with_premap(store, graph: dict, premap_record: dict, *, inventory=None) -> dict:
    """Align a derived module graph with pre-map model units, excluded paths and inherited toolchains."""
    inventory = inventory or _Inventory(store)
    modules = [dict(m) for m in graph["modules"]]
    excluded_paths = [item["path"].rstrip("/") for item in premap_record.get("excluded") or [] if item.get("path")]
    by_root_family: dict[tuple[str, str], dict] = {}
    gaps = list(graph["gaps"])
    module_roots: set[str] = set()
    for module in modules:
        if module["provenance"] == "build" and module.get("members"):
            root = module["members"][0]["path"]
            if module.get("kind") != "compose-service":
                module_roots.add(root)
            for eco in module.get("ecosystems") or ():
                by_root_family.setdefault((root, _family(eco)), module)

    resolved_units: list[tuple[dict, str]] = []
    added_dirs: set[str] = set()
    taken_ids = {m["id"] for m in modules}
    renamed = {}
    units = list(_technical_units(premap_record.get("units") or (), inventory, module_roots))
    workspaces = premap_record.get("workspace") or ()
    for ws in workspaces:
        path = _workspace_file(ws, inventory)
        if path or ws.get("tool") == "bazel":
            units.append({"root": ws["root"], "kind": ws["tool"] + "-workspace", "manifest": path,
                          "workspace_family": _workspace_family(ws)})
    if any((u.get("root") or ".") == "." and u["kind"] != "compose-service"
           and (u.get("workspace_family") or u["kind"] in PREMAP_KIND_ECOSYSTEM) for u in units):
        taken_ids -= {m["id"] for m in modules if m["provenance"] == "virtual"}
    solutions = {}
    for unit in units:
        root = unit.get("root") or "."
        eco = unit.get("workspace_family") or PREMAP_KIND_ECOSYSTEM.get(unit.get("kind") or "", "")
        fam = _family(eco) if eco else ""
        matched = by_root_family.get((root, fam))
        uname = unit.get("name")
        manifest_rel = unit.get("manifest")
        workspace = "workspace_family" in unit
        solution = unit["kind"] == "dotnet-workspace"
        service = unit["kind"] == "compose-service"
        if solution or service:
            matched = None
        elif matched and not workspace and matched["kind"] in ("workspace-member", "pnpm-workspace"):
            matched["kind"] = unit["kind"]
        elif unit["kind"].endswith("-target") or unit["kind"] == "dotnet-project":
            if matched and (matched["kind"] != unit["kind"] or uname != matched["name"]
                            or manifest_rel not in matched["manifests"]):
                matched = None  # independent targets and projects can share a directory
        if matched is not None:
            if eco and not workspace and eco not in matched["ecosystems"]:
                matched["ecosystems"] = sorted({*matched["ecosystems"], eco})
            if uname and uname != matched["name"] and uname not in matched["aliases"]:
                matched["aliases"] = sorted(dict.fromkeys([*matched["aliases"], uname]))
            if manifest_rel in inventory.headers and manifest_rel not in matched["manifests"]:
                matched["manifests"] = [*matched["manifests"], manifest_rel]
            if not workspace and matched["nature"] == "virtual":
                matched["nature"] = "concrete"
                if uname:
                    name = unit.get("display_name") or uname
                    ident = slug(name)
                    if ident and ident not in taken_ids:
                        renamed[matched["id"]] = ident
                        matched["id"] = ident
                        taken_ids.add(ident)
                    matched.update(name=name, named=True)
                    matched["aliases"] = sorted(set(matched["aliases"]) - {name})
            if unit.get("description"):
                matched["description"] = unit["description"]
            resolved_units.append((unit, matched["id"]))
            continue
        if not eco:
            continue
        if root not in inventory.directories and inventory.absence(root) != EMPTY_DIRECTORY:
            gaps.append({"kind": "directory_missing", "path": manifest_rel or root,
                         "detail": f"{unit['kind']} at {root} is outside the inventory",
                         "cause": "missing model directory", "remedy": "Include the project directory and rescan."})
            continue
        raw_name = (unit.get("display_name") or (str(uname).lstrip(":").replace(":", "-") if uname else "")
                    or PurePosixPath(root).name or PurePosixPath(inventory.root).name)
        ev_file = manifest_rel if manifest_rel in inventory.headers else None
        ident = slug(raw_name) or "unnamed"
        if ident in taken_ids:
            ident = f"{ident}@{root}"
        while ident in taken_ids:
            ident += "+"
        taken_ids.add(ident)
        created = {
            "id": ident, "name": raw_name, "named": bool(uname), "nature": "virtual" if workspace else "concrete",
            "aliases": [] if service else sorted({a for a in (uname, PurePosixPath(root).name) if a and a != raw_name}),
            "provenance": "build", "kind": unit["kind"], "location": "internal", "ecosystems": [eco],
            "description": unit.get("description"), "responsibility": "",
            "members": [] if service else [{"id": root, "kind": "directory", "path": root, "resolved": True}],
            "excluded": [], "manifests": [manifest_rel] if manifest_rel in inventory.headers else [],
            "registered_by": [], "evidence": [unit.get("origin") or {"path": ev_file, "line": None}] if ev_file else [],
            "dependencies": [], "external": [], "conflicts": [], "gaps": [], "status": "confirmed",
        }
        modules.append(created)
        if service:  # sharing a Compose file does not give each service ownership of its whole directory
            resolved_units.append((unit, ident))
            continue
        if solution:
            solutions[manifest_rel] = created
        elif unit["kind"] == "cmake-target":
            by_root_family.setdefault((root, fam), created)
        else:
            by_root_family[(root, fam)] = created
        added_dirs.add(root)
        resolved_units.append((unit, ident))

    if added_dirs:
        children = _children(m["members"][0]["path"] for m in modules if m["provenance"] == "build" and m["members"])
        for module in modules:
            if module["provenance"] in PHYSICAL and module.get("members"):
                module["excluded"] = children[module["members"][0]["path"]]

    _measure_modules(inventory, modules, excluded_paths)
    modules = [m for m in modules if not (
        m["provenance"] == "virtual" and ("." in added_dirs
        or not any((inventory.headers.get(f) or {}).get("language") or _is_runtime_file(f) for f in m["files"])))]
    attach_toolchains(modules, premap_record.get("toolchains") or [])

    by_id = {m["id"]: m for m in modules}
    edges = _Edges(by_id)
    for edge in graph["edges"]:
        src, dst = (renamed.get(edge[key], edge[key]) for key in ("source", "target"))
        if src in by_id and dst in by_id:
            key = f'{edge["kind"]}:{src}->{dst}'
            edges.edges[key] = {**edge, "id": key, "source": src, "target": dst}
    targets: dict[tuple[str, ...], set[str]] = {}
    owners: dict[str, set[str]] = {}
    roots: dict[tuple[str, str], set[str]] = {}
    resolved_units = [(u, renamed.get(i, i)) for u, i in resolved_units]
    for unit, ident in resolved_units:
        if unit["kind"] == "compose-service":
            targets.setdefault((unit["manifest"], unit["name"]), set()).add(ident)
            continue
        family = _family(by_id[ident]["ecosystems"][0])
        roots.setdefault((family, unit.get("root") or "."), set()).add(ident)
        references = (unit.get("name"), unit.get("root") or ".")
        if family == "cmake":
            references = (unit.get("name"),) if unit["kind"] == "cmake-target" else ()
        for reference in references:
            if reference:
                targets.setdefault((family, reference), set()).add(ident)
        if unit.get("name"):
            targets.setdefault((family, unit["name"], unit.get("root") or "."), set()).add(ident)
        if unit.get("manifest"):
            owners.setdefault(unit["manifest"], set()).add(ident)
    for ws in workspaces:
        family = _workspace_family(ws)
        parent = solutions.get(ws.get("manifest")) or by_root_family.get((ws["root"], family))
        if not parent:
            continue
        path = _workspace_file(ws, inventory) or next(iter(parent["manifests"]), None)
        for member in ws.get("members", ()):
            if member == ws["root"] and not ws.get("projects"):
                continue
            children = roots.get((family, member))
            if children and ws.get("projects"):
                children = {i for i in children if set(by_id[i]["manifests"]).intersection(ws["projects"])}
            if not children:
                if family == "cmake":  # a configured directory need not declare a target or project
                    continue
                gaps.append({"kind": "member_missing", "path": path or ws["root"], "detail": f"No {family} unit at {member}",
                             "cause": "missing model unit", "remedy": "Check the member path and build tool output."})
                continue
            for child_id in sorted(children):
                child = by_id[child_id]
                child["registered_by"] = sorted({*child["registered_by"], ws["root"]})
                site = {"path": path, "line": None} if path else None
                if site and site not in child["evidence"]:
                    child["evidence"] = [*child["evidence"], site]
                if f'contains:{parent["id"]}->{child_id}' not in edges.edges:
                    edges.add("contains", parent["id"], child_id, "confirmed", site)
    for unit, src_id in resolved_units:
        src = by_id[src_id]
        family = unit["manifest"] if unit["kind"] == "compose-service" else _family(src["ecosystems"][0])
        qualified = unit.get("dependency_roots") or {}
        for ref in unit.get("depends_on") or ():
            # A resolved directory narrows a name. Never fall back to a namesake elsewhere.
            key = (family, ref, qualified[ref]) if ref in qualified else (family, ref)
            candidates = targets.get(key, set()) - {src_id}
            if len(candidates) != 1:
                if not candidates and src_id in targets.get(key, ()):
                    continue
                gaps.append({"kind": "dependency_unresolved", "path": unit.get("manifest") or unit["root"],
                             "detail": f"{src_id} -> {ref}: {len(candidates)} matching {family} units",
                             "cause": "missing or ambiguous model target",
                             "remedy": "Check the tool's project references and model diagnostics."})
                continue
            dst = next(iter(candidates))
            src["dependencies"] = sorted({*src["dependencies"], ref})
            if f"declares:{src_id}->{dst}" not in edges.edges:
                path = unit.get("manifest")
                site = ({"path": path, "line": None} if path in inventory.headers
                        else next(iter(src["evidence"]), None))
                edges.add("declares", src_id, dst, "confirmed", unit.get("origin") or site)
    packages = premap_record.get("packages") or ()
    scoped = package_scopes(modules, packages)
    additions: dict[str, set[str]] = {}
    system_additions: dict[str, set[str]] = {}
    for package in packages:
        # The inventory lists these, the module asks for none of them: the parts of a manifest that its tool resolves before
        # it reads the dependencies (the SDKs of an MSBuild project, the parent of a pom and the BOMs it imports), what
        # another dependency needs (`// indirect` in a go.mod), and a program that mise installs in a folder of its own.
        if not package.get("name") or package.get("optional") or package.get("role") in ("bom", "parent") or (
                package.get("group") in ("msbuild-sdks", "indirect", "tools")):
            continue
        is_system = ecosystems.describe(package.get("ecosystem") or "").category == "system"
        bucket = system_additions if is_system else additions
        for site in package.get("used_in") or [package.get("declared_in") or ""]:
            path = site.partition("#")[0]
            targets = scoped.get((package.get("ecosystem"), package["name"], path))
            if targets is None:
                targets = owners[path] if len(owners.get(path, ())) == 1 else ()
            else:
                targets = [ident for ident, sign in targets.items() if not sign.get("optional")]
            for ident in targets:
                bucket.setdefault(ident, set()).add(package["name"])
    for ident, names in additions.items():
        for field in ("external", "dependencies"):
            by_id[ident][field] = sorted(names.union(by_id[ident][field]))
    for ident, names in system_additions.items():
        by_id[ident]["external"] = sorted(names.union(by_id[ident]["external"]))
    for gap in premap_record.get("gaps") or ():
        if not (gap.get("remedy") or gap["kind"].startswith("model_")):
            continue
        if gap in gaps or {k: v for k, v in gap.items() if k != "source"} in graph["gaps"]:
            continue  # the graph already carries the reader's original diagnostic
        gaps.append({"cause": gap.get("detail", gap["kind"]), "remedy": "Check the build tool and retry the scan.",
                     **gap})
    modules.sort(key=lambda m: m["id"])
    edge_list = edges.listed()
    updated = {**graph, "gaps": gaps, "modules": modules, "edges": edge_list,
               "coverage": _coverage_summary(inventory, modules, edge_list)}
    if digest := premap_digest(premap_record):
        updated["premap_digest"] = digest
    return updated
