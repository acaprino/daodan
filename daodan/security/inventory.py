"""Project selections and requests, grouped only within their own evidence sites."""
from collections import defaultdict
from dataclasses import dataclass, field
from pathlib import Path, PurePosixPath
from string import ascii_letters, digits

from daodan.core import ecosystems, versions
from daodan.core.module_derive import PREMAP_KIND_ECOSYSTEM
from daodan.core.premap import origins
from daodan.core.python_manifests import is_requirements
from daodan.security import catalog

OBSERVED = ("installed", "referenced")  # the sites that do not say which file selects the package
STDLIB = {"pypi": {"python-stdlib"}, "go": {"std"}}
CONDITIONS = ("marker", "group", "target", "alias", "catalog", "context")


def _declaration(row, path):
    return (row["ecosystem"], catalog.key(row["ecosystem"], row["name"]), path, row.get("version"),
            versions.npm_alias_target(row), *(row.get(field) for field in CONDITIONS))


def _site(row):
    return {k: row[k] for k in (*CONDITIONS, "sources", "optional", "version_from", "declared_in", "requested_in") if k in row}


def _request(row, **site):
    name = row["name"]
    if target := versions.npm_alias_target(row):
        site["alias"] = name
        name = target
    return row["ecosystem"], name, row.get("version"), {"kind": "declared", **site, **_site(row)}


def _remaining(facts, projected, represented, observed):
    """Preserve evidence without an owning module, even in a partially modeled workspace."""
    from daodan.core import service_registry, stack_recognition
    excluded = stack_recognition._left_out(facts)
    # Graphs without a physical module (e.g. a configure that stopped after
    # restoring packages) still have a resolver-owned, reachable closure.
    for graph in facts.get("package_graphs", ()):
        eco, path = graph["ecosystem"], graph["path"]
        if service_registry._is_excluded(path, excluded):
            continue
        from daodan.core import technologies
        for index, member in enumerate(graph["nodes"]):
            manifest = member.get("manifest")
            if not manifest or (eco, path, manifest) in projected or service_registry._is_excluded(manifest, excluded):
                continue
            for row in technologies._resolved_libraries(graph, index):
                yield eco, row["name"], row.get("version"), {
                    "kind": "resolved", "path": path,
                    "direct": row["direct"], **_site(row)}

    images = defaultdict(list)
    for name, path, line, reference in service_registry.image_sites(facts):
        images[name, path].append((line, reference))
    for service in facts.get("configured_services", ()):
        if service.get("image") and (image := service_registry.declared_image(service["image"])):
            path, _ = service_registry.service_site(service)
            images[image, path].append((service.get("image_line"), service["image"]))
    for (name, path), sites in images.items():
        if service_registry._is_excluded(path, excluded):
            continue
        for line, reference in dict.fromkeys(sites):
            yield "docker", name, reference, {"kind": "declared", "path": path, "line": line}

    for eco, name, path, line, row in service_registry.package_declarations(facts.get("packages")):
        if eco == "docker" and (name, path) in images:
            continue
        if service_registry._is_excluded(path, excluded):
            continue
        if _declaration(row, path) in represented or observed(eco, name, path, row):
            continue
        yield _request(row, path=path, line=line)


