"""Shared in-memory container state deduced from SCIP `project-value` symbols.

A module/package variable or a type's field/property (`code_graph.non_local_value_symbol`)
whose entries are both mutated (`scrive`) and read (`legge`) by product callables across
container indexing (`V[k] = v`, `del V[k]`, `V[k]`) or external container method chains
(`V.m1(...).m2(...)`, discarded return value vs consumed return value) becomes a
deterministic `store:memory/<file>/<qualified_name>` store with no library-specific rules.
"""
from __future__ import annotations

from collections import defaultdict
from pathlib import PurePosixPath

from daodan.core import code_graph, edge_view, entries, http_wrappers, semantic_store, service_registry

_WRAPPERS = frozenset({
    "parenthesized_expression", "as_expression", "satisfies_expression",
    "non_null_expression", "type_assertion", "await_expression", "await", "try_expression",
})
_MEMBER_NODES = frozenset({
    "member_expression", "attribute", "field_access", "field_expression",
    "selector_expression", "navigation_expression", "member_access_expression",
})
_SUBSCRIPT_NODES = frozenset({
    "subscript", "subscript_expression", "index_expression",
    "array_access", "element_access_expression", "indexing_expression",
})
_CALL_NODES = frozenset({"call", "call_expression", "method_invocation", "invocation_expression"})
_ASSIGN_NODES = frozenset({
    "assignment", "augmented_assignment", "assignment_expression",
    "augmented_assignment_expression", "assignment_statement", "compound_assignment_expression",
})
_UPDATE_NODES = frozenset({"update_expression", "inc_statement", "dec_statement"})
_LHS_GROUPS = frozenset({"pattern_list", "tuple_pattern", "expression_list", "parenthesized_expression"})
_DECL_HOLDERS = frozenset({
    "field_declaration", "property_declaration", "lexical_declaration", "variable_declaration",
    "variable_declarator", "var_spec", "const_spec", "static_item", "const_item", "assignment",
})
_GENERIC_TYPES = frozenset({
    "type_annotation", "generic_type", "generic_name", "subscript",
    "nullable_type", "pointer_type", "reference_type",
})
_TYPE_NAMES = frozenset({"type_identifier", "identifier", "simple_identifier"})
_FOR_CONTAINERS = frozenset({
    "for_in_statement", "for_statement", "enhanced_for_statement",
    "foreach_statement", "for_expression", "range_clause",
})


def _is_non_local(facts, decl: dict) -> bool:
    scope_id = decl.get("scope")
    while scope_id:
        record = facts.resolver.scope_record(decl["file"], scope_id)
        if record is None or record.get("kind") in ("function", "parameters"):
            return False
        scope_id = record.get("parent")
    return True


def _first_named(node, *, node_type: str | None = None):
    for child in node.named_children:
        if not child.is_extra and (node_type is None or child.type == node_type):
            return child
    return None


def _outer_type_name(node, source: bytes) -> str | None:
    cur = node
    while cur is not None and cur.type in _GENERIC_TYPES:
        cur = _first_named(cur)
    return entries._text(source, cur) if cur is not None and cur.type in _TYPE_NAMES else None


def _has_project_type(facts, decl: dict) -> bool:
    """Whether `decl`'s outer type annotation names a project class or interface."""
    tree = facts.tree(decl["file"])
    if isinstance(tree, str):
        return False
    pt = (decl["line"] - 1, decl["column"])
    cur = tree.root.named_descendant_for_point_range(pt, pt)
    while cur is not None and cur.type not in _DECL_HOLDERS:
        cur = cur.parent
    if cur is None:
        return False
    type_node = cur.child_by_field_name("type") or _first_named(cur, node_type="type_annotation")
    type_name = _outer_type_name(type_node, tree.source)
    if not type_name:
        return False
    folder = PurePosixPath(decl["file"]).parent
    imported = facts.imports.get(decl["file"], ())
    return any(
        item["kind"] == "class" and (
            item["file"] == decl["file"] or item["file"] in imported
            or PurePosixPath(item["file"]).parent == folder
        )
        for item in facts.by_name.get(type_name, ())
    )


