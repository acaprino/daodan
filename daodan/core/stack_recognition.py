"""The `stack` step by stack-analyser on the files `list_files` keeps: the tool's evidence comes out as the registry entries
(each with its signs), including separate host mentions; it runs before `find_modules` and takes no fact of the pre-map
(spec `pipeline-contract.md`, «The nine steps»).

`perimeter` names the folders and files the tool must not enter (only folders are listed on the disk, never entered when
the snapshot holds nothing in them), `found` reads its evidence, `run` runs it on a verified copy, `ensure` keeps
its record beside the snapshot (`stack.json`) and `tools` names the build tools it found, which choose the sources of
`find_modules` (`premap.BUILD_TOOLS`). A failure of the tool or a malformed evidence item is a gap with its cause, never an
error: the others still come out.
"""
from __future__ import annotations

import hashlib
import json
import os
import posixpath
import tempfile
from bisect import bisect_left
from pathlib import Path, PurePosixPath

from packaging.markers import InvalidMarker, Marker

from daodan.core import analysis_services
from daodan.core import confinement
from daodan.core import container
from daodan.core import ecosystems
from daodan.core import service_registry
from daodan.core import mercury, stack_analyser
from daodan.core import versions
from daodan.core.premap import origins
from daodan.core.snapshot_store import inventory_digest, open_snapshot
from daodan.formats import SOURCES as LANGUAGE_BY_EXTENSION
from daodan.formats import register as file_formats

SCHEMA, FILE = "daodan/stack/v3", "stack.json"
HOST_SOURCE = f"stack-analyser@{stack_analyser.VERSION}"
HOST_REASONS = ("invalid", "parser", "too-large", "unreadable")
SIGN_OF = {"image": "package", "action": "package", "terraform": "package"}  # the evidence kinds that are a package sign
MAX_STACK_COPY_BYTES = 512 * 1024 * 1024
MAX_RECORD_BYTES = 64 * 1024 * 1024  # normalized signs, registry metadata and host mentions
_derived: set[tuple[str, str]] = set()  # (record, inputs digest) derived by this process: not derived again here
_temporary: dict[Path, bytes] = {}  # process-only receipts when the user's cache is unavailable


# The sources only the stack is read from. What Mercury itself asks for comes from its own inventory.
PROJECT_FILES = {language: tuple(f"*{suffix}" for suffix, of in file_formats.STACK_SOURCES.items() if of == language)
                 for language in file_formats.STACK_SOURCES.values()}
# The folders a rule of Mercury matches by their name, whatever they hold.
STACK_FOLDERS = frozenset(criterion[:-1] for criterion, consumers in file_formats.CRITERIA.items()
                          if criterion.endswith("/") and file_formats.SCANNER in consumers)
# The lockfiles Mercury reads (`names` of its `src/lockfiles.ts`, and `yarn.lock`), but for `pylock.<name>.toml`.
LOCKFILES = frozenset((
    "Cargo.lock", "Gemfile.lock", "Manifest.toml", "Package.resolved", "Pipfile.lock", "Podfile.lock",
    "buildscript-gradle.lockfile", "bun.lock", "cabal.project.freeze", "composer.lock", "conan.lock", "gems.locked",
    "gradle.lockfile", "mix.lock", "npm-shrinkwrap.json", "package-lock.json", "packages.config", "packages.lock.json",
    "paket.lock", "pdm.lock", "pnpm-lock.yaml", "poetry.lock", "pubspec.lock", "pylock.toml", "rebar.lock", "renv.lock",
    "stack.yaml.lock", "uv.lock", "yarn.lock"))


def _is_lockfile(rel: str) -> bool:
    path = PurePosixPath(rel)
    return path.name in LOCKFILES or path.match("pylock.*.toml")


def _left_out(facts) -> tuple[str, ...]:
    """Apply the same exclusions to stack and security. Vendored files still provide evidence, and so does a lockfile
    marked as generated: a package manager writes every one, and the mark only folds it in a diff.

    The inventory alone supplies candidate files. A vendored label affects language statistics
    and cannot add an ignored path or a pruned directory to that inventory.
    """
    return tuple(item["path"] for item in facts.get("excluded") or ()
                 if isinstance(item, dict) and item.get("why") != "vendored"
                 and isinstance(item.get("path"), str) and item["path"]
                 and not (item.get("why") == "generated" and _is_lockfile(item["path"])))


