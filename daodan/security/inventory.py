"""Project selections and requests, grouped only within their own evidence sites."""
from collections import defaultdict
from dataclasses import dataclass, field
from pathlib import Path, PurePosixPath
from string import ascii_letters, digits

from daodan.core import ecosystems, mercury, versions
from daodan.core.premap import node_workspaces, origins
from daodan.core.premap.module_graph import is_image
from daodan.security import catalog

OBSERVED = ("installed", "referenced")  # the sites that do not say which file selects the package
STDLIB = {"pypi": {"python-stdlib"}, "go": {"std"}}
CONDITIONS = ("marker", "group", "target", "alias", "catalog", "context")
PYTHON = ("pyproject.toml", "setup.cfg", "setup.py")  # `project.dynamic` leaves the requests to the last two
# The manifests whose requests each lockfile answers. pylock.toml can be an export of one of the others, which come first.
ANSWERS = {"package-lock.json": ("package.json",), "npm-shrinkwrap.json": ("package.json",),
           "pnpm-lock.yaml": ("package.json",), "yarn.lock": ("package.json",), "bun.lock": ("package.json",),
           "Cargo.lock": ("Cargo.toml",), "uv.lock": PYTHON, "poetry.lock": PYTHON, "pdm.lock": PYTHON,
           "Pipfile.lock": ("Pipfile",), "pylock.toml": PYTHON}
# The requests that no lockfile holds: the build and Hatch install them in environments of their own.
APART = ("build-system.requires", "tool.hatch.envs.")
# What the project needs a package for, by the section of the manifest or the group of the lockfile that asks for it.
# After a final dot, the project's own name for it.
SCOPES = {
    "runtime": ("prod", "dependencies", "peerDependencies", "packages", "project.dependencies", "tool.poetry.dependencies",
                "setup.install_requires", "options.install_requires", "requires"),
    "dev": ("dev", "devDependencies", "dev-dependencies", "dev-packages", "dependency-groups.", "tool.uv.dev-dependencies",
            "tool.pdm.dev-dependencies.", "tool.poetry.dev-dependencies", "tool.poetry.group.", "tool.hatch.envs.", "envs.",
            "tools"),
    "build": ("build-dependencies", "build-system.requires", "build-requires", "python-requires", "msbuild-sdks"),
    "optional": ("optional", "optionalDependencies", "project.optional-dependencies.", "setup.extras_require",
                 "setup.extras_require.", "options.extras_require."),
}


def _declaration(row, path):
    return (row["ecosystem"], catalog.key(row["ecosystem"], row["name"]), path, row.get("version"),
            versions.npm_alias_target(row), *(row.get(field) for field in CONDITIONS))


def _site(row):
    return {k: row[k] for k in (*CONDITIONS, "sources", "optional", "version_from", "declared_in", "requested_in") if k in row}


def _request(row, **site):
    name, version = row["name"], row.get("version")
    if target := versions.npm_alias_target(row):
        site["alias"] = name
        name = target
    if (digest := row.get("digest")) and digest != version:  # of an image, as Docker writes it after the tag
        version = f"{version}@{digest}" if version else digest
    return row["ecosystem"], name, version, {"kind": "declared", **site, **_site(row)}


def _scope(site):
    if group := site.get("group"):
        for scope, names in SCOPES.items():
            if any(group.startswith(name) if name.endswith(".") else group == name for name in names):
                return scope
        if site["kind"] == "locked":  # Poetry's groups, the only ones a lockfile names as the project does
            return "dev"
    return None


def _asks(row, path):
    """The line of a pnpm or Yarn catalog, or of a file that pip takes only as constraints, asks for nothing: the files
    that take their version from it do, each package.json and the catalog's own file when its `overrides` do."""
    return not row.get("catalog") or PurePosixPath(path or "").name == "package.json" or path in row.get("used_in", ())


def _place(site):
    """Where a request stands. The file of its catalog can be above the project, and says nothing of its registries."""
    return site.get("path"), None if site.get("catalog") else site.get("declared_in"), site.get("alias")


