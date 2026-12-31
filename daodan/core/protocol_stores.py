"""Deterministic standard-protocol boundaries: HTML5 forms, W3C Web Storage, RFC 6265 cookies, and ANSI SQL.

All external symbol bindings live in `daodan/data/protocol-stores.json`, keyed by SCIP `(manager, package, descriptors)`.
No framework, third-party library or regular expression appears in this module (`test_codebase_map_link_types.py`,
`test_codebase_map_patterns.py`).
"""
from __future__ import annotations

from collections import defaultdict
import json
from pathlib import Path
import posixpath

from daodan.core import code_graph, edge_view, entries, flows, observed_entries, semantic_store
from daodan.core.languages import markup, sql
from daodan.core.link_types import REST
from daodan.core.snapshot_store import logical_digest
from daodan.formats import register

OBSERVED_STORES_FILE = "observed-stores.json"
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
ENV_MAPPINGS = {
    _descriptor_key(item["manager"], item["package"], item["descriptors"])
    for item in _CATALOG["env_mappings"]
}
ENV_READERS = {
    _descriptor_key(item["manager"], item["package"], item["descriptors"]): item
    for item in _CATALOG["env_readers"]
}
_MARKUP_KINDS = frozenset(_CATALOG["markup_languages"])
PROJECT_FILES = {None: register.sources("sql", *_MARKUP_KINDS)}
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


def env_mapping(symbols) -> bool:
    """Only one unambiguous standard-library mapping can establish a key read."""
    identities = {_symbol_key(symbol) for symbol in symbols}
    return len(identities) == 1 and identities <= ENV_MAPPINGS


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


_WEB_STORAGE_SUFFIXES = (".js", ".mjs", ".cjs", ".jsx", ".ts", ".mts", ".cts", ".tsx", ".vue", ".svelte", ".astro")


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
    if str(ref.get("file") or "").lower().endswith(_WEB_STORAGE_SUFFIXES):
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
            **({"origin": row["origin"]} if row.get("origin") else {}),
            **({"resolver": row["resolver"]} if row.get("resolver") else {}),
        }
        accesses.append(access)
        if row["ddl"]:
            declarations[f"sql/{final_key}"].add(f"{row['file']}::{row['raw']}")

    sorted_decls = {store_key: sorted(owners) for store_key, owners in sorted(declarations.items())}
    return accesses, sorted_decls, gaps


def _safe_rel(value) -> bool:
    if not isinstance(value, str) or not value or value.startswith(("/", "\\")) or "\x00" in value:
        return False
    norm = posixpath.normpath(value.replace("\\", "/"))
    return norm not in (".", "..") and not norm.startswith("../")


def _valid_protocol_event(ev) -> bool:
    if not isinstance(ev, dict) or not _safe_rel(ev.get("file")):
        return False
    line = ev.get("line")
    if type(line) is not int or line < 1:
        return False
    ev_kind = ev.get("kind")
    if ev_kind == "sql":
        query = ev.get("sql")
        return isinstance(query, str) and 1 <= len(query) <= 4096
    if ev_kind == "file":
        return ev.get("link") in ("scrive", "legge") and _safe_rel(ev.get("target"))
    return False


def _read_observed_stores(
    manifest: Path | None, digest: str, source_gaps: list[dict] | None,
) -> list[tuple[str | None, dict]]:
    if manifest is None:
        return []
    path = Path(manifest).with_name(OBSERVED_STORES_FILE)
    if not path.is_file():
        return []
    try:
        raw = json.loads(path.read_text(encoding="utf-8"))
        observers = raw.get("observers") if isinstance(raw, dict) else None
        if not isinstance(observers, dict):
            raise ValueError("missing observers")
    except (OSError, ValueError, TypeError):
        if source_gaps is not None:
            source_gaps.append({
                "kind": "observations_unreadable",
                "source": OBSERVED_STORES_FILE,
                "detail": "Could not validate runtime protocol observations against the snapshot.",
                "remedy": "Repeat dynamic observation in the container.",
            })
        return []
    if raw.get("digest") != digest:
        if source_gaps is not None:
            source_gaps.append({
                "kind": "observations_stale",
                "source": OBSERVED_STORES_FILE,
                "count": len(observers),
                "detail": "Excluded runtime protocol observations from a different snapshot.",
                "remedy": "Repeat dynamic observation on this revision in the container.",
            })
        return []
    if raw.get("exploration_digest"):
        from daodan.core import premap
        expected_exp = observed_entries.exploration_digest(digest, premap.load_record(manifest))
        if raw.get("exploration_digest") != expected_exp:
            if source_gaps is not None:
                source_gaps.append({
                    "kind": "observations_stale",
                    "source": OBSERVED_STORES_FILE,
                    "count": len(observers),
                    "detail": "Excluded runtime protocol observations from a different package graph.",
                    "remedy": "Repeat dynamic observation on this revision in the container.",
                })
            return []
    found: list[tuple[str | None, dict]] = []
    for obs in observers.values():
        if not isinstance(obs, dict):
            continue
        res = obs.get("resolver") if isinstance(obs.get("resolver"), str) else None
        for ev in obs.get("events") or ():
            if _valid_protocol_event(ev):
                found.append((res, ev))
    return found