def inventory(stack, facts, environment, gaps, references=()):
    """Preserve distinct modules, markers and evidence kinds. Declarations alone do not prove installation."""
    for row in references:
        manager = (row["manager"] or "").lower()
        eco = ecosystems.canonical(manager)
        name = row["package"]
        if not name or not manager or name in STDLIB.get(eco, ()):
            continue
        yield eco, name, row["version"], {"kind": "referenced", "manager": manager, **{
            k: row[k] for k in ("path", "source", "language")}}
    selected = defaultdict(list)
    locks = set()
    for unit in facts.get("node_declarations", ()):
        for row in unit.get("locked", ()):
            if slot := versions.npm_lock_slot(row):
                selected[slot].append(row)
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
    environments = {}
    if python and facts.get("units"):
        from daodan.core.technologies import python_environments
        environments = python_environments(facts)
    distributions = {(root, catalog.key("pypi", name)): release
                     for root, packages in python.items() for name, release in packages.items()}

    def observed(eco, name, path, row):
        if row.get("marker") or row.get("target"):
            return False
        if eco == "pypi" and path:
            root = environments.get(path) or row.get("environment_root") or Path(path).parent.as_posix()
            release = distributions.get((root, catalog.key(eco, name)))
            return versions.library_match(row, {"version": release}) is True
        return eco == "npm" and any(
            versions.library_match(row, choice) is True
            for choice in selected.get((path, name), ()))

    represented = set()
    projected = set()
    for module in stack.get("modules", ()):
        seen = defaultdict(list)
        for row in versions.library_resolutions(module):
            eco, name = row["ecosystem"], row["name"]
            if row.get("declared_in"):
                projected.add((eco, row.get("path"), row["declared_in"]))
            # A direct npm lock selection can also be projected into a module. Keep its one original lock site.
            if eco == "npm" and (row.get("path"), row.get("location"), name, row.get("version")) in locks:
                continue
            seen[versions.library_key(row)].append(row)
            yield eco, name, row.get("version"), {
                "kind": "resolved", "module": module["id"],
                **{k: row[k] for k in ("path", "direct") if k in row}, **_site(row)}
        for row in module.get("libraries", ()):
            represented.add(_declaration(row, row.get("path")))
            if observed(row["ecosystem"], row["name"], row.get("path"), row):
                continue
            if not any(versions.library_match(row, choice) is True for choice in seen[versions.library_key(row)]):
                yield _request(row, module=module["id"], **{k: row[k] for k in ("path", "line") if k in row})
    # Fast scans may find a declaration before any native model assigns it to a build module.
    # These are the same external package facts and exclusion rules used by technologies.derive.
    if any(facts.get(key) for key in ("packages", "package_graphs", "services", "configured_services", "docker_builds")):
        yield from _remaining(facts, projected, represented, observed)
    for tool in facts.get("toolchains", ()):
        if tool.get("tool"):
            yield "toolchain", tool["tool"], tool.get("version"), {
                "kind": "toolchain", **{k: tool[k] for k in ("declared_in", "root", "sources") if k in tool}}
    for declaration in facts.get("node_declarations", ()):
        for row in declaration.get("locked", ()):
            local = row["location"].rsplit("node_modules/", 1)[-1]
            yield "npm", row["name"], row.get("version"), {
                "kind": "locked", "path": row["path"], "location": row["location"], **_site(row),
                **({"alias": local} if local != row["name"] else {})}
        gaps["ignored_lock_entries"] += declaration.get("ignored_lock_entries", 0)
    for root, packages in python.items():
        for name, version in packages.items():
            yield "pypi", name, version, {"kind": "installed", "root": root, "source": environment["source"]}


def stated_origins(facts):
    """By ecosystem and folder, the origin the project states for each package (`premap.origins.stated`)."""
    scopes = defaultdict(lambda: defaultdict(dict))
    for eco, row in [*(("npm", row) for row in facts.get("node_declarations", ())),
                     *((PREMAP_KIND_ECOSYSTEM.get(unit["kind"], ""), unit) for unit in facts.get("units", ()))]:
        if (eco := ecosystems.canonical(eco)) in catalog.ECOSYSTEMS:
            scopes[eco][row.get("root", ".")].update(
                {ecosystems.key(eco, name): url for name, url in row.get("package_origins", {}).items()})
    return scopes


def _folders(site):
    """The folder a site speaks for and the ones above it, nearest first."""
    starts = [PurePosixPath(site["root"])] if site.get("root") else [
        PurePosixPath(site[key].partition("#")[0]).parent for key in ("declared_in", "path") if site.get(key)]
    return [str(folder) for start in starts for folder in (start, *start.parents)]


def foreign(scopes, eco, name, site, *, selected=None, run=()):
    """The origin of a package when it is not, or may not be, the public registry. What a folder states holds for the
    folders inside it, as in a workspace, unless one of those says where the package comes from. An installed or a
    referenced package does not say which file selects it: the origins the selections of its name have (`selected`, by
    folder) decide, else any statement that is not public. `run` are the folders of the files one environment installs."""
    names = [name, *([site["alias"]] if site.get("alias") else []), name.partition("/")[0] + "/"]
    many = [origins.EVERY, origins.REQUIREMENTS]
    if is_requirements(site.get("path") or ""):
        many.reverse()
    nearest, *above = _folders(site) or ["."]
    for group in [sorted({nearest, *run}), *([folder] for folder in above)]:
        stated = [scopes[eco].get(folder, {}) for folder in group]
        found = [url for folder in group for url in (selected or {}).get(folder, ())]
        found += [next(row[key] for key in names if key in row) for row in stated if not row.keys().isdisjoint(names)]
        found = found or [row[key] for row in stated for key in many if key in row][:1 if selected is None else None]
        if found:
            return next((url for url in found if url and not origins.public(eco, url)), None)
    return None