def _lock_answers(facts, members):
    """By ecosystem and manifest, the releases of each package in its lockfile, which is its folder's or its workspace's,
    each after the path of that file.
    `members` has the package.json of the members of the npm workspaces, each with the tool of its workspace."""
    held = {}
    locks = [(PurePosixPath(lock["path"]), lock) for lock in mercury.releases(facts) if lock.get("packages")]
    for path, lock in sorted(locks, key=lambda item: item[0].name == "pylock.toml"):
        eco = lock["ecosystem"]
        places = [(eco, path.with_name(manifest).as_posix()) for manifest in ANSWERS.get(path.name, ())]
        if not places or path.name == "pylock.toml" and places[0] in held:
            continue
        # Only pnpm can give a member a lockfile of its own. The other tools read the workspace's alone.
        if (tool := members.get(places[0][1])) and (tool, path.name) != ("pnpm", "pnpm-lock.yaml"):
            continue
        releases = held.setdefault(places[0], defaultdict(set))
        held.update(dict.fromkeys(places, releases))
        if "requests" in lock:
            # A member's own pnpm file blocks inheritance even when its importer is stale.
            continue
        for name, version, *_ in lock["packages"]:
            releases[ecosystems.key(eco, name)].add((lock["path"], version))
    for space in facts.get("workspace", ()):
        eco = ecosystems.canonical(space["tool"])
        for manifest in {name for names in ANSWERS.values() for name in names}:
            if releases := held.get((eco, (PurePosixPath(space["root"]) / manifest).as_posix())):
                for member in space.get("members", ()):
                    place = eco, (PurePosixPath(member) / manifest).as_posix()
                    held[place] = held.get(place, releases) if space["tool"] == "pnpm" else releases
    return held


def _remaining(facts, projected, represented, asked):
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
        if not _asks(row, path) or eco == "docker" and (name, path) in images:
            continue
        if service_registry._is_excluded(path, excluded):
            continue
        if _declaration(row, path) not in represented:
            yield asked(row, path=path, line=line)


