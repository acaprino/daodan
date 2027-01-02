"""Re-use the inventory's stack scan. Mercury keeps file candidates, declarations and lock evidence distinct: its sited
declarations are manifest facts, and the releases of the lockfiles are what these files say, never an installation."""

from collections import defaultdict
from pathlib import PurePosixPath
import posixpath
import tomllib

from daodan.core import ecosystems
from daodan.core.analysis_services import FactContext, FactResult
from daodan.core.premap import origins

NAME, VERSION, RANK = "stack-analyser", "daodan/premap/v6", "scanner"
SILENT = ("yarn.lock", "pnpm-lock.yaml", "bun.lock", "pdm.lock")  # their packages can have no address: the settings say it


def declarations(stack: dict) -> list:
    return _facts(stack).get("packages", [])


def lockfiles(stack: dict) -> list:
    from daodan.core import mercury
    return mercury.releases(_facts(stack))


def scanned(stack: dict) -> bool:
    """Whether the Mercury of this release read this snapshot. A scan that found no fact records no `package_source`."""
    from daodan.core import stack_analyser
    return NAME in (stack.get("ran") or ()) and stack.get("package_source") in (None, stack_analyser.VERSION)


def _facts(stack: dict) -> dict:
    if not scanned(stack):
        return {}
    return {key: stack[key] for key in ("packages", "toolchains", "node_lockfiles", "lockfiles") if stack.get(key)}


def stack_inputs(stack: dict) -> list:
    return [stack.get("package_source"), _facts(stack)]


def _image(row):
    """The declaration with the digest of an image apart from its tag, as the other readers write it. Mercury gives the two
    as Docker writes them. An image without a tag has its digest as its version too."""
    from daodan.core.premap.module_graph import tag_and_digest
    tag, digest = tag_and_digest(row.get("version", "")) if row["ecosystem"] == "docker" else ("", "")
    return {**row, "version": tag or digest, "digest": digest} if digest else dict(row)


def _cargo_sites(rows, inventory):
    """Join only explicit workspace inheritance, including renamed crates and non-ancestor workspaces."""
    shared, uses = {}, {}
    for item in rows:
        if item["ecosystem"] != "crates":
            continue
        path = item["declared_in"].partition("#")[0]
        if item.get("group") == "workspace.dependencies":
            shared.setdefault(path, {})[item.get("alias", item["name"])] = item
        elif item.get("inherited"):
            uses.setdefault(path, []).append(item)
    if not shared or not uses:
        return rows
    owners = {}
    for path in uses:
        folder = PurePosixPath(path).parent
        for parent in (folder, *folder.parents):
            rel = (parent / "Cargo.toml").as_posix()
            if rel not in inventory.headers:
                continue
            if rel not in owners:
                try:
                    doc = tomllib.loads(inventory.text(rel))
                except (ValueError, RecursionError, OSError):
                    doc = {}
                pkg = doc.get("package")
                owner = pkg.get("workspace") if isinstance(pkg, dict) else None
                owners[rel] = ("." if "workspace" in doc else owner if isinstance(owner, str) else None)
            owner = owners[rel]
            if owner is None:
                continue
            table = shared.get(posixpath.normpath((parent / owner / "Cargo.toml").as_posix()), {})
            for use in uses[path]:
                entry = table.get(use.get("alias", use["name"]))
                if entry and entry["name"] == use["name"]:
                    entry.setdefault("used_in", []).append(use["declared_in"])
            break
    return rows


def _sdk_pins(rows, inventory):
    """Give each project SDK without a version to the `msbuild-sdks` entry that NuGet takes for it: that of the nearest
    global.json, by name without case (NuGet.Client's `GlobalJsonReader`)."""
    pins, uses = {}, []
    for item in rows:
        if item["ecosystem"] == "nuget" and item.get("group") == "msbuild-sdks":
            path = item["declared_in"].partition("#")[0]
            if item.get("inherited"):
                uses.append((PurePosixPath(path).parent, item))
            elif PurePosixPath(path).name == "global.json":
                pins[path, item["name"].casefold()] = item
    for folder, use in uses:
        above = ((parent / "global.json").as_posix() for parent in (folder, *folder.parents))
        if pin := pins.get((next((path for path in above if path in inventory.headers), None), use["name"].casefold())):
            pin.setdefault("used_in", []).append(use["declared_in"])
    return rows


def _origins(locks: list) -> list:
    """Where the packages of each folder's lockfiles come from, by ecosystem."""
    pairs, said, unsaid = defaultdict(list), defaultdict(set), defaultdict(set)
    for lock in locks:
        eco, given = lock.get("ecosystem"), lock.get("origins") or {}
        folder, file = posixpath.split(lock["path"])
        place, silent = (eco, folder or "."), file in SILENT
        named = [(ecosystems.key(eco, name), url) for url, names in given.items() if url or not silent for name in names]
        held = {ecosystems.key(eco, name) for name, *_ in lock.get("packages", ())}
        without = held - {name for name, _ in named} if silent else set()
        pairs[place] += origins.whole(eco, origins.published(named, named) if eco == "crates" else named)
        unsaid[place] |= without
        said[place] |= held - without
    for place, names in unsaid.items():  # another lockfile of the folder does not say it for them, unless it holds them too
        pairs[place] += [(name, origins.UNSAID) for name in names - said[place]]
    return [row for (eco, folder), named in pairs.items() for row in origins.stated(eco, folder, named)]


def run(context: FactContext) -> FactResult | None:
    from daodan.core import mercury
    from daodan.core.premap import npm_lock
    if facts := _facts(context.stack):
        # Of npm's two lockfiles in a folder, only the one that npm reads says something of the project.
        if npm := {lock["path"] for lock in facts.get("lockfiles", ())
                   if lock["path"].endswith(("package-lock.json", "npm-shrinkwrap.json"))}:
            idle = npm - set(npm_lock.effective_locks(context.inventory.files, npm_lock.package_documents(context)[0]).values())
            facts["lockfiles"] = [lock for lock in facts["lockfiles"] if lock["path"] not in idle]
        if rows := facts.get("packages"):
            facts["packages"] = _sdk_pins(_cargo_sites([_image(row) for row in rows], context.inventory), context.inventory)
        if stated := _origins(mercury.releases(facts)):
            facts["package_origins"] = stated
        if locks := facts.get("lockfiles"):
            facts["lockfiles"] = mercury.grouped_locks(locks, facts.get("packages", ()))
        if locks := facts.get("node_lockfiles"):
            facts["node_lockfiles"] = [mercury.selection_graph(lock) for lock in locks]
        return {"version": context.stack["package_source"], "facts": facts}
