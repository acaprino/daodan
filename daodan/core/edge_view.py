"""Shared read-only view over lexical references and verified engine edges: calls and reads.

Consumers read this module instead of opening `engine-edges.sqlite` directly or
running an engine at query time. Each reference has one source: the edge store's
rows for it when it has any (a hole is no answer), else the lexical resolver. Two
answers never merge: where the store names another declaration it wins, and the
difference is counted in `coverage.lexical_disagreements`; a definition outside the
project removes the edge. An end seen in a run (`edge_store.OBSERVED`) answers only a
reference that neither the store's proven rows nor the lexical resolver answer, with
confidence `observed`: it proves the call can arrive there, never that a proven edge
is wrong. Every end a run saw, of a proven call too, is listed in the reference's `observations` (`call_ends`).
A lexical target the caller overrides stays, and its
divergence from the store is surfaced in `conflicts`. Candidate answers stay outside
confirmed edges. The store's rows with no reference (`occurrences`) are the index's answers at sites the
snapshot lists none for, an attribute or a type's member among them: they are handed over whole, by no merge.

Standard library only.
"""
from __future__ import annotations

from collections import defaultdict
from contextlib import ExitStack
from pathlib import Path
import sys

SCRIPT_DIR = Path(__file__).resolve().parent

from daodan.core import resolution  # noqa: E402
from daodan.core import resolve_edges  # noqa: E402
from daodan.core.edge_store import OBSERVED  # noqa: E402
from daodan.core import semantic_store  # noqa: E402
from daodan.core.snapshot_store import SnapshotStore, _unpack, logical_digest, open_snapshot  # noqa: E402

__all__ = [
    "EDGE_VIEW_SCHEMA",
    "EDGE_VIEW_VERSION",
    "classify_target_kind",
    "generators",
    "load_edge_view",
    "undecided",
]

EDGE_VIEW_SCHEMA = "daodan/edge-view/v1"
EDGE_VIEW_VERSION = 1


def call_ends(ref: dict):
    """Every evidenced project destination of a call, with the confidence of that particular edge."""
    observed = ref.get("observations", ())
    target = ref.get("target_id")
    flag = {"conflict": True} if ref.get("conflict") else {}
    if target and not any(end["target_id"] == target and end["confidence"] == ref.get("confidence") for end in observed):
        yield {"target_id": target, "confidence": ref.get("confidence") or "confirmed", "resolver": ref.get("resolver"), **flag}
    for end in observed:
        yield {**end, **flag}


def undecided(ref: dict) -> dict | None:
    """What the static analysis leaves open at a call: the project destinations it names and does not choose among
    (`target_ids`, empty when it knows only the declaration), why, and the tool that says so. A run changes nothing
    here: an end it saw is an edge of its own (`call_ends`), and an answer only runs give has no static alternative."""
    if (ref["resolution"] == "resolved" and ref.get("target_kind") in ("interface", "protocol")
            and not ref.get("declaration_id")):  # the lexical resolver alone: it looks for no implementation
        found = {"target_ids": [], "reason": "declaration-only", "resolver": ref["resolver"]}
    elif ref.get("implementation_gap"):
        found = {"target_ids": ref["implementation_candidates"], "reason": ref["implementation_gap"],
                 # The analyzer, last, where the lexical resolver agrees with it; none proves a contract of a package.
                 "resolver": (ref["provenance"] or [ref["resolver"]])[-1]}
    elif candidate := ref.get("engine_candidate"):
        found = {"target_ids": candidate.get("target_ids") or [i for i in [candidate["target_id"]] if i],
                 "reason": candidate["verdict"] or "uncertain", "resolver": candidate["resolver"]}
    else:
        return None
    return None if found["resolver"] in {end["resolver"] for end in ref.get("observations", ())} else found


GENERATORS = ("analysis", "model", "run")  # who generated a link, in the order a link lists them


