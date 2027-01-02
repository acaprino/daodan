"""Declared Node dependencies, install scripts and registry URLs, without inferring packages of the workspace.

The package manager owns package units, resolved links and membership. JSON gives the declarations independently, including
the script warning and the URLs a lockfile writes. npm's bundled npm-package-arg resolves hosted Git shorthand
in the container (premap.npm). Mercury supplies the parser of yarn.lock (premap.mercury_readers).
"""
from __future__ import annotations

import json
from collections import defaultdict
from functools import cache
from pathlib import PurePosixPath

from daodan.core.analysis_services import FactContext, FactResult

from daodan.core.build_units import _described, _table, _yaml, _yaml_loader, jsonc
from daodan.core.module_inventory import _is_address, _join
from daodan.core.premap import command_nodes, stack_packages
from daodan.core.premap.origins import EVERY, LOCAL as PATH, origin, public, registries, stated, whole

NAME, VERSION, RANK = "npm-files", "daodan/premap/v24", "reader"

INSTALL_SCRIPTS = ("preinstall", "install", "postinstall", "prepare")
DECLARED = ("dependencies", "devDependencies", "optionalDependencies", "peerDependencies")
LOCAL = (".", "/", "~", "file:", "link:", "workspace:", "portal:")
PATHS = ("./", "../", "/", "~/", "file:", "link:", "portal:")  # `~1.2` is a range, not a folder
PROJECT_FILES = {"npm": ("package.json", "npm-shrinkwrap.json", "package-lock.json"), "yarn": (".yarnrc.yml",),
                 "bunsh": ("bun.lock",), "pnpm": ("pnpm-lock.yaml", "pnpm-workspace.yaml")}
SOURCES = tuple(name for names in PROJECT_FILES.values() for name in names if name != "package.json")
# hosted-git-info's shortcuts, which npm 6 and Bun write in their lockfiles for a repository
GIT_HOSTS = {"github": "https://github.com", "gitlab": "https://gitlab.com", "bitbucket": "https://bitbucket.org",
             "gist": "https://gist.github.com"}
PNPM_KEY_SEPARATOR = {"5": "/", "5.0": "/", "5.1": "/", "5.2": "/", "5.3": "/", "5.4": "/",
                      "6": "@", "6.0": "@", "6.1": "@"}  # pnpm 8.6.0 and 8.6.1 alone write 6.1


def stack_inputs(stack: dict) -> list:
    """The Mercury scan supplies registry aliases, npm slots and the packages of the lockfiles for this exact snapshot."""
    return [stack.get("package_source"), stack_packages.declarations(stack), _selections(stack),
            stack_packages.lockfiles(stack), _overrides(stack)]


def _overrides(stack):
    from daodan.core import stack_analyser
    if stack.get("package_source") != stack_analyser.VERSION or stack_packages.NAME not in stack.get("ran", ()):
        return []
    return stack.get("node_overrides", [])


def _selections(stack):
    from daodan.core import stack_analyser
    if stack.get("package_source") != stack_analyser.VERSION or stack_packages.NAME not in stack.get("ran", ()):
        return {}
    return {row["path"]: {key: value for key, value in row.items() if key != "path"}
            for row in stack.get("npm_selections", ())}


def _fallback(setting: str) -> str:
    """A setting of Yarn with no variable set: `${NAME}` is empty, `${NAME-this}` and `${NAME:-this}` are `this`
    (`miscUtils.replaceEnvVariables`). A name has no dash."""
    text, *variables = setting.split("${")
    return text + "".join(name.partition("-")[2] + rest for name, _, rest in (part.partition("}") for part in variables))


def _document(inventory, path: str, gaps: list[dict], parse=json.loads) -> dict:
    if path not in inventory.headers:
        return {}
    # Registries, catalogs and overrides share one settings document per inventory.
    if parse is _yaml:
        if not hasattr(inventory, "_node_settings"):
            inventory._node_settings = {}
        if path in inventory._node_settings:
            return inventory._node_settings[path]
    text = inventory.text(path)
    try:
        data = parse(text)
        if not isinstance(data, dict):
            raise ValueError("not an object")
        if parse is _yaml:
            inventory._node_settings[path] = data
        return data
    except (ValueError, RecursionError):
        # Parser errors can include the source line and its credentials.
        gaps.append({"kind": "manifest_unreadable", "path": path,
                     "detail": f"Cannot read {path} as a mapping. Check the file syntax and refresh the snapshot."})
        return {}


