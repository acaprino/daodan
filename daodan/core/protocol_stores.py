"""Deterministic standard-protocol boundaries: HTML5 forms, W3C Web Storage, RFC 6265 cookies, and ANSI SQL.

All external symbol bindings live in `daodan/data/protocol-stores.json`, keyed by SCIP `(manager, package, descriptors)`.
No framework, third-party library or regular expression appears in this module (`test_codebase_map_link_types.py`,
`test_codebase_map_patterns.py`).
"""
from __future__ import annotations

from collections import defaultdict
import json
from pathlib import Path

from daodan.core import code_graph, edge_view, entries, flows, semantic_store
from daodan.core.languages import markup, sql
from daodan.core.link_types import REST

_DATA_PATH = Path(__file__).resolve().parent.parent / "data" / "protocol-stores.json"
_CATALOG = json.loads(_DATA_PATH.read_text(encoding="utf-8"))


def _descriptor_key(manager: str, package: str, desc_text: str) -> tuple[str, str, tuple[tuple[str, str], ...]]:
    return manager, package, tuple(code_graph.descriptors(desc_text))


def _symbol_key(symbol: str) -> tuple[str, str, tuple[tuple[str, str], ...]] | None:
    parts = code_graph.split_symbol(code_graph._global(symbol))
    if not parts:
        return None
    return parts[1], parts[2], tuple(code_graph.descriptors(parts[4]))


OPERATIONS = {
    _descriptor_key(item["manager"], item["package"], item["descriptors"]): item
    for item in _CATALOG["operations"]
}
STORAGE_RECEIVERS = {
    _descriptor_key(item["manager"], item["package"], item["descriptors"]): item["store"]
    for item in _CATALOG["storage_receivers"]
}
ENV_READERS = {
    _descriptor_key(item["manager"], item["package"], item["descriptors"]): item
    for item in _CATALOG["env_readers"]
}
_MARKUP_KINDS = frozenset(_CATALOG["markup_languages"])
_HTTP_SCHEMES = frozenset({"http", "https"})
_FORM_METHODS = frozenset({"get", "post"})


def operation(ref: dict) -> dict | None:
    """Return the protocol operation row when every sure external end of `ref` agrees on one entry."""
    symbols = ref.get("external_symbols") or ()
    if not symbols:
        return None
    matched = [OPERATIONS.get(key) if (key := _symbol_key(sym)) else None for sym in symbols]
    if not all(matched):
        return None
    first = matched[0]
    same = all(
        (item["protocol"], item.get("link"), item.get("store"), tuple(item["keys"]))
        == (first["protocol"], first.get("link"), first.get("store"), tuple(first["keys"]))
        for item in matched[1:]
    )
    return first if same else None


def env_reader(ref: dict) -> dict | None:
    """Return the standard-library environment reader spec when every sure external end of `ref` matches it."""
    symbols = ref.get("external_symbols") or ()
    if not symbols:
        return None
    matched = [ENV_READERS.get(key) if (key := _symbol_key(sym)) else None for sym in symbols]
    if not all(matched):
        return None
    first = matched[0]
    return first if all(item["key"] == first["key"] for item in matched[1:]) else None


def _scheme_prefix(url: str) -> str | None:
    for idx, ch in enumerate(url):
        if ch in ("/", "?", "#"):
            return None
        if ch == ":":
            head = url[:idx]
            if head and head[0].isalpha() and all(part.isalnum() or part in "+-." for part in head):
                return head.lower()
            return None
    return None


def _normalize_form_url(raw_url: str) -> tuple[str, str]:
    """Normalize an HTML5 `action`/`formaction` attribute into `('skip'|'gap'|'ok', text)` without regexes."""
    url = raw_url.strip()
    if not url or url[0] in ("#", "?"):
        return "skip", ""
    scheme = _scheme_prefix(url)
    if scheme is not None and scheme not in _HTTP_SCHEMES:
        return "skip", ""
    if "{%" in url or "<?" in url:
        return "gap", ""
    out: list[str] = []
    idx = 0
    size = len(url)
    while idx < size:
        if url.startswith("{{", idx):
            close = url.find("}}", idx + 2)
            if close < 0:
                return "gap", ""
            out.append("${}")
            idx = close + 2
            continue
        if url.startswith("<%", idx):
            close = url.find("%>", idx + 2)
            if close < 0:
                return "gap", ""
            tag_head = url[idx + 2:idx + 3]
            if tag_head not in ("=", "-"):
                return "gap", ""
            out.append("${}")
            idx = close + 2
            continue
        if url.startswith("${", idx):
            depth = 0
            end = idx + 1
            while end < size:
                if url[end] == "{":
                    depth += 1
                elif url[end] == "}":
                    depth -= 1
                    if depth == 0:
                        break
                end += 1
            if depth != 0:
                return "gap", ""
            out.append("${}")
            idx = end + 1
            continue
        out.append(url[idx])
        idx += 1
    return "ok", "".join(out)