def _refused(option: str, entry: str) -> bool:
    """Whether the tool exits with an error for `entry` of `option` (`perimeterProblem` of its `src/cli.ts`): a folder name
    that holds a separator, a path that starts with a drive letter or has a `..` segment."""
    if option == "skipDirs":
        return "/" in entry or "\\" in entry
    return (entry[:1].isascii() and entry[:1].isalpha() and entry[1:2] == ":"
            or ".." in entry.replace("\\", "/").split("/"))


def perimeter(root: Path, files: list[str], excluded: tuple[str, ...]) -> tuple[tuple[str, ...], tuple[str, ...], list[dict]]:
    """`(skip_dirs, ignore, gaps)`: a folder is live when a snapshot file is inside it, at any depth. Only what lies in a
    live folder is listed. A folder that is not live goes by its name to `skip_dirs` (the tool skips it at every depth),
    or, when a live folder has that name or the tool refuses it as a name (`_refused`), by its path to `ignore`, as does
    every link (never followed; `skipDirs` does not stop the tool opening a link to a file) and each path the snapshot
    leaves out. An `ignore` entry the tool refuses
    (`_refused`) is left out and is a gap `perimeter_entry_left_out`: the tool enters that folder, and the evidence
    outside the snapshot is dropped afterwards."""
    live = {"."} | {parent.as_posix() for rel in files for parent in PurePosixPath(rel).parents}
    names = {PurePosixPath(folder).name for folder in live}
    skip, ignore, pending = set(), {path.rstrip("/") for path in excluded if path.rstrip("/")}, ["."]
    while pending:
        folder = pending.pop()
        try:
            with os.scandir(root / folder) as listing:  # name, folder or not, link or not: a folder, a link or a file
                listed = [(item.name, item.is_dir(follow_symlinks=False), item.is_symlink() or item.is_junction())
                          for item in listing]
        except OSError:  # the tool meets the same folder and says so
            continue
        for name, is_folder, link in listed:
            rel = (PurePosixPath(folder) / name).as_posix()
            if link:
                ignore.add(rel)
            elif not is_folder:
                continue
            elif rel in live:
                pending.append(rel)
            elif name in names or _refused("skipDirs", name):
                ignore.add(rel)
            else:
                skip.add(name)
    gaps = [{"kind": "perimeter_entry_left_out", "option": "ignore", "entry": entry}
            for entry in sorted(ignore) if _refused("ignore", entry)]
    return tuple(sorted(skip)), tuple(sorted(n for n in ignore if not _refused("ignore", n))), gaps


def _storable(text: str) -> bool:
    """JSON admits lone UTF-16 surrogates. They cannot be stored in a UTF-8 snapshot."""
    try:
        text.encode("utf-8")
    except UnicodeEncodeError:
        return False
    return True


def _identifier(value: object) -> bool:
    return isinstance(value, str) and "://" not in value and _storable(value)


def _item(item) -> tuple | None:
    """The key of an evidence item, `(tech, kind, value, path, line, source)`; None when it is not an object, lacks a key
    or holds a value of the wrong kind."""
    if not isinstance(item, dict):
        return None
    tech, kind, value, path, line, source = key = tuple(
        item.get(name) for name in ("tech", "kind", "value", "path", "line", "source"))
    # Only the separate mentions array may supply an endpoint. Identifiers cannot contain a URL.
    ok = (kind in ("package", "image", "action", "terraform", "file", "extension", "source", "env")
          and all(_identifier(text) for text in (value, path, source, tech or ""))
          and isinstance(tech, (str, type(None))) and (line is None or type(line) is int and line > 0))
    return key if ok else None