def package_documents(context) -> tuple[dict[str, dict], list[dict]]:
    """One read-only mapping per snapshot folder. Keep bad sites for lock evidence and npm diagnostics."""
    inventory = context.inventory
    if not hasattr(inventory, "_npm_documents"):
        gaps = []
        documents = {str(PurePosixPath(rel).parent): _document(inventory, rel, gaps)
                     for rel in inventory.files if PurePosixPath(rel).name == "package.json"}
        inventory._npm_documents = documents, gaps
    return inventory._npm_documents


def manifests(context) -> dict[str, dict]:
    """Only readable manifests can supply scripts or roots to restore."""
    documents, gaps = package_documents(context)
    if not gaps:
        return documents
    inventory = context.inventory
    if not hasattr(inventory, "_npm_readable"):
        invalid = {str(PurePosixPath(gap["path"]).parent) for gap in gaps}
        inventory._npm_readable = {root: doc for root, doc in documents.items() if root not in invalid}
    return inventory._npm_readable


def dependencies(manifest: dict):
    for field in DECLARED:
        for name, spec in _table(manifest.get(field)).items():
            if field == "dependencies" and name in _table(manifest.get("optionalDependencies")):
                continue  # npm gives the optional request precedence in this slot.
            if name and isinstance(spec, str):
                yield field, name, spec.strip()


def is_alias(spec: object) -> bool:
    """Route npm's alias protocol to npm-package-arg, including mixed-case prefixes."""
    return isinstance(spec, str) and spec.lstrip().lower().startswith("npm:")


def needs_host_parser(manifest: dict) -> bool:
    """Ask npm about unresolved slash-containing specifications. Only its parser identifies a Git shorthand."""
    return any("/" in spec and not spec.startswith(LOCAL) and not is_alias(spec) and not origin(spec)
               for _, _, spec in dependencies(manifest))


def pnpm_lock(text: str) -> dict:
    """@pnpm/lockfile.fs lib/yamlDocuments.js separates an optional env lock from the project.

    The list command gives members only. Keep the project's resolutions, never those of the
    manager itself. Reject two project graphs even if one of them would supply a missing link.
    """
    import yaml

    documents = yaml.load_all(text, Loader=_yaml_loader())
    try:
        first = next(documents, {})
        importers = _table(_table(first).get("importers"))
        tools = _table(importers.get("."))
        if (set(importers) == {"."} and "configDependencies" in tools
                and tools.keys() <= {"configDependencies", "packageManagerDependencies"}):
            first = next(documents, {})
        extra = object()
        if not isinstance(first, dict) or next(documents, extra) is not extra:
            raise ValueError("ambiguous pnpm lock")
        return first
    except yaml.YAMLError:
        raise ValueError("invalid pnpm lock") from None
    finally:
        documents.close()


def pnpm_importers(inventory, root: str) -> dict:
    """Keep only the importer table after collecting registries, even for large dependency trees."""
    cache = getattr(inventory, "_pnpm_importers", {})
    if root not in cache:
        return _table(_document(inventory, _join(root, "pnpm-lock.yaml"), [], pnpm_lock).get("importers"))
    return cache[root]


def _pnpm_requests(doc, separator, root, documents, releases):
    """Match the entire package key before looking up the release from SCALIBR.

    Mercury's @pnpm/dependency-path expects name@version. Formats 5 and 6 use /name/version
    and /name@version. The workspace list gives members and no registry selections.
    """
    from daodan.core import mercury, versions

    positions = {(name, version): i for i, (name, version, *_) in enumerate(releases)}
    packages = _table(doc.get("packages"))
    for folder, importer in _table(doc.get("importers", {".": doc})).items():
        if not isinstance(folder, str) or not isinstance(importer, dict):
            continue
        path = PurePosixPath(folder)
        if path.is_absolute() or path.as_posix() != folder or ".." in path.parts or ":" in folder or "\\" in folder:
            continue
        place = _join(root, folder)
        if place not in documents:
            continue
        for field in sorted(mercury.GROUPS):
            for name, entry in _table(importer.get(field)).items():
                if not isinstance(name, str) or not mercury.NAME.fullmatch(name):
                    continue
                spec = _table(importer.get("specifiers")).get(name)
                if isinstance(entry, dict):
                    spec, entry = entry.get("specifier"), entry.get("version")
                if not isinstance(spec, str) or _table(documents[place].get(field)).get(name) != spec:
                    continue
                if not isinstance(entry, str) or "patch_hash=" in entry:
                    continue
                key = entry if entry.startswith("/") else f"/{name}{separator}{entry}"
                item = packages.get(key)
                if not mercury.TOKEN.fullmatch(key) or not isinstance(item, dict):
                    continue
                if {"gitHosted", "repo", "directory", "type", "commit"} & _table(item.get("resolution")).keys():
                    continue
                target = _identity(key)
                prefix = f"/{target}{separator}"
                if not target or not key.startswith(prefix) or item.get("name", target) != target:
                    continue
                release = versions.pnpm_release(key[len(prefix):])
                index = positions.get((target, release))
                if index is not None and item.get("version", release) == release:
                    yield {"declared_in": _join(place, "package.json"), "group": field, "name": name,
                           "key": key, "to": index}