def generators(fact: dict) -> list[str]:
    """Who generated a link, from the facts it carries, whether an edge of the flow links, a step of a flow or a
    relation of the map: `model` when it exists through a rule a model wrote (`rule`, `flows.link_facts`), `run` when
    a recorded execution saw it (`observed` among its grades, or as its confidence, its handler's or its status; or
    the origin `osservato`), `analysis` when the static analysis alone gives it (an analyzer's answer, a declaration,
    a join on a key with no rule). It says who, never how (`origin`) nor how far to trust it (`status`)."""
    grades = [grade for grade in fact.get("grades")
              or (fact.get("handler_confidence") or fact.get("confidence") or fact.get("status"),) if grade]
    run = OBSERVED in grades or fact.get("origin") == "osservato"
    static = not run or any(grade != OBSERVED for grade in grades)
    found = {"analysis": static and not fact.get("rule"), "model": bool(fact.get("rule")), "run": run}
    return [name for name in GENERATORS if found[name]]


# The package of the page's `invoke` of Tauri, as an engine names a call it resolved into a package (`external`).
TAURI_SDK = ("npm", "@tauri-apps/api")


def into_command_sdk(ref: dict) -> bool:
    """Whether an engine resolved the call `ref` into the package of the page's `invoke` (`TAURI_SDK`): the SDK dispatches
    the command, so the registered native function is its destination. Kept here, by the reader of the engine's answers,
    so that the links name no tool."""
    sdk = ref.get("external") or {}
    return (sdk.get("manager"), sdk.get("package")) == TAURI_SDK


def uncertainty(evidence: dict) -> str | None:
    """Why a call, a binding, or an effect derived from it cannot establish a path."""
    if evidence.get("conflict"):
        return "conflicting destinations at the same call site"
    if evidence.get("confidence") == "uncertain" or evidence.get("handler_confidence") == "uncertain":
        return "unproved destination"
    return None

_PROTOCOLS = frozenset({"typing.Protocol", "typing_extensions.Protocol"})
_ABSTRACT = frozenset({"abc.abstractmethod", "abc.abstractclassmethod", "abc.abstractstaticmethod", "abc.abstractproperty"})


def _python_names(sem_db):
    """`full_name(file, dotted)`: what a Python name stands for, through the file's imports and those of the project's
    modules they lead to. A name no import binds stays as written."""
    python = "file IN (SELECT file FROM sem_coverage WHERE language='python')"
    imports = {(file, name): _unpack(blob) for file, name, blob in sem_db.execute(
        f"SELECT file, name, payload FROM sem_bindings WHERE kind='import' AND {python}")}
    modules = defaultdict(list)
    for file, module, target in sem_db.execute(f"SELECT file, module, target FROM sem_modules WHERE {python}"):
        modules[file, module].append(target)

    def full_name(file: str, dotted: str, seen=frozenset()) -> str:
        head, _, rest = dotted.partition(".")
        bound = imports.get((file, head))
        if bound is None or (file, dotted) in seen:
            return dotted
        name = ".".join(part for part in ("" if bound["mode"] == "namespace" else bound["imported"], rest) if part)
        found = modules.get((file, bound["module"]), ())
        if name and len(found) == 1:
            return full_name(found[0], name, seen | {(file, dotted)})
        return f"{bound['module']}.{name}" if name else bound["module"]

    return full_name


def _build_target_kinds(store: SnapshotStore, sem_db) -> dict[str, str]:
    """What a call of each callable or class goes through: `protocol` or `interface` where the declaration leaves the
    body that runs to another, else `concrete`. A declaration without a body, a function of a Python stub (`.pyi`) and a
    Python abstract method are an `interface`, a method without behaviour in a `typing.Protocol` is a `protocol`. A call
    of a class or of an enum's variant builds it."""
    # A method is a target like a function: an engine edge to it must reach the view.
    declarations = {decl_id: {**_unpack(blob), "file": file} for decl_id, file, blob in sem_db.execute(
        "SELECT id, file, payload FROM sem_declarations WHERE kind IN ('function','method','class')")}
    owners = {(file, scope_id): f"{file}::{scope['declaration']}" for file, scope_id, blob in sem_db.execute(
        "SELECT file, id, payload FROM sem_scopes")
        if (scope := _unpack(blob)).get("kind") == "class" and scope.get("declaration")}
    full_name = _python_names(sem_db)
    file_symbols: dict[str, dict] = {}

    def written(decl: dict, key: str) -> set[str]:
        """The full names of the `bases` or `decorators` of a Python declaration, without subscript or arguments."""
        file = decl["file"]
        if file not in file_symbols:
            file_symbols[file] = (store.get_file(file, semantic=False) or {}).get("symbols") or {}
        symbol = file_symbols[file].get(decl.get("qualified_name") or decl["name"]) or {}
        return {full_name(file, text.split("[", 1)[0].split("(", 1)[0])
                for signature in symbol.get("signatures") or () if isinstance(signature, dict)
                for text in signature.get(key) or ()}

    protocols = {decl_id for decl_id in set(owners.values()) if (decl := declarations.get(decl_id))
                 and "bases_complete" in decl
                 and not (decl.get("bases") == [] and decl.get("bases_complete") is True)
                 and written(decl, "bases") & _PROTOCOLS}
    kinds = {}
    for decl_id, decl in declarations.items():
        if decl.get("contract"):
            kinds[decl_id] = "concrete" if decl.get("variant") else "interface"
        elif decl.get("decorated") and written(decl, "decorators") & _ABSTRACT:
            kinds[decl_id] = "interface"
        elif not decl.get("trivial", True):  # a snapshot saved before the reader recorded it keeps the open call
            kinds[decl_id] = "concrete"
        elif owners.get((decl["file"], decl["scope"])) in protocols:
            kinds[decl_id] = "protocol"
        elif "trivial" in decl and decl["file"].endswith(".pyi"):
            kinds[decl_id] = "interface"
        else:
            kinds[decl_id] = "concrete"
    return kinds