def _extension_sites(evidence: dict, files: set[str], excluded: tuple[str, ...],
                     languages: dict[str, str | None]) -> dict[tuple[str, str], str | None]:
    """For each cited folder or file, the first inventoried file bearing each reported suffix.

    Mercury supplies the technology and the case-sensitive suffix, including compound suffixes.
    None means the suffix exists but all its files were excluded or classified differently by content.
    """
    wanted: dict[str, set[str]] = {}
    for tech, kind, value, path, _, _ in evidence:
        if tech and kind == "extension" and value.startswith("."):
            wanted.setdefault(path.removeprefix("/"), set()).add(value)
    sites: dict[tuple[str, str], str | None] = {}
    if not wanted:
        return sites
    for rel in sorted(files):
        folder, _, name = rel.rpartition("/")
        for location in (folder, rel):
            missing = wanted.get(location)
            if not missing:
                continue
            suffixes = [suffix for suffix in missing if name != suffix and name.endswith(suffix)]
            if not suffixes:
                continue
            default = LANGUAGE_BY_EXTENSION.get(posixpath.splitext(name)[1].lower())
            eligible = ((default is None or languages.get(rel, default) == default)
                        and not service_registry._is_excluded(rel, excluded))
            for suffix in suffixes:
                sites[location, suffix] = rel if eligible else None
            if eligible:
                missing.difference_update(suffixes)
    return sites


TEXT_FIELDS = ("version", "marker", "group", "target", "alias", "role")  # a declaration's optional facts, as Mercury writes them
_EXCLUDED = object()


def _package(item, files: set[str], excluded: tuple[str, ...]) -> dict | object | None:
    """Only explicit declarations of the verified copy. The component's legacy triples have no site."""
    if not isinstance(item, dict) or item.get("source") != "stack-analyser":
        return None
    kind, name, path = (item.get(k) for k in ("type", "name", "path"))
    line = item.get("line")
    if (not all(_identifier(s) and s.strip() for s in (kind, name, path))
            or kind not in stack_analyser.ECOSYSTEMS or "#" in path
            or (line is not None and (type(line) is not int or line < 1))
            or any(k in item and not _identifier(item[k]) for k in TEXT_FIELDS)
            or item.get("inherited", True) is not True):
        return None
    is_excluded = (".." not in path.replace("\\", "/").split("/")
                   and service_registry._is_excluded(path, excluded))
    if not is_excluded and path not in files:
        return None
    ecosystem = stack_analyser.ECOSYSTEMS[kind]
    fields = {key: item[key] for key in (*TEXT_FIELDS, "inherited") if item.get(key)}
    if "crate" in item:
        if ecosystem != "crates" or not mercury.valid_crate(item["crate"]):
            return None
        fields["crate"] = item["crate"]
    if ecosystem == "npm" and fields.get("version", "").startswith("catalog:"):
        fields.pop("version")  # The catalog states the request. This is only a reference to it.
    if ecosystem == "npm" and "alias" in fields:
        # Manifest readers join on the local import name. Keep the requested registry identity separately.
        if not fields.get("version"):
            return None
        fields["package_name"] = name
        name = fields.pop("alias")
    if ecosystem == "pypi":
        name = service_registry.package_key(ecosystem, name)
        try:
            if "marker" in fields:
                fields["marker"] = str(Marker(fields["marker"]))
        except InvalidMarker:
            return None
    if is_excluded:
        return _EXCLUDED
    if "version" in fields:
        fields["version"] = versions.library_request(ecosystem, fields["version"])
    return {"ecosystem": ecosystem, "name": name, "declared_in": f"{path}#L{line}" if line else path,
            **fields}


def _mention(item: object, known: dict, files: set[str]) -> tuple | None:
    """Trust only a site in the inventory and the exact pair exported by the pinned catalogue."""
    if not isinstance(item, dict) or item.keys() != {"tech", "host", "path", "line"}:
        return None
    tech, host, path, line = item["tech"], item["host"], item["path"], item["line"]
    if (not all(isinstance(s, str) for s in (tech, host, path)) or path not in files
            or type(line) is not int or line < 1 or host not in known.get(tech, {}).get("hosts", ())):
        return None
    return tech, "host", host, path, line, HOST_SOURCE