def _identity(key) -> str | None:
    """The name in pnpm's and Bun's `name@what was selected`: pnpm wrote `/name@version` in its lockfile 6 and
    `/name/version` before it. None for a key that says no name."""
    key = key if isinstance(key, str) else ""
    path = key.removeprefix("/")
    name = path[:at] if (at := path.find("@", 1)) > 0 else ""
    if name.count("/") == name.startswith("@") and name:
        return name
    return "/".join(path.split("/")[:2 if path.startswith("@") else 1]) if path != key else None


def _requested(spec) -> str | None:
    """The origin a catalog's entry asks for: a path, a URL or a Git host's shortcut. None for a range, a tag or an
    alias."""
    text = str(spec)
    head, colon, _ = text.partition(":")
    return PATH if text.startswith(PATHS) else colon and GIT_HOSTS.get(head) or origin(text)


def _written(text) -> str | None:
    """The origin of what a lockfile writes for a package: it is a path where it is no address."""
    return (_requested(text) or PATH) if text else None


def _first_format(dependencies):
    """The packages of an npm lockfile 1, each with its own inside, and the origin it writes for each: a `version` that
    is no release is the source. A bundled package has no name here, because another package's archive holds it."""
    tables = [_table(dependencies)]
    for table in tables:  # it grows with the packages inside each package
        for name, entry in ((name, _table(entry)) for name, entry in table.items()):
            if is_alias(version := entry.get("version")):
                name = _identity(version.partition(":")[2])
            text = entry.get("resolved") or version
            yield (None if entry.get("bundled") else name,
                   _written(text) if ":" in str(text) and not is_alias(text) else None)
            tables.append(_table(entry.get("dependencies")))


def _catalogs(inventory, root: str, manager: str, manifest: dict) -> list[tuple[str, str, dict]]:
    """The catalogs of a folder: file, name and entries. Each manager has its own file: Bun's is package.json, in
    `workspaces` or, when that has none, beside it. npm has none: it stands for a project that shows no manager, whose
    catalog can be in any."""
    files = {"pnpm": "pnpm-workspace.yaml", "yarn": ".yarnrc.yml"}
    holders = [(path, _document(inventory, path, [], _yaml)) for name, file in files.items()
               if manager in (name, "npm") for path in [_join(root, file)]]
    if manager in ("bun", "npm"):
        spaces = _table(manifest.get("workspaces"))
        holders.append((_join(root, "package.json"), spaces if {"catalog", "catalogs"} & spaces.keys() else manifest))
    return [(path, name, table) for path, holder in holders
            for name, table in (("default", holder.get("catalog")), *_table(holder.get("catalogs")).items())
            if isinstance(table, dict)]


def _pnpm_registries(settings: dict):
    """The registries of `pnpm-workspace.yaml`, as pnpm's own `registrySettings.js` (`@pnpm/config.reader`) reads them:
    `registry` is the default one, and `registries` gives a URL to each scope or, since pnpm 11.23, scopes to each URL."""
    yield EVERY, settings.get("registry")
    for key, said in _table(settings.get("registries")).items():
        if isinstance(said, dict):
            scopes = said.get("scopes")
            for scope in scopes if isinstance(scopes, list) else ():
                yield EVERY if scope == "@" else f"{scope}/", key
        else:
            yield EVERY if key == "default" else f"{key}/", said


