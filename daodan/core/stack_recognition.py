"""The `stack` step by stack-analyser on the files `list_files` keeps: the tool's evidence comes out as the registry entries
(each with its signs), with the host mentions it adds; it runs before `find_modules` and takes no fact of the pre-map
(spec `pipeline-contract.md`, «The eight steps»).

`perimeter` names the folders and files the tool must not enter (only folders are listed on the disk, never entered when
the snapshot holds nothing in them), `found` reads its evidence, `run` runs it and adds the host mentions, `ensure` keeps
its record beside the snapshot (`stack.json`) and `tools` names the build tools it found, which choose the sources of
`find_modules` (`premap.BUILD_TOOLS`). A failure of the tool or a malformed evidence item is a gap with its cause, never an
error: the others still come out.
"""
from __future__ import annotations

import hashlib
import json
import os
import posixpath
import sys
import tempfile
from pathlib import Path, PurePosixPath

from packaging.markers import InvalidMarker, Marker
from packaging.specifiers import InvalidSpecifier, SpecifierSet

SCRIPT_DIR = Path(__file__).resolve().parent

from daodan.core import confinement  # noqa: E402
from daodan.core import container  # noqa: E402
from daodan.core import service_registry  # noqa: E402
from daodan.core import stack_analyser  # noqa: E402
from daodan.core.languages._treesitter import get_parser  # noqa: E402
from daodan.core.registry_hosts import check_hosts  # noqa: E402
from daodan.core.snapshot_store import inventory_digest, open_snapshot  # noqa: E402
from daodan.core.module_inventory import _Inventory  # noqa: E402
from daodan.formats import SOURCES as LANGUAGE_BY_EXTENSION  # noqa: E402

SCHEMA, FILE = "daodan/stack/v2", "stack.json"
SOURCES = ("stack-analyser", "registry_hosts")  # the sources of the signs this step makes
SIGN_OF = {"image": "package", "action": "package", "terraform": "package"}  # the evidence kinds that are a package sign
MAX_STACK_COPY_BYTES = 512 * 1024 * 1024
MAX_RECORD_BYTES = 64 * 1024 * 1024  # normalized signs, registry metadata and host mentions
_derived: set[tuple[str, str]] = set()  # (record, inputs digest) derived by this process: not derived again here
_temporary: dict[Path, bytes] = {}  # process-only receipts when the user's cache is unavailable


def _left_out(facts) -> tuple[str, ...]:
    """The paths `excluded` names, of the snapshot's header (`file_inventory.excluded`) or of the pre-map."""
    return tuple(item["path"] for item in facts.get("excluded") or ()
                 if isinstance(item, dict) and isinstance(item.get("path"), str) and item["path"])