def _non_local_index(facts) -> tuple[dict[tuple[str, str], list[dict]], dict[str, list[dict]]]:
    by_file_qname: dict[tuple[str, str], list[dict]] = defaultdict(list)
    by_qname: dict[str, list[dict]] = defaultdict(list)
    for decl in facts.declarations.values():
        if decl["kind"] in ("binding", "property") and not semantic_store._is_test_path(decl["file"]) and _is_non_local(facts, decl):
            qname = str(decl.get("qualified_name") or decl["name"])
            by_file_qname[(decl["file"], qname)].append(decl)
            by_qname[qname].append(decl)
    return by_file_qname, by_qname


def _resolve_symbol_fallback(symbol: str, detail: str, file: str, by_file_qname: dict, by_qname: dict) -> dict | None:
    if not symbol or not code_graph.non_local_value_symbol(symbol, detail):
        return None
    parts = code_graph.split_symbol(code_graph._global(symbol))
    chain = code_graph.descriptors(parts[4]) if parts else []
    qname = ".".join(name for name, suffix in chain if suffix in ("type", "term"))
    if not qname:
        return None
    if local := by_file_qname.get((file, qname)):
        return local[0]
    candidates = by_qname.get(qname) or ()
    if len(candidates) == 1:
        return candidates[0]
    ns = "/".join(name.replace(".", "/") for name, suffix in chain if suffix == "namespace")
    if ns:
        matched = [decl for decl in candidates if PurePosixPath(decl["file"]).with_suffix("").as_posix().endswith(ns)]
        if len(matched) == 1:
            return matched[0]
    return None


def _store_identity(
    facts, vid: str | None, symbol: str, detail: str, file: str,
    by_file_qname: dict, by_qname: dict, type_cache: dict[str, bool],
) -> str | None:
    decl = facts.declarations.get(vid) if vid else None
    if decl is None and vid and "::" in vid:
        decl_file, _, qname = vid.partition("::")
        if decl_file and qname and not semantic_store._is_test_path(decl_file):
            same = by_file_qname.get((decl_file, qname))
            if not same:
                return f"{decl_file}/{qname}"
            decl = same[0]
    if decl is None:
        decl = _resolve_symbol_fallback(symbol, detail, file, by_file_qname, by_qname)
    if decl is None or decl["kind"] not in ("binding", "property") or semantic_store._is_test_path(decl["file"]):
        return None
    if not _is_non_local(facts, decl):
        return None
    if decl["id"] not in type_cache:
        type_cache[decl["id"]] = _has_project_type(facts, decl)
    if type_cache[decl["id"]]:
        return None
    qname = decl.get("qualified_name") or decl["name"]
    return f"{decl['file']}/{qname}"


def _enclosing_owner(facts, file: str, line: int, column: int) -> str | None:
    inside = [
        decl for decl in facts.functions.get(file, ())
        if (span := decl.get("span")) and len(span) >= 4
        and (span[0], span[1]) <= (line, column) <= (span[2], span[3])
    ]
    if not inside:
        return None
    innermost = max(inside, key=lambda decl: (decl["span"][0], decl["span"][1], -decl["span"][2], -decl["span"][3]))
    return facts.node(innermost["id"])


def _call_index(view: dict) -> tuple[dict[tuple, list[dict]], dict[tuple, list[dict]]]:
    by_span: dict[tuple, list[dict]] = defaultdict(list)
    by_head: dict[tuple, list[dict]] = defaultdict(list)
    for ref in view["references"]:
        span = ref.get("span")
        if span and len(span) == 4 and None not in span:
            by_span[(ref["file"], span[0], span[1], span[2], span[3])].append(ref)
            parts = ref.get("parts") or ()
            if parts:
                by_head[(ref["file"], span[0], span[1], str(parts[-1]))].append(ref)
    return by_span, by_head


