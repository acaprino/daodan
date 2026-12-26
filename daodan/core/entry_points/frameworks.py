"""The helpers the framework sources of `FRAMEWORK_SOURCES` and `TEMPLATE_SOURCES` share; no framework in it."""
from __future__ import annotations

import json
import posixpath
from pathlib import PurePosixPath

from daodan.core.analysis_services import memory_gb, quoted
from daodan.core.paths import inside


_DEP_SECTIONS = ("dependencies", "devDependencies")


def _alias_target(spec: object) -> tuple[str, str | None] | None:
    """Parse an npm alias spec (`npm:<pkg>[@<version>]`) into `(package_name, version_spec)`, or None if invalid."""
    from daodan.core.premap import npm_lock

    if not npm_lock.is_alias(spec):
        return None
    rest = spec.strip()[4:]
    if not rest or rest.startswith((".", "/", "~")) or "://" in rest:
        return None
    if rest.startswith("@"):
        slash = rest.find("/")
        if slash <= 1:
            return None
        at = rest.find("@", slash + 1)
        pkg, ver = (rest[:at], rest[at + 1:]) if at > 0 else (rest, "")
        scope, _, name = pkg[1:].partition("/")
        if not scope or not name or "/" in name or any(ch.isspace() or ch in ":@" for ch in pkg[1:]):
            return None
    else:
        at = rest.find("@")
        pkg, ver = (rest[:at], rest[at + 1:]) if at > 0 else (rest, "")
        if not pkg or "/" in pkg or any(ch.isspace() or ch in ":@" for ch in pkg):
            return None
    if ver and npm_lock.is_alias(ver):
        return None
    return pkg, ver or None


def _manifest_packages(manifest: dict) -> list[tuple[str, str | None]]:
    """Declared `(registry_package_name, version_spec)` pairs from `dependencies` and `devDependencies`."""
    from daodan.core.premap import npm_lock

    declared: list[tuple[str, str | None]] = []
    for section in _DEP_SECTIONS:
        table = manifest.get(section)
        if not isinstance(table, dict):
            continue
        for local, spec in table.items():
            if not isinstance(local, str) or not local:
                continue
            if npm_lock.is_alias(spec):
                target = _alias_target(spec)
                if target is not None:
                    declared.append(target)
            else:
                declared.append((local, spec.strip() or None if isinstance(spec, str) else None))
    return declared


def _stated_packages(context) -> dict[str, list[tuple[str, str | None]]]:
    """Direct npm declarations from `context.stated['packages']` keyed by `package.json` relative path."""
    stated = getattr(context, "stated", None)
    raw = stated.get("packages") if isinstance(stated, dict) else None
    if not raw:
        return {}
    from daodan.core import service_registry

    by_file: dict[str, list[tuple[str, str | None]]] = {}
    for eco, local, file, _, package in service_registry.package_declarations(raw):
        if eco != "npm" or not file or PurePosixPath(file).name != "package.json":
            continue
        if package.get("group") not in (None, *_DEP_SECTIONS):
            continue
        name = package.get("package_name") or local
        if isinstance(name, str) and name:
            ver = package.get("version")
            by_file.setdefault(file, []).append((name, ver.strip() or None if isinstance(ver, str) else None))
    return by_file


def folders(context, names) -> list[str]:
    """The folders whose `package.json` declares any of `names` in `dependencies` or `devDependencies` (including npm
    aliases such as `"my-next": "npm:next@^15"`), in the inventory's order; one that is not valid JSON, or not an
    object, is skipped: `npm-files` reports it."""
    wanted = set(names)
    stated = _stated_packages(context)
    found = []
    for rel in context.inventory.files:
        if PurePosixPath(rel).name != "package.json":
            continue
        if any(pkg in wanted for pkg, _ in stated.get(rel, ())):
            found.append(PurePosixPath(rel).parent.as_posix())
            continue
        try:
            manifest = json.loads(context.inventory.text(rel))
        except ValueError:
            continue
        if isinstance(manifest, dict) and any(pkg in wanted for pkg, _ in _manifest_packages(manifest)):
            found.append(PurePosixPath(rel).parent.as_posix())
    return found


def package_version(context, folder: str, names) -> str | None:
    """Declared npm version spec for any package in `names` within `folder`'s `package.json`, or None."""
    wanted = set(names)
    rel = "package.json" if folder in ("", ".") else f"{folder}/package.json"
    for pkg, ver in _stated_packages(context).get(rel, ()):
        if pkg in wanted and ver:
            return ver
    if rel not in context.inventory.files:
        return None
    try:
        manifest = json.loads(context.inventory.text(rel))
    except (OSError, ValueError, KeyError):
        return None
    if not isinstance(manifest, dict):
        return None
    for pkg, ver in _manifest_packages(manifest):
        if pkg in wanted and ver:
            return ver
    return None