def _lockfile(item: object, files: set[str]) -> dict | None:
    """A lockfile of the inventory with its releases, each `[name, version, *groups]`, the names that each origin gives,
    and the count of its entries left out. None for a site, a type or an origin that Mercury cannot have read
    there: without its origin, a private package would pass for the public one of the same name."""
    if not isinstance(item, dict):
        return None
    path, kind, rows, ignored, said = (item.get(key) for key in ("path", "type", "packages", "ignored", "origins"))
    if (not isinstance(path, str) or path not in files or not isinstance(rows, list)
            or ignored is not None and (type(ignored) is not int or ignored < 1)
            or item.get("reason") not in (None, *HOST_REASONS)
            or said is not None and not isinstance(said, dict)):
        return None
    packages = [row for row in rows if isinstance(row, list) and len(row) > 1
                and all(_identifier(text) and text.strip() for text in row)]
    given: dict[str, list[str]] = {}
    for address, names in (said or {}).items():
        url = origins.source(address) or ""
        if not isinstance(names, list) or not _storable(url):
            return None
        given.setdefault(url, []).extend(filter(_identifier, names))
    ecosystem = ecosystems.canonical(kind) if isinstance(kind, str) else None
    if (packages or kind is not None) and ecosystem not in ecosystems.REGISTRY:
        return None
    found = {key: value for key, value in (("packages", packages), ("origins", ecosystem and given)) if value}
    if any(key in item for key in mercury.GRAPH_FIELDS):
        if len(packages) != len(rows) or not mercury.valid_graph(item, ecosystem):
            return None  # An index into the unfiltered package list cannot be applied after dropping a row.
        found.update({key: item[key] for key in mercury.GRAPH_FIELDS if item.get(key)})
        if "markers" in found:
            # Retain the index of a malformed condition without publishing its contents.
            markers = []
            for text in found["markers"]:
                try:
                    Marker(text)
                except (InvalidMarker, RecursionError, ValueError, OverflowError):
                    text = ""
                markers.append(text)
            found["markers"] = markers
    return {"path": path, **({"ecosystem": ecosystem, **found} if found else {}), **({"ignored": ignored} if ignored else {})}


def _signs(payload: dict, known: dict, files: set[str], excluded: tuple[str, ...],
           languages: dict[str, str | None], packages: list[dict] | None = None,
           hints: list[dict] | None = None, lockfiles: list[dict] | None = None
           ) -> tuple[dict[str, list[dict]], list[dict]]:
    """Unique evidence of each component, placed on inventoried files. An excluded or contradicted sign stays out.
    An unknown path, a missing technology or a malformed component or item is counted in the gaps."""
    evidence, malformed, pending = {}, 0, [payload]
    seen, gaps = set(), []

    def rows(component: dict, field: str) -> list:
        nonlocal malformed
        values = component.get(field, [])
        if isinstance(values, list):
            return values
        malformed += 1
        return []

    # A possible completion of a dynamic authority is never a sign, including when no engine is set.
    for hint in rows(payload, "hostHints"):
        site = dict(hint) if isinstance(hint, dict) else {}
        basis = site.pop("basis", None)
        if basis not in ("domain", "variable") or not (key := _mention(site, known, files)):
            malformed += 1
        elif hints is not None and (key, basis) not in seen and not service_registry._is_excluded(site["path"], excluded):
            hints.append({**site, "basis": basis, "source": HOST_SOURCE})
            seen.add((key, basis))
    for issue in rows(payload, "hostGaps"):
        if (isinstance(issue, dict) and isinstance(path := issue.get("path"), str) and path in files
                and issue.get("reason") in HOST_REASONS):
            if not service_registry._is_excluded(path, excluded):
                gaps.append({"kind": "host_values_unreadable", "path": path, "reason": issue["reason"]})
        else:
            malformed += 1
    for item in rows(payload, "lockfiles"):
        if not (lock := _lockfile(item, files)):
            malformed += 1
        elif not service_registry._is_excluded(lock["path"], excluded):
            malformed += len(item["packages"]) - len(lock.get("packages", ()))
            if lock.get("partial") or mercury.incomplete_extra(lock):
                gaps.append({"kind": "model_partial", "source": "stack-analyser", "path": lock["path"],
                             "detail": "Some lockfile dependencies could not be linked to an exact release."})
            if item.get("reason"):
                gaps.append({"kind": "lockfile_unreadable", "path": lock["path"], "reason": item["reason"]})
            if lockfiles is not None and len(lock) > 1:
                lockfiles.append(lock)
    while pending:
        component = pending.pop()
        if not isinstance(component, dict):
            malformed += 1
            continue
        pending.extend(rows(component, "childs"))
        if "hostGaps" in payload and "mentions" not in component and component is not payload:
            malformed += 1
        for item in rows(component, "mentions"):
            if key := _mention(item, known, files):
                evidence[key] = None
            else:
                malformed += 1
        if packages is not None:
            for item in rows(component, "declarations"):
                package = _package(item, files, excluded)
                if package is _EXCLUDED:
                    continue
                if isinstance(package, dict):
                    key = tuple(package.items())
                    if key not in seen:
                        seen.add(key)
                        packages.append(package)
                else:
                    malformed += 1
        for item in rows(component, "evidence"):
            key = _item(item)
            if key is None:
                malformed += 1
            else:
                evidence[key] = None
    sites = _extension_sites(evidence, files, excluded, languages)
    eligible: list[str] | None = None
    signs, placed, nameless, outside = {}, set(), 0, []
    for tech, kind, value, path, line, source in evidence:
        path = path.removeprefix("/")
        if not tech:
            nameless += 1
            continue
        if service_registry._is_excluded(path, excluded):
            continue
        if kind == "extension":
            if (path, value) not in sites:
                outside.append(path or ".")
                continue
            path = sites[path, value]
            if path is None:
                continue
        elif path not in files:
            # matchAllFiles reports directories as files, by basename or by full path for matchFullPath.
            name = posixpath.basename(path)
            if (kind != "file" or source != "stack-analyser" or line is not None
                    or name not in STACK_FOLDERS or value not in (name, "/" + path)):
                outside.append(path)
                continue
            if eligible is None:
                eligible = sorted(rel for rel in files if not service_registry._is_excluded(rel, excluded))
            prefix = path + "/"
            index = bisect_left(eligible, prefix)
            if index == len(eligible) or not eligible[index].startswith(prefix):
                outside.append(path)
                continue
            # Two ancestors with the same name can share this descendant. Keep each directory's path.
            kind, value, path = "folder", path, eligible[index]
        key = tech, kind, value, path, line, source
        if key not in placed:
            placed.add(key)
            strength = "mentioned" if kind in ("env", "host", "folder") else "declared"
            signs.setdefault(tech, []).append({"sign": SIGN_OF.get(kind, kind), "value": value, "path": path,
                                               "line": line, "strength": strength, "source": source})
    return signs, gaps + ([{"kind": "evidence_without_technology", "count": nameless}] if nameless else []) + (
        [{"kind": "evidence_outside_snapshot", "count": len(outside), "paths": sorted(set(outside))[:5]}] if outside else []
    ) + ([{"kind": "evidence_malformed", "count": malformed}] if malformed else [])