def inventory(stack, facts, environment, gaps, references=()):
    """Preserve distinct modules, markers and evidence kinds. Declarations alone do not prove installation: one that a
    known release answers has that release, and its own version in `requirement`."""
    for row in references:
        manager = (row["manager"] or "").lower()
        eco = ecosystems.canonical(manager)
        name = row["package"]
        if not name or not manager or name in STDLIB.get(eco, ()):
            continue
        yield eco, name, row["version"], {"kind": "referenced", "manager": manager, **{
            k: row[k] for k in ("path", "source", "language")}}
    from daodan.core import service_registry
    # Step 3 reads the lockfiles before step 4 knows the submodules, whose requests are left out too.
    submodules = tuple(row["path"] for row in facts.get("excluded", ()) if row.get("why") == "submodule")
    units, lockfiles, graphs = (
        [row for row in facts.get(facet, ()) if not service_registry._is_excluded(row.get(place), submodules)]
        for facet, place in (("node_declarations", "root"), ("lockfiles", "path"), ("node_lockfiles", "path")))
    targets = (environment or {}).get("uv_targets")
    if isinstance(targets, dict):
        lockfiles = [mercury.targeted_lock(lock, targets) for lock in lockfiles]
    # npm puts at the root what a member of the workspace has not in its own folder.
    above, members = {}, {}
    for space in facts.get("workspace", ()):
        manifests = {(PurePosixPath(member) / "package.json").as_posix() for member in space.get("members", ())}
        if space["tool"] == "npm":
            above.update(dict.fromkeys(manifests, (PurePosixPath(space["root"]) / "package.json").as_posix()))
        if ecosystems.canonical(space["tool"]) == "npm":
            members.update(dict.fromkeys(manifests, space["tool"]))
    installed, slots = defaultdict(list), defaultdict(list)
    selections, moved = defaultdict(set), defaultdict(set)
    # An override replaced these requests: the release it chose answers them, whatever range they ask for.
    for _, rule, row in mercury.overridden(facts):
        for request in rule.get("requests", ()):
            if request["to"] == row["location"]:
                moved[request["declared_in"], rule["selector"][-1]["name"]].add((row["name"], row["version"]))
    pnpm = {PurePosixPath(lock["path"]).with_name("package.json").as_posix(): lock
            for lock in [*lockfiles, *graphs] if PurePosixPath(lock["path"]).name == "pnpm-lock.yaml"
            and (lock.get("packages") or "nodes" in lock)}

    def pnpm_owns(manifest, owner):
        """Only pnpm lets a member have its own lockfile. Its selections take precedence."""
        return members.get(manifest, "pnpm") == "pnpm" and (owner == manifest or owner not in pnpm)

    for manifest, lock in pnpm.items():
        for edge in lock.get("requests", ()):
            owner = edge["declared_in"]
            if pnpm_owns(manifest, owner):
                name, version, *_ = lock["packages"][edge["to"]]
                selections[owner, edge["name"], edge["group"]].add((name, version))
    for lock in graphs:
        direct = defaultdict(list)
        manifest = PurePosixPath(lock["path"]).with_name("package.json").as_posix()
        for edge in lock["roots"]:
            if edge.get("declared_in"):
                direct[edge["to"]].append(edge)
        # pnpm reports dev_only. Yarn and Bun carry the groups reached in the pre-map.
        whole = lock["manager"] == "pnpm" and not lock["skipped"]
        for node in lock["nodes"]:
            edges, dev = direct[node["key"]], node.get("dev_only")
            if lock["manager"] == "yarn" and manifest not in members:
                # The descriptor selects a release for this manifest, local name and section.
                # A transitive use of the same release can contribute a different group.
                for edge in edges:
                    selections[edge["declared_in"], edge["name"], edge["group"]].add((node["name"], node["version"]))
            if lock["manager"] == "bun" and manifest not in members:
                for edge in edges:  # one place for each name of a manifest, as in npm's tree
                    slots[edge["declared_in"], edge["name"]].append({**node, "path": lock["path"]})
            if "groups" in node:
                edges = [{"group": group} for group in node["groups"]] or [{}]
            elif not edges or not dev and all(edge["group"] == "devDependencies" for edge in edges):
                edges = [*edges, {"group": "dev" if dev else "prod"} if whole else {}]
            for edge in edges:
                owner = edge.get("declared_in")
                if owner and (lock["manager"] != "pnpm" or pnpm_owns(manifest, owner)):
                    slots[owner, edge["name"]].append({**node, "path": lock["path"]})
                yield "npm", node["name"], node["version"], {
                    "kind": "locked", "path": lock["path"], "manager": lock["manager"], "key": node["key"],
                    **{key: edge[key] for key in ("declared_in", "group") if key in edge},
                    **({"alias": edge["name"]} if owner and edge["name"] != node["name"] else {}),
                    **({"origin": node["origin"]} if "origin" in node else {}),
                    **({"dev_only": True} if dev else {})}
    for tree in facts.get("node_installations", ()):
        if tree.get("partial"):
            gaps["incomplete_node_installation"] += 1
        for row in tree["installed"]:
            if row["direct"]:
                path = (Path(tree["root"]) / "package.json").as_posix()
                installed[path, row.get("alias", row["name"])].append(row)
            yield "npm", row["name"], row["version"], {
                "kind": "installed", "root": tree["root"], "observed_at": tree["observed_at"],
                **{k: row[k] for k in ("direct", "location", "alias", "tag") if k in row}}
    locks = {(lock["path"], node["key"], node["name"], node["version"]) for lock in graphs for node in lock["nodes"]}
    for unit in units:
        for row in unit.get("locked", ()):
            slot = versions.npm_lock_slot(row)
            if slot and PurePosixPath(row["path"]).with_name("package.json").as_posix() not in members:
                slots[slot].append(row)
            locks.add((row["path"], row["location"], row["name"], row.get("version")))
    python = (environment or {}).get("packages", {})
    environments = {}
    if python and facts.get("units"):
        from daodan.core.technologies import python_environments
        environments = python_environments(facts)
    distributions = {(root, catalog.key("pypi", name)): release
                     for root, packages in python.items() for name, release in packages.items()}

    # Yarn resolves exact descriptors. A compatible transitive cannot replace a missing descriptor.
    held = _lock_answers({**facts, "lockfiles": lockfiles,
                          "node_lockfiles": [lock for lock in graphs if lock["manager"] != "yarn"]}, members)

    def answers(row, path, resolved):
        """The releases that answer a request, from the closest knowledge of what the project installs: a lockfile can be
        older, or of another tool."""
        eco, name = ecosystems.canonical(row["ecosystem"]), row["name"]
        if row.get("group") == "tools":  # mise puts each in a folder of its own
            return

        def placed(found):
            return found.get((path, name)) or found.get((above.get(path), name), ()) if eco == "npm" else ()

        if not row.get("marker") and not row.get("target"):
            if eco == "pypi" and path:
                root = environments.get(path) or row.get("environment_root") or Path(path).parent.as_posix()
                yield {"version": distributions.get((root, catalog.key(eco, name)))}
            yield from placed(installed)
        yield from resolved
        if eco == "npm" and len(moved.get((path, name), ())) == 1:
            (found, release), = moved[path, name]
            yield {"name": found, "version": release, "moved": True}
        target = versions.npm_alias_target(row) or name
        # npm's and pnpm's lockfiles say the release at the place of the request, whatever it asks for.
        locked = {(slot["name"], slot.get("version")) for slot in placed(slots)}
        exact = {slot["path"] for slot in placed(slots)}
        if eco == "npm" and row.get("version"):
            locked.update(selections.get((path, name, row.get("group")), ()))
        # Without a version it asks for a repository, an address or a folder, which no release answers.
        if not (row.get("group") or "").startswith(APART) and (
                eco not in ("npm", "crates") or row.get("version") or row.get("inherited")):
            locked.update((target, release) for lock, release in held.get((eco, path), {}).get(ecosystems.key(eco, target), ())
                          if lock not in exact)
        # A lockfile holds the releases for every marker and target, those of transitive requests too: one alone answers.
        choices = [choice for found, release in locked
                   if versions.library_match(row, choice := {"name": found, "version": release}) is True]
        if len(choices) == 1:
            yield from choices

    def asked(row, resolved=(), **site):
        eco, name, stated, site = _request(row, **site)
        answer = next((choice for choice in answers(row, site.get("path"), resolved)
                       if choice.get("moved") or versions.library_match(row, choice) is True), None)
        if not answer:
            return eco, name, stated, site
        if answer.get("moved") and answer["name"] != name:  # the override also names another package
            name, site = answer["name"], {**site, "alias": row["name"]}
        return eco, name, answer["version"], {**site, "requirement": _display(stated or "*", eco)}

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
            if _asks(row, row.get("path")):
                represented.add(_declaration(row, row.get("path")))
                yield asked(row, seen[versions.library_key(row)], module=module["id"],
                            **{k: row[k] for k in ("path", "line") if k in row})
    # Fast scans may find a declaration before any native model assigns it to a build module.
    # These are the same external package facts and exclusion rules used by technologies.derive.
    if any(facts.get(key) for key in ("packages", "package_graphs", "services", "configured_services", "docker_builds")):
        yield from _remaining(facts, projected, represented, asked)
    for tool in facts.get("toolchains", ()):
        if tool.get("tool"):
            yield "toolchain", tool["tool"], tool.get("version"), {
                "kind": "toolchain", **{k: tool[k] for k in ("declared_in", "root", "sources") if k in tool}}
    for declaration in units:
        for row in declaration.get("locked", ()):
            local = row["location"].rsplit("node_modules/", 1)[-1]
            for group in row.get("groups") or (None,):
                yield "npm", row["name"], row.get("version"), {
                    "kind": "locked", "path": row["path"], "location": row["location"], **_site(row),
                    **({"group": group} if group else {}), **({"alias": local} if local != row["name"] else {})}
        gaps["ignored_lock_entries"] += declaration.get("ignored_lock_entries", 0)
    for lock in lockfiles:
        for name, version, *groups in lock.get("packages", ()):
            for group in groups or (None,):
                yield lock["ecosystem"], name, version, {
                    "kind": "locked", "path": lock["path"], **({"group": group} if group else {}),
                    **({"target": lock["target"]} if lock.get("target") else {})}
        gaps["ignored_lock_entries"] += lock.get("ignored", 0)
    for root, packages in python.items():
        for name, version in packages.items():
            yield "pypi", name, version, {"kind": "installed", "root": root, "source": environment["source"]}


