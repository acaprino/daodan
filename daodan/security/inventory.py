"""Project selections and requests, grouped only within their own evidence sites."""
from collections import defaultdict
from pathlib import Path

from daodan.core import versions
from daodan.security import catalog

MANAGERS = {"cargo": "crates", "crates.io": "crates", "pip": "pypi", "python": "pypi"}
STDLIB = {"python": {"python-stdlib"}, "pip": {"python-stdlib"}, "pypi": {"python-stdlib"}, "gomod": {"std"}}


CONDITIONS = ("marker", "group", "target", "alias", "catalog")


def _declaration(row, path):
    return (row["ecosystem"], catalog.key(row["ecosystem"], row["name"]), path, row.get("version"),
            *(row.get(field) for field in CONDITIONS))


def _site(row):
    return {k: row[k] for k in (*CONDITIONS, "sources", "optional", "version_from") if k in row}


def compatible(row, release):
    """Do not let a conflicting selection hide an independent declaration."""
    return bool(release) and (not row.get("version") or
                              versions.admits(row["ecosystem"], row["version"], release) is True)


def inventory(stack, facts, environment, gaps, references=()):
    """Preserve distinct modules, markers and evidence kinds. Declarations alone do not prove installation."""
    for row in references:
        manager = (row["manager"] or "").lower()
        eco = MANAGERS.get(manager, manager)
        name = row["package"]
        if not name or not manager or name in STDLIB.get(manager, ()):
            continue
        yield eco, name, row["version"], {"kind": "referenced", **{
            k: row[k] for k in ("path", "source", "language")}}
    selected = defaultdict(list)
    locks = set()
    for unit in facts.get("node_declarations", ()):
        for row in unit.get("locked", ()):
            path = Path(row["path"]).with_name("package.json").as_posix()
            selected[path, row["location"].removeprefix("node_modules/")].append(row)
            locks.add((row["path"], row["location"], row["name"], row.get("version")))
    for tree in facts.get("node_installations", ()):
        if tree.get("partial"):
            gaps["incomplete_node_installation"] += 1
        for row in tree["installed"]:
            if row["direct"]:
                path = (Path(tree["root"]) / "package.json").as_posix()
                selected[path, row.get("alias", row["name"])].append(row)
            yield "npm", row["name"], row["version"], {
                "kind": "installed", "root": tree["root"], "observed_at": tree["observed_at"],
                **{k: row[k] for k in ("direct", "location", "alias", "tag") if k in row}}
    python = (environment or {}).get("packages", {})
    distributions = {(root, catalog.key("pypi", name)): release
                     for root, packages in python.items() for name, release in packages.items()}

    def observed(eco, name, path, row):
        if row.get("marker"):
            return False
        if eco == "pypi" and path:
            release = distributions.get((Path(path).parent.as_posix(), catalog.key(eco, name)))
            return release is not None and compatible(row, release)
        return eco == "npm" and any(
            compatible(row, choice.get("version")) or choice.get("tag") == row.get("version")
            for choice in selected.get((path, name), ()))

    represented = set()
    for module in stack.get("modules", ()):
        resolved = module.get("resolved_libraries", ())
        seen = defaultdict(list)
        for row in resolved:
            eco, name = row["ecosystem"], row["name"]
            # A direct npm lock selection can also be projected into a module. Keep its one original lock site.
            if eco == "npm" and (row.get("path"), row.get("location"), name, row.get("version")) in locks:
                continue
            seen[(eco, catalog.key(eco, name), row.get("marker"), row.get("target"))].append(row.get("version"))
            yield eco, name, row.get("version"), {
                "kind": "resolved", "module": module["id"],
                **{k: row[k] for k in ("path", "direct", "marker", "sources") if k in row}}
        for row in module.get("libraries", ()):
            key = row["ecosystem"], catalog.key(row["ecosystem"], row["name"]), row.get("marker"), row.get("target")
            represented.add(_declaration(row, row.get("path")))
            if observed(row["ecosystem"], row["name"], row.get("path"), row):
                continue
            if not any(compatible(row, version) for version in seen[key]):
                yield row["ecosystem"], row["name"], row.get("version"), {
                    "kind": "declared", "module": module["id"],
                    **{k: row[k] for k in ("path", "line") if k in row}, **_site(row)}
    # Fast scans may find a declaration before any native model assigns it to a build module.
    # These are the same external package facts and exclusion rules used by technologies.derive.
    if facts.get("packages"):
        from daodan.core import service_registry, stack_recognition
        excluded = stack_recognition._left_out(facts)
        for eco, name, path, line, row in service_registry.package_declarations(facts["packages"]):
            if service_registry._is_excluded(path, excluded):
                continue
            if _declaration(row, path) in represented or observed(eco, name, path, row):
                continue
            yield eco, name, row.get("version"), {
                "kind": "declared", "path": path, "line": line, **_site(row)}
    for declaration in facts.get("node_declarations", ()):
        for row in declaration.get("locked", ()):
            yield "npm", row["name"], row.get("version"), {
                "kind": "locked", "path": row["path"], "location": row["location"]}
        gaps["ignored_lock_entries"] += declaration.get("ignored_lock_entries", 0)
    for root, packages in python.items():
        for name, version in packages.items():
            yield "pypi", name, version, {"kind": "installed", "root": root, "source": environment["source"]}