def classify_target_kind(store: SnapshotStore, target_id: str | None) -> str | None:
    """Return `protocol`, `interface` or `concrete` for one declaration ID (`_build_target_kinds`)."""
    if not target_id:
        return None
    with semantic_store.semantic_reader(store) as sem_db:
        return _build_target_kinds(store, sem_db).get(target_id, "concrete")


_SIBLING_LANGUAGES = {
    "typescript": ("typescript", "javascript"),
    "javascript": ("typescript", "javascript"),
    "java": ("java", "kotlin"),
    "kotlin": ("java", "kotlin"),
    "c": ("c", "cpp"),
    "cpp": ("c", "cpp"),
}


def _store_answer(rows, target_kinds: dict, *, complete: bool = True) -> dict | None:
    """The one answer the store's rows give a reference, or None when they give none.

    A direct callable end is the target; a contract with one project implementation in a complete index and no
    external end points to the implementation; several callable ends, or an uncertain one, are a
    candidate; with only external ends the reference is external, and `external_symbols` lists the symbol of each
    (`external` keeps the first end's package); one project implementation beside them, of a contract outside
    the project, is a candidate of that answer; with only values it stays unresolved, `project-value`, and the one
    kind the ends share is `detail`. A dead end, or a target outside the declarations, answers nothing.
    """
    rows = [row for row in rows if row["verdict"] != "dead-end" and not (
        row["verdict"] == "project-callable" and row["confidence"] != "uncertain"
        and row.get("target_id") not in target_kinds)]
    if not rows:
        return None
    sure = [row for row in rows if row["confidence"] != "uncertain"]
    reached = [row for row in sure if row["verdict"] == "project-callable"]
    chains = {id(row): (row.get("payload") or {}).get("chain") or () for row in reached}
    direct = list(dict.fromkeys(row["target_id"] for row in reached if "implementation" not in chains[id(row)]))
    implemented = list(dict.fromkeys(row["target_id"] for row in reached if "implementation" in chains[id(row)]))
    external = [row for row in sure if row["verdict"] == "external"]
    doubtful = [row for row in rows if row["confidence"] == "uncertain"]
    target, dispatch = None, {}
    if not doubtful:
        if len(direct) == 1:
            target = direct[0]
            contract = target_kinds.get(target) in ("interface", "protocol")
            if contract or implemented:
                dispatch["declaration_id"] = target
            if (contract and complete and len(implemented) == 1 and not external
                    and target_kinds[implemented[0]] == "concrete"):
                target = implemented[0]
            elif implemented or contract:
                dispatch["implementation_candidates"] = sorted(implemented)
                dispatch["implementation_gap"] = (
                    "partial-index" if not complete else "external-alternative" if external else
                    "unresolved-dispatch" if implemented else "declaration-only")
        elif not direct and len(implemented) == 1 and not external:
            if not complete:
                return {"target": None, "row": reached[0], "candidate": "partial-index"}
            if target_kinds[implemented[0]] != "concrete":
                return {"target": None, "row": reached[0], "candidate": "declaration-only"}
            target = implemented[0]
    if target is not None:
        return {"target": target, "row": next(row for row in reached if row["target_id"] == target),
                "dispatch": dispatch}
    if doubtful:
        row = next((row for row in doubtful if row.get("target_id")), doubtful[0])
        candidates = sorted({r["target_id"] for r in (*reached, *doubtful) if r.get("target_id")})
        return {"target": None, "row": row, "candidate": ((row.get("payload") or {}).get("uncertain") or {}).get("reason"),
                **({"target_ids": candidates} if len(candidates) > 1 else {})}
    if len(set(direct + implemented)) > 1:
        return {"target": None, "row": reached[0], "candidate": "several-targets",
                "target_ids": sorted(set(direct + implemented))}
    if external:
        answer = {"target": None, "row": external[0], "external": external[0].get("external"),
                  "reason": external[0]["payload"].get("reason") or "external"}
        if len(external) == len(sure):  # no end of another class beside them: the symbols name the whole answer
            answer["external_symbols"] = sorted({row["symbol"] for row in external if row.get("symbol")})
        if implemented:  # one: several are `several-targets` above
            answer["dispatch"] = {"implementation_candidates": implemented, "implementation_gap": "external-alternative"}
        return answer
    values = [row for row in sure if row["verdict"] == "project-value"]
    answer = {"target": None, "row": sure[0], "reason": "project-value" if values else sure[0]["verdict"]}
    named = {(row.get("payload") or {}).get("binding_id") for row in values}  # the value's declaration, when one
    if len(named) == 1 and None not in named:
        answer["binding_id"] = named.pop()
    if len(values) == len(sure):
        declared = {(row.get("payload") or {}).get("value_id") or (row.get("payload") or {}).get("binding_id")
                    for row in values}
        if len(declared) == 1 and None not in declared:
            answer["value_id"] = declared.pop()
        else:
            symbols = {row.get("symbol") for row in values}
            if len(symbols) == 1 and None not in symbols:
                answer["value_symbol"] = next(iter(symbols))
    kinds = {(row.get("payload") or {}).get("detail") for row in values}  # what the value is: a parameter, a variable
    if len(values) == len(sure) and len(kinds) == 1 and None not in kinds:
        answer["detail"] = next(iter(kinds))
    return answer


