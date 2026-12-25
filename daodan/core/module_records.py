"""Declared and proposed module records: their validation, the proposals ledger
beside the manifest, and the resolution of members and evidence against the
snapshot."""
from __future__ import annotations

import json
import os
import tempfile
from pathlib import Path

from daodan.core.module_inventory import _Inventory, _json, _plain, _posix, slug
from daodan.core.snapshot_store import open_snapshot
from daodan.core.source_files import hash_text

DECLARED_SCHEMA = "daodan/declared-modules/v1"
LEDGER_SCHEMA = "daodan/module-proposals/v1"
LEDGER_FILE = "proposals.json"
DECLARED_FILE = "codebase-modules.json"
MODULE_KINDS = ("component", "feature")
LOCATIONS = ("internal", "external")
MAX_MEMBERS = 500
MAX_MODULES = 500


def validate_module(record: object) -> dict:
    if not isinstance(record, dict):
        raise ValueError("a module must be an object")
    unknown = set(record) - {"name", "kind", "location", "responsibility", "members", "evidence"}
    if unknown:
        raise ValueError("unknown module fields: " + ", ".join(sorted(unknown)))
    name = record.get("name")
    if not isinstance(name, str) or not name.strip() or len(name) > 100:
        raise ValueError("module name must be a short text")
    kind = record.get("kind")
    if kind not in MODULE_KINDS:
        raise ValueError(f"module {name}: kind is required, one of " + ", ".join(MODULE_KINDS))
    location = record.get("location", LOCATIONS[0])
    if location not in LOCATIONS:
        raise ValueError(f"module {name}: location must be one of " + ", ".join(LOCATIONS))
    if kind == "feature" and location == "external":
        raise ValueError(f"module {name}: a feature is a highlight over internal members, it has no external location")
    responsibility = record.get("responsibility", "")
    if not isinstance(responsibility, str) or len(responsibility) > 1000:
        raise ValueError(f"module {name}: responsibility must be text of at most 1000 characters")
    members = record.get("members") or []
    if location == "external":
        if members:
            raise ValueError(f"module {name}: an external module has no members; cite the files that bind to it as evidence")
    elif (not isinstance(members, list) or not members or len(members) > MAX_MEMBERS
            or any(not isinstance(m, str) or not m.strip() or len(m) > 1000 for m in members)):
        raise ValueError(f"module {name}: members must be 1 to {MAX_MEMBERS} entity ids or paths")
    evidence = record.get("evidence", [])
    if not isinstance(evidence, list) or any(not isinstance(e, str) or not e.strip() or len(e) > 1000 for e in evidence):
        raise ValueError(f"module {name}: evidence must be a list of path, path:line or path#heading references")
    return {"name": name.strip(), "kind": kind, "location": location, "responsibility": responsibility.strip(),
            "members": list(dict.fromkeys(m.strip() for m in members)),
            "evidence": list(dict.fromkeys(e.strip() for e in evidence))}


def validate_modules(value: object, *, source: str) -> list[dict]:
    if isinstance(value, dict) and "modules" in value:
        if value.get("schema") not in (None, DECLARED_SCHEMA, LEDGER_SCHEMA):
            raise ValueError(f"{source}: unsupported schema")
        value = value["modules"]
    if not isinstance(value, list) or len(value) > MAX_MODULES:
        raise ValueError(f"{source}: modules must be a list of at most {MAX_MODULES} records")
    records = [validate_module(item) for item in value]
    if len({slug(r["name"]) for r in records}) != len(records):
        raise ValueError(f"{source}: module names must be distinct")
    return records


def ledger_name(manifest: Path) -> Path:
    return Path(manifest).with_name(LEDGER_FILE)


def load_ledger(manifest: Path) -> list[dict]:
    path = ledger_name(manifest)
    _plain(path)
    if not path.exists():
        return []
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as error:
        raise ValueError(f"not a readable proposals ledger: {error}") from error
    if not isinstance(value, dict) or value.get("schema") != LEDGER_SCHEMA:
        raise ValueError("not a proposals ledger of this schema")
    return validate_modules(value, source=LEDGER_FILE)


def write_ledger(manifest: Path, records: list[dict], *, replace: bool = False) -> list[dict]:
    """Record proposals beside the manifest; a same-named proposal replaces the earlier one."""
    manifest = Path(manifest).resolve()
    kept = [] if replace else [r for r in load_ledger(manifest) if slug(r["name"]) not in {slug(x["name"]) for x in records}]
    proposals = sorted([*kept, *records], key=lambda r: slug(r["name"]))
    path = ledger_name(manifest)
    descriptor, name = tempfile.mkstemp(prefix=".proposals-", dir=path.parent)
    with os.fdopen(descriptor, "wb") as stream:
        stream.write(_json({"schema": LEDGER_SCHEMA, "modules": proposals}).encode("utf-8"))
    os.replace(name, path)
    return proposals


def _non_local_scopes(semantic: dict) -> set[str]:
    """Scopes outside any function or parameter list: module, class and namespace scopes."""
    by_id = {s["id"]: s for s in semantic.get("scopes") or () if isinstance(s, dict) and "id" in s}
    kept = set()
    for ident, item in by_id.items():
        cur = item
        while cur is not None and cur.get("kind") not in ("function", "parameters"):
            parent = cur.get("parent")
            cur = by_id.get(parent) if parent is not None else None
        if cur is None:
            kept.add(ident)
    return kept