def _selected(sites, facts, scopes):
    """By package and folder, the origin of each selection: a declaration, a resolution or a lock entry."""
    from daodan.core import service_registry
    selected = defaultdict(lambda: defaultdict(list))
    sites = [row for row in sites if row[2]["kind"] not in OBSERVED]
    for _, _, path, _, row in service_registry.package_declarations(facts.get("packages")):
        manager, name, _, site = _request(row, path=path)  # one that an installed package answers is not in `sites`
        eco = ecosystems.canonical(manager)
        sites.append((eco, ecosystems.key(eco, name), site))
    for eco, name, site in sites:
        if folders := _folders(site):
            selected[eco, name][folders[0]].append(foreign(scopes, eco, name, site))
    return selected


# This is a display allowlist, not a version parser. Preserve epochs, revisions and
# range operators without copying arbitrary URLs, local paths or interpolations.
_DISPLAY = frozenset(ascii_letters + digits + " ._-+~^*!<>=|,()[]#")


def _display(value, eco):
    if not isinstance(value, str) or not 0 < len(value) <= versions.MAX_LENGTH:
        return None
    if eco == "docker":
        if set(value) <= _DISPLAY | set("/:@") and "://" not in value:
            if "@" not in value or (value.count("@") == 1 and "@sha256:" in value):
                return value
        return None
    epoch, colon, rest = value.partition(":")
    if colon and epoch.isascii() and epoch.isdecimal():
        return value if set(rest) <= _DISPLAY else None
    return value if set(value) <= _DISPLAY else None


@dataclass
class Component:
    ecosystem: str
    name: str
    value: str | None
    requested: bool
    comparable: bool
    origin: str | None = None
    evidence: list[dict] = field(default_factory=list)

    def describe(self):
        item = {"ecosystem": self.ecosystem, "name": self.name, "evidence": self.evidence,
                "category": ecosystems.describe(self.ecosystem).category}
        if value := _display(self.value, self.ecosystem):
            item["requirement" if self.requested else "version"] = value
        if self.origin:
            item["origin"] = self.origin
        return item


def components(stack, facts, environment, gaps, references=()):
    """One coordinate per release or unresolved request and origin, retaining all of its evidence sites."""
    grouped, scopes, rows, runs = {}, stated_origins(facts), [], defaultdict(set)
    for manager, name, value, site in inventory(stack, facts, environment, gaps, references):
        eco = ecosystems.canonical(manager)
        rows.append((manager, eco, ecosystems.key(eco, name), value, site))
    selected = _selected([(eco, name, site) for _, eco, name, _, site in rows], facts, scopes)
    if (environment or {}).get("packages") and facts.get("units"):
        from daodan.core.technologies import python_environments
        for path, root in python_environments(facts).items():
            runs[root].add(PurePosixPath(path).parent.as_posix())
    for manager, eco, name, value, site in rows:
        requested = site["kind"] in ("declared", "toolchain")
        identity = value
        comparable = False
        if not requested and eco in catalog.ECOSYSTEMS:
            try:
                identity = versions.release_key(eco, value)
                comparable = True
            except (TypeError, ValueError):
                pass  # The scanner reports this unresolved selection explicitly.
        if manager != eco:
            site.setdefault("manager", manager)
        origin = foreign(scopes, eco, name, site, selected=selected[eco, name] if site["kind"] in OBSERVED else None,
                         run=runs[site["root"]] if eco == "pypi" and site["kind"] == "installed" else ())
        key = eco, name, requested, identity, origin
        if key not in grouped:
            grouped[key] = Component(eco, name, value, requested, comparable, origin)
        component = grouped[key]
        if site["kind"] == "installed":
            component.value = value
        component.evidence.append(site)
    return sorted(grouped.values(), key=lambda c: (c.ecosystem, c.name, c.requested, c.value or "", c.origin or ""))