def _origins(inventory, root: str, lock: dict, gaps: list[dict], beside, pnpm: dict) -> list[tuple[str, str | None]]:
    """The packages the lockfiles, `.yarnrc.yml` and `pnpm-workspace.yaml` of a folder name, each with the origin they
    give for it. Another lockfile holds the packages of `beside` and can leave out where they come from: npm's says it
    for those that it holds too."""
    packages = _table(lock.get("packages"))
    npm = [(None if entry.get("inBundle") or "node_modules/" not in location
            else entry.get("name") or location.rsplit("node_modules/", 1)[-1], _written(entry.get("resolved")))
           for location, entry in ((location, _table(entry)) for location, entry in packages.items())
           ] or list(_first_format(lock.get("dependencies")))
    npm = [*whole("npm", npm), *((name, url) for name, url in npm if isinstance(name, str) and name in beside)]
    urls = []
    for key, entry in _table(pnpm.get("packages")).items():
        name, resolution = _table(entry).get("name") or _identity(key), _table(_table(entry).get("resolution"))
        urls.extend((name, url) for field in ("tarball", "repo", "directory") if isinstance(url := resolution.get(field), str)
                    # pnpm 7 and before write the registry's own address without the registry
                    and (field != "tarball" or ":" in url))
    bun = _document(inventory, _join(root, "bun.lock"), gaps, jsonc)
    # Bun's package tuple holds the package identifier, then the registry's URL ("" for the default one). A package of
    # Git, an archive or a folder has no second text: its identifier holds the source after the name.
    for entry in _table(bun.get("packages")).values():
        if isinstance(entry, list) and entry and isinstance(entry[0], str):
            name, said = _identity(entry[0]), entry[1] if len(entry) > 1 else None
            urls.append((name, said if isinstance(said, str) else
                         entry[0].removeprefix(f"{name}@")))
    yarn = _document(inventory, _join(root, ".yarnrc.yml"), gaps, _yaml)
    settings = [(EVERY, yarn.get("npmRegistryServer")),
                *((f"@{scope}/", _table(entry).get("npmRegistryServer"))
                  for scope, entry in _table(yarn.get("npmScopes")).items()),
                *_pnpm_registries(_document(inventory, _join(root, "pnpm-workspace.yaml"), gaps, _yaml))]
    return [*npm, *((name, _written(url)) for name, url in urls if isinstance(url, str)),
            *((name, origin(_fallback(url)))
              for name, url in settings if isinstance(url, str))]


def effective_locks(files):
    """npm gives shrinkwrap precedence. Preserve the caller's spelling for its file reader."""
    locks = {}
    for rel in files:
        if not rel.endswith(("package-lock.json", "npm-shrinkwrap.json")):
            continue
        path = PurePosixPath(rel)
        root = str(path.parent)
        if path.name == "npm-shrinkwrap.json" or (path.name == "package-lock.json" and root not in locks):
            locks[root] = rel
    return locks


def _groups(entry) -> list[str]:
    """What needs a package of npm's lockfile. npm marks what only development or only an optional dependency needs, and
    `devOptional` when both do. With `dev`, `optional` is of a package that only development asks for."""
    marks = ["dev"] if entry.get("dev") else [group for group in ("dev", "optional")
                                              if entry.get("devOptional") or entry.get(group)]
    return marks or ["prod"]


def locked(packages, path, *, public_only=False):
    """Reuse the packages table already read for script warnings. npm query only describes
    workspaces here. A lock entry is evidence of selection, never an installed package.
    One from another source keeps its place, and the `package_origins` say where it comes from.
    `public_only` keeps the exact releases of the public registry, for the check before a restore.
    """
    locked = []
    gaps = {}
    for location, raw in packages.items():
        entry = _table(raw)
        if not location or entry.get("link") or "node_modules" not in PurePosixPath(location).parts:
            continue
        if public_only and not entry.get("resolved"):
            continue
        name = entry.get("name") or location.rsplit("node_modules/", 1)[-1]
        version = entry.get("version")
        reason = None
        if public_only and not public("npm", origin(entry["resolved"]) or ""):
            reason = "non_public_source"
        elif not isinstance(name, str) or not name or not isinstance(version, str) or not version:
            reason = "missing_identity_or_version"
        if reason:
            gaps[reason] = gaps.get(reason, 0) + 1
            continue
        row = {"name": name, "version": version, "path": path, "location": location}
        # Only the exact workspace's own slot and declaration establish its request.
        # A hoisted or transitive package needs the manager's graph to identify its consumers.
        folder, separator, local = location.rpartition("/node_modules/")
        if separator and folder and not public_only:
            relative = PurePosixPath(folder)
            workspace = _table(packages.get(folder))
            if (not relative.is_absolute() and relative.as_posix() == folder and ":" not in folder
                    and "\\" not in folder and not {"..", "node_modules"}.intersection(relative.parts)
                    and any(local in _table(workspace.get(field)) for field in DECLARED)):
                row["declared_in"] = (PurePosixPath(path).parent / relative / "package.json").as_posix()
        locked.append(row)
    declaration = {}
    if locked:
        declaration["locked"] = locked
    if gaps:
        declaration.update(ignored_lock_entries=sum(gaps.values()), lock_gaps=gaps)
    return declaration


