"""Candidate addresses in snapshot strings. A location proves neither a service nor a connection."""
from __future__ import annotations

from collections import defaultdict
from pathlib import Path
from urllib.parse import urlsplit

from daodan.core import entries, flows, premap, secret_mask, semantic_store, service_registry, stack_recognition
from daodan.core.languages import _treesitter, get_adapter
from daodan.core.module_inventory import _Inventory, _digest
from daodan.core.snapshot_store import _unpack, open_snapshot

SCHEMA = "daodan/address-sites/v1"


def path(manifest: Path) -> Path:
    return manifest.with_name("address-sites.json")


def for_inventory(manifest: Path, digest: str) -> dict:
    """A receipt alone cannot certify a later reading of the same inventory."""
    record = stack_recognition.verified_record(path(manifest), SCHEMA)
    if (digest and record.get("inventory_digest") == digest
            and record.get("snapshot_stamp") == premap._snapshot_stamp(manifest)
            and record.get("queries") == _digest(entries.QUERIES["strings"])):
        return record
    return {}


def _names(hole, grammar: str, source: bytes, facts: flows.Facts, file: str) -> list[dict]:
    names = []
    for node in _treesitter.nodes_of_types(grammar, hole, ("identifier", "simple_identifier", "interpolated_identifier")):
        name = entries._text(source, node)
        matches = facts.constants(name, file, *entries._at(node))
        item = {"name": name}
        if len(matches) == 1:
            item.update(file=matches[0]["file"], line=matches[0]["line"])
        names.append(item)
    return names


def _strings(query, root, source: bytes):
    """Group captures by their immediate string. A nested literal belongs only to itself."""
    from tree_sitter import QueryCursor

    captures = QueryCursor(query).captures(root)
    pieces = defaultdict(set)
    for kind in ("text", "fragment", "hole"):
        for node in captures.get(kind, ()):
            pieces[node.parent].add(node)
    holes = set(captures.get("hole", ()))
    for string in sorted(pieces, key=lambda n: n.start_byte):
        parts = sorted(pieces[string], key=lambda n: n.start_byte)
        if not any(b"://" in source[n.start_byte:n.end_byte] for n in parts if n not in holes):
            continue
        # Preserve escapes between fragments, without folding any part of an expression.
        start, chunks, missing = parts[0].start_byte, [], []
        for node in parts:
            if node in holes:
                chunks.extend((source[start:node.start_byte], b"${}"))
                start = node.end_byte
                missing.append(node)
        chunks.append(source[start:parts[-1].end_byte])
        yield string, b"".join(chunks).decode("utf-8"), missing


def _public_pattern(pattern: str) -> str | None:
    """Omit credentials, query and fragment even when the secret catalogue does not recognise them."""
    try:
        url = urlsplit(pattern)
    except ValueError:
        return None
    if "@" in url.path:
        return None
    return url._replace(netloc=url.netloc.rpartition("@")[2], query="", fragment="").geturl()


def _sites(file: str, grammar: str, source: bytes, root, query, facts: flows.Facts):
    seen = set()
    protected = None
    for node, raw, holes in _strings(query, root, source):
        line, column = entries._at(node)
        end = node.end_point[0] + 1
        holder = facts.enclosing(file, line, column=column)
        function = facts.named(holder["id"]) if holder else None
        if not holes:
            key = line, function, raw
            if key in seen:
                continue
            seen.add(key)
        if protected is None:
            # Scan the entire file before cutting out a site. Masking can change UTF-8 byte offsets.
            text = source.decode("utf-8")
            masked = secret_mask.mask_prompt(text, file)
            protected = {i for i, (a, b) in enumerate(zip(text.split("\n"), masked.split("\n")), 1) if a != b}
        hidden = any(i in protected for i in range(line, end + 1))
        yield {"file": file, "line": line, "column": column, "end_line": end, "function": function,
               "pattern": None if hidden else _public_pattern(raw),
               "parts": [] if hidden else [_names(h, grammar, source, facts, file) for h in holes]}


def _scan(inventory: _Inventory, facts: flows.Facts, record: dict) -> None:
    excluded = stack_recognition._left_out(inventory.store)
    for file, header in inventory.store.iter_file_headers_only():
        if service_registry._is_excluded(file, excluded):
            continue
        language = header.get("language")
        grammar = (header.get("parser_profile") or {}).get("grammar") or entries.QUERIES["grammars"].get(language)
        if grammar not in entries.QUERIES["strings"]:
            reason = f"no strings query for {grammar or language}" if language else "no address reader for this file format"
        elif header.get("status") == "parse-skipped":
            reason = "the snapshot skipped parsing this file"
        elif (query := entries._query(grammar, "strings")) is None:
            reason = f"the {grammar} grammar or strings query is unavailable"
        else:
            try:
                text = inventory.text(file, cache=False)
            except ValueError:
                reason = "source missing or different from the snapshot"
            else:
                source = get_adapter(language).script_text(text).encode("utf-8")
                root = entries._parse(source, grammar)
                try:
                    sites = list(_sites(file, grammar, source, root, query, facts))
                except ValueError:
                    reason = "could not protect the source of address candidates"
                else:
                    record["sites"].extend(sites)
                    if not root.has_error:
                        continue
                    reason = f"{grammar} syntax errors may hide address candidates"
        record["gaps"].append({"kind": "address_sites_unread", "path": file, "detail": f"{file}: {reason}"})


def write(manifest: Path, digest: str) -> dict:
    stamp = premap._snapshot_stamp(manifest)
    record = {"schema": SCHEMA, "inventory_digest": digest, "snapshot_stamp": stamp,
              "queries": _digest(entries.QUERIES["strings"]), "sites": [], "gaps": []}
    with open_snapshot(manifest) as store:
        inventory = _Inventory(store)
        if inventory.digest != digest:
            raise ValueError("inventory changed before reading addresses")
        if store.get("reading") == "not-started":
            record["gaps"].append({"kind": "address_snapshot_missing", "detail": "read the snapshot for address sites"})
        else:
            with semantic_store.semantic_reader(store) as db:
                # Only lexical reads in this snapshot can supply declarations. No index or runtime evidence.
                reads = db.execute("SELECT payload FROM sem_references WHERE kind='read'")
                facts = flows.Facts(store, db, {"references": (), "reads": (_unpack(row[0]) for row in reads)})
                _scan(inventory, facts, record)
    if stamp != premap._snapshot_stamp(manifest):
        raise ValueError("snapshot changed while reading addresses")
    stack_recognition.publish_record(path(manifest), record)
    return record