def _collect_forms(facts, store, asking: str) -> tuple[list[dict], list[dict]]:
    route_calls: list[dict] = []
    gaps: list[dict] = []
    for file, header in store.iter_file_headers_only():
        if semantic_store._is_test_path(file) or (header or {}).get("language") not in _MARKUP_KINDS:
            continue
        lines = facts.source.lines(file)
        if lines is None:
            continue
        content = "\n".join(lines)
        lang = (header or {}).get("language")
        hint = None if lang == "markup" else lang
        for line, raw_action, raw_method in markup.form_submissions(content, language=hint):
            low_method = raw_method.strip().lower()
            if low_method == "dialog":
                continue
            status, norm_url = _normalize_form_url(raw_action)
            if status == "skip":
                continue
            holder = facts.enclosing(file, line)
            owner = (facts.node(holder["id"]) if holder else None) or f"{file}::{flows.MODULE}"
            site = f"{file}:{line}"
            if low_method not in _FORM_METHODS or status != "ok":
                gaps.append({"site": site, "symbol": owner, "reason": "rotta: route not a literal"})
                continue
            key = REST.key(asking, low_method.upper(), norm_url)
            if key is None:
                gaps.append({"site": site, "symbol": owner, "reason": "rotta: route not a literal"})
                continue
            route_calls.append({"symbol": owner, "key": key, "site": site})
    return route_calls, gaps


def _read_protocol_call(facts, ref: dict, spec: dict, parts: list[str]) -> dict | str:
    span = ref.get("span") or [None] * 4
    tree = facts.tree(ref["file"])
    if isinstance(tree, str):
        return "call arguments not readable" + (f": {tree}" if tree else "")
    node = entries._call(tree.root, span) if None not in span else None
    args = flows._positional(node, tree) if node is not None else None
    if args is None:
        return "call arguments not readable"
    return {
        "file": ref["file"],
        "line": span[0],
        "parts": parts,
        "tree": tree,
        "node": node,
        "args": args,
        "scope": ref.get("scope"),
        "callees": ref.get("external_symbols") or [],
        "parameters": spec.get("parameters"),
    }


def _first_value(specs: list[str], call: dict, facts, *, template: bool = False) -> str | None:
    for item in specs:
        found = flows._value(item, call, facts, template=template)
        if isinstance(found, str) and found:
            return found
    return None


def _storage_store_name(facts, ref: dict, call: dict) -> str | None:
    callee = call["node"].child_by_field_name("function")
    receiver = flows._unwrapped(callee.child_by_field_name("object")) if callee is not None else None
    if receiver is not None:
        target = receiver.child_by_field_name("property") or receiver
        at = (ref["file"], *entries._at(target))
        for sym in facts.occurrences.get(at, ()):
            skey = _symbol_key(sym)
            if skey in STORAGE_RECEIVERS:
                return STORAGE_RECEIVERS[skey]
        for read in facts.reads.get(at, ()):
            for sym in read.get("external_symbols") or ():
                skey = _symbol_key(sym)
                if skey in STORAGE_RECEIVERS:
                    return STORAGE_RECEIVERS[skey]
    prefix = [str(part) for part in (ref.get("parts") or ())[:-1]]
    if prefix and prefix[-1] in ("localStorage", "sessionStorage"):
        return prefix[-1]
    return None


def _enclosing_sql_owner(facts, file: str, line: int) -> str:
    holder = facts.enclosing(file, line)
    return (facts.node(holder["id"]) if holder else None) or f"{file}::{flows.MODULE}"


def _resolve_sql_records(
    pending: list[dict], modules_of: dict[str, str],
) -> tuple[list[dict], dict[str, list[str]], list[dict]]:
    schemas_by_table: dict[str, set[str]] = defaultdict(set)
    for row in pending:
        if row["schema"]:
            schemas_by_table[row["table"]].add(row["schema"])

    ddl_modules: dict[str, set[str]] = defaultdict(set)
    for row in pending:
        if row["ddl"]:
            tkey = f"{row['schema']}.{row['table']}" if len(schemas_by_table.get(row["table"], ())) > 1 and row["schema"] else row["table"]
            mod = modules_of.get(row["file"])
            if mod:
                ddl_modules[tkey].add(mod)

    accesses: list[dict] = []
    declarations: dict[str, set[str]] = defaultdict(set)
    gaps: list[dict] = []
    for row in pending:
        multi_schema = len(schemas_by_table.get(row["table"], ())) > 1
        tkey = f"{row['schema']}.{row['table']}" if multi_schema and row["schema"] else row["table"]
        decl_mods = ddl_modules.get(tkey) or set()
        if len(decl_mods) > 1:
            caller_mod = modules_of.get(row["file"])
            if caller_mod not in decl_mods:
                gaps.append({
                    "site": row["site"],
                    "symbol": row["symbol"],
                    "reason": f"sql: table {tkey} is declared in several modules ({', '.join(sorted(decl_mods))})",
                })
                continue
            final_key = f"{caller_mod}/{tkey}"
        else:
            final_key = tkey
        access = {
            "symbol": row["symbol"],
            "link": row["link"],
            "store": "sql",
            "key": final_key,
            "site": row["site"],
            **({"resolver": row["resolver"]} if row.get("resolver") else {}),
        }
        accesses.append(access)
        if row["ddl"]:
            declarations[f"sql/{final_key}"].add(f"{row['file']}::{row['raw']}")

    sorted_decls = {store_key: sorted(owners) for store_key, owners in sorted(declarations.items())}
    return accesses, sorted_decls, gaps


