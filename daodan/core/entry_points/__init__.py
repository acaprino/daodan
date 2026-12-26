"""`find_entry_points`: where a flow of the project starts, as the official tools read it, outside the pre-map.

`entry-points.json` (`daodan/entry-points/v1`) beside the manifest, in Daodan's store, never in the project. Its sources are
model sources of the pre-map's kind (`NAME`, `VERSION`, `RANK`, `commands`, `read`): OWASP Noir (`noir_entries`) and each
framework's own tool (`framework_entries`), run in Daodan's container by the runner the caller supplies. They run with the
pre-map's machinery (`premap.Context`, `premap._run`, `premap.join`), each reading the pre-map (`Context.stated`): the
toolchains a runner prepares and the restores it refuses come from there (`docs/architecture/steps/06-find-entry-points.md`, «Contract»). The record
is bound to the snapshot as the pre-map is, to the pre-map it read (its `inputs_digest`) and to its sources' versions. A framework's
source runs only for a framework the stack found (`_chosen`, from `registry_build.READERS`); Noir runs on every project.
Once the snapshot is read, the step also binds the routes to its functions with no rule (`bound`, kept under `bound`); the flows
read the rows with the manifests' own (`flow_entries.evidence`) and take that binding where the rules of the session name no handler.
"""
from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
import tempfile

SCRIPT_DIR = Path(__file__).resolve().parents[1]

from daodan.core import confinement  # noqa: E402
from daodan.core import premap  # noqa: E402
from daodan.core.analysis_services import CommandRunner, fact_sources, source_inputs
from daodan.core import preparation  # noqa: E402
from daodan.core.snapshot_store import inventory_digest, open_snapshot  # noqa: E402

from daodan.core.entry_points import angular, astro, nextjs, noir, nuxt, react_router, sveltekit  # noqa: E402

SCHEMA = "daodan/entry-points/v1"
FILE = "entry-points.json"
SOURCES = fact_sources(noir, nextjs, react_router, nuxt, sveltekit, angular, astro)
# Each registered source owns the interpretation of its rows. Template events join the script's entries.
for _source in SOURCES:
    if (getattr(_source, "ENTRY_KIND", None) not in ("route", "template", "scanner")
            or not callable(getattr(_source, "from_record", None))):
        raise TypeError(f"{_source.NAME}: missing entry interpretation")
FRAMEWORK_SOURCES = tuple(s for s in SOURCES if s.ENTRY_KIND == "route")
TEMPLATE_SOURCES = tuple(s for s in SOURCES if s.ENTRY_KIND == "template")
SCANNERS = tuple(s for s in SOURCES if s.ENTRY_KIND == "scanner")
IDENTITY = {  # individual observations: no two rows are one fact
    "noir_entries": (),  # of a single scanner
    "framework_entries": (),  # of a framework's own tool (`next`, `react-router`, `angular`)
    "tool_versions": (),  # what a source knows of its tool's version in a folder: declared, resolved, installed, executed
}


def path(manifest: Path) -> Path:
    return Path(manifest).with_name(FILE)


def _reader(source) -> str:
    """The module of `source` as `registry_build.READERS` names it, from `core/`."""
    return Path(source.__file__).resolve().relative_to(SCRIPT_DIR).as_posix()


from daodan.core.router import CatalogRouter  # noqa: E402

_READER_ROUTER_CACHE: CatalogRouter | None = None


def _reader_router() -> CatalogRouter:
    """Build the reader router lazily to avoid circular imports with `registry_build`."""
    global _READER_ROUTER_CACHE
    if _READER_ROUTER_CACHE is None:
        from daodan.core.registry_build import READERS as _REGISTRY_READERS
        _READER_ROUTER_CACHE = CatalogRouter(
            "entry_points.readers",
            {ident: (reader,) for ident, reader in _REGISTRY_READERS.items()},
            _reader,
        )
    return _READER_ROUTER_CACHE