def found(payload: dict, registry: dict, files: set[str], excluded: tuple[str, ...],
          *, languages: dict[str, str | None] | None = None,
          packages: list[dict] | None = None, hints: list[dict] | None = None,
          lockfiles: list[dict] | None = None) -> tuple[list[dict], list[dict]]:
    """Place the component evidence once and attach the registry's metadata."""
    known = {entry["id"]: entry for entry in registry["entries"]}
    signs, gaps = _signs(payload, known, files, excluded, languages or {}, packages, hints, lockfiles)
    return entries_for(signs, known, gaps), gaps


def entries_for(signs: dict[str, list[dict]], known: dict, gaps: list[dict]) -> list[dict]:
    """Use current registry names also for retained signs from a previous scan."""
    out = []
    for ident in sorted(signs):
        if ident not in known:
            gaps.append({"kind": "not_in_registry", "entry": ident})
        entry = known.get(ident, {"id": ident, "name": ident})
        category = service_registry.entry_category(entry)
        out.append({"id": ident, "name": entry.get("name"), "kind": "project" if category != "service" else "service",
                    "category": category, "type": entry.get("type"), "site": entry.get("site"),
                    "mark": entry.get("mark"), "source": "registry",
                    "signs": sorted(signs[ident], key=lambda s: (s["sign"], s["path"] or "", s["line"] or 0, s["value"]))})
    return out


def _failed(checker: str, reason: str, checkers: list[dict], gaps: list[dict]) -> None:
    checkers.append({"checker": checker, "state": "failed", "reason": reason})
    gaps.append({"kind": "checker_failed", "checker": checker, "detail": reason})