def _control_source(
    ctrl: dict, facts, snapshot_files: set[str], folder: str, fallbacks: list[tuple[str, str]],
) -> tuple[str | None, str | None]:
    caught = ctrl.get("handler") or {}
    if caught.get("line"):
        place = observed_entries._project(caught.get("source") or caught.get("url"), snapshot_files, folder)
        if place:
            at = {
                "file": place,
                "line": caught["line"],
                "name": caught.get("name"),
                **({"start": caught["start"]} if caught.get("start") else {}),
            }
            fn_decl = flows._handler_at(facts, at)
            if fn_decl is not None:
                anonymous = fn_decl["name"] == "(anonymous)"
                sym = fn_decl["id"] if anonymous else facts.node(fn_decl["id"])
                return sym, f"{place}:{fn_decl['line']}"
    for ran in ctrl.get("calls") or ():
        if ran.get("line"):
            place = observed_entries._project(ran.get("source"), snapshot_files, folder)
            if place:
                holder = facts.enclosing(place, ran["line"])
                sym = (facts.node(holder["id"]) if holder else None) or f"{place}::{flows.MODULE}"
                return sym, f"{place}:{holder['line'] if holder else ran['line']}"
    return fallbacks[0] if fallbacks else (None, None)


def _collect_observed_protocols(
    manifest: Path | None,
    facts,
    store,
    asking: str,
    ruled_callees: set[str],
    apps: list[dict],
    entries_list: list[dict],
    observed_offered: list[dict],
    source_gaps: list[dict] | None,
    sql_pending: list[dict],
) -> list[dict]:
    snapshot_files = set(store.iter_paths())
    runtime_events = _read_observed_stores(manifest, logical_digest(store), source_gaps)
    observed_accesses: list[dict] = []

    screen_entries: list[tuple[bool, tuple, dict]] = []
    for item in entries_list:
        if isinstance(item.get("schema"), str) and item.get("symbol") and item.get("site"):
            skey = REST.key(flows.ANY_SERVICE, "GET", item["schema"])
            if skey:
                screen_entries.append((bool(item.get("page")), skey, item))

    def match_screen(path_text: str) -> dict | None:
        skey = REST.key(asking, "GET", path_text) if path_text else None
        if skey is None:
            return None
        met = [
            ((is_page, grade), item)
            for is_page, target_key, item in screen_entries
            if (grade := REST.meet(skey, target_key)) is not None
        ]
        return max(met, key=lambda pair: pair[0])[1] if met else None

    for app_row in apps or ():
        declared = str(app_row.get("declared_in") or "")
        manifest_file = declared.partition("#")[0]
        folder = posixpath.dirname(manifest_file)
        manifest_fb = (f"{manifest_file}::{flows.MODULE}", manifest_file) if manifest_file in snapshot_files else None
        for screen in app_row.get("pages") or ():
            screen_url = str(screen.get("url") or "")
            screen_path = observed_entries._path(screen_url) if screen_url else ""
            page_entry = match_screen(screen_path)
            fallbacks = [
                pair for pair in (
                    (page_entry["symbol"], page_entry["site"]) if page_entry else None,
                    manifest_fb,
                ) if pair
            ]
            for ctrl in observed_entries._walk(screen.get("controls") or []):
                if ctrl.get("state") != "pressed":
                    continue
                for ev in ctrl.get("server_protocol") or ():
                    if _valid_protocol_event(ev):
                        runtime_events.append(("explore-interval", ev))
                client_items = ctrl.get("client_stores") or ()
                if client_items:
                    src_sym, src_site = _control_source(ctrl, facts, snapshot_files, folder, fallbacks)
                    src_file = src_site.rsplit(":", 1)[0] if src_site else ""
                    if src_sym and src_site and not semantic_store._is_test_path(src_file) and src_sym not in ruled_callees:
                        for cs in client_items:
                            if not isinstance(cs, dict):
                                continue
                            st_name = cs.get("store")
                            lk_name = cs.get("link")
                            ky_val = cs.get("key")
                            if (
                                st_name in ("localStorage", "sessionStorage", "cookies")
                                and lk_name in ("scrive", "legge")
                                and isinstance(ky_val, str)
                                and 1 <= len(ky_val.strip()) <= 128
                            ):
                                observed_accesses.append({
                                    "symbol": src_sym,
                                    "link": lk_name,
                                    "store": st_name,
                                    "key": ky_val.strip(),
                                    "site": src_site,
                                    "origin": "osservato",
                                    "resolver": "explore",
                                })
                if observed_offered:
                    for req in ctrl.get("requests") or ():
                        if not isinstance(req, dict):
                            continue
                        cnames = [
                            nm.strip() for nm in (req.get("cookies_set") or ())
                            if isinstance(nm, str) and 1 <= len(nm.strip()) <= 128 and "=" not in nm
                        ]
                        if not cnames:
                            continue
                        rkey = REST.key(asking, req.get("method"), req.get("path") or req.get("url"))
                        if rkey is None:
                            continue
                        for _call, matched in flows.join(REST, [{"key": rkey}], observed_offered):
                            if len(matched) != 1:
                                continue
                            target = matched[0]
                            tfile = target["site"].rsplit(":", 1)[0]
                            if semantic_store._is_test_path(tfile) or target["symbol"] in ruled_callees:
                                continue
                            for cname in cnames:
                                observed_accesses.append({
                                    "symbol": target["symbol"],
                                    "link": "scrive",
                                    "store": "cookies",
                                    "key": cname,
                                    "site": target["site"],
                                    "origin": "osservato",
                                    "resolver": "explore",
                                })

    if runtime_events:
        written_files = {
            posixpath.normpath(ev["target"].replace("\\", "/"))
            for _res, ev in runtime_events
            if ev.get("kind") == "file" and ev.get("link") == "scrive"
        }
        code_files = {
            decl["file"] for decl in facts.declarations.values()
            if isinstance(decl.get("file"), str)
        }
        for obs_res, ev in runtime_events:
            ev_file = posixpath.normpath(ev["file"].replace("\\", "/"))
            if ev_file not in snapshot_files or semantic_store._is_test_path(ev_file):
                continue
            caller = _enclosing_sql_owner(facts, ev_file, ev["line"])
            if caller in ruled_callees:
                continue
            site = f"{ev_file}:{ev['line']}"
            if ev.get("kind") == "sql":
                rows, _dyn, _failed = sql.statement_tables(ev["sql"])
                for item in rows:
                    sql_pending.append({
                        "file": ev_file,
                        "symbol": caller,
                        "site": site,
                        "link": str(item["link"]),
                        "schema": str(item["schema"]),
                        "table": str(item["table"]),
                        "raw": str(item["raw"]),
                        "ddl": False,
                        "resolver": obs_res,
                        "origin": "osservato",
                    })
            elif ev.get("kind") == "file":
                target_rel = posixpath.normpath(ev["target"].replace("\\", "/"))
                if semantic_store._is_test_path(target_rel):
                    continue
                if ev["link"] == "legge" and target_rel in code_files and target_rel not in written_files:
                    continue
                observed_accesses.append({
                    "symbol": caller,
                    "link": ev["link"],
                    "store": "files",
                    "key": target_rel,
                    "site": site,
                    "origin": "osservato",
                    **({"resolver": obs_res} if obs_res else {}),
                })
    return observed_accesses


def collect(
    facts,
    store,
    view: dict,
    asking: str,
    ruled_callees: set[str],
    modules_of: dict[str, str],
    *,
    manifest: Path | None = None,
    apps: list[dict] = (),
    entries_list: list[dict] = (),
    observed_offered: list[dict] = (),
    source_gaps: list[dict] | None = None,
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

    observed_direct = _collect_observed_protocols(
        manifest, facts, store, asking, ruled_callees, list(apps), list(entries_list),
        list(observed_offered), source_gaps, sql_pending,
    )
    sql_accesses, store_declarations, sql_gaps = _resolve_sql_records(sql_pending, modules_of)
    accesses.extend(sql_accesses)
    accesses.extend(observed_direct)
    gaps.extend(sql_gaps)
    return form_routes, accesses, store_declarations, gaps