def __getattr__(name: str):
    if name == "_READER_ROUTER":
        return _reader_router()
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
_INPUT_FILES = (
    Path(__file__).resolve().with_name("angular_templates.mjs"),
    Path(__file__).resolve().with_name("astro_templates.mjs"),
    Path(__file__).resolve().with_name("next_routes.mjs"),
    Path(__file__).resolve().with_name("nuxt_pages.mjs"),
    SCRIPT_DIR.parent / "data" / "entry-queries.json",
)


def _asset_digests() -> dict[str, str]:
    """Content digests of the helper scripts and query catalog so edits invalidate `entry-points.json`."""
    return {
        file.name: hashlib.sha256(file.read_bytes().replace(b"\r\n", b"\n")).hexdigest()
        for file in _INPUT_FILES
    }


def _chosen(sources, found, stated=None) -> tuple:
    """Keep framework readers proved by a direct package declaration even with an incomplete stack."""
    from daodan.core.service_registry import package_declarations
    sources = SOURCES if sources is None else fact_sources(*sources)
    declared = {package.get("package_name") or local
                for eco, local, file, _, package in package_declarations((stated or {}).get("packages"))
                if eco == "npm" and file and os.path.basename(file) == "package.json"
                and package.get("group") in (None, "dependencies", "devDependencies")}
    matches = {_reader(source): {"npm"} for source in sources
               if declared.intersection(getattr(source, "PACKAGES", ()))}
    return _reader_router().plan(sources, found, declarations=matches)[0]


def _found(manifest: Path, digest: str):
    """The registry ids the stack step found for the inventory of `digest` (`stack_recognition.found_ids`)."""
    from daodan.core import stack_recognition
    return stack_recognition.found_ids(manifest, digest)


def _inputs(digest, root, premap_digest, sources) -> str:
    value = [digest, root, premap_digest, source_inputs(sources), _asset_digests(), SCHEMA]
    return hashlib.sha256(json.dumps(value, sort_keys=True).encode("utf-8")).hexdigest()


def _premap_inputs(record: dict) -> str:
    fields = ("inputs_digest", "packages", "toolchains", "starts", "units", "declared_entries",
              "configured_services", "workflow_triggers", "gaps")
    value = [*(record.get(key) for key in fields), preparation.refusals(record)]
    return hashlib.sha256(json.dumps(value, sort_keys=True).encode("utf-8")).hexdigest()


def derive(manifest: Path, store, stated: dict, sources=None, runner: CommandRunner | None = None,
           report=None, found=None) -> dict:
    """The record of the snapshot in `store`, its sources run in `SOURCES`' order on the pre-map `stated`; `runner` and
    `report` as `premap.derive` takes them; `found`, the registry ids the stack found, chooses the sources (`_chosen`)."""
    from daodan.core.entry_points import flow_entries
    sources = _chosen(sources, found, stated)
    context = premap.Context(manifest, store)
    context.stated = stated
    toolchains, refused = stated.get("toolchains", ()), preparation.refusals(stated)
    statuses, parts, gaps = [], [], []
    for source in sources:
        status, part, found = premap._run(source, context, runner, toolchains, refused, IDENTITY)
        statuses.append(status)
        if part:
            parts.append(part)
        gaps.extend(found)
        if report is not None:  # `report(status, done, total)`: each source as it ends
            report(status, len(statuses), len(sources))
    digest = inventory_digest(store)
    premap_inputs = _premap_inputs(stated)
    declared, missing = flow_entries.from_premap(stated, store)
    return {"schema": SCHEMA,
            "declared_entries": declared, "declaration_gaps": missing,
            "binding": {"manifest": str(Path(manifest).resolve()), "inventory_digest": digest, "root": store["root"],
                        "unread": store.get("unread") or {}, "excluded": store.get("excluded") or [],
                        "premap": premap_inputs},
            "inputs_digest": _inputs(digest, store["root"], premap_inputs, sources), "sources": statuses,
            **premap.join(parts, IDENTITY), "gaps": gaps}