def _places(path):
    """Where something can be said of a site: its path and the folders above it, nearest first."""
    place = PurePosixPath(path)  # `pyproject.toml#dev` is a part of a file
    yield str(place.with_name(place.name.partition("#")[0] or place.name) if place.name else place)
    yield from map(str, place.parents)


class Origins:
    """Where a site's package comes from, as the facts `package_origins` say. None: the public registry, or no word."""

    def __init__(self, sites, facts, environment):
        self.stated = {(row["ecosystem"], row["path"]): {
            ecosystems.key(row["ecosystem"], name): url for name, url in row["origins"].items()}
            for row in facts.get("package_origins", ())}
        # The (path, declared_in, alias) of the declarations, resolutions and lock entries of a package, by folder and by
        # the root of the installation they are part of: a Python environment, or a Node tree. Under None, all of them.
        self.selections, self.installed = defaultdict(lambda: defaultdict(set)), defaultdict(set)
        self.files = defaultdict(set)  # by root, the files a Python environment installs
        # By the folder of a package.json, the root of its npm project: the one that a manager stated, else the topmost
        # folder whose `node_modules` it takes packages from, else itself when it has a lockfile. Folders above come first.
        self.managers = {row["root"]: row["manager"] for row in facts.get("node_declarations", ()) if row.get("manager")}
        self.trees = {root: root for root in self.managers}
        for tree in sorted(facts.get("node_installations", ()), key=lambda tree: tree["root"]):
            owners = {row["location"].partition("node_modules")[0].rstrip("/") or "." for row in tree["installed"]}
            if owners:  # an installation that failed, or gave only private packages, says nothing of the root
                root = [tree["root"], *(place for place in _places(tree["root"]) if place in owners)][-1]
                self.trees[tree["root"]] = self.trees.setdefault(root, root)
        for space in facts.get("workspace", ()):
            if space["tool"] in ("npm", *node_workspaces.PROBES):
                self.trees.update(dict.fromkeys((space["root"], *space.get("members", ())), space["root"]))
        # The npm projects whose packages are known: one that is not among them is not in the project. `listed`: not even
        # as a package that the reader of the installed ones left out.
        locked = {self._root(row["root"]) for row in facts.get("node_declarations", ())
                  if row.get("manager") == "npm" and row.get("locked")}
        rows = [(self._root(row["root"]), row) for row in facts.get("node_installations", ())]
        self.known = locked | {root for root, row in rows if row["installed"]}
        self.listed = locked | self.known - {root for root, row in rows if row.get("partial")}
        self.answers = {}
        from daodan.core import service_registry
        from daodan.core.technologies import python_environments
        python = (environment or {}).get("packages") or ()
        environments = python_environments(facts) if python and facts.get("units") else {}
        # By ecosystem and folder, the root of the project that installs its packages: it has a lockfile or an environment.
        self.projects = defaultdict(dict)
        for manager, _, _, site in sites:
            if site["kind"] == "locked":
                folder = PurePosixPath(site["path"]).parent.as_posix()
                self.projects[ecosystems.canonical(manager)][folder] = folder
        # An environment can hold also what a manifest without a lockfile asks for. Then no lockfile speaks for all of it.
        locking = set(self.projects["pypi"])
        shared = {root for path, root in environments.items() if locking.isdisjoint(_places(path))}
        self.projects["pypi"].update({root: root for root in python} | {
            folder: root for folder, root in ((PurePosixPath(path).parent.as_posix(), root) for path, root in environments.items())
            if folder not in locking or root not in shared})
        self.projects["npm"].update(self.trees)
        if not self.stated:
            return
        for path, root in environments.items():
            self.files[root].add(path)
        # A declaration that an installed package answers is not in `sites`.
        declared = [_request(row, path=path) for _, _, path, _, row
                    in service_registry.package_declarations(facts.get("packages")) if _asks(row, path)]
        for manager, name, _, site in [*declared, *sites]:
            if site["kind"] not in OBSERVED:
                eco = ecosystems.canonical(manager)
                package, row = (eco, ecosystems.key(eco, name)), _place(site)
                for path in filter(None, row[:2]):
                    folder = PurePosixPath(path).parent.as_posix()
                    self.selections[package][folder].add(row)
                    self.installed[*package, self._root(folder) if eco == "npm" else environments.get(path)].add(row)
                    self.installed[*package, None].add(row)
            elif manager == "npm" and site["kind"] == "installed":  # its tree holds it, even if no file selects it
                self.installed.setdefault(("npm", ecosystems.key("npm", name), self._root(site["root"])), set())

    def project(self, eco, site):
        """The root of the project that a site is part of: the nearest that has one, else its own folder."""
        here = site.get("root") or PurePosixPath(site.get("path") or ".").parent.as_posix()
        return next((self.projects[eco][place] for place in _places(here) if place in self.projects[eco]), here)

    def _roots(self, path):
        """The roots of the npm projects around a path, nearest first: the members of a workspace share theirs."""
        return (self.trees[place] for place in _places(path) if place in self.trees)

    def _root(self, path):
        return next(self._roots(path), None)

    def _said(self, eco, name, *paths, alias=None):
        """(origin, does a lockfile say it is the public registry?). The nearest place that names the package, or whose
        lockfile holds it, decides, unless a nearer one sets a registry that is not public for its scope or for all.
        Above the root of an npm project only the settings hold, and not for one that npm or Bun locked: Yarn reads them
        there, and pnpm in the folder of its workspace. Nor does the npm lockfile of a folder above speak for a package
        that a nearer one holds without its registry."""
        scope = every = unsaid = None
        for path in [path for path in paths if path] or ["."]:
            root, own = self._root(path) if eco == "npm" else None, True
            for place in _places(path):
                said = self.stated.get((eco, place), {})
                url = own and (said.get(name) or said.get(alias))
                if url and url != origins.UNSAID:
                    return url, False
                unsaid = url or eco == "npm" and unsaid
                if own and origins.LOCKED in said and not unsaid:
                    return said[origins.LOCKED], True
                scope, every = scope or said.get(name.partition("/")[0] + "/"), every or said.get(origins.EVERY)
                if (url := scope or every) and not origins.public(eco, url):
                    return url, False
                own = own and place != root
                if not own and self.managers.get(root) in ("npm", "bun"):
                    break
        return None, False

    def of(self, eco, name, site):
        if site["kind"] == "locked" and site.get("origin"):
            host = site["origin"]
            url = "https://" + host
            try:
                if not origins.public(eco, url):
                    return url if host not in ("unknown", "patch") else host
            except ValueError:
                return "unknown"
        if not self.stated:
            return None
        if site["kind"] not in OBSERVED:
            return self._first(eco, name, [_place(site)])
        if site.get("direct") and site.get("alias"):  # the package.json that gives it this other name asks for it
            return self._first(eco, name, [((PurePosixPath(site["root"]) / "package.json").as_posix(), None, site["alias"])])
        # Installed and imported packages do not say which file selects them. A Python environment's: one of its files.
        # Else the nearest folder where one does, else any of the same installation: no npm package manager reads what
        # another project says. A dependency of another package: what holds for all. Node finds a package that the
        # nearest project is known not to have in the `node_modules` of one above. When they are all known not to have
        # it, the code comes to it through a file of another project (a link, a relative import): any that has it.
        here = site.get("root") or PurePosixPath(site.get("path") or ".").parent.as_posix()
        root, files, folders = None, (), self.selections.get((eco, name), {})
        if eco == "npm":
            root = near = self._root(here)
            if near in self.known:
                around = list(self._roots(here))
                root = next((root for root in around if (eco, name, root) in self.installed
                             or name in self.stated.get((eco, root), ())),  # its lockfile names one that no row has
                            None if self.listed.issuperset(around) else near)
            here = here if root in (near, None) else root
        elif eco == "pypi":
            root = next((place for place in _places(here) if place in self.files), None)
            files = self.files.get(root, ())
        place = None
        if site["kind"] == "referenced" or not files:
            above = PurePosixPath(root).parents if eco == "npm" and root else ()
            place = next((place for place in _places(here) if place in folders and PurePosixPath(place) not in above), None)
        rows = folders[place] if place else self.installed.get((eco, name, root))
        key = (eco, name, place, root) if rows else (eco, name, None if files else here, root, site.get("alias"))
        if key not in self.answers:
            self.answers[key] = self._first(eco, name, rows or [(path, None, site.get("alias")) for path in files or [here]])
        return self.answers[key]

    def _first(self, eco, name, rows):
        """A lockfile's word that it is the public registry comes first, then an origin that is not."""
        said = [self._said(eco, name, path, declared_in, alias=alias) for path, declared_in, alias in rows]
        return None if any(locked for _, locked in said) else min(
            (url for url, _ in said if url and not origins.public(eco, url)), default=None)