def read_aliases(pending: dict[tuple[str, str], list[dict]], signs: list[dict], gaps: list[dict]) -> None:
    """Only requests missing from the stack scan need npm's parser, once for the whole inventory."""
    from daodan.core import stack_analyser, stack_recognition
    from daodan.core.container import Gap

    try:
        targets = stack_analyser.npm_aliases(list(pending))
    except Gap as error:
        paths = {site["declared_in"].partition("#")[0] for sites in pending.values() for site in sites}
        gaps.extend({"kind": "dependency_unresolved", "path": path, "detail": error.cause, "remedy": error.remedy}
                    for path in sorted(paths))
        return
    for declarations, target in zip(pending.values(), targets, strict=True):
        if isinstance(target, dict) and all(stack_recognition._identifier(target.get(k)) and target[k].strip()
                                            for k in ("name", "version")):
            signs.extend({**site, "package_name": target["name"], "version": target["version"]} for site in declarations)
        else:
            for site in declarations:
                gaps.append({"kind": "dependency_unresolved", "path": site["declared_in"].partition("#")[0],
                             "detail": "Invalid npm alias. Use a named registry package as the target."})


def _npm_requests(packages: dict, slots: dict, compared: dict) -> dict[str, list[tuple[str, str | None, str]]]:
    """What each package of an npm lock asks for: the local name, the range that npm compares and the place that answers.
    `compared` has that range where it is not the request as it is written, and None where there is none to compare.
    Follow Node's NODE_MODULES_PATHS lookup in the packages table, including shadowing. Never open a path from the lock."""
    from daodan.core import mercury
    from daodan.core.preparation import node

    # The root asks for the folders of its workspaces without writing it, and any range takes a folder. Another link is
    # there for a package that asks for the folder by its path.
    links = {location.removeprefix("node_modules/"): str(entry.get("resolved")) for location, entry in packages.items()
             if _table(entry).get("link") and location.rfind("node_modules/") == 0}
    by_path = {name for entry in packages.values() for field in DECLARED
               for name, request in _table(_table(entry).get(field)).items() if str(request).startswith(PATHS)}
    members = node._workspaces(_table(packages.get("")), "", "npm")
    workspaces = {name: "*" for name, folder in links.items() if name not in by_path or node._names(members, folder)}
    found = {}
    for location, entry in {"": {}, **packages}.items():
        folder = PurePosixPath(location)
        if not isinstance(entry, dict) or entry.get("link") or folder.is_absolute() or ".." in folder.parts:
            continue
        # npm keeps one request for a name. Each table replaces the one before, as in Arborist's Node._loadDeps.
        asked = {}
        for field in ("peerDependencies", "dependencies", "optionalDependencies",
                      *(("devDependencies",) if location not in slots else ())):
            asked.update({name: compared.get((location, field, name), request)
                          for name, request in _table(entry.get(field)).items()
                          if isinstance(request, str) and mercury.NAME.fullmatch(name)})
        if not location:
            asked.update(workspaces)
        found[location] = []
        for name, request in asked.items():
            places = ((base / "node_modules" / name).as_posix() for base in (folder, *folder.parents)
                      if base.name != "node_modules")
            if (place := next((place for place in places if place in packages), None)) is None:
                continue
            if _table(packages[place]).get("link"):
                place = str(packages[place].get("resolved"))
            found[location].append((name, request, place))
    return found