def _resolve_symbol(inventory: _Inventory, store, path: str, symbol: str) -> tuple[str | None, dict | None, str]:
    """`(canonical_name, spec, reason)` from the file's symbol spans, else its module/class declarations."""
    symbols_map = ((store.get_file(path, semantic=False) or {}).get("symbols") or {})
    if symbol in symbols_map:
        return symbol, symbols_map[symbol], ""
    suffix = "." + symbol
    matches = [name for name in symbols_map if name.endswith(suffix)]
    if len(matches) == 1:
        return matches[0], symbols_map[matches[0]], ""
    if len(matches) > 1:
        return None, None, "symbol is ambiguous in the snapshot of this file"

    semantic = (store.get_file(path, semantic=True) or {}).get("semantic") or {}
    allowed = _non_local_scopes(semantic)
    by_qname: dict[str, list[tuple[int, int]]] = {}
    for decl in semantic.get("declarations") or ():
        span = decl.get("span")
        qname = decl.get("qualified_name")
        if (decl.get("kind") in ("binding", "property") and decl.get("scope") in allowed
                and isinstance(qname, str) and isinstance(span, list) and len(span) >= 3
                and isinstance(span[0], int) and isinstance(span[2], int)):
            by_qname.setdefault(qname, []).append((span[0], span[2]))
    candidates = [symbol] if symbol in by_qname else [name for name in by_qname if name.endswith(suffix)]
    if len(candidates) > 1:
        return None, None, "symbol is ambiguous in the snapshot of this file"
    if len(candidates) == 1:
        canonical = candidates[0]
        lines = inventory.text(path).split("\n")
        total = max(len(lines), 1)
        start = max(1, min(min(s for s, _ in by_qname[canonical]), total))
        end = max(start, min(max(e for _, e in by_qname[canonical]), total))
        return canonical, {"start": start, "end": end, "hash": hash_text("\n".join(lines[start - 1:end]))}, ""
    return None, None, "symbol is not in the snapshot of this file"


def _member(inventory: _Inventory, store, text: str, symbols: bool = True) -> dict:
    """One member as the snapshot knows it: a symbol, a file, a directory, or unresolved with the reason. Without
    `symbols` a symbol is checked on the inventory only: its file is there, the symbol itself is `pending`."""
    if "::" in text:
        path, symbol = text.split("::", 1)
        path = _posix(path)
        record = {"id": f"{path}::{symbol}", "kind": "symbol", "path": path, "symbol": symbol, "resolved": False}
        if path not in inventory.headers:
            record["reason"] = inventory.absence(path)
            return record
        if not symbols:
            record.update(resolved=True, pending=True)
            return record
        canonical, spec, reason = _resolve_symbol(inventory, store, path, symbol)
        if spec is None or canonical is None:
            record["reason"] = reason
            return record
        record.update(id=f"{path}::{canonical}", symbol=canonical, resolved=True,
                      start_line=spec.get("start"), end_line=spec.get("end"), hash=spec.get("hash"))
        return record
    path = _posix(text)
    if path in inventory.headers:
        return {"id": path, "kind": "file", "path": path, "resolved": True}
    if path in inventory.directories:
        return {"id": path, "kind": "directory", "path": path, "resolved": True}
    return {"id": path, "kind": "file", "path": path, "resolved": False, "reason": inventory.absence(path)}


def _evidence(inventory: _Inventory, text: str) -> dict:
    path, _, anchor = text.partition("#")
    cited_line = None
    if not anchor and ":" in path:
        head, _, tail = path.rpartition(":")
        if head and tail.isdigit():
            path, cited_line = head, int(tail)
    path = _posix(path)
    if path not in inventory.headers:
        return {"path": path, "line": None, "resolved": False, "reason": inventory.absence(path)}
    if cited_line is not None:
        lines = inventory.headers[path].get("lines")
        if lines is None:
            lines = len(inventory.text(path).splitlines())
        if not 1 <= cited_line <= lines:
            return {"path": path, "line": None, "resolved": False, "reason": f"cite {text}: no such line in the snapshot"}
        return {"path": path, "line": cited_line, "resolved": True}
    record = {"path": path, "line": None, "resolved": True}
    if anchor:
        from daodan.core.manifest_syntax import tree
        try:
            root, said, picked = tree("markdown", inventory.text(path), strict=False)
        except (ValueError, LookupError) as error:
            record.update(resolved=False, reason=str(error))
            return record
        target = slug(anchor)
        for heading in picked(root, ("atx_heading", "setext_heading")):
            content = (heading.child_by_field_name("heading_content")
                       or next((c for c in heading.named_children
                                if c.type in ("inline", "paragraph", "heading_content")), None))
            if content is None:
                continue
            heading_text = said(content).strip()
            if heading.type == "atx_heading" and heading_text.endswith("#"):
                stripped = heading_text.rstrip("#")
                if not stripped or stripped[-1] in (" ", "\t"):
                    heading_text = stripped.strip()
            if slug(heading_text.replace("`", "").replace("*", "")) == target:
                record["line"] = heading.start_point[0] + 1
                break
        else:
            record.update(resolved=False, reason=f"heading #{anchor} not found in {path}")
    return record


def resolve_members(manifest: Path, texts: list[str]) -> list[dict]:
    """Members as the snapshot knows them, each resolved or with the reason it is not."""
    with open_snapshot(manifest) as store:
        inventory = _Inventory(store)
        return [_member(inventory, store, text) for text in texts]


def resolve_evidence(manifest: Path, texts: list[str]) -> list[dict]:
    """`path`, `path:line` or `path#heading` references, each resolved or with the reason it is not."""
    with open_snapshot(manifest) as store:
        inventory = _Inventory(store)
        return [_evidence(inventory, text) for text in texts]