def _scanner_input(root: Path, copy: Path, expected: dict[str, str | None], excluded: tuple[str, ...]) -> None:
    """Stage only hash-verified files, including those from which the scanner makes no finding."""
    from daodan.core.source_files import MAX_FILE_BYTES

    remaining = MAX_STACK_COPY_BYTES
    for rel, digest in expected.items():
        if service_registry._is_excluded(rel, excluded):
            continue
        path = Path(rel)
        if path.anchor or ".." in path.parts or not path.parts:
            raise ValueError(f"{rel}: invalid inventory path")
        if not digest:
            raise container.Gap(f"{rel}: the inventory does not contain a raw source hash",
                                "refresh the snapshot before recognizing technologies")
        try:
            read = confinement.read_source(root, root / path, min(MAX_FILE_BYTES, remaining))
        except (OSError, ValueError) as error:
            raise ValueError(f"{rel}: source unavailable for stack recognition") from error
        if read is None:
            raise ValueError(f"{rel}: the stack scanner copy exceeds its source size budget")
        _, data = read
        if hashlib.sha256(data).hexdigest() != digest:
            raise ValueError(f"{rel}: source changed since the snapshot")
        destination = copy / path
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_bytes(data)
        remaining -= len(data)


def run(manifest: Path, registry: dict | None = None) -> dict:
    """One external run on the verified inventory. A failed scanner supplies no new signs."""
    manifest = Path(manifest)
    registry = registry or service_registry.load()
    checkers, gaps, payload, ran = [], [], {}, []
    with open_snapshot(manifest) as store:  # the files the inventory lists: the stack is read from the inventory alone
        root, left_out = Path(store["root"]), _left_out(store)
        expected, languages = {}, {}
        for rel, header in store.iter_listed():
            if not service_registry._is_excluded(rel, left_out):
                expected[rel] = header.get("raw_hash")
                if "language" in header:
                    languages[rel] = header["language"]
        files = sorted(expected)
    skip_dirs, ignore, more = perimeter(root, files, left_out)
    fork_excluded = ignore + tuple(gap["entry"] for gap in more)
    gaps += more
    try:
        with tempfile.TemporaryDirectory(prefix="daodan-stack-source-") as directory:
            copy = Path(directory)
            try:
                _scanner_input(root, copy, expected, left_out)
            except ValueError as error:
                raise container.Gap(str(error), "refresh the snapshot before recognizing technologies") from error
            answer = stack_analyser.run(copy, skip_dirs=skip_dirs, ignore=ignore)
            if not isinstance(answer, dict) or not all(isinstance(answer.get(k), list) for k in ("childs", "evidence")):
                raise container.Gap("invalid stack component", "verify the stack-analyser installation")
        payload = answer
        checkers.append({"checker": "stack-analyser", "state": "ran"})
        ran.append("stack-analyser")
        if "mentions" not in payload or "hostGaps" not in payload:
            gaps.append({"kind": "host_contract_missing"})
    except container.Gap as gap:
        _failed("stack-analyser", f"{analysis_services.quoted(gap.cause)} ({gap.remedy})", checkers, gaps)
    except Exception as error:  # Unexpected tool diagnostics can contain source text.
        _failed("stack-analyser", type(error).__name__, checkers, gaps)
    packages, hints, lockfiles = [], [], []
    entries, more = found(payload, registry, set(files), fork_excluded, languages=languages, packages=packages,
                          hints=hints, lockfiles=lockfiles)
    verified = {rel for rel in files if not service_registry._is_excluded(rel, fork_excluded)}
    inventory = mercury.facts(payload, verified, gaps, HOST_SOURCE)
    return {"found": entries, "checkers": checkers, "gaps": gaps + more, "ran": ran,
            **inventory, **({"package_source": stack_analyser.VERSION} if packages or lockfiles or inventory else {}),
            **({"host_hints": hints} if hints else {}),
            **({"packages": packages} if packages else {}), **({"lockfiles": lockfiles} if lockfiles else {})}


def ids(record: dict, categories=None) -> list[str] | None:
    """The registry ids the tool found by itself (of `categories`, of any without), sorted; None when it did not run, and
    every source the stack chooses runs as without it."""
    if not any(c.get("checker") == "stack-analyser" and c.get("state") == "ran" for c in record.get("checkers") or ()):
        return None
    return sorted({entry["id"] for entry in record.get("found") or ()
                   if (categories is None or entry.get("category") in categories)
                   and any(sign.get("source") == "stack-analyser" and sign.get("strength") == "declared"
                           for sign in entry.get("signs") or ())})