def _override_sites(rules: list[dict], packages: dict, locked: list[dict], compared: dict) -> None:
    """Relate npm overrides to observed lock slots. Never promote a rule to a direct dependency.

    For each request npm takes the first key that covers it, from the innermost object outwards, and the package it
    leads to continues from that key, whatever release it has (OverrideSet.getEdgeRule and Node.addEdgeIn,
    @npmcli/arborist 9.9.4 and 10.0.5). That library is npm's installer: loadVirtual reads the project on disk, while
    here only the packages table of the chosen lock is available.
    """
    from daodan.core import graph_algorithms, versions

    rules = [rule for rule in rules if rule["group"] == "overrides"]
    if not rules or not locked:
        return
    slots = {row["location"]: row for row in locked}
    requests = _npm_requests(packages, slots, compared)
    asked = defaultdict(set)
    for rows in requests.values():
        for name, request, _ in rows:
            asked[name].add(request)
    # A key is the chain of its selectors. An object tries its inner keys in the order of the file, then its own. A key
    # that gives no release answers its requests too.
    by_key, tried = {}, defaultdict(dict)
    for rule in rules:
        key = tuple((step["name"], step.get("range")) for step in rule["selector"])
        by_key.setdefault(key, rule)
        for depth, (name, _) in enumerate(key):
            tried[key[:depth], name].setdefault(key[:depth + 1])
    objects = {scope for scope, _ in tried}
    for key in {key[:depth] for key in by_key for depth in range(1, len(key) + 1)}:
        tried[key, key[-1][0]].setdefault(key)

    @cache
    def chosen(scope, name, request):
        for depth in range(len(scope), -1, -1):
            for key in tried.get((scope[:depth], name), ()):
                if key[-1][1] is None or (request is not None and versions.npm_ranges_overlap(key[-1][1], request)):
                    return key
        # Where no key covers the request, the value of the object still answers for its own name (Edge.spec).
        return scope if scope and scope[-1][0] == name else None

    @cache
    def continues(key):
        """The object that the requests below a key start from. A key without inner keys differs from the object
        around it only for these two names. Where this lock shows no difference, one walk does for both."""
        outer = key[:-1]
        alike = key not in objects and all(chosen(key, name, request) == chosen(outer, name, request)
                                           for name in {step[0] for step in key[-2:]} for request in asked[name])
        return outer if alike else key

    def answers(state):
        place, scope = state
        return [(answer, chosen(scope, name, request)) for name, request, answer in requests.get(place, ())]

    def onward(state):
        return [(answer, continues(key) if key else state[1]) for answer, key in answers(state)]

    def governed(place, rule):
        """Whether the slot has the release of the rule. `"paint": "*"` keeps each request as its package wrote it. A tag
        has no range to compare: npm takes whatever release the lock holds from an address, and no copy from Git or from a
        path (lib/dep-valid.js)."""
        row = slots[place]
        unchanged = rule["version"] == "*" and rule["name"] == rule["selector"][-1]["name"] and "reference" not in rule
        admitted = versions.admits("npm", rule["version"], row["version"])
        if admitted is None:
            admitted = str(packages[place].get("resolved")).startswith(("https:", "http:"))
        return not unchanged and row["name"] == rule["name"] and admitted

    def published_as_is(place):
        """npm overrides neither a bundled package nor one that a published shrinkwrap pins."""
        folder = PurePosixPath(place)
        return packages[place].get("inBundle") or any(
            _table(packages.get(above.as_posix())).get("hasShrinkwrap") for above in (folder, *folder.parents))

    found = {pair for state in graph_algorithms.reachable([("", ())], onward) for pair in answers(state)}
    for place, key in sorted(found, key=lambda pair: pair[0]):
        rule = by_key.get(key, {})
        if "version" in rule and place in slots and governed(place, rule) and not published_as_is(place):
            rule.setdefault("locations", []).append(place)