def _value_symbol_lookup(sem_db):
    """Lazy resolver mapping a non-local SCIP `project-value` symbol to its unique snapshot declaration ID."""
    from pathlib import PurePosixPath
    from daodan.core import code_graph

    by_file_qname: dict[tuple[str, str], list[str]] = defaultdict(list)
    by_qname: dict[str, list[tuple[str, str]]] = defaultdict(list)
    scopes: dict[str, dict[str, dict]] = defaultdict(dict)
    for file_rel, sid, blob in sem_db.execute("SELECT file, id, payload FROM sem_scopes"):
        scopes[file_rel][sid] = _unpack(blob) or {}
    for ident, file_rel, name, blob in sem_db.execute(
            "SELECT id, file, name, payload FROM sem_declarations WHERE kind IN ('binding','property')"):
        payload = _unpack(blob) or {}
        cur = scopes[file_rel].get(str(payload.get("scope") or ""))
        while cur is not None and cur.get("kind") not in ("function", "parameters"):
            parent = cur.get("parent")
            cur = scopes[file_rel].get(parent) if parent is not None else None
        if cur is None:
            qname = str(payload.get("qualified_name") or name)
            by_file_qname[(file_rel, qname)].append(ident)
            by_qname[qname].append((file_rel, ident))

    def resolve(symbol: str, detail: str, file_rel: str) -> str | None:
        if not code_graph.non_local_value_symbol(symbol, detail):
            return None
        parts = code_graph.split_symbol(code_graph._global(symbol))
        chain = code_graph.descriptors(parts[4]) if parts else []
        qname = ".".join(name for name, kind in chain if kind in ("type", "term"))
        if not qname:
            return None
        if local := by_file_qname.get((file_rel, qname)):
            return local[0]
        candidates = by_qname.get(qname) or ()
        if len(candidates) == 1:
            return candidates[0][1]
        ns = "/".join(name.replace(".", "/") for name, kind in chain if kind == "namespace")
        if ns:
            matched = [ident for rel, ident in candidates
                       if PurePosixPath(rel).with_suffix("").as_posix().endswith(ns)]
            if len(matched) == 1:
                return matched[0]
        return None

    return resolve