def tools(record: dict) -> list[str] | None:
    """The registry ids of the build tools (`category` `tool`) the tool found by itself (`ids`): they choose the sources of
    `find_modules`."""
    return ids(record, ("tool",))


# --------------------------------------------------------------------------------------------- the record

def path(manifest: Path) -> Path:
    return Path(manifest).with_name(FILE)


def _inputs(manifest: Path, registry: dict) -> tuple[str, str]:
    """The digest of what the record is derived from, and the snapshot's inventory digest."""
    with open_snapshot(manifest) as store:
        digest = inventory_digest(store)
        value = [digest, store["root"], store.get("excluded") or [], SCHEMA, stack_analyser.VERSION,
                 stack_analyser.SHA256, "verified-inputs-v9"]
    hasher = hashlib.sha256(json.dumps(value, sort_keys=True).encode("utf-8"))
    # 64 entries at a time, each a complete JSON value: one string of the whole registry (0.7 MB) was step 4's peak
    # memory, and one `json.dumps` per entry doubled the time.
    entries = registry.get("entries", [])
    hasher.update(json.dumps({k: v for k, v in registry.items() if k != "entries"}, sort_keys=True).encode("utf-8"))
    for start in range(0, len(entries), 64):
        hasher.update(json.dumps(entries[start:start + 64], sort_keys=True).encode("utf-8"))
    return hasher.hexdigest(), digest


def _receipt(target: Path) -> Path:
    """Keep the expected hash outside the mutable snapshot, bound to its location and the pinned scanner."""
    from daodan.core.shared import shared_cache_dir
    target = Path(target).resolve()
    key = hashlib.sha256(os.fsencode(os.path.normcase(target)) + stack_analyser.SHA256.encode()).hexdigest()
    return shared_cache_dir() / "stack-records" / key


def _replace(target: Path, data: bytes) -> None:
    confinement.reject_link_chain(target)
    descriptor, name = tempfile.mkstemp(prefix=".stack-", dir=target.parent)
    try:
        with os.fdopen(descriptor, "wb") as stream:
            stream.write(data)
        os.replace(name, target)
    except BaseException:
        Path(name).unlink(missing_ok=True)
        raise


def _publish(manifest: Path, record: dict) -> None:
    publish_record(path(manifest), record)