def rows(record: dict) -> tuple[list[dict], list[dict]]:
    """The routes of `record` (Noir's and those of `FRAMEWORK_SOURCES`) and the gaps of its sources. A template source's rows are no
    routes: they stand for, or join, the tree reader's at the same events (`entries.compiled`); its gaps are told here."""
    routes, gaps = [], []
    for source in (*SCANNERS, *FRAMEWORK_SOURCES):
        found, said = source.from_record(record)
        routes.extend(found)
        gaps.extend(said)
    for source in TEMPLATE_SOURCES:
        gaps += source.from_record(record)[1]
    return routes + record.get("declared_entries", []), gaps + record.get("declaration_gaps", [])


def reading(db, routes: list[dict]) -> str:
    """What a binding holds for: the routes it binds, the snapshot the semantic store `db` was built from (`sem_meta`) and the code
    of the binder and of the links' readers (`flows._links_reader_digest`)."""
    from daodan.core import flows
    from daodan.core import semantic_store
    row = db.execute("SELECT payload FROM sem_meta WHERE key='manifest_digest'").fetchone()
    value = [semantic_store._unpack(row[0]) if row else None, flows._links_reader_digest(), routes]
    return hashlib.sha256(json.dumps(value, sort_keys=True).encode("utf-8")).hexdigest()


def bound(manifest: Path, record: dict, facts=None, routes: list[dict] | None = None) -> dict:
    """The routes of `record` (`rows`, or `routes`) bound to the snapshot's functions with no rule (`binder.bind`): `{reading, rows,
    route_named}`, each row with its `symbol` or its `gap`, and the names the routes give functions written with no name, which the
    nodes of the links take (`Facts.name_routes`). The binding `record` keeps for the same `reading` is given as it is. The step calls
    it once the snapshot is read and keeps it in the record; the links call it with their own `facts` where the rules of the session
    name no handler written in place (`flows.bind_declared`)."""
    from daodan.core import binder
    from daodan.core import flows
    from daodan.core import semantic_store
    if facts is None:
        with open_snapshot(manifest) as store, semantic_store.semantic_reader(store) as db:
            return bound(manifest, record, flows.Facts(store, db), routes)
    if routes is None:
        routes = [row for row in rows(record)[0] if row["reader"] != "manifesto"]
    stamp = reading(facts.db, routes)
    kept = record.get("bound") or {}
    if kept.get("reading") == stamp:
        return kept
    found = binder.bind(routes, facts, facts.resolver)
    return {"reading": stamp, "rows": found, "route_named": dict(facts.route_named)}


def one_entry(declared: list[dict]) -> list[dict]:
    """One route, one entry: the bound rows `declared` (`flows.bind_declared`) less the route of a source outside
    `FRAMEWORK_SOURCES` (Noir) on the schema of a bound row of one of them (the text of the path where a row has no schema), in
    the file or on the function that row starts, provided its method is the row's or the row has none (a page answers any;
    Noir's method is not copied onto it). Another path, or a method no row of that file and path carries, is a route of its own."""
    framework = {source.NAME for source in FRAMEWORK_SOURCES}

    def file_of(site: str) -> str:
        file, _, line = site.rpartition(":")
        return file if line.isdecimal() else site

    def route_of(item: dict):
        return item.get("schema") or item.get("path")

    by_path: dict = {}
    for item in declared:
        if item["reader"] in framework and not item.get("gap"):
            by_path.setdefault(route_of(item), []).append(item)
    kept = []
    for item in declared:
        method = item.get("method")
        same = next((n for n in by_path.get(route_of(item), ())
                     if (not n.get("module") or not item.get("module") or n["module"] == item["module"])
                     and (file_of(n["site"]) == file_of(item["site"]) or n["symbol"] == item["symbol"])
                     and method and n.get("method") in (None, method)), None) \
            if item["reader"] not in framework and "schema" in item else None
        if same is None:
            kept.append(item)
    return kept