def load_edge_view(
    store: SnapshotStore | Path | str,
    *,
    engine_store: Path | str | None = None,
    lexical_overrides: dict[str, str] | None = None,
) -> dict:
    """One source per call and read reference of one snapshot: the edge store, else the lexical resolver."""
    with ExitStack() as stack:
        if not isinstance(store, SnapshotStore):
            store = stack.enter_context(open_snapshot(Path(store)))
        if store.format != "sqlite" or store.connection is None:
            return {
                "schema": EDGE_VIEW_SCHEMA,
                "version": EDGE_VIEW_VERSION,
                "manifest_digest": logical_digest(store),
                "parser_fingerprint": store.metadata.get("parser_fingerprint"),
                "resolver_version": semantic_store.RESOLVER_VERSION,
                "profile": {
                    "lexical_resolver": resolution.LEXICAL_RESOLVER,
                    "engine": None,
                    "engine_available": False,
                },
                "coverage": {"status": "unsupported_format", "languages": {}, "lexical_disagreements": 0},
                "references": [],
                "reads": [],
                "occurrences": [],
                "candidates": [],
                "conflicts": [],
                "gaps": ["JSON snapshot holds no semantic reference table"],
            }

        sem_db = stack.enter_context(semantic_store.semantic_reader(store))
        target_kinds = _build_target_kinds(store, sem_db)
        resolve_value_symbol = None
        edge_path = Path(engine_store) if engine_store is not None else resolve_edges.default_edge_store(store.path)
        gaps: list[str] = []
        engine_edges: list[dict] = []
        holes: dict[str, str] = {}
        binding: dict | None = None

        engine_pass = None
        languages_covered: dict[str, dict] = {}
        missing: set[str] = set()
        types_added: dict[str, list] = {}  # the type packages a language's indexer installed (`name@version`)
        environments = {}
        if not edge_path.is_file():
            coverage_status = "missing_store"
            engine_pass = resolve_edges.pass_state(store.path)
            if engine_pass is not None and engine_pass["state"] != "finished":
                gaps.append(f"engine pass {engine_pass['state']}: "
                            + (engine_pass.get("reason") or f"started {engine_pass.get('started_at')}"))
        else:
            loaded_edges, binding, reason = resolve_edges.read_edge_store(edge_path, store)
            if reason is not None or loaded_edges is None:
                coverage_status = "rejected_store"
                gaps.append(reason or "engine edge store rejected")
            else:
                from daodan.core import engine_pass as stages
                entries = binding.get("languages") or {}
                obsolete = stages.superseded_languages(entries, manifest=store.path) if engine_store is None else set()
                if obsolete:
                    gaps.append("the native index or its model options changed for " + ", ".join(sorted(obsolete))
                                + "; run analysis again")
                    entries = {language: entry for language, entry in entries.items() if language not in obsolete}
                    binding = {**binding, "engine": " + ".join(sorted({entry["engine"] for entry in entries.values()})) or None}
                engine_edges = [edge for edge in loaded_edges if edge["language"] not in obsolete] if obsolete else loaded_edges
                holes = {hole["reference_id"]: hole["class"] for hole in resolve_edges.read_edge_holes(edge_path)
                         if hole["reference_id"] is not None and hole["language"] not in obsolete}
                for language, entry in sorted(entries.items()):
                    installed = (entry.get("indexer") or {}).get("installed_packages")
                    if installed:
                        environments[language] = {"source": entry["engine"], "packages": installed}
                    if (entry.get("indexer") or {}).get("types"):
                        types_added[language] = entry["indexer"]["types"]
                    coverage = entry.get("coverage")
                    if coverage:
                        # Stores from before unread intervals lowered the coverage remain readable.
                        if (coverage.get("files") or {}).get("unread"):
                            coverage = {**coverage, "state": "lower-bound"}
                        languages_covered[language] = coverage
                expected = (set(stages.pass_languages(sem_db)) & stages.ENGINE_LANGUAGES.keys()) | set(stages.no_analyzer(sem_db))
                missing = expected - languages_covered.keys()
                gaps.extend(f"no engine coverage for {language}" for language in sorted(missing))
                coverage_status = "complete" if languages_covered and not missing and all(
                    entry["state"] == "complete" for entry in languages_covered.values()) else "lower-bound"
                if obsolete and not entries:
                    coverage_status = "rejected_store"

        rows_by_ref: dict[str, list[dict]] = {}
        for edge in engine_edges:
            if edge.get("reference_id") is not None:
                rows_by_ref.setdefault(edge["reference_id"], []).append(edge)
        overrides = dict(lexical_overrides or {})
        references: list[dict] = []
        reads: list[dict] = []
        candidates: list[dict] = []
        conflicts: list[dict] = []
        disagreements = 0

        def _language_complete(language: str) -> bool:
            if languages_covered.get(language, {}).get("state") != "complete":
                return False
            for sibling in _SIBLING_LANGUAGES.get(language, (language,)):
                if sibling in missing:
                    return False
                if sibling in languages_covered and languages_covered[sibling].get("state") != "complete":
                    return False
            return True

        rows = sem_db.execute(
            "SELECT id, kind, file, caller, target_id, resolution, payload FROM sem_references "
            "WHERE kind IN ('call','read') ORDER BY file, l0, c0, id"
        ).fetchall()

        for ref_id, kind, file_rel, caller, target_id, res_state, blob in rows:
            payload = _unpack(blob)
            if ref_id in overrides:
                target_id = overrides[ref_id]
                res_state = "resolved" if target_id else "unresolved"
                payload = {**payload, "target_id": target_id, "resolution": res_state}
            # Older structural snapshots accepted a method with the same name on any Rust receiver.
            if ("tauri_command" in payload and payload.get("tauri_registration_version") != 2
                    and target_id and target_id.partition("::")[0].endswith(".rs")):
                target_id, res_state = None, "unresolved"
                payload = {**payload, "reason": "refresh the snapshot to verify the Tauri builder registration"}
            lex_resolver = payload.get("resolver") or resolution.LEXICAL_RESOLVER

            record = {
                **payload,
                "id": ref_id,
                "file": file_rel,
                "caller": caller,
                "target_id": target_id,
                "resolution": res_state,
                "resolver": lex_resolver,
                "confidence": "confirmed" if res_state == "resolved" else None,
                "provenance": [lex_resolver] if res_state == "resolved" else [],
                "lexical_resolution": res_state,
                "lexical_target_id": target_id,
                "lexical_reason": payload.get("reason"),
                "target_kind": target_kinds.get(target_id) if target_id else None,
            }

            found_rows = rows_by_ref.get(ref_id, ())
            if any((row.get("payload") or {}).get("conflict") for row in found_rows):
                # The recorder compares both ends. An observed external end may
                # have no project declaration in the list of observations below.
                record["conflict"] = True
            if kind == "call":
                ends = {}
                for row in found_rows:
                    if row["confidence"] == OBSERVED and row["verdict"] == "project-callable" and row.get("target_id") in target_kinds:
                        end = {key: row[key] for key in ("target_id", "confidence", "resolver")}
                        if (row.get("payload") or {}).get("conflict"):
                            end["conflict"] = True
                        ends[(row["target_id"], row["confidence"], row["resolver"])] = end
                if ends:
                    record["observations"] = [ends[key] for key in sorted(ends)]
            static = [row for row in found_rows if row["confidence"] != OBSERVED]
            complete = all(_language_complete(row["language"]) for row in static)
            answer = _store_answer(static, target_kinds, complete=complete)
            if answer is None:
                # No proven answer from the store: the lexical one stands, and a hole says why the store has
                # none; where the lexical resolver has none either, an end seen in a run answers.
                if ref_id in holes:
                    record["hole"] = holes[ref_id]
                if res_state != "resolved":
                    observed = _store_answer([row for row in found_rows if row["confidence"] == OBSERVED], target_kinds)
                    if observed is not None and "candidate" not in observed:
                        answer = observed
            if answer is not None:
                found, row = answer["target"], answer["row"]
                eng_resolver = row.get("resolver")
                eng_reason = (row.get("payload") or {}).get("reason")
                if found is not None and res_state == "resolved" and found == target_id:
                    if eng_resolver not in record["provenance"]:
                        record["provenance"].append(eng_resolver)
                elif ref_id in overrides and res_state == "resolved":
                    # A lexical target the caller overrides stays; a different store target is a conflict.
                    if found is not None:
                        record["conflict"] = True
                        conflicts.append({
                            "reference_id": ref_id,
                            "file": file_rel,
                            "caller": caller,
                            "span": payload.get("span"),
                            "lexical_target_id": target_id,
                            "lexical_resolver": lex_resolver,
                            "engine_target_id": found,
                            "engine_resolver": eng_resolver,
                            "reason": "divergent-lexical-and-engine-targets",
                        })
                elif found is not None:
                    disagreements += res_state == "resolved"
                    record.update(
                        target_id=found,
                        resolution="resolved",
                        resolver=eng_resolver,
                        confidence=row["confidence"] if row["confidence"] == OBSERVED else "confirmed",
                        provenance=[eng_resolver],
                        reason=eng_reason or f"engine-{row.get('verdict')}",
                        target_kind=target_kinds.get(found, "concrete"),
                    )
                elif "candidate" in answer:
                    candidate_entry = {
                        "reference_id": ref_id,
                        "file": file_rel,
                        "caller": caller,
                        "span": payload.get("span"),
                        "verdict": answer["candidate"],
                        "resolver": eng_resolver,
                        "target_id": None if "target_ids" in answer else row.get("target_id"),
                        **({"target_ids": answer["target_ids"]} if "target_ids" in answer else {}),
                    }
                    record["engine_candidate"] = candidate_entry
                    candidates.append(candidate_entry)
                    if res_state == "resolved":
                        # The store wins and names no single target.
                        record.update(target_id=None, resolution="unresolved", resolver=eng_resolver,
                                      confidence=None, provenance=[], target_kind=None,
                                      reason=eng_reason or answer["candidate"])
                else:
                    obs_conf = OBSERVED if row.get("confidence") == OBSERVED else None
                    record.update(target_id=None, resolution="unresolved", resolver=eng_resolver,
                                  confidence=obs_conf, provenance=[eng_resolver] if obs_conf else [],
                                  target_kind=None, reason=answer["reason"])
                    if answer.get("binding_id"):
                        record["binding_id"] = answer["binding_id"]
                    value_id = answer.get("value_id")
                    if kind == "read" and not value_id and not answer.get("binding_id") and answer.get("value_symbol"):
                        if resolve_value_symbol is None:
                            resolve_value_symbol = _value_symbol_lookup(sem_db)
                        value_id = resolve_value_symbol(answer["value_symbol"], answer.get("detail", ""), file_rel)
                    if kind == "read" and value_id and value_id != answer.get("binding_id"):
                        record["value_id"] = value_id
                    if answer.get("external"):
                        record["external"] = answer["external"]
                    if answer.get("external_symbols"):
                        record["external_symbols"] = answer["external_symbols"]
                    if kind == "read" and "detail" in answer:
                        record["detail"] = answer["detail"]

                if record["target_id"] == found:  # the store's answer stands, a target or none
                    record.update(answer.get("dispatch", {}))
            if kind == "read":
                reads.append(record)
                continue
            references.append(record)

        return {
            "schema": EDGE_VIEW_SCHEMA,
            "version": EDGE_VIEW_VERSION,
            **({"environments": environments} if environments else {}),
            "manifest_digest": logical_digest(store),
            "parser_fingerprint": store.metadata.get("parser_fingerprint"),
            "resolver_version": semantic_store.RESOLVER_VERSION,
            "profile": {
                "lexical_resolver": resolution.LEXICAL_RESOLVER,
                "engine": binding.get("engine") if binding else None,
                "engine_available": coverage_status in {"complete", "lower-bound"},
                "engine_store": edge_path.as_posix() if edge_path.is_file() else None,
                "engine_reports": binding.get("engine_reports", {}) if binding else {},
                **({"types_added": types_added} if types_added else {}),  # only when an indexer added some
            },
            "coverage": {
                "status": coverage_status,
                "languages": languages_covered,
                "lexical_disagreements": disagreements,
                "engine_pass": engine_pass,
            },
            "references": references,
            "reads": reads,
            "occurrences": [edge for edge in engine_edges if edge.get("reference_id") is None],
            "candidates": candidates,
            "conflicts": conflicts,
            "gaps": gaps,
        }