def _lookup_call_refs(file: str, call_node, source: bytes, by_span: dict, by_head: dict) -> list[dict]:
    if call_node.type == "method_invocation":
        obj = call_node.child_by_field_name("object")
        name_node = call_node.child_by_field_name("name")
        if obj is None or name_node is None:
            return []
        key = (file, obj.start_point[0] + 1, obj.start_point[1], name_node.end_point[0] + 1, name_node.end_point[1])
        return by_span.get(key) or by_head.get(
            (file, obj.start_point[0] + 1, obj.start_point[1], entries._text(source, name_node)), []
        )
    callee = call_node.child_by_field_name("function") or (
        call_node.named_children[0] if call_node.named_children else None
    )
    if callee is None:
        return []
    key = (file, callee.start_point[0] + 1, callee.start_point[1], callee.end_point[0] + 1, callee.end_point[1])
    if found := by_span.get(key):
        return found
    tail = (
        callee.child_by_field_name("property") or callee.child_by_field_name("attribute")
        or callee.child_by_field_name("field") or callee.child_by_field_name("name")
    )
    if tail is None and callee.named_children:
        tail = callee.named_children[-1]
    if tail is None:
        return []
    return by_head.get((file, callee.start_point[0] + 1, callee.start_point[1], entries._text(source, tail)), [])


def _external_container_call(
    refs: list[dict], ties: dict[tuple[str, str], str], ecosystems: dict[str, str],
) -> str | None:
    """`'container'` for a verified external container call, `'project'` for a project callable/contract, else None."""
    if not refs:
        return None
    for ref in refs:
        if ref["resolution"] == "resolved" or edge_view.undecided(ref) or ref.get("dispatch"):
            return "project"
        if edge_view.uncertainty(ref) or not ref.get("external_symbols") or http_wrappers.asked(ref) is not None:
            return None
        pkg = ref.get("external") or {}
        eco = ecosystems.get(str(pkg.get("manager") or ""))
        if eco and (eco, service_registry.package_key(eco, str(pkg.get("package") or ""))) in ties:
            return None
    return "container"


def _is_lhs_target(node) -> bool:
    cur = node
    while cur.parent is not None and cur.parent.type in _LHS_GROUPS:
        cur = cur.parent
    parent = cur.parent
    if parent is None:
        return False
    if parent.type in _ASSIGN_NODES:
        left = parent.child_by_field_name("left")
        return cur == left if left is not None else (bool(parent.named_children) and cur == parent.named_children[0])
    if parent.type in _UPDATE_NODES or parent.type == "delete_statement":
        return True
    return parent.type == "unary_expression" and any(child.type == "delete" for child in parent.children)


def _is_discarded_call(node) -> bool:
    parent = node.parent
    if parent is None:
        return False
    if parent.type in ("expression_statement", "semicolon_statement"):
        return True
    if parent.type == "unary_expression" and any(child.type == "void" for child in parent.children):
        return True
    return (
        parent.type == "statements"
        and bool(parent.named_children)
        and (node != parent.named_children[-1] or (parent.parent is not None and parent.parent.type == "function_body"))
    )


def _is_membership_or_iter(node) -> bool:
    parent = node.parent
    if parent is None:
        return False
    if parent.type == "comparison_operator" and parent.named_children and node == parent.named_children[-1]:
        return any(child.type in ("in", "not in", "not_in") for child in parent.children)
    if parent.type == "binary_expression" and node == parent.child_by_field_name("right"):
        return any(child.type == "in" for child in parent.children)
    if parent.type in _FOR_CONTAINERS:
        right = parent.child_by_field_name("right") or parent.child_by_field_name("value")
        return node == right
    return False


def _classify_expr(
    file: str, expr, source: bytes, by_span: dict, by_head: dict,
    ties: dict[tuple[str, str], str], ecosystems: dict[str, str],
) -> str | None:
    """`'scrive'`, `'legge'`, `'project'` (disqualifies the value as a project dependency), or None."""
    if _is_lhs_target(expr):
        return None
    cur = expr
    saw_subscript = False
    saw_call = False
    while cur.parent is not None:
        parent = cur.parent
        if parent.type in _WRAPPERS:
            cur = parent
            continue
        if parent.type in _SUBSCRIPT_NODES and parent.named_children and cur == parent.named_children[0]:
            cur = parent
            saw_subscript = True
            continue
        if parent.type in _MEMBER_NODES and parent.named_children and cur == parent.named_children[0]:
            cur = parent
            continue
        if parent.type in _CALL_NODES:
            is_receiver = (
                cur == parent.child_by_field_name("object")
                if parent.type == "method_invocation"
                else cur == (parent.child_by_field_name("function") or (parent.named_children[0] if parent.named_children else None))
            )
            if is_receiver:
                refs = _lookup_call_refs(file, parent, source, by_span, by_head)
                verdict = _external_container_call(refs, ties, ecosystems)
                if verdict != "container":
                    return verdict
                saw_call = True
                cur = parent
                continue
        break
    if saw_call:
        return "scrive" if _is_discarded_call(cur) else "legge"
    if saw_subscript:
        return "scrive" if _is_lhs_target(cur) else "legge"
    return "legge" if _is_membership_or_iter(cur) else None


