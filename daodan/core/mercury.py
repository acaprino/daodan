"""Mercury inventory boundary. File matches are candidates. A lock records selections, never an install."""
from collections import defaultdict
from pathlib import PurePosixPath
import re

from daodan.core import graph_algorithms, versions

LOCKS = {"pnpm-lock.yaml": "pnpm", "bun.lock": "bun", "yarn.lock": "yarn"}
GROUPS = {"dependencies", "devDependencies", "optionalDependencies"}
# These are identifiers already extracted by the native parsers, never lines from a manifest.
NAME = re.compile(r"(?:@[\w.-]+/)?[\w.-]+", re.ASCII)
TOKEN = re.compile(r"[\w@./()=+-]{1,2048}", re.ASCII)
TOOL = re.compile(r"[\w.-]+", re.ASCII)
VERSION = re.compile(r"[\w .+*|<>=^~,!()-]{1,256}", re.ASCII)
# What a file asks of a tool. nvm names a long-term support line with a slash (`lts/*`, `lts/hydrogen`): nothing else does.
CONSTRAINT = re.compile(r"(?:lts/)?" + VERSION.pattern, re.ASCII)
HOST = re.compile(r"[a-z0-9.-]+(?::[0-9]{1,5})?", re.ASCII)


def _token(pattern, value):
    return isinstance(value, str) and pattern.fullmatch(value) is not None


def _lock(row, files):
    path = row["path"]
    if LOCKS.get(PurePosixPath(path).name) != row.get("manager") or not row.get("manager"):
        raise ValueError
    nodes, edges, roots = row["nodes"], row["edges"], row["roots"]
    if not all(isinstance(items, list) for items in (nodes, edges, roots)):
        raise ValueError
    keys = set()
    for node in nodes:
        if (not isinstance(node, dict) or node.keys() - {"key", "name", "version", "origin"} or
                not _token(NAME, node["name"]) or not _token(TOKEN, node["key"]) or
                not _token(VERSION, node["version"]) or
                ("origin" in node and not _token(HOST, node["origin"]))):
            raise ValueError
        keys.add(node["key"])
    vertices = row.get("nonRegistry", [])
    if not isinstance(vertices, list) or vertices and row["manager"] != "pnpm":
        raise ValueError
    for index, key in enumerate(vertices):
        if key != f"git-{index}" or key in keys:
            raise ValueError
        keys.add(key)
    for collection in (edges, roots):
        for edge in collection:
            if (not isinstance(edge, dict) or set(edge) != {"from", "to", "name", "group"} or
                    edge["group"] not in GROUPS or not _token(NAME, edge["name"]) or edge["to"] not in keys):
                raise ValueError
            source = edge["from"]
            if collection is edges:
                if source not in keys:
                    raise ValueError
            elif (not isinstance(source, str) or not source or "\\" in source or ":" in source or
                  PurePosixPath(source).is_absolute() or ".." in PurePosixPath(source).parts or
                  PurePosixPath(source).as_posix() != source):
                raise ValueError
    if type(row["skipped"]) is not int or row["skipped"] < 0:
        raise ValueError
    # A missing workspace manifest does not disprove the selection, but cannot establish a direct site.
    sites = []
    for edge in roots:
        owner = (PurePosixPath(path).parent / edge["from"] / "package.json").as_posix()
        sites.append({**edge, **({"declared_in": owner} if owner in files else {})})
    return {"path": path, "manager": row["manager"], "nodes": nodes, "edges": edges, "roots": sites,
            "skipped": row["skipped"], **({"non_registry": vertices} if vertices else {})}


def _inside(location):
    return _token(TOKEN, location) and not any(part in ("", ".", "..") for part in location.split("/"))