def publish_record(target: Path, record: dict) -> None:
    """Publish a stack or attribution record atomically and retain its digest outside the snapshot."""
    target = Path(target).absolute()
    confinement.reject_link_chain(target)
    target = target.resolve()
    data = json.dumps(record, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")
    if len(data) > MAX_RECORD_BYTES:
        raise container.Gap(f"stack record exceeds {MAX_RECORD_BYTES} bytes", "analyze a smaller project")
    _replace(target, data)
    digest = hashlib.sha256(data).digest()
    try:
        receipt = _receipt(target)
        confinement.reject_link_chain(receipt)
        receipt.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
        receipt = receipt.resolve()
        _replace(receipt, digest)
        _temporary.pop(target, None)
    except (OSError, ValueError):
        _temporary[target] = digest  # without a durable receipt a later process must derive it again


def recorded(manifest: Path) -> dict:
    return verified_record(path(manifest), SCHEMA)


def verified_record(target: Path, schema: str) -> dict:
    """Read only the exact bytes published from validated evidence. A missing receipt is a cache miss."""
    try:
        target = Path(target).absolute()
        confinement.reject_link_chain(target)
        target = target.resolve()
        expected = _temporary.get(target)
        if expected is None:
            receipt = _receipt(target)
            confinement.reject_link_chain(receipt)
            receipt = receipt.resolve()
            saved = confinement.read_source(receipt.parent, receipt, hashlib.sha256().digest_size)
            if saved is None:
                return {}
            expected = saved[1]
        read = confinement.read_source(target.parent, target, MAX_RECORD_BYTES)
        if read is None or hashlib.sha256(read[1]).digest() != expected:
            return {}
        record = json.loads(read[1])
    except (OSError, ValueError, RecursionError):
        return {}
    return record if isinstance(record, dict) and record.get("schema") == schema else {}


def for_inventory(manifest: Path, digest: str) -> dict:
    """The stack record for this exact inventory, or no evidence at all."""
    record = recorded(manifest)
    return record if digest and record.get("inventory_digest") == digest else {}


def named(manifest: Path, digest: str) -> list[str] | None:
    """The build tools of the record beside `manifest` (`tools`) when it was derived from the inventory of `digest`;
    None without one: every source of `find_modules` runs."""
    return for_inventory(manifest, digest).get("tools")


def found_ids(manifest: Path, digest: str | None) -> list[str] | None:
    """Every registry id the tool found by itself (`ids`) in the record beside `manifest`, when it was derived from the
    inventory of `digest`; None without one: every source of `find_entry_points` runs."""
    record = recorded(manifest)
    return ids(record) if digest and record.get("inventory_digest") == digest else None


def imports(manifest: Path, digest: str | None, surface: str | None = None) -> dict[str, list[dict]]:
    """The imports the tool read in the sources (its signs `source`) of the technologies the registry puts on `surface`
    (on any surface, with none), by file: each its technology, the name imported and its line, from the record beside `manifest` when it was derived
    from the inventory of `digest`; empty without one. They say what a file uses, never that it starts anything."""
    record = recorded(manifest)
    if not digest or record.get("inventory_digest") != digest:
        return {}
    on = {ident for ident, held in service_registry.surfaces().items() if surface is None or surface in held}
    found: dict[str, list[dict]] = {}
    for entry in record.get("found") or ():
        for sign in entry.get("signs") or () if entry["id"] in on else ():
            if sign.get("sign") == "source" and sign.get("source") == "stack-analyser" and sign.get("path"):
                found.setdefault(sign["path"], []).append(
                    {"tech": entry["id"], "import": sign["value"], "line": sign.get("line")})
    return found


def _read(manifest: Path, digest: str, *, retry_failed: bool = False) -> dict | None:
    record = recorded(manifest)
    if record.get("inputs_digest") != digest or "found" not in record:
        return None
    # Node or the network may have come since the tool failed, unless this process remembers the failure or derived this
    # record itself: a timeout or an exit with an error is not remembered as an install is.
    if ((retry_failed or (str(path(manifest)), digest) not in _derived)
            and any(g.get("kind") == "checker_failed" and not stack_analyser._failed
                    or g.get("kind") in ("host_contract_missing", "evidence_malformed")
                    or g.get("kind") in ("host_values_unreadable", "lockfile_unreadable")
                    and g.get("reason") in ("parser", "unreadable")
                    for g in record.get("gaps", ()))):
        return None
    return record


def fresh(manifest: Path, registry: dict | None = None, *, retry_failed: bool = False) -> dict | None:
    """Return the same record that passed the freshness check, without reopening it."""
    manifest = Path(manifest).absolute()
    confinement.reject_link_chain(manifest)
    manifest = manifest.resolve()
    if not path(manifest).exists(follow_symlinks=False):
        return None
    digest, _ = _inputs(manifest, registry or service_registry.load())
    return _read(manifest, digest, retry_failed=retry_failed)


def state(manifest: Path, registry: dict | None = None, *, retry_failed: bool = False) -> str:
    """fresh, stale or missing; a read."""
    if fresh(manifest, registry, retry_failed=retry_failed):
        return "fresh"
    if not path(manifest).exists(follow_symlinks=False):
        return "missing"
    return "stale"


def ensure(manifest: Path, registry: dict | None = None, *, retry_failed: bool = False) -> dict:
    """The record of `manifest` (`run`, with `tools`), derived and written again when it is not fresh."""
    manifest = Path(manifest).absolute()
    confinement.reject_link_chain(manifest)
    manifest = manifest.resolve()
    registry = registry or service_registry.load()
    digest, inventory = _inputs(manifest, registry)
    record = _read(manifest, digest, retry_failed=retry_failed)
    if record is None:
        target = path(manifest)
        confinement.reject_link_chain(target)
        answer = run(manifest, registry)
        record = {"schema": SCHEMA, "inputs_digest": digest, "inventory_digest": inventory, **answer,
                  "tools": tools(answer)}
        _publish(manifest, record)
        _derived.add((str(target), digest))
    return record