def collect(
    facts, store, view: dict, asking: str, ruled_callees: set[str], modules_of: dict[str, str],
) -> tuple[list[dict], list[dict], dict[str, list[str]], list[dict]]:
    """Collect HTML5 form routes, W3C Web Storage / RFC 6265 cookie accesses, and ANSI SQL table links."""
    form_routes, gaps = _collect_forms(facts, store, asking)
    accesses: list[dict] = []
    sql_pending: list[dict] = []

    for file, header in store.iter_file_headers_only():
        if semantic_store._is_test_path(file) or (header or {}).get("language") != "sql":
            continue
        lines = facts.source.lines(file)
        if lines is None:
            continue
        rows, dynamic_tbl, _failed = sql.statement_tables("\n".join(lines))
        for item in rows:
            line = int(item["line"])
            sql_pending.append({
                "file": file,
                "symbol": _enclosing_sql_owner(facts, file, line),
                "site": f"{file}:{line}",
                "link": str(item["link"]),
                "schema": str(item["schema"]),
                "table": str(item["table"]),
                "raw": str(item["raw"]),
                "ddl": bool(item["ddl"]),
                "resolver": None,
            })
        if dynamic_tbl:
            gaps.append({"site": f"{file}:1", "symbol": f"{file}::{flows.MODULE}", "reason": "sql: table name is not a literal"})

    for ref in view.get("references") or ():
        if semantic_store._is_test_path(ref["file"]) or edge_view.uncertainty(ref):
            continue
        spec = operation(ref)
        if spec is None:
            continue
        caller = facts.node(ref.get("caller")) or f"{ref['file']}::{flows.MODULE}"
        if caller in ruled_callees:
            continue
        span = ref.get("span") or [None, None, None, None]
        site = f"{ref['file']}:{span[0]}"
        parts = [str(part) for part in ref.get("parts") or ()]
        call = _read_protocol_call(facts, ref, spec, parts)
        if isinstance(call, str):
            gaps.append({"site": site, "symbol": caller, "reason": call})
            continue
        proto = spec["protocol"]
        resolver = ref.get("resolver")
        if proto == "web_storage":
            store_name = _storage_store_name(facts, ref, call)
            if store_name is None:
                gaps.append({
                    "site": site,
                    "symbol": caller,
                    "reason": f"{spec['link']} Storage: receiver is neither localStorage nor sessionStorage",
                })
                continue
            key_val = _first_value(spec["keys"], call, facts)
            if key_val is None:
                gaps.append({"site": site, "symbol": caller, "reason": f"{spec['link']} {store_name}: key {flows._not_literal(call)}"})
                continue
            accesses.append({
                "symbol": caller, "link": spec["link"], "store": store_name, "key": key_val, "site": site,
                **({"resolver": resolver} if resolver else {}),
            })
        elif proto == "cookie":
            store_name = spec["store"]
            key_val = _first_value(spec["keys"], call, facts)
            if key_val is None:
                gaps.append({"site": site, "symbol": caller, "reason": f"{spec['link']} {store_name}: key {flows._not_literal(call)}"})
                continue
            accesses.append({
                "symbol": caller, "link": spec["link"], "store": store_name, "key": key_val, "site": site,
                **({"resolver": resolver} if resolver else {}),
            })
        elif proto == "sql":
            query_text = _first_value(spec["keys"], call, facts, template=True)
            if query_text is None:
                gaps.append({"site": site, "symbol": caller, "reason": f"sql: query {flows._not_literal(call)}"})
                continue
            rows, dynamic_tbl, failed = sql.statement_tables(query_text)
            if dynamic_tbl:
                gaps.append({"site": site, "symbol": caller, "reason": "sql: table name is not a literal"})
            elif failed and not rows:
                gaps.append({"site": site, "symbol": caller, "reason": "sql: query could not be parsed"})
            for item in rows:
                sql_pending.append({
                    "file": ref["file"],
                    "symbol": caller,
                    "site": site,
                    "link": str(item["link"]),
                    "schema": str(item["schema"]),
                    "table": str(item["table"]),
                    "raw": str(item["raw"]),
                    "ddl": bool(item["ddl"]),
                    "resolver": resolver,
                })

    sql_accesses, store_declarations, sql_gaps = _resolve_sql_records(sql_pending, modules_of)
    accesses.extend(sql_accesses)
    gaps.extend(sql_gaps)
    return form_routes, accesses, store_declarations, gaps