def write(manifest: Path, sources=None, runner=None, report=None, stated: dict | None = None) -> dict:
    """Derive entry points from the supplied model or the pre-map already bound to this snapshot."""
    manifest = Path(manifest).resolve()
    target = path(manifest)
    confinement.reject_link_chain(target)
    if stated is None:
        stated = premap.current(manifest)
    with open_snapshot(manifest) as store:
        stamp = premap._snapshot_stamp(manifest)
        record = derive(manifest, store, stated, sources, runner, report, _found(manifest, inventory_digest(store)))
        if store.metadata.get("reading") != "not-started":  # the binder reads the snapshot's functions: only once it is read
            try:
                record["bound"] = bound(manifest, record)
            except ValueError:  # a semantic store of another resolver: the links bind the rows, and say why they cannot
                pass
        if inventory_digest(store) != record["binding"]["inventory_digest"] or premap._snapshot_stamp(manifest) != stamp:
            raise ValueError("snapshot changed during the entry points; retry")
        record["binding"]["snapshot_stamp"] = stamp
    record["egress"] = premap.egress_state(record)  # stale for a request only when its answer changes
    descriptor, name = tempfile.mkstemp(prefix=".entry-points-", dir=target.parent)
    try:
        with os.fdopen(descriptor, "wb") as stream:
            stream.write(json.dumps(record, indent=1, ensure_ascii=False, sort_keys=True).encode("utf-8"))
        os.replace(name, target)
    except BaseException:
        Path(name).unlink(missing_ok=True)
        raise
    return json.loads(target.read_text(encoding="utf-8"))


def _read_record(manifest: Path) -> dict:
    target = path(manifest)
    confinement.reject_link_chain(target)
    record = json.loads(target.read_text(encoding="utf-8"))
    if not isinstance(record, dict) or record.get("schema") != SCHEMA or not isinstance(record.get("binding"), dict):
        raise ValueError("invalid entry-point record")
    for key in ("sources", "gaps", "declared_entries", "declaration_gaps"):
        if key in ("declared_entries", "declaration_gaps") and key not in record:
            continue
        if not isinstance(items := record.get(key), list) or not all(isinstance(item, dict) for item in items):
            raise ValueError(f"invalid entry-point {key}")
    return record


def read_record(manifest: Path) -> dict:
    """The record beside `manifest`, refused when it belongs to another snapshot."""
    record = _read_record(manifest)
    if not premap.binding_matches(Path(manifest), record["binding"]):
        raise ValueError("the record of the entry points belongs to a different snapshot")
    return record


def state(manifest: Path, sources=None, runner=None) -> dict:
    """Freshness without executing a source, as `premap.state` says it: also stale when the pre-map it read is not the one
    beside the manifest."""
    manifest = Path(manifest).resolve()
    target = path(manifest)
    report = {"entry_points": str(target), "manifest": str(manifest)}
    if not target.is_file():
        return {**report, "state": "missing", "reason": "no record of the entry points beside the manifest"}
    try:
        record = _read_record(manifest)
    except (OSError, ValueError) as error:
        return {**report, "state": "corrupt", "reason": str(error)}
    binding = record.get("binding") or {}
    try:
        report_input = premap.current(manifest)
        stated = _premap_inputs(report_input)
    except (OSError, ValueError, TypeError, KeyError) as error:
        return {**report, "state": "stale", "reason": str(error)}
    sources = _chosen(sources, _found(manifest, binding.get("inventory_digest")), report_input)
    inputs = _inputs(binding.get("inventory_digest"), binding.get("root"), stated, sources)
    if record.get("inputs_digest") != inputs or not premap.binding_matches(manifest, binding):
        return {**report, "state": "stale", "reason": "snapshot, pre-map or sources changed since the entry points"}
    return {**report, **premap.freshness(record, runner)}


def ensure(manifest: Path, sources=None, runner=None, report=None) -> dict:
    """The record of `manifest`, derived again when it is not fresh; with a runner, also when model commands were left
    `not_run`; one kept with a runner asks again what still waits for an answer (`premap.ask_again`)."""
    if state(manifest, sources, runner)["state"] == "fresh":
        record = read_record(manifest)
        if runner is not None:
            premap.ask_again(record)
        return record
    return write(manifest, sources, runner, report)
