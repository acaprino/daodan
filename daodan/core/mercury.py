"""Mercury inventory boundary. File matches are candidates. A lock records selections, never an install."""
from pathlib import PurePosixPath
import re

from daodan.core import graph_algorithms

LOCKS = {"pnpm-lock.yaml": "pnpm", "bun.lock": "bun", "yarn.lock": "yarn"}
GROUPS = {"dependencies", "devDependencies", "optionalDependencies"}
# These are identifiers already extracted by the native parsers, never lines from a manifest.
NAME = re.compile(r"(?:@[\w.-]+/)?[\w.-]+", re.ASCII)
TOKEN = re.compile(r"[\w@./()=+-]{1,2048}", re.ASCII)
TOOL = re.compile(r"[\w.-]+", re.ASCII)
VERSION = re.compile(r"[\w .+*|<>=^~,!()-]{1,256}", re.ASCII)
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


def _npm_lock(row, files):
    """Validate physical slots and direct workspace sites before they enter the snapshot."""
    path = PurePosixPath(row["path"])
    nodes, skipped = row["nodes"], row["skipped"]
    if (path.name not in ("package-lock.json", "npm-shrinkwrap.json") or not isinstance(nodes, list)
            or type(skipped) is not int or skipped < 0):
        raise ValueError
    locked = []
    seen = set()
    for node in nodes:
        if not isinstance(node, dict) or node.keys() - {"location", "name", "version", "workspace"}:
            raise ValueError
        location = node["location"]
        if (not _token(TOKEN, location) or not _token(NAME, node["name"]) or not _token(VERSION, node["version"])
                or location in seen or any(part in ("", ".", "..") for part in location.split("/"))):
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
    return {"path": row["path"], **({"locked": locked} if locked else {}),
            **({"ignored_lock_entries": skipped, "lock_gaps": {"missing_identity_or_version": skipped}}
               if skipped else {})}


def facts(payload, files, gaps, source):
    """Accept only the supported collections and sites in this scan. Reject malformed files individually."""
    result = {}
    for field, facet in (("managerFiles", "manager_files"), ("toolchains", "toolchains"),
                         ("nodeLocks", "node_lockfiles"), ("npmLocks", "npm_selections"),
                         ("readerGaps", "reader_gaps")):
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
                    if not _token(TOOL, row["tool"]) or not _token(VERSION, row["version"]):
                        raise ValueError
                    value = {"declared_in": path, "tool": row["tool"], "version": row["version"]}
                elif field == "npmLocks":
                    value = _npm_lock(row, files)
                elif field == "nodeLocks":
                    value = _lock(row, files)
                else:
                    if row["reason"] not in {"unreadable", "invalid-or-unsupported", "binary-lock", "partial-lock", "git-source"}:
                        raise ValueError
                    detail = ("Git dependencies preserve graph edges but have no npm coordinates."
                              if row["reason"] == "git-source" else f"Mercury could not read all facts ({row['reason']}).")
                    gaps.append({"kind": "model_partial", "source": source, "path": path, "detail": detail})
                    continue
                result.setdefault(facet, []).append(value)
            except (ValueError, KeyError, TypeError):
                gaps.append({"kind": "evidence_malformed", "source": source, "field": field})
    return result


def selection_graph(lock):
    """Two reachability sets, as in Scalibr's pnpm v9 reader. Keep peer keys until both visits finish."""
    if lock["manager"] != "pnpm":
        return lock
    links = {}
    for edge in lock["edges"]:
        links.setdefault(edge["from"], []).append(edge["to"])
    def visit(dev):
        starts = {edge["to"] for edge in lock["roots"] if (edge["group"] == "devDependencies") == dev}
        return graph_algorithms.reachable(starts, lambda key: links.get(key, ()))
    ordinary, development = visit(False), visit(True)
    def package(row):
        return row["name"], row["version"], row.get("origin")
    runtime = {package(node) for node in lock["nodes"] if node["key"] in ordinary}
    nodes = []
    for node in lock["nodes"]:
        if node["key"] in development and package(node) not in runtime and not lock["skipped"]:
            node = {**node, "dev_only": True}
        nodes.append(node)
    return {**lock, "nodes": nodes}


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