def stated_versions(context, folders, name: str) -> dict[str, dict]:
    """What each of `folders` says of the version of the npm package `name` before anything runs, each with the file that says it:
    `declared`, the range in its `package.json`, and `resolved`, the one release the lockfile of its package manager selects for
    that folder. A value no file gives is left out: it is unknown, never the other one.

    **Example.** `web/package.json` asks for `next` `^14.2.0` and `pnpm-lock.yaml` selects `14.2.3` for `web`: the row holds both.
    With Yarn it holds the range only, because the snapshot keeps no `yarn.lock`."""
    # shortcut: npm and pnpm; `bun.lock` and `yarn.lock` leave `resolved` unknown, read them when an operation depends on it
    from daodan.core import preparation, versions
    from daodan.core.premap import npm_lock, npm_start
    inventory, documents, found = context.inventory, {}, {}
    managers = npm_start.named(npm_lock.manifests(context))
    for folder in folders:
        row = found[folder] = {}
        if declared := package_version(context, folder, (name,)):
            row["declared"] = {"version": quoted(declared) if "://" in declared else declared,
                               "from": posixpath.normpath(posixpath.join(folder, "package.json"))}
        root, manager = npm_start.scope(folder, inventory, managers)
        names = {"npm": ("npm-shrinkwrap.json", "package-lock.json"), "pnpm": ("pnpm-lock.yaml",)}.get(manager, ())
        lock = next((rel for file in names if (rel := posixpath.normpath(posixpath.join(root, file))) in inventory.headers), None)
        if lock is None:
            continue
        if lock not in documents:
            documents[lock] = preparation.lock_document(inventory.text(lock), posixpath.basename(lock))
        version = preparation.locked_direct(name, documents[lock], posixpath.basename(lock), posixpath.relpath(folder, root))
        try:
            versions.parse_version("npm", version)
        except ValueError:  # none, or no release: `link:../next` is a folder
            continue
        row["resolved"] = {"version": version, "from": lock}
    return found


def nearest_first(folders: list[str]) -> list[str]:
    """The deepest first, the root last."""
    return sorted(folders, key=lambda folder: (folder == ".", -len(folder), folder))


def folder_of(folders: list[str], file: str) -> str | None:
    """The first of `folders` that holds `file` (the nearest, when they are `nearest_first`)."""
    return next((folder for folder in folders if inside(file, folder)), None)


def shortened(text: str) -> str:
    """A text of the tool, checked whole for secrets (`quoted`), then both ends of it when it is long: the cause is first in React
    Router's and the stack after it, and Remix writes its warnings first."""
    text = quoted(text)
    return text if len(text) <= 600 else f"{text[:300]} [...] {text[-300:]}"


def excerpt(result: dict) -> str:
    """What the tool said."""
    return shortened(result["stderr"] or result["stdout"])


def stopped(result: dict, script: str, seconds: str, least: int) -> str:
    """Why a source's script did not give its answer, in the words of the tool: the cause it wrote, or the limit that ended it."""
    if result["returncode"] == 124:  # `timeout` ended the command
        return f"{script} did not end in {seconds} seconds"
    if result["returncode"] == 137:  # `timeout` had to kill it, or the memory of the run did: the signal does not say which
        return f"{script} was killed (exit 137): it did not end in {seconds} seconds, or it ran out of memory ({memory_gb(result, least)} GB)"
    return f"{script} exited with {result['returncode']}: {excerpt(result)}"


def column_bytes(line: str, units: int) -> int:
    """The column in bytes, as the snapshot writes it, of a column the compiler gives in UTF-16 code units."""
    seen = 0
    for index, char in enumerate(line):
        if seen >= units:
            return len(line[:index].encode("utf-8"))
        seen += 2 if ord(char) > 0xFFFF else 1
    return len(line.encode("utf-8"))


def from_record(report: dict, name: str, version: str) -> tuple[list[dict], list[dict]]:
    """The rows `name@version` persisted in an entry-points report and its gaps there."""
    source = f"{name}@{version}"
    return (
        [row for row in report.get("framework_entries", ()) if source in row["sources"]],
        [gap for gap in report["gaps"] if gap.get("source") == source],
    )


def recorded(manifest, name: str, version: str) -> list[dict]:
    """The rows `name@version` persisted for a snapshot, or `[]` when no readable record exists."""
    from pathlib import Path
    from daodan.core.entry_points import read_record
    try:
        return from_record(read_record(Path(manifest)), name, version)[0]
    except (OSError, KeyError, TypeError, ValueError):
        return []