def _npm_lock(row, files):
    """Validate physical slots, direct workspace sites and what npm compares in a request before they enter the snapshot."""
    path = PurePosixPath(row["path"])
    nodes, skipped, requests = row["nodes"], row["skipped"], row.get("requests", [])
    if (path.name not in ("package-lock.json", "npm-shrinkwrap.json") or not isinstance(nodes, list)
            or type(skipped) is not int or skipped < 0 or not isinstance(requests, list)):
        raise ValueError
    for request in requests:
        if (not isinstance(request, dict) or request.keys() - {"location", "group", "name", "range"}
                or request["location"] != "" and not _inside(request["location"])
                or request["group"] not in GROUPS | {"peerDependencies"} or not _token(NAME, request["name"])
                or "range" in request and not _token(VERSION, request["range"])):
            raise ValueError
    locked = []
    seen = set()
    for node in nodes:
        if not isinstance(node, dict) or node.keys() - {"location", "name", "version", "workspace"}:
            raise ValueError
        location = node["location"]
        if (not _inside(location) or not _token(NAME, node["name"]) or not _token(VERSION, node["version"])
                or location in seen):
            raise ValueError
        seen.add(location)
        folder, separator, local = ("/" + location).rpartition("/node_modules/")
        if not separator or not _token(NAME, local):
            raise ValueError
        entry = {"path": row["path"], "name": node["name"], "version": node["version"], "location": location}
        if "workspace" in node:
            if not folder or node["workspace"] != folder[1:] or "node_modules" in folder.split("/"):
                raise ValueError
            owner = (path.parent / node["workspace"] / "package.json").as_posix()
            if owner in files:
                entry["declared_in"] = owner
        locked.append(entry)
    return {"path": row["path"], **({"locked": locked} if locked else {}), **({"requests": requests} if requests else {}),
            **({"ignored_lock_entries": skipped, "lock_gaps": {"missing_identity_or_version": skipped}}
               if skipped else {})}


def _override(row):
    """Keep the selector chain, including version filters. Reject unparsed specs and foreign sites. An npm key that gives
    no release has only its selector."""
    selector = row["selector"]
    group = row["group"]
    file = PurePosixPath(row["path"]).name
    bare = group == "overrides" and not row.keys() & {"name", "version", "reference"}
    if (row.keys() - {"path", "group", "selector", "name", "version", "reference"}
            or group not in ("overrides", "pnpm.overrides", "resolutions")
            or not (file == "package.json" or file == "pnpm-workspace.yaml" and group == "pnpm.overrides")
            or not bare and (not _token(NAME, row["name"]) or not _token(VERSION, row["version"]))
            or "reference" in row and not _token(NAME, row["reference"])
            or not isinstance(selector, list) or not 1 <= len(selector) <= 32):
        raise ValueError
    for step in selector:
        if (not isinstance(step, dict) or step.keys() - {"name", "range"} or not _token(NAME, step["name"])
                or "range" in step and not _token(VERSION, step["range"])):
            raise ValueError
    return row


def facts(payload, files, gaps, source):
    """Accept only the supported collections and sites in this scan. Reject malformed files individually."""
    result = {}
    for field, facet in (("managerFiles", "manager_files"), ("toolchains", "toolchains"),
                         ("nodeLocks", "node_lockfiles"), ("npmLocks", "npm_selections"),
                         ("nodeOverrides", "node_overrides"), ("readerGaps", "reader_gaps")):
        rows = payload.get(field, [])
        for row in rows if isinstance(rows, list) else [None]:
            try:
                if not isinstance(row, dict) or row.get("path") not in files:
                    raise ValueError
                path = row["path"]
                if field == "managerFiles":
                    names = row["managers"]
                    if not isinstance(names, list) or not names or not all(_token(TOOL, name) for name in names):
                        raise ValueError
                    value = {"path": path, "managers": names}
                elif field == "toolchains":
                    if not _token(TOOL, row["tool"]) or not _token(CONSTRAINT, row["version"]):
                        raise ValueError
                    value = {"declared_in": path, "tool": row["tool"], "version": row["version"]}
                elif field == "npmLocks":
                    value = _npm_lock(row, files)
                elif field == "nodeOverrides":
                    value = _override(row)
                elif field == "nodeLocks":
                    value = _lock(row, files)
                else:
                    if row["reason"] not in {"unreadable", "invalid-or-unsupported", "too-large", "binary-lock",
                                             "partial-lock", "git-source"}:
                        raise ValueError
                    detail = ("Git dependencies preserve graph edges but have no npm coordinates."
                              if row["reason"] == "git-source" else f"Mercury could not read all facts ({row['reason']}).")
                    gaps.append({"kind": "model_partial", "source": source, "path": path, "detail": detail})
                    continue
                result.setdefault(facet, []).append(value)
            except (ValueError, KeyError, TypeError):
                gaps.append({"kind": "evidence_malformed", "source": source, "field": field})
    return result


def valid_crate(value):
    return _token(TOOL, value)


GRAPH_FIELDS = ("edges", "roots", "partial", "extraComplete", "conditional", "markers")