def _refused(option: str, entry: str) -> bool:
    """Whether the tool exits with an error for `entry` of `option` (`perimeterProblem` of its `src/cli.ts`): a folder name
    that holds a separator, a path that starts with a drive letter or has a `..` segment."""
    if option == "skipDirs":
        return "/" in entry or "\\" in entry
    return (entry[:1].isascii() and entry[:1].isalpha() and entry[1:2] == ":" and entry[2:3] in ("/", "\\")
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


def _item(item) -> tuple | None:
    """The key of an evidence item, `(tech, kind, value, path, line, source)`; None when it is not an object, lacks a key
    or holds a value of the wrong kind."""
    if not isinstance(item, dict):
        return None
    tech, kind, value, path, line, source = key = tuple(
        item.get(name) for name in ("tech", "kind", "value", "path", "line", "source"))
    ok = (all(isinstance(text, str) for text in (kind, value, path, source)) and isinstance(tech, (str, type(None)))
          and isinstance(line, (int, type(None))))
    return key if ok else None


def _extension_sites(evidence: dict, files: set[str], excluded: tuple[str, ...],
                     languages: dict[str, str | None]) -> dict[tuple[str, str], str | None]:
    """For each cited folder or file, the first inventoried file bearing each reported suffix.

    The fork supplies the technology and the case-sensitive suffix, including compound suffixes.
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


def _package(item, files: set[str], excluded: tuple[str, ...]) -> dict | None:
    """Only explicit declarations of the verified copy. The component's legacy triples have no site."""
    if not isinstance(item, dict) or item.get("source") != "stack-analyser":
        return None
    kind, name, path = (item.get(k) for k in ("type", "name", "path"))
    line = item.get("line")
    if (not all(isinstance(s, str) and s.strip() for s in (kind, name, path))
            or kind not in stack_analyser.ECOSYSTEMS or path not in files or "#" in path
            or service_registry._is_excluded(path, excluded)
            or (line is not None and (type(line) is not int or line < 1))
            or any(k in item and not isinstance(item[k], str) for k in ("version", "marker"))):
        return None
    ecosystem = stack_analyser.ECOSYSTEMS[kind]
    fields = {key: item[key] for key in ("version", "marker") if item.get(key)}
    if ecosystem == "pypi":
        name = service_registry.package_key(ecosystem, name)
        try:
            if "marker" in fields:
                fields["marker"] = str(Marker(fields["marker"]))
            if "version" in fields:
                fields["version"] = str(SpecifierSet(fields["version"]))
        except InvalidMarker:
            return None
        except InvalidSpecifier:
            pass  # Poetry also accepts constraints outside PEP 440.
    return {"ecosystem": ecosystem, "name": name, "declared_in": f"{path}#L{line}" if line else path,
            **fields}


def _signs(payload: dict, files: set[str], excluded: tuple[str, ...],
           languages: dict[str, str | None], packages: list[dict] | None = None
           ) -> tuple[dict[str, list[dict]], list[dict]]:
    """Unique evidence of each component, placed on inventoried files. An excluded or contradicted sign stays out.
    An unknown path, a missing technology or a malformed component or item is counted in the gaps."""
    evidence, malformed, pending = {}, 0, [payload]
    seen = set()
    while pending:
        component = pending.pop()
        childs, items = (component.get("childs") or [], component.get("evidence") or []) if isinstance(component, dict) \
            else (None, None)
        if not (isinstance(childs, list) and isinstance(items, list)):
            malformed += 1
            continue
        pending.extend(childs)
        if packages is not None:
            declarations = component.get("declarations", [])
            if isinstance(declarations, list):
                for item in declarations:
                    if package := _package(item, files, excluded):
                        key = tuple(package.items())
                        if key not in seen:
                            seen.add(key)
                            packages.append(package)
                    else:
                        malformed += 1
            else:
                malformed += 1
        for item in items:
            key = _item(item)
            if key is None:
                malformed += 1
            else:
                evidence[key] = None
    sites = _extension_sites(evidence, files, excluded, languages)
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
            outside.append(path)
            continue
        key = tech, kind, value, path, line, source
        if key not in placed:
            placed.add(key)
            signs.setdefault(tech, []).append({"sign": SIGN_OF.get(kind, kind), "value": value, "path": path,
                                               "line": line, "strength": "mentioned" if kind == "env" else "declared",
                                               "source": source})
    return signs, ([{"kind": "evidence_without_technology", "count": nameless}] if nameless else []) + (
        [{"kind": "evidence_outside_snapshot", "count": len(outside), "paths": sorted(set(outside))[:5]}] if outside else []
    ) + ([{"kind": "evidence_malformed", "count": malformed}] if malformed else [])


def found(payload: dict, registry: dict, files: set[str], excluded: tuple[str, ...],
          mentions: list[tuple[str, dict]] = (), *, languages: dict[str, str | None] | None = None,
          packages: list[dict] | None = None
          ) -> tuple[list[dict], list[dict]]:
    """The entries of the tool's `payload` as registry entries with their signs, and the gaps; `mentions`
    are signs already made, `(entry id, sign)`. An id the registry lacks comes out with its own name and a gap."""
    signs, gaps = _signs(payload, files, excluded, languages or {}, packages)
    for ident, sign in mentions:
        signs.setdefault(ident, []).append(sign)
    known, out = {entry["id"]: entry for entry in registry["entries"]}, []
    for ident in sorted(signs):
        if ident not in known:
            gaps.append({"kind": "not_in_registry", "entry": ident})
        entry = known.get(ident, {"id": ident, "name": ident})
        category = service_registry.entry_category(entry)
        out.append({"id": ident, "name": entry.get("name"), "kind": "project" if category != "service" else "service",
                    "category": category, "type": entry.get("type"), "site": entry.get("site"),
                    "mark": entry.get("mark"), "source": "registry",
                    "signs": sorted(signs[ident], key=lambda s: (s["sign"], s["path"] or "", s["line"] or 0, s["value"]))})
    return out, gaps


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
    """`{"found", "checkers", "gaps", "ran"}` for `manifest`, from the tool's evidence on the snapshot's files and the host
    mentions; the perimeter leaves out what the snapshot's header excludes (`file_inventory.excluded`). `ran` is the
    sources whose signs this run made, sorted: `stack-analyser` when the tool ran, `registry_hosts` when the host check
    did. A failure of the tool is a gap with its cause and remedy; the host mentions stay. The snapshot's store is closed
    while the tool runs."""
    manifest = Path(manifest)
    registry = registry or service_registry.load()
    checkers, gaps, payload, mentions, ran = [], [], {}, [], set()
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
            _scanner_input(root, copy, expected, fork_excluded)
            payload = stack_analyser.run(copy, skip_dirs=skip_dirs, ignore=ignore)
        checkers.append({"checker": "stack-analyser", "state": "ran"})
        ran.add("stack-analyser")
    except container.Gap as gap:
        _failed("stack-analyser", f"{gap.cause} ({gap.remedy})", checkers, gaps)
    except Exception as error:  # nothing the tool meets ends the step
        _failed("stack-analyser", f"{type(error).__name__}: {error}", checkers, gaps)
    with open_snapshot(manifest) as store:
        inventory = _Inventory(store)
        try:
            answer = check_hosts(registry["entries"], service_registry.Project(
                [], files, lambda rel: service_registry._lines(inventory, rel)))
            mentions = [(ident, {"sign": "host", "value": value, "path": path, "line": line, "strength": "mentioned",
                                 "source": "registry_hosts"}) for ident, value, path, line in answer["signs"]]
            checkers.append({"checker": "host", "state": "ran"})
            ran.add("registry_hosts")
            gaps += [{**gap, "checker": "host"} for gap in answer.get("gaps") or ()]
        except Exception as error:  # a checker's failure is its gap, never the end of the others
            _failed("host", f"{type(error).__name__}: {error}", checkers, gaps)
        packages = []
        entries, more = found(payload, registry, set(files), fork_excluded, mentions, languages=languages, packages=packages)
    return {"found": entries, "checkers": checkers, "gaps": gaps + more, "ran": sorted(ran),
            **({"packages": packages, "package_source": stack_analyser.VERSION} if packages else {})}


def ids(record: dict, categories=None) -> list[str] | None:
    """The registry ids the tool found by itself (of `categories`, of any without), sorted; None when it did not run, and
    every source the stack chooses runs as without it."""
    if not any(c.get("checker") == "stack-analyser" and c.get("state") == "ran" for c in record.get("checkers") or ()):
        return None
    return sorted({entry["id"] for entry in record.get("found") or ()
                   if (categories is None or entry.get("category") in categories)
                   and any(sign.get("source") == "stack-analyser" for sign in entry.get("signs") or ())})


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
        value = [digest, store["root"], store.get("excluded") or [], registry, SCHEMA, stack_analyser.VERSION,
                 stack_analyser.SHA256, "verified-inputs-v2"]
    return hashlib.sha256(json.dumps(value, sort_keys=True).encode("utf-8")).hexdigest(), digest


def _receipt(target: Path) -> Path:
    """Keep the expected hash outside the mutable snapshot, bound to its location and the pinned scanner."""
    from daodan.core.shared import shared_cache_dir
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
    target = path(manifest).absolute()
    data = json.dumps(record, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")
    if len(data) > MAX_RECORD_BYTES:
        raise container.Gap(f"stack record exceeds {MAX_RECORD_BYTES} bytes", "analyze a smaller project")
    _replace(target, data)
    digest = hashlib.sha256(data).digest()
    try:
        receipt = _receipt(target)
        confinement.reject_link_chain(receipt.parent)
        receipt.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
        _replace(receipt, digest)
        _temporary.pop(target, None)
    except (OSError, ValueError):
        _temporary[target] = digest  # without a durable receipt a later process must derive it again


def recorded(manifest: Path) -> dict:
    """Read only the exact bytes published from validated evidence. A missing receipt is a cache miss."""
    try:
        target = path(manifest).absolute()
        expected = _temporary.get(target)
        if expected is None:
            receipt = _receipt(target)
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
    return record if isinstance(record, dict) and record.get("schema") == SCHEMA else {}


def for_inventory(manifest: Path, digest: str) -> dict:
    """The stack record for this exact inventory, or no evidence at all."""
    record = recorded(manifest)
    return record if digest and record.get("inventory_digest") == digest else {}


def named(manifest: Path, digest: str) -> list[str] | None:
    """The build tools of the record beside `manifest` (`tools`) when it was derived from the inventory of `digest`;
    None without one: every source of `find_modules` runs."""
    return for_inventory(manifest, digest).get("tools")


def found_ids(manifest: Path, digest: str) -> list[str] | None:
    """Every registry id the tool found by itself (`ids`) in the record beside `manifest`, when it was derived from the
    inventory of `digest`; None without one: every source of `find_entry_points` runs."""
    record = recorded(manifest)
    return ids(record) if record.get("inventory_digest") == digest else None


def imports(manifest: Path, digest: str | None, surface: str) -> dict[str, list[dict]]:
    """The imports the tool read in the sources (its signs `source`) of the technologies the registry puts on `surface`,
    by file: each its technology, the name imported and its line, from the record beside `manifest` when it was derived
    from the inventory of `digest`; empty without one. They say what a file uses, never that it starts anything."""
    record = recorded(manifest)
    if not digest or record.get("inventory_digest") != digest:
        return {}
    on = {ident for ident, held in service_registry.surfaces().items() if surface in held}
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
    # A grammar may have been placed since a previous run recorded its absence.
    missing = {g["language"] for g in record.get("gaps", ()) if g.get("kind") == "source_grammar_unavailable"}
    if any(get_parser(language) is not None for language in missing):
        return None
    # Node or the network may have come since the tool failed, unless this process remembers the failure or derived this
    # record itself: a timeout or an exit with an error is not remembered as an install is.
    if (not stack_analyser._failed and (retry_failed or (str(path(manifest)), digest) not in _derived)
            and any(g.get("kind") == "checker_failed" and g.get("checker") == "stack-analyser"
                    for g in record.get("gaps", ()))):
        return None
    return record


def fresh(manifest: Path, registry: dict | None = None, *, retry_failed: bool = False) -> dict | None:
    """Return the same record that passed the freshness check, without reopening it."""
    manifest = Path(manifest).absolute()
    confinement.reject_link_chain(manifest)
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