# This is a display allowlist, not a version parser. Preserve epochs, revisions and
# range operators without copying arbitrary URLs, local paths or interpolations.
_DISPLAY = frozenset(ascii_letters + digits + " ._-+~^*!<>=|,()[]#")


def _display(value, eco):
    if not isinstance(value, str) or not 0 < len(value) <= versions.MAX_LENGTH:
        return None
    if eco == "docker":
        return value if set(value) <= _DISPLAY | set("/:@") and "://" not in value and is_image(value) else None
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
    projects: list[str] = field(default_factory=list)  # of each evidence site

    def scope(self):
        """What needs the package, as its evidence says. `unknown` beside `dev`, `build` or `optional`: production can
        need it too, since what selects the release does not say who does. Where a lockfile of the project holds it, only
        that counts for the project."""
        # A conditional declaration still documents the request. For this release
        # its project's evaluated uv paths decide which groups apply on the target.
        sites = list(zip(self.projects, self.evidence, strict=True))
        targeted = {project for project, site in sites if site["kind"] == "locked" and site.get("target")}
        said = [(project, site["kind"], _scope(site)) for project, site in sites
                if not (project in targeted and site["kind"] == "declared" and site.get("marker"))]
        found = {scope for _, _, scope in said if scope}
        locked = {project for project, kind, _ in said if kind == "locked"}
        if found and "runtime" not in found and any(
                scope is None and (kind == "locked" or kind != "declared" and project not in locked)
                for project, kind, scope in said):
            found.add("unknown")
        return [scope for scope in (*SCOPES, "unknown") if scope in found]

    def describe(self):
        item = {"ecosystem": self.ecosystem, "name": self.name, "evidence": self.evidence,
                "category": ecosystems.describe(self.ecosystem).category}
        if value := _display(self.value, self.ecosystem):
            item["requirement" if self.requested else "version"] = value
        if self.origin:
            item["origin"] = self.origin
        if scope := self.scope():
            item["scope"] = scope
        return item


def components(stack, facts, environment, gaps, references=()):
    """One coordinate per release or unresolved request and origin, retaining all of its evidence sites."""
    grouped = {}
    # The requests that a release answers come last: they are more evidence of it, and never a release of their own.
    rows = sorted(inventory(stack, facts, environment, gaps, references), key=lambda row: "requirement" in row[3])
    sources = Origins(rows, facts, environment)
    for manager, name, value, site in rows:
        eco = ecosystems.canonical(manager)
        name = ecosystems.key(eco, name)
        requested = site["kind"] in ("declared", "toolchain") and "requirement" not in site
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
        origin = sources.of(eco, name, site)
        key = eco, name, requested, identity, origin
        if key not in grouped and "requirement" in site:
            # Its folder takes the package from another place than the release: it is still a request, and has no answer.
            value, requested, comparable = site.pop("requirement"), True, False
            key = eco, name, requested, value, origin
        component = grouped.setdefault(key, Component(eco, name, value, requested, comparable, origin))
        if site["kind"] == "installed":
            component.value = value
        component.evidence.append(site)
        component.projects.append(sources.project(eco, site))
    return sorted(grouped.values(), key=lambda c: (c.ecosystem, c.name, c.requested, c.value or "", c.origin or ""))