def valid_graph(row, ecosystem):
    """Only indices in this file. uv can also address an extra vertex after the package rows."""
    file = PurePosixPath(row["path"]).name
    expected = {"uv.lock": "pypi", "Cargo.lock": "crates", "Gemfile.lock": "rubygems", "gems.locked": "rubygems"}
    if file not in expected or ecosystem != expected[file] or type(row.get("partial", False)) is not bool:
        return False

    if file != "uv.lock" and any(field in row for field in ("extraComplete", "conditional", "markers")):
        return False
    extras = row.get("extraComplete", [])
    if not isinstance(extras, list) or not all(type(flag) is bool for flag in extras):
        return False
    size = len(row["packages"]) + len(extras)

    def index(value):
        return type(value) is int and 0 <= value < size

    def root(value):
        if file == "uv.lock":
            return value in ("prod", "dev")
        if file == "Cargo.lock":
            return isinstance(value, str) and value.startswith("cargo:") and valid_crate(value[6:])
        return value == "gem"

    for key, check in (("edges", index), ("roots", root)):
        items = row.get(key, [])
        if not isinstance(items, list) or not all(isinstance(pair, list) and len(pair) == 2 and
                                                  index(pair[0]) and check(pair[1]) for pair in items):
            return False
    markers = row.get("markers", [])
    if not isinstance(markers, list) or not all(
            isinstance(text, str) and len(text) <= 1024 and (not text or text.isprintable())
            and not any(char in text for char in ":/@?#\\") for text in markers):
        return False
    links = row.get("conditional", [])
    return isinstance(links, list) and all(
        isinstance(link, list) and len(link) == 3 and (index(link[0]) or root(link[0]))
        and index(link[1]) and type(link[2]) is int and 0 <= link[2] < len(markers) for link in links)


def _uses(edges, roots):
    """Breadth-first reachability per group, per lock. Cycles end and shared dependencies keep both proofs."""
    links, starts = defaultdict(list), defaultdict(set)
    for source, target in edges:
        links[source].append(target)
    for target, group in roots:
        starts[group].add(target)
    return {group: graph_algorithms.reachable(seeds, lambda key: links.get(key, ()))
            for group, seeds in starts.items()}


def _uv_paths(graph, size, target=None):
    """Definite paths and their upper bound. An unresolved ancestor guards all its descendants."""
    roots, edges = list(graph.get("roots", ())), list(graph.get("edges", ()))
    maybe_roots, maybe_edges = [], []
    active = [versions.python_marker(text, target) if target else None for text in graph.get("markers", ())]
    for source, dest, marker in graph.get("conditional", ()):
        if active[marker] is False:
            continue
        if isinstance(source, str):
            (roots if active[marker] else maybe_roots).append((dest, source))
        else:
            (edges if active[marker] else maybe_edges).append((source, dest))
    uses = _uses(edges, roots)
    if not maybe_roots and not maybe_edges:
        return uses, uses
    roots.extend(maybe_roots)
    edges.extend(maybe_edges)
    possible = _uses(edges, roots)
    if not target:
        # A universal inventory includes ordinary dependencies for all platforms.
        # Extras still need an explicit path free of unresolved markers.
        ordinary = _uses(((a, b) for a, b in edges if a < size and b < size),
                         ((dest, group) for dest, group in roots if dest < size))
        for group, reached in ordinary.items():
            uses.setdefault(group, set()).update(reached)
    uses["unknown"] = possible.get("prod", set()) - uses.get("prod", set())
    return uses, possible


def incomplete_extra(lock, possible=None):
    """Only a broken extra reached from a uv root makes the file partial."""
    flags = lock.get("extraComplete", ())
    if all(flags):
        return False
    if possible is None:
        _, possible = _uv_paths(lock, len(lock["packages"]))
    return any(not complete and any(vertex in reached for reached in possible.values())
               for vertex, complete in enumerate(flags, len(lock["packages"])))


def _uv_packages(lock, target=None):
    uses, possible = _uv_paths(lock, len(lock["packages"]), target)
    partial = lock.get("partial") or incomplete_extra(lock, possible)
    return [[*pkg[:2], *_groups(uses, index, partial)] for index, pkg in enumerate(lock["packages"])]


def targeted_lock(lock, targets):
    """Specialize only the graph whose file the indexer read. Keep every locked release."""
    if (graph := lock.get("uv_graph")) and (target := versions.python_environment(targets.get(lock["path"]))):
        label = " ".join(["Kiri", *(target[key] for key in ("sys_platform", "platform_machine", "implementation_name",
                                                            "python_full_version") if key in target)])
        return {**lock, "packages": _uv_packages({**graph, "packages": lock["packages"]}, target),
                "target": label}
    return lock