def run(context: FactContext) -> FactResult | None:
    from daodan.core.premap import npm_start

    inventory = context.inventory
    documents, unread = package_documents(context)
    # A folder above a package can hold their settings, or a lockfile, without a package.json.
    alone = {str(path.parent) for path in map(PurePosixPath, inventory.headers) if path.name in SOURCES}
    if not documents and not alone:
        return None
    locks = effective_locks(inventory.files)
    stack = getattr(context, "stack", {})
    selections = _selections(stack)
    compared = {path: {(row["location"], row["group"], row["name"]): row.get("range") for row in found.pop("requests", ())}
                for path, found in selections.items()}
    keys_by_root, rules_by_root = defaultdict(list), defaultdict(list)
    for rule in map(dict, _overrides(stack)):
        root = str(PurePosixPath(rule["path"]).parent)
        keys_by_root[root].append(rule)
        if "version" in rule:
            rules_by_root[root].append(rule)
    aliases = {(row["declared_in"].partition("#")[0], row.get("group"), row["name"]): row
               for row in stack_packages.declarations(stack) if row["ecosystem"] == "npm" and row.get("package_name")}
    read = {row["path"]: row.get("packages") for row in stack_packages.lockfiles(stack)}
    scanned = {path: packages for path, packages in read.items() if packages}
    pending = {}
    declarations, signs, statements, gaps = [], [], [], list(unread)
    requests = []

    def sources(root, lock):
        """One YAML read for origins, workspace links and direct pnpm requests."""
        beside = {name for file in stack_packages.SILENT for name, *_ in scanned.get(_join(root, file), ())}
        path = _join(root, "pnpm-lock.yaml")
        pnpm = _document(inventory, path, gaps, pnpm_lock)
        if pnpm:
            if not hasattr(inventory, "_pnpm_importers"):
                inventory._pnpm_importers = {}
            inventory._pnpm_importers[root] = _table(pnpm.get("importers"))
            separator = PNPM_KEY_SEPARATOR.get(str(pnpm.get("lockfileVersion")))
            if separator and path in scanned:
                sites = _pnpm_requests(pnpm, separator, root, documents, scanned[path])
                # The pre-map joins by lock path. An empty list rules out a transitive fallback.
                requests.append({"path": path, "requests": list(sites)})
        return _origins(inventory, root, lock, gaps, beside, pnpm)

    managers = npm_start.named(documents)

    def pins(path: str, packages: dict) -> dict:
        """The releases of npm's lockfile, with what needs each. No cached selection is consulted by
        preparation.node.npm_refusal."""
        found = selections[path] if path in selections else locked(packages, path)
        rows = [{**row, "groups": _groups(_table(packages.get(row["location"])))} for row in found.get("locked", ())]
        return {**found, "locked": rows} if rows else found

    @cache
    def held(folder: str, manager: str) -> list[tuple[str, str, dict]]:
        return _catalogs(inventory, folder, manager, documents.get(folder, {}))

    @cache
    def catalogs(root: str) -> list[tuple[str, str, dict]]:
        """Those that a package can ask, nearest first. The manager's own come before what another one left behind. It is
        the one of the nearest folder that holds a catalog, where `packageManager` comes before a lockfile: the others
        refuse a project that names it."""
        folders = [str(folder) for folder in (PurePosixPath(root), *PurePosixPath(root).parents)]
        shown = (npm_start.scope(folder, inventory, managers) for folder in folders if held(folder, "npm"))
        own = next((managers.get(folder, found) for folder, found in shown), "npm")
        return [catalog for manager in dict.fromkeys((own, "npm")) for folder in folders for catalog in held(folder, manager)]

    def of_catalog(root: str, name: str, spec: str) -> tuple[str, dict]:
        """What a `catalog:` request asks for, as if it were written in its place, and the catalog that says it."""
        asked = spec.partition(":")[2].strip() or "default"
        entries = ((path, table.get(name)) for path, title, table in catalogs(root) if title == asked)
        return next(((_fallback(entry.strip()), {"catalog": f"catalog:{asked}", "version_from": path})
                     for path, entry in entries if isinstance(entry, str)), (spec, {}))

    for root, manifest in documents.items():
        rel = _join(root, "package.json")
        scripts = _table(manifest.get("scripts"))
        own = [f"scripts.{k}" for k in INSTALL_SCRIPTS if k in scripts]
        lock_path = locks.get(root)
        lock = _document(inventory, lock_path, gaps) if lock_path else {}
        if (lock and lock.get("lockfileVersion") == 1 and not isinstance(lock.get("packages"), dict)
                and lock.get("dependencies") and lock_path not in read):
            gaps.append({"kind": "lock_format_unsupported", "path": lock_path,
                         "cause": "npm lockfileVersion 1 has no packages table",
                         "detail": f"{lock_path} uses lockfileVersion 1, which omits the packages table needed to "
                                   "attribute resolved versions to workspace slots.",
                         "remedy": "Regenerate the lockfile with npm 7 or later (lockfileVersion 2 or 3)."})
        packages = _table(lock.get("packages"))
        theirs = sorted(key.rsplit("node_modules/", 1)[-1] for key, entry in packages.items()
                        if key and _table(entry).get("hasInstallScript"))
        if own or theirs:
            named = ", ".join([*own, *theirs[:10]]) + (f" and {len(theirs) - 10} more" if len(theirs) > 10 else "")
            gaps.append({"kind": "not_executed", "path": rel,
                         "detail": f"Install scripts are not run ({named}). Check generated files after container setup."})
        origins = sources(root, lock)
        declaration = {}
        _described(declaration, manifest)
        if lock_path:
            declaration.update(pins(lock_path, packages))
        if manager := npm_start.locked_manager(root, inventory):  # the folder with a lockfile is a project of its own
            declaration["manager"] = manager
        if rules := rules_by_root.get(root):
            declaration["overrides"] = rules
            # Without Mercury's reading of the lock, nothing says which requests have no range to compare.
            if manager == "npm" and managers.get(root, "npm") == "npm" and lock_path in compared:
                _override_sites(keys_by_root[root], packages, declaration.get("locked", []), compared[lock_path])
        try:
            lines = command_nodes.json_lines(inventory.text(rel)) if manifest else {}
        except (ValueError, LookupError):
            lines = {}
            gaps.append({"kind": "manifest_unreadable", "path": rel,
                         "detail": "JSON declaration lines unavailable. Restore the bundled grammar and scan again."})
        for field, name, spec in dependencies(manifest):
            if spec.startswith("workspace:"):
                declaration.setdefault("workspace_dependencies", []).append({"name": name, "group": field})
                continue
            if spec.startswith(("file:", "link:", "portal:")):
                path = spec.partition(":")[2]
                declaration.setdefault("path_dependencies", []).append(
                    {"name": name, "path": None if _is_address(path) else _join(root, path)})
            shared = {}
            if spec.startswith("catalog:"):
                spec, shared = of_catalog(root, name, spec)
            origins.append((name, _requested(spec) if shared else PATH if spec.startswith(PATHS) else origin(spec)))
            line = lines.get((field, name))
            sign = {"ecosystem": "npm", "name": name, "group": field,
                    "declared_in": f"{rel}#L{line}" if line else rel, **shared}
            if is_alias(spec):
                target = aliases.get((rel, field, name))
                if not target:
                    pending.setdefault((name, spec), []).append(sign)
                    continue
                sign.update(package_name=target["package_name"], version=target["version"])
            elif spec and ":" not in spec and "/" not in spec:
                sign["version"] = spec
            signs.append(sign)
        declaration.update(registries(origins))
        statements += stated("npm", root, origins)
        if declaration:
            declarations.append({"root": root, **declaration})
    for root in sorted(alone - documents.keys()):
        lock = _document(inventory, locks[root], gaps) if root in locks else {}
        statements += stated("npm", root, sources(root, lock))
        found = pins(locks[root], _table(lock.get("packages"))) if root in locks else {}
        if root in rules_by_root:
            found = {**found, "overrides": rules_by_root[root]}
        if found:
            declarations.append({"root": root, **found})
    # Include unused entries for the inventory. Only explicit consumers count as requests.
    entries = []
    for root in sorted(alone | documents.keys()):
        for path, title, table in held(root, "npm"):
            if PurePosixPath(path).name == "package.json":
                continue  # Bun shares the manifest site. Keep version_from on each requesting group.
            overrides = (_table(_document(inventory, path, [], _yaml).get("overrides"))
                         if path.endswith("pnpm-workspace.yaml") else {})
            for name, spec in table.items():
                if not isinstance(spec, str) or not name:
                    continue
                spec = _fallback(spec.strip())
                catalog = f"catalog:{title}"
                entry = {"ecosystem": "npm", "name": name, "declared_in": path, "catalog": catalog}
                if overrides.get(name) in (catalog, "catalog:" if title == "default" else catalog):
                    entry["used_in"] = [path]
                if is_alias(spec):
                    pending.setdefault((name, spec), []).append(entry)
                    continue
                if spec and ":" not in spec and "/" not in spec:
                    entry["version"] = spec
                entries.append(entry)
    if pending:
        read_aliases(pending, signs, gaps)
    # The same lookup that established the origin owns the site. No second choice of workspace or registry.
    tools = {}
    members = []
    central = {}
    for sign in [*entries, *signs]:
        site = sign.get("version_from")
        if "catalog" in sign and not site:
            central[sign["declared_in"], sign["catalog"], sign["name"]] = sign
        else:
            members.append(sign)
        if sign["name"] == "typescript" and "package_name" not in sign and sign.get("version"):
            path = site or sign["declared_in"].partition("#")[0]
            tools[path, sign["version"]] = {"tool": "typescript", "declared_in": path, "version": sign["version"]}
    for sign in members:
        if site := sign.get("version_from"):
            if entry := central.get((site, sign["catalog"], sign["name"])):
                entry.setdefault("used_in", []).append(sign["declared_in"])
    signs = [*central.values(), *members]
    return {"facts": {key: items for key, items in (("packages", signs), ("toolchains", list(tools.values())),
                                                    ("node_declarations", declarations), ("lockfiles", requests),
                                                    ("package_origins", statements)) if items},
            "gaps": gaps}


def attach(record: dict) -> None:
    """Enrich only the package units a model supplied. A declaration on its own cannot establish a unit."""
    by_root = {row["root"]: row for row in record.get("node_declarations", ())}
    local = {(_join(root, "package.json"), dep["name"], group)
             for root, row in by_root.items() for dep in row.get("workspace_dependencies", ())
             for group in (None, dep["group"])}  # The scanner omits an unambiguous group.
    if local and "packages" in record:
        record["packages"] = [p for p in record["packages"] if p.get("ecosystem") != "npm" or
                              (p["declared_in"].partition("#")[0], p["name"], p.get("group")) not in local]
    for unit in record.get("units", ()):
        if unit["kind"] != "npm-package" or unit["root"] not in by_root:
            continue
        row = by_root[unit["root"]]
        for field in ("description", "path_dependencies"):
            if field in row:
                unit.setdefault(field, row[field])
        if "registries" in row:
            unit["registries"] = sorted({*unit.get("registries", ()), *row["registries"]})
