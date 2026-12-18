"""Inventory of Daodan's stack catalogue and the adapters registered in this checkout."""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
import inspect
import json
from pathlib import Path, PurePosixPath
import sys
from types import ModuleType

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from daodan.core import build_units, container_runner, dynamic, engine_pass, entry_points, premap  # noqa: E402
from daodan.core import preparation, registry_build, service_registry, stack_analyser  # noqa: E402
from daodan.core.container import Gap  # noqa: E402
from daodan.core.dynamic import runner  # noqa: E402
from daodan.core.premap import command_nodes, compose  # noqa: E402
from daodan.formats import register  # noqa: E402

STACK_RESULT = ROOT / "tests/fixtures/benchmarks/project-model/results/daodan_stack.json"


def _read(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def _file(source) -> str:
    source = source if isinstance(source, ModuleType) or inspect.isfunction(source) else type(source)
    return Path(inspect.getfile(source)).resolve().relative_to(ROOT).as_posix()


def _sources_for(stage: str, registered) -> list[dict]:
    rows = []
    for source in registered:
        version = source.DOCUMENTED.format("installed") if hasattr(source, "DOCUMENTED") else source.VERSION
        row = {"stage": stage, "id": source.NAME, "file": _file(source), "rank": source.RANK,
               "version": version, "uses_container": callable(getattr(source, "commands", None))}
        if stage == "premap":
            row["stack_route_ids"] = sorted(ident for ident, names in premap.BUILD_TOOLS.items() if source.NAME in names)
            if getattr(source, "COMMAND_NODES", False):
                row["emits_command_nodes"] = True
                names = (getattr(source, "COMMAND_MANIFESTS", None) or getattr(source, "files", None)
                         or getattr(source, "MAKEFILES", None))
                if names is None and hasattr(source, "MANIFEST"):
                    names = (source.MANIFEST,)
                if names:
                    row["filenames"] = sorted(names)
        if model_facets := getattr(source, "MODEL_FACETS", ()):
            row["model_facets"] = sorted(model_facets)
        rows.append(row)
    return rows


def _sources() -> list[dict]:
    admitted = {"manifests": sorted(register.MANIFESTS), "source_extensions": dict(sorted(register.SOURCES.items())),
                "document_extensions": sorted(register.DOCUMENTS), "stack_extensions": dict(sorted(register.STACK_SOURCES.items())),
                "presentation_extensions": sorted(register.PRESENTATION), "makefile_pattern": register.MAKEFILES.pattern}
    sources = [{"stage": "file_inventory", "id": "file-formats", "file": register.PATH.relative_to(ROOT).as_posix(),
                "admitted": admitted}]
    sources.extend({"stage": "build_manifests", "id": name, "ecosystem": ecosystem, "file": _file(read)}
                   for name, (ecosystem, read) in build_units.READERS.items())
    sources.extend({"stage": "build_manifests", "id": f"*{suffix}", "ecosystem": ecosystem, "file": _file(read)}
                   for suffix, (ecosystem, read) in build_units.SUFFIX_READERS.items())
    sources.extend(_sources_for("premap", premap.SOURCES))
    sources.extend(_sources_for("entry_points", entry_points.SOURCES))
    for matches, read in command_nodes.READERS:
        names = compose.COMPOSE_FILES if matches is compose.is_compose_file else getattr(matches, "__self__", ())
        sources.append({"stage": "static_command_nodes", "id": read.__name__, "file": _file(read),
                        "filenames": sorted(names),
                        **({"matcher": matches.__name__} if inspect.isfunction(matches) else {})})
    sources.extend({"stage": "native_runner_tools", "id": name, "file": _file(container_runner)}
                   for name in container_runner.TOOLS)
    sources.extend({"stage": "toolchain_preparation", "id": name, "file": _file(preparation),
                    **({"version": spec["version"]} if spec.get("version") else {})}
                   for name, spec in preparation.NEEDS.items())
    sources.extend({"stage": "restore", "id": name, "file": _file(preparation),
                    "family": spec.get("family", name), "filenames": sorted(spec.get("marks", ())),
                    "lockfiles": sorted(spec.get("locks", ()))} for name, spec in preparation.RESTORES.items())
    sources.extend({"stage": "semantic_index", "id": spec.name, "languages": sorted(spec.languages),
                    "file": f"daodan/core/indexers/{spec.indexer}.py", "requires_container": spec.needs_container}
                   for spec in engine_pass.ENGINES)
    sources.extend({"stage": "start_runner_family", "id": name, "file": _file(runner)} for name in runner.FAMILIES)
    sources.extend({"stage": "runtime_observer", "id": observer.NAME, "version": observer.VERSION,
                    "languages": sorted(observer.LANGUAGES), "file": _file(observer)} for observer in dynamic.observers())
    return sorted(sources, key=lambda source: (source["stage"], source["id"]))


def _official_types(rows: list[dict], registered: set[str]) -> dict[str, str]:
    """Check the official export against the checked-in registry before enriching its rows."""
    if not isinstance(rows, list):
        raise ValueError("The Stack Analyser export must be a JSON array")
    types = {}
    for row in rows:
        ident, kind = row["tech"], row["type"]
        if types.setdefault(ident, kind) != kind:
            raise ValueError(f"Upstream supplies conflicting types for {ident!r}")
    if registered != types.keys():
        only_registry = sorted(registered - types.keys())
        only_upstream = sorted(types.keys() - registered)
        raise ValueError(f"Upstream export differs from the registry. Registry only {only_registry}; upstream only {only_upstream}")
    return types


def _historical_command_contexts(record: dict, entries: dict, sources: list[dict]) -> dict[str, list[dict]]:
    """Join recorded stack evidence to readers by manifest path, without inferring invocation of the technology."""
    native_by_filename = defaultdict(list)
    for source in sources:
        if source.get("emits_command_nodes"):
            for name in source.get("filenames", ()):
                native_by_filename[name].append(source["id"])

    contexts = defaultdict(list)
    for fixture_name, fixture in sorted(record["fixtures"].items()):
        ids_for_name = defaultdict(list)
        for ident in set(fixture.get("ids") or ()) & entries.keys():
            ids_for_name[entries[ident]["name"].casefold()].append(ident)
        declarations = set()
        for hits in fixture.get("output", {}).values():
            for hit in hits or ():
                ids = ids_for_name.get(hit["name"].casefold(), ())
                if len(ids) == 1 and (file := hit.get("evidence")):
                    declarations.add((ids[0], file.partition("#")[0]))
        for ident, file in sorted(declarations):
            reader = command_nodes.reader(file)
            native = native_by_filename.get(PurePosixPath(file).name)
            if reader or native:
                contexts[ident].append({"fixture": fixture_name, "path": file,
                                        **({"static_reader": reader.__name__} if reader else {}),
                                        **({"native_sources": sorted(native)} if native else {})})
    return contexts


def catalog(upstream: list[dict] | None = None) -> dict:
    registry = service_registry.load()
    by_id = {entry["id"]: entry for entry in registry["entries"]}
    registered = {ident for ident, entry in by_id.items() if "stack-analyser" in entry["from"]}
    types = _official_types(upstream, registered) if upstream is not None else {}
    recorded = _read(STACK_RESULT)
    counts = Counter(ident for fixture in recorded["fixtures"].values() for ident in set(fixture.get("ids") or ()))
    sources = _sources()
    contexts = _historical_command_contexts(recorded, by_id, sources)
    entries = []
    for ident, entry in sorted(by_id.items()):
        entries.append({"id": ident, "name": entry["name"], "kind": entry["kind"], "registry_type": entry["type"],
                        "category": service_registry.entry_category(entry), "origins": sorted(entry["from"]),
                        "stack_rule": ident in registered, "historical_fixture_hits": counts[ident],
                        **({"stack_type": types[ident]} if ident in types else {}),
                        **({"historical_command_contexts": contexts[ident]} if ident in contexts else {}),
                        **({"premap_routes": sorted(premap.BUILD_TOOLS[ident])} if ident in premap.BUILD_TOOLS else {}),
                        **({"dedicated_reader": "daodan/core/" + registry_build.READERS[ident]}
                           if ident in registry_build.READERS else {})})
    return {"schema": "daodan/tool-coverage/v1",
            "inputs": {"registry": service_registry.REGISTRY.relative_to(ROOT).as_posix(), "versions": registry["versions"],
                       "pinned_stack_analyser": {"version": stack_analyser.VERSION,
                                                 "release": stack_analyser.ARCHIVE.relative_to(ROOT).as_posix(),
                                                 "sha256": stack_analyser.SHA256},
                       "official_types": upstream is not None,
                       "premap_routes": "daodan/data/build-tools.json",
                       "dedicated_readers": "daodan/core/registry_build.py:READERS",
                       "historical_stack": {"file": STACK_RESULT.relative_to(ROOT).as_posix(),
                                            "version": recorded["version"], "commit": recorded["code"]["local"],
                                            "fixtures": len(recorded["fixtures"])}},
            "summary": {"registry_ids": len(entries), "stack_rule_ids": len(registered),
                        "categories": dict(sorted(Counter(entry["category"] for entry in entries).items())),
                        "stack_types": dict(sorted(Counter(types.values()).items())),
                        "premap_route_ids": len(premap.BUILD_TOOLS), "dedicated_reader_ids": len(registry_build.READERS),
                        "historical_command_context_ids": len(contexts),
                        "native_command_sources": sorted(source["id"] for source in sources
                                                         if source.get("emits_command_nodes")),
                        "sources_by_stage": dict(sorted(Counter(source["stage"] for source in sources).items()))},
            "stack_catalogue": entries, "sources": sources}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    upstream = parser.add_mutually_exclusive_group()
    upstream.add_argument("--upstream-json", type=Path, help="Use the pinned Stack Analyser's --catalogue JSON export")
    upstream.add_argument("--upstream", action="store_true", help="Export the pinned Stack Analyser catalogue directly")
    parser.add_argument("--out", type=Path, help="Write the result here instead of stdout")
    args = parser.parse_args()
    try:
        official = stack_analyser.catalogue() if args.upstream else _read(args.upstream_json) if args.upstream_json else None
        result = json.dumps(catalog(official), ensure_ascii=False, indent=2) + "\n"
        if args.out:
            args.out.parent.mkdir(parents=True, exist_ok=True)
            args.out.write_text(result, encoding="utf-8", newline="\n")
        else:
            sys.stdout.write(result)
    except Gap as exc:
        parser.exit(1, f"{exc.cause}. {exc.remedy}\n")
    except (ValueError, KeyError, TypeError, OSError) as exc:
        parser.exit(1, f"{exc}\n")


if __name__ == "__main__":
    main()