def _groups(uses, key, partial):
    # A missing production path must never turn a shared dependency into a development-only one.
    if key not in uses.get("prod", ()) and (partial or key in uses.get("unknown", ())):
        return []
    return [group for group in ("prod", "dev", "optional", "build-dependencies") if key in uses.get(group, ())]


def selection_graph(lock):
    """Keep Node slots and peer keys distinct until reachability is known."""
    pnpm = lock["manager"] == "pnpm"
    groups = {"dependencies": "prod", "devDependencies": "dev", "optionalDependencies": "prod" if pnpm else "optional"}
    uses = _uses(((edge["from"], edge["to"]) for edge in lock["edges"]),
                 ((edge["to"], groups[edge["group"]]) for edge in lock["roots"]))
    if not pnpm:
        nodes = [{**node, "groups": _groups(uses, node["key"], lock["skipped"])} for node in lock["nodes"]]
        return {**lock, "nodes": nodes}
    ordinary, development = uses.get("prod", set()), uses.get("dev", set())

    def package(row):
        return row["name"], row["version"], row.get("origin")
    runtime = {package(node) for node in lock["nodes"] if node["key"] in ordinary}
    nodes = []
    for node in lock["nodes"]:
        if node["key"] in development and package(node) not in runtime and not lock["skipped"]:
            node = {**node, "dev_only": True}
        nodes.append(node)
    return {**lock, "nodes": nodes}


def grouped_locks(locks, declarations):
    """Join local Cargo packages and Bundler's direct gems to their own manifests. uv records its roots itself."""
    by_site = defaultdict(list)
    cargo = {PurePosixPath(lock["path"]).parent for lock in locks if PurePosixPath(lock["path"]).name == "Cargo.lock"}
    for row in declarations:
        path = PurePosixPath(row["declared_in"].partition("#")[0])
        if row["ecosystem"] == "crates" and row.get("crate"):
            root = next((parent for parent in path.parents if parent in cargo), None)
            by_site[root, row["crate"], row["name"]].append((path, row))
        elif row["ecosystem"] == "rubygems":
            by_site[path, row["name"]].append((path, row))

    def seeds(lock):
        path = PurePosixPath(lock["path"])
        for index, owner in lock["roots"]:
            name, version = lock["packages"][index][:2]
            if owner == "gem":
                file = path.with_name("Gemfile" if path.name == "Gemfile.lock" else "gems.rb")
                matches = by_site[file, name]
            else:
                matches = by_site[path.parent, owner[6:], name]
            if len({file for file, _ in matches}) != 1:
                yield index, "unknown"
                continue
            groups = set()
            for _, row in matches:
                group = row.get("group")
                if owner != "gem":
                    # Separate aliases of a crate can request different releases from the same manifest.
                    matched = versions.library_match(row, {"version": version})
                    if matched is False:
                        continue
                    group = {"dependencies": "prod", "dev-dependencies": "dev",
                             "build-dependencies": "build-dependencies"}.get(group)
                    if row.get("target") or matched is None:
                        group = None
                groups.add(group if group in ("prod", "dev", "build-dependencies") else "unknown")
            for group in groups or {"unknown"}:
                yield index, group

    result = []
    for lock in locks:
        row = {key: value for key, value in lock.items() if key != "origins" and key not in GRAPH_FIELDS}
        if PurePosixPath(lock["path"]).name == "uv.lock" and (lock.get("roots") or lock.get("conditional")):
            row["packages"] = _uv_packages(lock)
            if lock.get("conditional"):
                row["uv_graph"] = {key: lock[key] for key in GRAPH_FIELDS if key in lock}
        elif lock.get("roots"):
            uses = _uses(lock.get("edges", ()), seeds(lock))
            row["packages"] = [[*pkg, *_groups(uses, index, lock.get("partial"))]
                               for index, pkg in enumerate(lock["packages"])]
        result.append(row)
    return result


def releases(facts):
    """Every lockfile in one shape, `path`, `ecosystem`, `packages` and `origins`: the rows of SCALIBR's readers, and those
    of Mercury's for Yarn, Bun and pnpm 9. A patched package, or one of an unknown place, has no origin here: its own
    evidence says it."""
    rows = list(facts.get("lockfiles", ()))
    for lock in facts.get("node_lockfiles", ()):
        given = {}
        for node in lock["nodes"]:
            if (host := node.get("origin")) and host not in ("unknown", "patch"):
                given.setdefault(f"https://{host}", []).append(node["name"])
        rows.append({"path": lock["path"], "ecosystem": "npm", "origins": given,
                     "packages": [[node["name"], node["version"]] for node in lock["nodes"]]})
    return rows