def _expr_at(tree, span: list[int] | None, line: int | None, column: int | None):
    if span and len(span) == 4 and None not in span:
        node = tree.root.named_descendant_for_point_range((span[0] - 1, span[1]), (span[2] - 1, span[3]))
    elif line is not None and column is not None:
        node = tree.root.named_descendant_for_point_range((line - 1, column), (line - 1, column))
        if node is None or node.start_point != (line - 1, column):
            return None
    else:
        return None
    while node is not None and node.parent is not None and (node.parent.start_byte, node.parent.end_byte) == (node.start_byte, node.end_byte):
        node = node.parent
    if (node is not None and node.parent is not None and node.parent.type in _MEMBER_NODES
            and node.parent.named_children and node != node.parent.named_children[0]):
        node = node.parent
    return node


def _gather_sites(facts, view: dict) -> list[tuple]:
    sites: list[tuple] = []
    for read in view["reads"]:
        if read.get("reason") == "project-value" and not edge_view.uncertainty(read):
            span = read.get("span")
            sites.append((
                read["file"], facts.node(read.get("caller")), span[0] if span else None,
                span[1] if span else None, span, read.get("value_id") or read.get("binding_id"),
                "", str(read.get("detail") or ""), read.get("resolver"),
            ))
    for occ in view.get("occurrences") or ():
        if occ.get("verdict") == "project-value" and occ.get("confidence") != "uncertain" and occ.get("c0") is not None:
            payload = occ.get("payload") or {}
            sites.append((
                occ["file"], None, occ.get("l0"), occ.get("c0"), None,
                payload.get("value_id") or payload.get("binding_id"), str(occ.get("symbol") or ""),
                str(payload.get("detail") or ""), occ.get("resolver"),
            ))
    return sites


def collect(
    facts, view: dict, ruled_callees: set[str],
    ties: dict[tuple[str, str], str], ecosystems: dict[str, str],
) -> list[dict]:
    """Deterministic `scrive` / `legge` accesses on shared `store:memory/<file>/<qualified_name>` containers."""
    if not view.get("profile", {}).get("engine_available"):
        return []
    by_file_qname, by_qname = _non_local_index(facts)
    by_span, by_head = _call_index(view)
    type_cache: dict[str, bool] = {}
    seen_sites: set[tuple[str, str, int]] = set()
    disqualified: set[str] = set()
    candidates: dict[str, list[dict]] = defaultdict(list)

    for file, owner, line, col, span, vid, symbol, detail, resolver in _gather_sites(facts, view):
        if not line or semantic_store._is_test_path(file):
            continue
        store_key = _store_identity(facts, vid, symbol, detail, file, by_file_qname, by_qname, type_cache)
        if store_key is None or store_key in disqualified:
            continue
        tree = facts.tree(file)
        if isinstance(tree, str):
            continue
        expr = _expr_at(tree, span, line, col)
        if expr is None or (file, store_key, expr.start_byte) in seen_sites:
            continue
        seen_sites.add((file, store_key, expr.start_byte))
        holder = owner or _enclosing_owner(facts, file, line, col or 0)
        if holder is None or holder in ruled_callees:
            continue
        verdict = _classify_expr(file, expr, tree.source, by_span, by_head, ties, ecosystems)
        if verdict == "project":
            disqualified.add(store_key)
        elif verdict in ("scrive", "legge"):
            candidates[store_key].append({
                "symbol": holder, "link": verdict, "store": "memory", "key": store_key,
                "site": f"{file}:{line}", **({"resolver": resolver} if resolver else {}),
            })

    out: list[dict] = []
    for store_key in sorted(candidates):
        rows = candidates[store_key]
        links = {row["link"] for row in rows}
        if store_key not in disqualified and "scrive" in links and "legge" in links:
            out.extend(rows)
    return out
